"""Opt-in native execution mechanics. An issued task owns admission and mathematics."""

from collections import deque
from dataclasses import asdict, dataclass
from hashlib import file_digest, sha256
import json
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import subprocess
import sys
import time
from urllib.parse import quote, unquote
from zipfile import ZIP_DEFLATED, ZipFile


def require(predicate, message):
    if not predicate:
        raise ValueError(message)


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False) + '\n').encode()


def strict_json(raw):
    def unique(items):
        result = {}
        for k, v in items:
            require(k not in result, f'Duplicate JSON member {k}')
            result[k] = v
        return result

    def bad_number(value):
        raise ValueError(f'Non-finite JSON number {value}')

    return json.loads(raw, object_pairs_hook=unique, parse_constant=bad_number)


def sha(value):
    return sha256(value).hexdigest()


def write_new(path, value):
    with path.open('xb') as stream:
        stream.write(json_bytes(value))


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


def regular_path(path):
    for node in (path, *path.parents):
        if not node.exists() and not node.is_symlink():
            continue
        attributes = getattr(node.lstat(), 'st_file_attributes', 0)
        require(not node.is_symlink() and not attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                f'Reparse or link in controlled namespace: {node}')


def windows_component(value):
    require(isinstance(value, str) and value and not value.endswith(('.', ' ')) and
            len(value.encode('utf-16-le'))//2 <= 255,
            'Invalid Windows component length or ending')
    reserved = ntpath.isreserved(value) if hasattr(ntpath,'isreserved') else PureWindowsPath(value).is_reserved()
    require(not re.search(r'[<>:"/\\|?*\x00-\x1f]', value) and not reserved,
            f'Unsafe Windows component: {value}')
    return value


def check_path_length(path, limit=240):
    # Windows counts UTF-16 code units. Leave a small margin for native adapter paths.
    require(len(str(path).encode('utf-16-le')) // 2 <= limit, f'Controlled path is too long: {path}')


def role_component(name):
    require(isinstance(name, str) and name and name not in ('.', '..') and
            not any(c in name for c in ('/', '\\')) and not any(ord(c)<32 for c in name),
            'Unsafe literal role name')
    token = 'role-' + quote(name, safe='').replace('.','%2E')
    require(decode_role(token) == name, 'Role mapping is not reversible')
    return token


def decode_role(token):
    windows_component(token)
    require(token.startswith('role-'), 'Missing role namespace prefix')
    literal = unquote(token[5:], encoding='utf-8', errors='strict')
    require(token == 'role-' + quote(literal, safe='').replace('.','%2E') and literal and literal not in ('.', '..') and
            not any(c in literal for c in ('/', '\\')) and not any(ord(c)<32 for c in literal),
            'Noncanonical role path')
    return literal


@dataclass(frozen=True)
class JobSpec:
    role: str
    command: tuple
    outputs: tuple
    counters: dict


@dataclass(frozen=True)
class NativeLimit:
    processes: int
    memory_bytes: int
    cpu_ms: int
    wall_ms: int
    read_bytes: int
    write_bytes: int
    output_bytes: int


@dataclass(frozen=True)
class SafetyWindow:
    worker: NativeLimit
    shared: NativeLimit
    workers: int
    drain_ms: int
    reserve_read: int
    reserve_write: int
    reserve_output: int
    minimum_free_bytes: int
    controller_memory: int


@dataclass(frozen=True)
class AttemptPlan:
    directory: Path
    attempt: str
    binding: str
    identity: str
    jobs: tuple
    launcher: dict
    worker_code: dict


def namespace(parent, attempt, jobs):
    """Validate every planned native path without creating it."""
    parent = Path(parent).absolute()
    require(parent.is_dir() and '..' not in parent.parts, 'Attempt parent must be an existing local directory')
    regular_path(parent)
    # Attempt names are physical IDs (use I, R1, etc.), distinct from literal role names.
    require(isinstance(attempt, str) and re.fullmatch(r'[A-Z0-9][A-Z0-9_-]{0,31}', attempt), 'Invalid attempt ID')
    directory = parent / windows_component('attempt-' + attempt)
    ids = set()
    require(jobs, 'Attempt has no jobs')
    for spec in jobs:
        token = role_component(spec.role)
        require(token.casefold() not in ids, f'Case-colliding physical role: {spec.role}')
        ids.add(token.casefold())
        require(spec.command and all(isinstance(x,str) and x and '\0' not in x for x in spec.command),
                'Invalid command argument')
        require(len(spec.command)>=4 and spec.command[1:3]==('-I','-B') and
                Path(spec.command[0]).is_absolute() and Path(spec.command[3]).is_absolute() and
                Path(spec.command[3]).suffix=='.py',
                'Commands require actual CPython, -I -B, and a named absolute adapter script')
        require(Path(spec.command[0]).absolute()==Path(sys.executable).resolve(),
                'Unqualified interpreter in worker command')
        require(isinstance(spec.counters,dict) and all(isinstance(k,str) and k and integer(v) for k,v in spec.counters.items()),
                'Invalid allocated counters')
        members = {'input.json','stdout.txt','stderr.txt','pause','native.json','final.json'}
        for output in spec.outputs:
            windows_component(output)
            require(output.casefold() not in members, f'Output collides with controlled path: {output}')
            members.add(output.casefold())
        for member in members:
            check_path_length(directory / token / member)
    for member in ('ATTEMPT.json','DISPATCHED.json','NATIVE_FINAL.json'):
        check_path_length(directory / member)
    return directory


def validate_binding(binding):
    require(isinstance(binding,str) and bool(re.fullmatch('[0-9a-f]{64}',binding)), 'Invalid exact admission SHA-256')


def prepare_attempt(parent, *, attempt, jobs, binding):
    validate_binding(binding)
    specs = tuple(JobSpec(j.role, tuple(j.command), tuple(j.outputs), j.counters.copy()) for j in jobs)
    root = namespace(parent, attempt, specs)
    interpreter=Path(sys.executable).resolve()
    bootstrap=Path(__file__).resolve().with_name('workflow_worker_bootstrap.py')
    launcher={str(path):file_identity(path) for path in (interpreter,bootstrap)}
    worker_code={j.command[3]:file_identity(Path(j.command[3])) for j in specs}
    data=attempt_identity(root,attempt,binding,specs,launcher,worker_code)
    identity = sha(json_bytes(data))
    root.mkdir(exist_ok=False)
    write_new(root / 'ATTEMPT.json', data)
    return AttemptPlan(root,attempt,binding,identity,specs,launcher,worker_code)


def attempt_identity(root,attempt,binding,jobs,launcher,worker_code):
    return dict(schema=1,path=str(root.resolve()),attempt=attempt,binding=binding,jobs=[asdict(j) for j in jobs],
                launcher=launcher,worker_code=worker_code)


def original_binding(graph):
    """Keep literal graph bytes and the unchanged verifier's graph identity together."""
    from lcl.verify import verify_graph

    verified=verify_graph(graph)
    require(verified['valid'],'Invalid named original: '+str(verified['errors']))
    raw=json_bytes(graph)
    return dict(graph=strict_json(raw),literal_sha256=sha(raw),graph_digest=verified['graph_digest'])


def validate_window(window):
    for limit in (window.worker,window.shared):
        require(all(integer(n,1) for n in asdict(limit).values()), 'Native ceilings must be positive exact integers')
    require(all(integer(x,1) for x in (window.workers,window.drain_ms,window.reserve_read,
            window.reserve_write,window.reserve_output,window.minimum_free_bytes,window.controller_memory)),
            'Missing native supervision or drain reserve')
    require(window.workers*window.worker.processes+1<=window.shared.processes and all(
        getattr(window.worker,k)<=getattr(window.shared,k) for k in asdict(window.worker)),
        'Worker ceilings exceed shared reservation')
    require(window.worker.memory_bytes+window.controller_memory<=window.shared.memory_bytes,
            'Worker and controller commitment exceed shared ceiling')
    for limit in (window.worker,window.shared):
        require(window.drain_ms<limit.wall_ms and window.drain_ms<limit.cpu_ms and
                window.reserve_read<limit.read_bytes and window.reserve_write<limit.write_bytes and
                window.reserve_output<limit.output_bytes, 'Insufficient stop-to-hard-limit headroom')


def usage(sample, elapsed, output):
    return dict(processes=sample['active_processes'], memory_bytes=sample['peak_tree_commit'],
                cpu_ms=(sample['user_100ns']+sample['kernel_100ns']+9999)//10000,
                wall_ms=elapsed,read_bytes=sample['read_bytes'],write_bytes=sample['write_bytes'],output_bytes=output)


def violations(actual, limit):
    return [k for k,v in asdict(limit).items() if not isinstance(actual,dict) or
            not integer(actual.get(k)) or actual[k]>v]


def file_identity(path):
    regular_path(path)
    require(path.is_file(), f'Missing regular payload: {path}')
    with path.open('rb') as stream:
        return dict(bytes=os.fstat(stream.fileno()).st_size,sha256=file_digest(stream,'sha256').hexdigest())


def classify_receipt(path, attempt_id, spec, native, limit, *, archived=False):
    """A complete application receipt cannot override native usage or containment."""
    charged = spec.counters.copy()
    over = violations(native.get('actual',{}),limit)
    if over:
        return dict(status='CAP_EXCEEDED',charged=charged,reason=', '.join(over))
    if type(native.get('exit_code')) is not int or native['exit_code']!=0 or native.get('reason') or native.get('drained') is not True:
        return dict(status='UNSEALED',charged=charged,reason='Native interruption, exit or incomplete drain')
    try:
        expected={'INPUT.json','stdout.txt','stderr.txt','FINAL.json',*spec.outputs}
        if archived:
            expected.add('NATIVE.json')
        require({p.name for p in path.iterdir()}==expected and {p.name for p in artifact_files(path)}==expected,
                'Missing or undeclared worker output')
        ingress=dict(attempt_identity=attempt_id,role=spec.role,allocation=spec.counters)
        require((path/'INPUT.json').read_bytes()==json_bytes(ingress),'Altered worker input receipt')
        fp = path / 'FINAL.json'
        regular_path(fp)
        release = strict_json(fp.read_bytes())
        require(set(release)=={'attempt_identity','role','charges','files','status'} and
                release['status'] in ('SEALED','INCOMPLETE'), 'Malformed worker receipt')
        require((release['attempt_identity'],release['role'])==(attempt_id,spec.role), 'Wrong worker identity')
        actual = release['charges']
        require(isinstance(actual,dict) and actual.keys()==charged.keys() and all(
            integer(actual[k]) and actual[k]<=v for k,v in charged.items()), 'Invalid or excessive logical charges')
        payload=release['files']
        require(isinstance(payload,dict) and all(isinstance(v,dict) and integer(v.get('bytes'))
                for v in payload.values()) and payload=={n:file_identity(path/n) for n in spec.outputs},
                'Altered payload inventory')
    except (ValueError,TypeError,OSError,AttributeError) as exc:
        return dict(status='UNSEALED',charged=charged,reason=str(exc))
    return dict(status=release['status'],charged=actual,receipt=file_identity(fp))


def output_bytes(path):
    return sum(p.stat().st_size for p in artifact_files(path))


def artifact_files(root):
    def fail(exc):
        raise exc

    for directory, dirs, files in os.walk(root,followlinks=False,onerror=fail):
        parent=Path(directory)
        member_names=set()
        for name in dirs+files:
            windows_component(name)
            require(name.casefold() not in member_names, f'Case-colliding artifact: {parent/name}')
            member_names.add(name.casefold())
            regular_path(parent/name)
            check_path_length(parent/name)
        for name in files:
            path=parent/name
            require(path.is_file(),f'Irregular artifact: {path}')
            yield path


def artifact_identities(root):
    if not root.exists():
        require(not root.is_symlink(),'Redirected artifact folder')
        return {}
    regular_path(root)
    return {p.relative_to(root).as_posix():file_identity(p) for p in sorted(artifact_files(root))}


def stop_threshold(actual, limit, window):
    thresholds = dict(cpu_ms=window.drain_ms,wall_ms=window.drain_ms,
                      read_bytes=window.reserve_read,write_bytes=window.reserve_write,
                      output_bytes=window.reserve_output)
    for k,reserve in thresholds.items():
        if actual[k]>=getattr(limit,k)-reserve:
            return f'{k} stop threshold'
    for k in ('processes','memory_bytes'):
        if actual[k]>getattr(limit,k):
            return f'{k} ceiling'
    return None


def footered(receipt, window):
    """Bind terminal bytes and conservative final write/output charges exactly."""
    actual=receipt['actual']
    footer=0
    for _ in range(12):
        charge={k:actual[k]+footer if actual[k] is not None else None
                for k in ('write_bytes','output_bytes')}
        receipt['terminal_bytes']=footer
        receipt['final_charged']=charge
        over=any(charge[k] is not None and charge[k]>getattr(window.shared,k) for k in charge)
        if over and 'terminal evidence headroom' not in receipt['over']:
            receipt['over'].append('terminal evidence headroom')
            if receipt['status']!='CUSTODY_UNRESOLVED':
                receipt['status']='CAP_EXCEEDED'
        size=len(json_bytes(receipt))
        if size==footer:
            return receipt
        footer=size
    raise RuntimeError('Terminal accounting could not stabilize')


def unresolved_receipt(plan,active,reservations,unentered):
    return dict(attempt_identity=plan.identity,status='CUSTODY_UNRESOLVED',active_processes=active,
                custody_error='Terminal detail exceeds reserved evidence or write headroom',
                entered_reservations=reservations,unentered=unentered)


def minimum_receipt_reserve(plan,window):
    """Bound all role keys and reservations plus the no-readback fallback marker."""
    reservations={j.role:j.counters for j in plan.jobs}
    roles=list(reservations)
    return max(len(json_bytes(unresolved_receipt(plan,active,reservations,roles)))
               for active in (None,window.shared.processes))


class Worker:
    """Assign a gated process to both existing native Job objects before release."""

    def __init__(self, Job, shared, folder, spec, plan, limit):
        folder.mkdir(exist_ok=False)
        self.folder,self.spec,self.start = folder,spec,time.monotonic()
        self.reason = self.paused = self.process = None
        write_new(folder/'INPUT.json',dict(attempt_identity=plan.identity,role=spec.role,allocation=spec.counters))
        self.job = Job(memory=limit.memory_bytes,processes=limit.processes,user_cpu_ms=limit.cpu_ms)
        try:
            with (folder/'stdout.txt').open('xb') as out,(folder/'stderr.txt').open('xb') as err:
                executable,_,_,worker,*options=spec.command
                bootstrap=Path(__file__).resolve().with_name('workflow_worker_bootstrap.py')
                code=bootstrap.read_bytes()
                require(dict(bytes=len(code),sha256=sha(code))==plan.launcher[str(bootstrap)],
                        'Bound launcher changed at handoff')
                command=(executable,'-I','-B','-S','-c',code.decode(),plan.worker_code[worker]['sha256'],worker,*options)
                self.process=subprocess.Popen(command,cwd=folder,stdout=out,stderr=err,
                                              stdin=subprocess.PIPE,creationflags=0x00000008)
                for native in (shared,self.job):
                    native.check(native.assign(native.handle,int(self.process._handle)))
                self.process.stdin.write(b'contained\n')
                self.process.stdin.close()
        except BaseException:
            try:
                if self.process is not None:
                    if self.process.poll() is None:
                        self.process.kill()
                    self.process.wait(timeout=2)
                    self.process.stdin.close()
            finally:
                self.job.close(self.job.handle)
            raise

    def sample(self):
        return usage(self.job.sample(), int((time.monotonic()-self.start)*1000), output_bytes(self.folder))

    def pause(self, reason):
        if self.paused is None:
            self.paused,self.reason=time.monotonic(),reason
            (self.folder/'pause').touch(exist_ok=False)

    def terminate(self):
        if self.job.sample()['active_processes']:
            self.job.check(self.job.kill(self.job.handle,90))

    def close_after_stop(self, milliseconds):
        try:
            self.terminate()
            deadline=time.monotonic()+milliseconds/1000
            while self.job.sample()['active_processes'] and time.monotonic()<deadline:
                time.sleep(0.01)
            if self.job.sample()['active_processes']:
                raise RuntimeError('Terminal native drain failed')
            self.process.wait(timeout=milliseconds/1000)
        finally:
            self.job.close(self.job.handle)


def run_attempt(plan, window, *, expected_binding, observe_stop=None):
    """Run only an already admitted opt-in adapter. Returns engineering receipts, not authority."""
    from tools.d403_run import Controller
    from tools.d405_run import host_memory
    from tools.v5_native import Job

    validate_window(window)
    require(os.name=='nt', 'This adapter requires Windows Job Objects')
    require(expected_binding==plan.binding, 'Mismatch with caller-bound admission')
    root = plan.directory
    regular_path(root)
    regular_path(root/'ATTEMPT.json')
    identity=attempt_identity(root,plan.attempt,plan.binding,plan.jobs,plan.launcher,plan.worker_code)
    require(sha(json_bytes(identity))==plan.identity==sha((root/'ATTEMPT.json').read_bytes()), 'Changed attempt or roster')
    require(root==namespace(root.parent,plan.attempt,plan.jobs),'Changed physical namespace')
    require(list(root.iterdir())==[root/'ATTEMPT.json'], 'Attempt is already used or has unexpected files')
    for p,expected in (plan.launcher|plan.worker_code).items():
        require(file_identity(Path(p))==expected,f'Changed worker input at dispatch: {p}')
    require(min(window.reserve_output,window.reserve_write)>=minimum_receipt_reserve(plan,window),
            'Insufficient reserved bytes for the roster-bound terminal fallback')
    work, shared = window.worker, window.shared
    slots = min(window.workers,len(plan.jobs), (getattr(os,'process_cpu_count',os.cpu_count)() or 1),
                (shared.memory_bytes-window.controller_memory)//work.memory_bytes)
    total_jobs = deque(plan.jobs)
    started=time.monotonic()
    controller=Controller()
    initial=controller.read()
    require(initial['peak_commit']<=window.controller_memory and slots>=1,
            'Insufficient controller or worker commitment headroom')
    require(shutil.disk_usage(root).free>=window.minimum_free_bytes+shared.output_bytes+window.reserve_write,
            'Insufficient exclusive workspace and drain storage')
    memory=host_memory()
    require(min(memory['available'],memory['page_available'])>=shared.memory_bytes,
            'Insufficient shared memory and page-file commitment')
    stop=None
    active={}
    outcomes={}
    peak=0
    launching=None
    custody_error=None

    def shared_usage(job,*,custody_observation=True):
        output=output_bytes(root) if custody_observation else None
        native = job.sample()
        current = controller.read()
        native['active_processes'] += 1  # the supervisor is outside the worker Job
        native['peak_tree_commit'] += current['peak_commit']
        native['user_100ns'] += current['cpu_100ns']-initial['cpu_100ns']
        for k in ('read','write'):
            native[k+'_bytes'] += current[k]-initial[k]
        return usage(native,int((time.monotonic()-started)*1000),output)

    with Job(memory=shared.memory_bytes-window.controller_memory,processes=shared.processes-1,
             user_cpu_ms=shared.cpu_ms) as job:
        write_new(root/'DISPATCHED.json',dict(identity=plan.identity,window=asdict(window),workers=slots))
        try:
            while active or (total_jobs and stop is None):
                stop = stop or stop_threshold(shared_usage(job),shared,window)
                if not stop and shutil.disk_usage(root).free<window.minimum_free_bytes+window.reserve_write:
                    stop='native storage headroom'
                if not stop and observe_stop and observe_stop():
                    stop='operator interruption'
                if not stop and total_jobs and len(active)<slots:
                    spec=total_jobs.popleft()
                    launching=spec
                    try:
                        active[spec.role]=Worker(Job,job,root/role_component(spec.role),spec,plan,work)
                    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
                        outcomes[spec.role]=dict(status='UNSEALED',charged=spec.counters.copy(),reason=f'Launch failed: {exc}')
                        stop='native launch failure'
                    launching=None
                peak=max(peak,job.sample()['active_processes'])
                for role,item in list(active.items()):
                    current=item.sample()
                    failed=stop or stop_threshold(current,work,window)
                    if item.process.poll() is not None and not item.job.sample()['active_processes']:
                        native=dict(exit_code=item.process.returncode,reason=item.reason,actual=current,drained=True)
                        # The per-role terminal file is part of the output ceiling.
                        for _ in range(4):
                            measured=current['output_bytes']+len(json_bytes(native))
                            if native['actual']['output_bytes']==measured:
                                break
                            native['actual']=current|dict(output_bytes=measured)
                        require(native['actual']['output_bytes']==current['output_bytes']+len(json_bytes(native)),
                                'Cannot close exact per-role evidence byte accounting')
                        verdict=classify_receipt(item.folder,plan.identity,item.spec,native,work)
                        write_new(item.folder/'NATIVE.json',native)
                        outcomes[role]=verdict
                        item.job.close(item.job.handle)
                        del active[role]
                        if verdict['status']=='CAP_EXCEEDED':
                            stop='native worker hard ceiling exceeded'
                    else:
                        if not failed and item.process.poll() is not None:
                            failed='descendants remained after parent exit'
                        if failed:
                            item.pause(failed)
                        if item.paused is not None and (time.monotonic()-item.paused)*1000>=window.drain_ms:
                            item.terminate()
                            if (time.monotonic()-item.paused)*1000>=2*window.drain_ms:
                                raise RuntimeError('Native process tree failed to drain under hard Job containment')
                if len(active)>=slots or not total_jobs or stop:
                    if active:
                        time.sleep(0.01)
        except BaseException as exc:
            stop=stop or f'{type(exc).__name__}: {exc}'
            if launching is not None and launching.role not in outcomes:
                outcomes[launching.role]=dict(status='UNSEALED',charged=launching.counters.copy(),reason=stop)
        finally:
            for role,item in active.items():
                outcomes[role]=dict(status='UNSEALED',charged=item.spec.counters.copy(),reason=stop or 'Native stop')
                try:
                    item.close_after_stop(window.drain_ms)
                except BaseException as exc:
                    custody_error=f'{type(exc).__name__}: {exc}'
        try:
            remaining=job.sample()['active_processes']
            if remaining:
                job.check(job.kill(job.handle,90))
                deadline=time.monotonic()+window.drain_ms/1000
                while (remaining:=job.sample()['active_processes']) and time.monotonic()<deadline:
                    time.sleep(0.01)
        except BaseException as exc:
            remaining=None
            custody_error=f'Shared native stop or observation failed: {exc}'
        try:
            for role,verdict in outcomes.items():
                verdict['artifacts']=artifact_identities(root/role_component(role))
            actual=shared_usage(job)
        except (OSError,ValueError) as exc:
            custody_error=f'Unsafe or unavailable attempt payload inventory: {exc}'
            try:
                actual=shared_usage(job,custody_observation=False)
            except (OSError,ValueError):
                actual={k:None for k in asdict(shared)}
    over = violations(actual,shared)
    status='STOPPED' if stop else ('SEALED' if all(r['status']=='SEALED' for r in outcomes.values()) else 'INCOMPLETE')
    if remaining or custody_error:
        status='CUSTODY_UNRESOLVED'
    elif over:
        status='CAP_EXCEEDED'
    receipt=dict(attempt_identity=plan.identity,status=status,custody_error=custody_error,
                 stop=stop,over=over,active_processes=remaining,actual=actual,workers=slots,peak=peak,
                 outcomes=outcomes,unentered=[item.role for item in total_jobs])
    receipt=footered(receipt,window)
    if receipt['terminal_bytes']>min(window.reserve_output,window.reserve_write):
        reservations={j.role:j.counters for j in plan.jobs if j.role in outcomes}
        receipt=unresolved_receipt(plan,remaining,reservations,receipt['unentered'])
    write_new(root/'NATIVE_FINAL.json',receipt)
    return receipt


def checked_terminal(plan):
    root = plan.directory
    terminal=root/'NATIVE_FINAL.json'
    regular_path(terminal)
    raw=terminal.read_bytes()
    final=strict_json(raw)
    keys={'attempt_identity','status','custody_error','stop','over','active_processes','actual','workers',
          'peak','outcomes','unentered','terminal_bytes','final_charged'}
    require(isinstance(final,dict) and final.keys()==keys and final['attempt_identity']==plan.identity and
            type(final['active_processes']) is int and final['active_processes']==0 and final['custody_error'] is None and
            final['status'] in {'SEALED','INCOMPLETE','STOPPED','CAP_EXCEEDED'} and
            type(final['terminal_bytes']) is int and final['terminal_bytes']==len(raw),
            'Attempt is missing a bound drained terminal receipt')
    roles={j.role:j for j in plan.jobs}
    outcomes,unentered=final['outcomes'],final['unentered']
    require(isinstance(outcomes,dict) and isinstance(unentered,list) and all(isinstance(k,str) for k in unentered) and
            len(set(unentered))==len(unentered) and set(outcomes).isdisjoint(unentered) and
            set(outcomes)|set(unentered)==set(roles),'Incomplete entered/unentered role partition')
    for role,value in outcomes.items():
        maximum=roles[role].counters
        require(isinstance(value,dict) and value.get('status') in {'SEALED','INCOMPLETE','UNSEALED','CAP_EXCEEDED'} and
                isinstance(value.get('charged'),dict) and value['charged'].keys()==maximum.keys() and all(
                integer(value['charged'][k]) and value['charged'][k]<=n for k,n in maximum.items()),
                'Invalid terminal role reservation')
        if value['status'] in {'UNSEALED','CAP_EXCEEDED'}:
            require(value['charged']==maximum,'Open role requires a full reservation')
    if final['status']=='SEALED':
        require(not unentered and all(v['status']=='SEALED' for v in outcomes.values()),
                'Sealed attempt contains incomplete roles')
    actual=final['actual']
    require(isinstance(actual,dict) and actual.keys()==NativeLimit.__dataclass_fields__.keys() and
            all(integer(x) for x in actual.values()),'Invalid terminal resource measurements')
    require(final['final_charged']=={k:actual[k]+len(raw) for k in ('write_bytes','output_bytes')} and
            actual['output_bytes']+len(raw)==output_bytes(root),'Terminal evidence bytes disagree')
    require(file_identity(root/'ATTEMPT.json')['sha256']==plan.identity,'Archived attempt manifest changed')
    dispatched=root/'DISPATCHED.json'
    regular_path(dispatched)
    dispatch=strict_json(dispatched.read_bytes())
    require(dispatch.get('identity')==plan.identity,'Archived dispatch identity changed')
    limit=NativeLimit(**dispatch['window']['worker'])
    for role,outcome in outcomes.items():
        folder=root/role_component(role)
        require(outcome.get('artifacts')==artifact_identities(folder),f'Archived role artifacts changed: {role}')
        if outcome['status'] in {'SEALED','INCOMPLETE'}:
            native=strict_json((folder/'NATIVE.json').read_bytes())
            verdict=classify_receipt(folder,plan.identity,roles[role],native,limit,archived=True)
            require(verdict=={k:v for k,v in outcome.items() if k!='artifacts'},f'Archived worker seal changed: {role}')


def seal_archive(plan, destination, inventory, *, staging_bytes, minimum_free_bytes):
    """Copy a drained attempt with exclusive paths and byte-level readback."""
    root = plan.directory
    checked_terminal(plan)
    destination,inventory=Path(destination).absolute(),Path(inventory).absolute()
    for path in (destination,inventory):
        regular_path(path)
        windows_component(path.name)
        check_path_length(path)
        require(not path.exists() and not path.is_relative_to(root), 'Archive destinations must be fresh and outside attempt')
    require(destination.parent==inventory.parent and destination.name.casefold()!=inventory.name.casefold(),
            'Archive and inventory require distinct paths in one parent')
    members = {p.relative_to(root).as_posix():file_identity(p) for p in sorted(artifact_files(root))}
    # Bound headers, central-directory records, optional ZIP64 fields and compression expansion.
    raw_total=sum(r['bytes'] for r in members.values())
    required=2*raw_total+sum(1024+2*len(name.encode()) for name in members)+4096
    required+=len(json_bytes(members))+1024
    require(integer(staging_bytes,1) and integer(minimum_free_bytes,1) and required<=staging_bytes and
            shutil.disk_usage(destination.parent).free>=minimum_free_bytes+staging_bytes,
            'Archive exceeds approved staging or free storage')
    with ZipFile(destination,'x',compression=ZIP_DEFLATED) as archive:
        for name in members:
            archive.write(root/name,name)
    with ZipFile(destination) as archive:
        require(len(archive.namelist())==len(members) and set(archive.namelist())==set(members) and
                archive.testzip() is None,'Archive member or CRC mismatch')
        for name,expected in members.items():
            with archive.open(name) as stream:
                actual=dict(bytes=archive.getinfo(name).file_size,sha256=file_digest(stream,'sha256').hexdigest())
            require(actual==expected==file_identity(root/name),f'Archived payload identity mismatch: {name}')
    require(set(members)=={p.relative_to(root).as_posix() for p in artifact_files(root)},
            'Attempt namespace changed during archive readback')
    checked_terminal(plan)
    record=dict(attempt_identity=plan.identity,archive=file_identity(destination),members=members)
    write_new(inventory,record)
    return record
