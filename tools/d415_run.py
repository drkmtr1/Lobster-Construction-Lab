"""Detached Windows Job supervisor for the D415 retained quota chambers."""
import argparse
from collections import Counter, deque
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))

from d403_run import Controller, runtime_files, sha
from d403_signed import ROOT, require, wire
from d405_run import host_memory
from d409_run import GIB, MIB, GUARDS, Lease, total_cpu
from d415_freeze import DOC,FIXTURE,PURPOSE,TOTALS,summarize
from d415_finish import UNION_RESERVE,finish
from d409_aux import Limit
from v5_native import Job

SHARED = dict(memory=32*GIB,processes=32,user_cpu_ms=5_750_000)
INDIVIDUAL = dict(memory=GIB,processes=1,user_cpu_ms=115_000)
BOUND = GUARDS | dict(cpu=5400,wall=1680,read=1280*MIB,write=448*MIB,job_cpu=103,job_wall=265,job_read=40*MIB,job_write=8*MIB,drain=10)
FILES = (
    'tools/d415_chambers.py','tools/d415_freeze.py','tools/d415_run.py','tools/d415_worker.py',
    'tools/d415_controls.py','tools/d415_union.py','tools/d415_finish.py','tools/d414_blocks.py',
    'tools/d414_worker.py','tools/d414_freeze.py','tools/d403_run.py','tools/d403_signed.py',
    'tools/d405_run.py','tools/d409_run.py','tools/d409_worker.py','tools/d409_aux.py','tools/v5_native.py',
    'lcl/__init__.py','lcl/model.py','lcl/verify.py','research/MASTER_PROOF_WORKING.md',
)
DOCS = ('D414_ACCEPTANCE.md','D415_ISSUED_PACKET.txt','DECISION.md','PROOFS.md','MATH_REVIEW.md',
        'FROZEN_PUBLIC.json','ROSTER_REVIEW.md','ADMISSION.md','CONTROLS.json','READINESS.md','RECOVERY.md')


def identities():
    runtime = Path(sys.executable).resolve().parent
    paths = [ROOT/p for p in FILES]+[DOC/p for p in DOCS]+runtime_files()
    paths += [runtime/p for p in ('Lib/argparse.py','Lib/functools.py','Lib/collections/__init__.py',
                                   'Lib/subprocess.py','Lib/pathlib/__init__.py','Lib/shutil.py',
                                   'Lib/bisect.py','Lib/sqlite3/__init__.py','Lib/sqlite3/dbapi2.py',
                                   'Lib/fractions.py','Lib/numbers.py','Lib/decimal.py',
                                   'Lib/_pydecimal.py','DLLs/_decimal.pyd')]
    return {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
             'runtime/'+p.relative_to(runtime).as_posix()):sha(p) for p in paths}


def validate(release,freeze,out):
    live = subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()
    head = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    require(live==[head,'refs/heads/main'] and head==release['main'],'Stale live binding')
    require(not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT),'Dirty execution checkout')
    roster = json.loads((DOC/'FROZEN_PUBLIC.json').read_bytes())
    require(release['allocation']=='I' and release['sources']==identities()
            and release['freeze']==sha(freeze)==roster['local_freeze_sha256']
            and release['output']==out.relative_to(ROOT).as_posix()
            and release['shared']==SHARED and release['individual']==INDIVIDUAL
            and release['guards']==BOUND and not out.exists(),'Stale or used release identity')


def launch(freeze,out,fixture='science',*,admitted=None,fixture_guards=None):
    freeze,out = freeze.resolve(),out.resolve()
    require(out.is_relative_to(ROOT/'runs') and freeze.is_relative_to(ROOT/'runs')
            and not out.exists(),'Exclusive ignored outputs and frozen inputs required')
    raw = freeze.read_bytes()
    identity = hashlib.sha256(raw).hexdigest()
    frozen = json.loads(raw)
    science = fixture=='science'
    purpose = PURPOSE if science else FIXTURE
    require(frozen['purpose']==purpose and (not science or (admitted==identity and fixture_guards is None)),
            'Science and disposable release scopes differ')
    tasks = deque(enumerate(frozen['jobs']))
    n_roles = len(tasks)
    if science:
        recomputed=summarize(frozen['rows'],frozen['jobs'])
        require(len(frozen['rows'])==18 and n_roles==397
                and dict(recomputed)==frozen['bounds']
                and all(recomputed[k]+UNION_RESERVE.get(k,0)<=v for k,v in TOTALS.items()),
                'Actual admitted role count or science ceiling changed')
    available = host_memory()
    safe_width=min(available['available'],available['page_available'])//GIB-2
    width=min(n_roles,os.process_cpu_count() or 1,SHARED['processes'],safe_width)
    require(width>0 and len(tasks)<=397,'Insufficient physical or native commit headroom')
    require(shutil.disk_usage(out.parent).free>=18*GIB,'Insufficient native storage headroom')
    guards = BOUND|(fixture_guards or {})
    shared = SHARED if science else SHARED|dict(user_cpu_ms=90_000)
    individual = INDIVIDUAL if science else INDIVIDUAL|dict(user_cpu_ms=30_000)
    ctl = Controller()
    start = ctl.read()
    tick = time.monotonic()
    out.mkdir()
    jobs,sealed = {},{}
    peak,leases = 0,0
    pause,reason = None,None

    def combined(sup,native):
        return dict(cpu_100ns=sup['cpu_100ns']-start['cpu_100ns']+
                    native['user_100ns']+native['kernel_100ns'],
                    read=sup['read']-start['read']+native['read_bytes'],
                    write=sup['write']-start['write']+native['write_bytes'])

    with Job(**shared) as container:
        while jobs or (tasks and pause is None):
            while tasks and len(jobs)<width and pause is None:
                i,task = tasks.popleft()
                key = task['key']
                folder = out/key
                command = [sys.executable,'-I','-B',str(ROOT/'tools/d415_worker.py'),
                           str(freeze),identity,str(folder),str(i),fixture]
                jobs[key] = Lease(container,folder,command,individual)
                leases = max(leases,len(jobs))
            now = time.monotonic()
            sample = container.sample()
            peak = max(peak,sample['active_processes'])
            sup = ctl.read()
            totals = combined(sup,sample)
            if pause is None:
                if totals['cpu_100ns']>=guards['cpu']*10**7 or now-tick>=guards['wall']:
                    reason = 'shared-time-guard'
                elif totals['read']>=guards['read'] or totals['write']>=guards['write']:
                    reason = 'shared-I/O-guard'
                elif (host_memory()['available']<4*GIB or shutil.disk_usage(out).free<16*GIB+256*MIB
                      or sup['peak_commit']>=256*MIB):
                    reason = 'shared-native-headroom'
                if reason:
                    pause = now
            for key,lease in list(jobs.items()):
                if lease.proc.poll() is not None:
                    rec = lease.seal(start['peak_commit'])
                    rec['within_issued_D415_job'] = (rec['within_job'] and total_cpu(rec['measured'])<=120
                                                     and rec['elapsed']<=300
                                                     and rec['measured']['read_bytes']<=64*MIB
                                                     and rec['evidence_before_seal']<=16*MIB-65536
                                                     and rec['measured']['write_bytes']<=32*MIB)
                    sealed[key] = rec
                    del jobs[key]
                    if (not rec['within_issued_D415_job'] or (rec['exit_code'] and not rec['killed'])) and pause is None:
                        reason,pause = 'native-worker-failure',now
                    continue
                stats = lease.job.sample()
                if fixture=='force' and (lease.path/'force_ready').exists():
                    lease.terminate('disposable interruption')
                    continue
                if pause is not None:
                    lease.pause(reason)
                elif (stats['read_bytes']>=guards['job_read'] or stats['write_bytes']>=guards['job_write']
                      or total_cpu(stats)>=guards['job_cpu'] or now-lease.clock>=guards['job_wall']):
                    lease.pause('per-role native guard')
                if ((lease.paused is not None and now-lease.paused>=guards['drain'])
                    or stats['read_bytes']>=52*MIB or stats['write_bytes']>=24*MIB
                    or total_cpu(stats)>=114 or now-lease.clock>=287):
                    lease.terminate(lease.reason or 'hard per-role safeguard')
            if jobs:
                time.sleep(.025)
        final = container.sample()
        require(not final['active_processes'],'Native workers failed to drain')
    scientific = Counter()
    unsealed = {}
    receipts = {}
    by_key = {r['key']:r for r in frozen['jobs']}
    for key in sealed:
        file = out/key/'RECEIPT.json'
        if file.is_file():
            raw = file.read_bytes()
            receipt = json.loads(raw)
            require(receipt['key']==key and receipt['identity']==identity, 'Unsealed science receipt')
            if science:
                require(all(receipt['counters'].get(k,0)<=v for k,v in by_key[key]['bounds'].items()),
                        'Measured work exceeded its bounded preflight reservation')
            scientific.update(receipt['counters'])
            receipts[key]=hashlib.sha256(raw).hexdigest()
        elif sealed[key]['exit_code']==0:
            raise ValueError('Normally exited job lacks immutable receipt')
        elif science:
            unsealed[key] = dict(reason=sealed[key]['reason'], exit_code=sealed[key]['exit_code'],
                                 reservation=by_key[key]['bounds'])
            scientific.update(by_key[key]['bounds'])
    union=None
    if (science or fixture=='union') and reason is None and not tasks and not unsealed:
        def guard_union():
            snap=ctl.read()
            now=combined(snap,final)
            if (now['cpu_100ns']>=guards['cpu']*10**7 or time.monotonic()-tick>=guards['wall']
                or now['read']>=guards['read'] or now['write']>=guards['write']
                or snap['peak_commit']>=256*MIB or shutil.disk_usage(out).free<16*GIB+256*MIB):
                raise Limit('union-native-guard')
        union=finish(frozen,out,receipts,guard_union)
        scientific.update(union['counters'])
    evidence = sum(p.stat().st_size for p in out.rglob('*') if p.is_file())
    sup = ctl.read()
    totals = combined(sup,final)
    elapsed = time.monotonic()-tick
    commit = final['peak_tree_commit']+sup['peak_commit']
    within = (totals['cpu_100ns']<=6000*10**7 and elapsed<=1800 and totals['read']<=2*GIB
              and totals['write']<=GIB-MIB and evidence<=512*MIB-MIB and commit<=34*GIB
              and peak+1<=34 and all(r['within_issued_D415_job'] for r in sealed.values()))
    if science:
        within = within and all(scientific[k]<=v for k,v in TOTALS.items())
    result = dict(purpose=fixture,freeze=identity,shared=shared,individual=individual,guards=guards,
                  measured=final,combined=totals,peak_in_job=peak,peak_worker_leases=leases,
                  logical_processors=os.process_cpu_count(),peak_commit=commit,elapsed=elapsed,
                  evidence_before_seal=evidence,within_allocation=within,reason=reason,
                  remaining=[r[1]["key"] for r in tasks],roles=sealed,available_at_start=available,
                  scientific=dict(scientific),receipt_hashes=receipts,unsealed_reserved=unsealed,union=union)
    with (out/'NATIVE.json').open('xb') as f:
        f.write(wire(result))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('freeze',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--release',type=Path,required=True)
    args = parser.parse_args()
    release = json.loads(args.release.read_bytes())
    freeze,out = args.freeze.resolve(),args.out.resolve()
    validate(release,freeze,out)
    result = launch(freeze,out,admitted=release['freeze'])
    print(json.dumps({k:v for k,v in result.items() if k!='roles'}))
    require(result['within_allocation'],'Native result outside admitted envelope')


if __name__=='__main__':
    main()
