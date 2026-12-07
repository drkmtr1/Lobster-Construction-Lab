"""D406 release binding and Windows Job supervision."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT,require,wire
from d403_run import Controller,runtime_files,sha
from d405_run import host_memory
from v5_native import execute

MIB,GIB=1<<20,1<<30
BASE=dict(memory_bytes=4*GIB,cpu_ms=23_400_000,wall_ms=3_515_000,read_stop_bytes=3584*MIB,
          write_stop_bytes=768*MIB,log_stop_bytes=2*MIB,processes=26)
DOC=ROOT/'evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION'
FILES=['tools/'+name+'.py' for name in ('d406_slots','d406_freeze','d406_worker','d406_run','d406_controls',
                                       'd405_batch','d405_run','d404_core','d403_signed','d403_run','v5_native')]
FILES+=['lcl/__init__.py','lcl/model.py','lcl/verify.py']
DOCS=['D405_ACCEPTANCE.md','D406_ISSUED_PACKET.txt','DECISION.md','PROOFS.md','MATH_REVIEW.md','LITERATURE.md',
      'FROZEN_PUBLIC.json','ROSTER_REVIEW.md','ADMISSION.md','CONTROLS.json','READINESS.md']


def identities():
    runtime=Path(sys.executable).resolve().parent
    paths=[ROOT/p for p in FILES]+[DOC/p for p in DOCS]+runtime_files()
    paths+=[p for p in (runtime/'Lib'/'collections/__init__.py',runtime/'Lib'/'subprocess.py',
                        runtime/'Lib'/'pathlib/__init__.py',runtime/'Lib'/'functools.py') if p.is_file()]
    return {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
             'runtime/'+p.relative_to(runtime).as_posix()):sha(p) for p in paths}


def validate_release(r,live,roster,out):
    local=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    require(r['allocation']=='I' and r['main']==local==live,'Stale or unauthorized allocation')
    require(not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT),'Dirty release checkout')
    require(r['sources']==identities() and r['frozen']==sha(roster) and r['output']==str(out) and
            r['limits']==BASE and r['lanes']==24,'Released source, input or limits changed')
    require(not out.exists(),'Scientific identity already exists')


def launch(mode,roster,out,lanes,*,caps=None,pause=False,force=False):
    roster,out=roster.resolve(),out.resolve()
    require(roster.is_relative_to(ROOT/'runs') and out.is_relative_to(ROOT/'runs'),'Only local output/input scope')
    require(1<=lanes<=min(24,os.process_cpu_count() or 1),'Unsupported lane count')
    mem=host_memory()
    require(mem['available']>=12*GIB and mem['page_available']>=12*GIB,'Low measured host memory headroom')
    require(shutil.disk_usage(out.parent).free>=25*GIB+128*MIB,'Storage headroom')
    limits=BASE|{'processes':lanes+2}|(caps or {})
    out.mkdir()
    if pause: (out/'pause').touch(exist_ok=False)
    before_id=sha(roster)
    ctl=Controller(); a=ctl.read(); native={}; peak=0

    def sample(info):
        nonlocal peak
        native.update(info)
        peak=max(peak,info['active_processes'])

    def stop():
        b=ctl.read()
        if native['active_processes']>limits['processes'] or b['peak_commit']>=256*MIB:
            return 'Native process or controller commitment guard'
        if b['cpu_100ns']-a['cpu_100ns']+native['user_100ns']+native['kernel_100ns']>=limits['cpu_ms']*10000:
            return 'Combined CPU guard'
        if b['read']-a['read']+native['read_bytes']>=limits['read_stop_bytes'] or \
                b['write']-a['write']+native['write_bytes']>=limits['write_stop_bytes']:
            return 'Combined I/O guard'
        if host_memory()['available']<8*GIB or shutil.disk_usage(out).free<24*GIB+128*MIB:
            return 'Host resource reserve guard'
        if force and any(out.glob('*/started')):
            return 'Forced disposable prefix drain'
        return None

    result=execute([sys.executable,'-I','-B',str(ROOT/'tools/d406_worker.py'),'dispatch',str(roster),str(out),
                    before_id,mode,str(lanes)],limits,out/'stdout.txt',out/'stderr.txt',cwd=out,
                   env=os.environ.copy(),stop=stop,observe=sample)
    b=ctl.read(); n=result['measured']
    cpu=b['cpu_100ns']-a['cpu_100ns']+n['user_100ns']+n['kernel_100ns']
    read=b['read']-a['read']+n['read_bytes']; writing=b['write']-a['write']+n['write_bytes']
    memory=n['peak_tree_commit']+b['peak_commit']
    written=sum(f.stat().st_size for f in out.rglob('*') if f.is_file())
    result.update(active_sample_peak=peak,combined=dict(cpu_100ns=cpu,read=read,write=writing),limits=limits,
                  roster=before_id,mode=mode,conservative_commit=memory,evidence_bytes=written,available_at_start=mem,
                  within_packet=(cpu<=24000*10**7 and result['wall_ms']<=3_600_000 and read<=4*GIB and writing<=GIB and
                                 memory<=12*GIB and written<=GIB and n['active_processes']==0 and
                                 n['total_processes']<=limits['processes'] and peak<=limits['processes']))
    (out/'native.json').write_bytes(wire(result))
    return result


def main():
    release,roster,out=(Path(f).resolve() for f in sys.argv[1:])
    remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()
    require(len(remote)==2 and remote[1]=='refs/heads/main','Cannot verify live D406 release')
    r=json.loads(release.read_bytes())
    validate_release(r,remote[0],roster,out)
    result=launch('science',roster,out,r['lanes'])
    print(json.dumps(result))
    require(result['within_packet'] and (result['exit_code']==0 or result['stop']),'Unclassified scientific stop')


if __name__=='__main__':
    main()
