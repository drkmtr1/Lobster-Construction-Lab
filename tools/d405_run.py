"""One D405 allocation with Windows Job accounting and a bounded controller."""
import ctypes as ct
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT, require, wire
from d403_run import Controller, runtime_files, sha
from v5_native import execute

MIB,GIB = 1<<20,1<<30
BASE = dict(memory_bytes=2*GIB,processes=26,cpu_ms=3_500_000,wall_ms=1_760_000,
            read_stop_bytes=1792*MIB,write_stop_bytes=384*MIB,log_stop_bytes=2*MIB)
DOC = ROOT/'evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION'
FILES = ['tools/'+p+'.py' for p in ('d405_batch','d405_freeze','d405_run','d405_worker','d405_controls',
                                    'd404_core','d403_signed','d403_run','v5_native')]
FILES += ['lcl/__init__.py','lcl/model.py','lcl/verify.py']
DOCS = ('D404_ACCEPTANCE.md','D405_ISSUED_PACKET.txt','DECISION.md','PROOFS.md','FROZEN_PUBLIC.json','ROSTER_REVIEW.md',
        'MATH_REVIEW.md','ADMISSION.md','READINESS.md','CONTROLS.json')


class HostMemory(ct.Structure):
    _fields_ = [('length',ct.c_uint32),('load',ct.c_uint32)] + [(p,ct.c_uint64) for p in
       ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]


def host_memory():
    data = HostMemory()
    data.length = ct.sizeof(data)
    if not ct.WinDLL('kernel32',use_last_error=True).GlobalMemoryStatusEx(ct.byref(data)):
        raise ct.WinError(ct.get_last_error())
    return {'total':data.total,'available':data.available,'page_available':data.page_available}


def identities():
    runtime = Path(sys.executable).resolve().parent
    paths = [ROOT/p for p in FILES]+[DOC/p for p in DOCS]+runtime_files()
    lib = runtime/'Lib'
    paths += [p for p in (lib/'collections/__init__.py',lib/'itertools.py',lib/'subprocess.py',
                         lib/'pathlib/__init__.py',lib/'heapq.py') if p.is_file()]
    return {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
             'runtime/'+p.relative_to(runtime).as_posix()):sha(p) for p in paths}


def release_check(r,live,roster,out):
    local = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    require(r['allocation']=='I' and r['main']==local==live, 'Stale or unauthorized allocation')
    require(not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT),'Dirty release checkout')
    require(r['sources']==identities() and r['frozen']==sha(roster) and r['output']==str(out) and
            r['limits']==BASE and r['lanes']==24, 'Binding changed')
    require(not out.exists(), 'Allocation has a prior output')


def launch(mode,roster,out,lanes,*,limits=None,pause=False,force=False):
    roster,out = roster.resolve(),out.resolve()
    require(roster.is_relative_to(ROOT/'runs') and out.is_relative_to(ROOT/'runs'), 'Local scoped outputs only')
    require(1<=lanes<=min(24,os.process_cpu_count() or 1),'Unsafe worker lane count')
    require(shutil.disk_usage(out.parent).free>=24*GIB+512*MIB,'Insufficient free storage')
    mem = host_memory()
    require(mem['available']>=10*GIB and mem['page_available']>=10*GIB,'Unavailable host commit reserve')
    # Inherited console: at most one helper for the dispatcher, no helper per lane.
    process_reserve = lanes+2
    lim = BASE | {'processes':process_reserve} if limits is None else limits
    require(lim['processes']==process_reserve and lim['memory_bytes']<=BASE['memory_bytes'],'Unsafe Job reservation')
    out.mkdir()
    if pause:
        (out/'pause').touch(exist_ok=False)
    before_id = sha(roster)
    ctr = Controller()
    before = ctr.read()
    native = {}
    max_active = 0

    def sample(a):
        nonlocal max_active
        native.update(a)
        max_active = max(max_active,a['active_processes'])

    def stop():
        a = ctr.read()
        if a['peak_commit']>256*MIB:
            return 'Controller commit guard'
        if native['active_processes']>lim['processes']:
            return 'Native active process guard'
        if a['cpu_100ns']-before['cpu_100ns']+native['user_100ns']+native['kernel_100ns']>=lim['cpu_ms']*10000:
            return 'Combined CPU guard'
        if (a['read']-before['read']+native['read_bytes']>=lim['read_stop_bytes'] or
                a['write']-before['write']+native['write_bytes']>=lim['write_stop_bytes']):
            return 'Combined I/O guard'
        if host_memory()['available']<8*GIB or shutil.disk_usage(out).free<24*GIB+64*MIB:
            return 'Host reserve guard'
        if force and any(out.glob('*/started')):
            return 'Forced disposable descendant drain'
        return None

    result = execute([sys.executable,'-I','-B',str(ROOT/'tools/d405_worker.py'),'dispatch',str(roster),str(out),
                      before_id,mode,str(lanes)],lim,out/'stdout.txt',out/'stderr.txt',cwd=out,
                     env=os.environ.copy(),stop=stop,observe=sample)
    after = ctr.read()
    child = result['measured']
    cpu = after['cpu_100ns']-before['cpu_100ns']+child['user_100ns']+child['kernel_100ns']
    read = after['read']-before['read']+child['read_bytes']
    written = after['write']-before['write']+child['write_bytes']
    peak = after['peak_commit']+child['peak_tree_commit']
    output = sum(p.stat().st_size for p in out.rglob('*') if p.is_file())
    result.update(launcher=mode,roster=before_id,limits=lim,combined=dict(cpu_100ns=cpu,read=read,write=written),
                  conservative_commit=peak,evidence_bytes=output,available_at_start=mem,active_sample_peak=max_active,
                  within_packet=(read<=2*GIB and written<=512*MIB and output<=512*MIB and cpu<=3600*10**7 and
                                 result['wall_ms']<=1800_000 and peak<=8*GIB and child['active_processes']==0 and
                                 child['total_processes']<=lim['processes'] and max_active<=lim['processes'] and
                                 child['peak_tree_commit']<=lim['memory_bytes']))
    with (out/'native.json').open('xb') as f:
        f.write(wire(result))
    return result


def main():
    receipt,roster,out = (Path(p).resolve() for p in sys.argv[1:])
    live = subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()
    require(len(live)==2 and live[1]=='refs/heads/main','Cannot verify live scientific release')
    r = json.loads(receipt.read_bytes())
    release_check(r,live[0],roster,out)
    result = launch('science',roster,out,r['lanes'])
    print(json.dumps(result))
    require(result['within_packet'] and (result['exit_code']==0 or result['stop']),'Unclassified scientific stop')


if __name__=='__main__':
    main()
