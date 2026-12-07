"""One identity-bound D408 allocation with inherited Windows Job containment."""
import argparse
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
from v5_native import execute

GIB, MIB = 2**30, 2**20
LIMITS = dict(memory_bytes=6*GIB,cpu_ms=39_500_000,wall_ms=5_370_000,
              read_stop_bytes=3800*MIB,write_stop_bytes=768*MIB,
              log_stop_bytes=2*MIB,processes=24)
EARLY = dict(cpu=38_800,wall=5280,read=3584*MIB,write=640*MIB,log=MIB,drain=30)
DOC = ROOT / 'evidence/validation/D408_JOINT_SPECTRAL_SELECTION'
FILES = ['tools/'+p+'.py' for p in ('d408_run','d408_worker','d408_select','d408_freeze','d408_controls',
          'd407_sources','d406_slots','d405_batch','d405_run','d404_core','d403_run','d403_signed','v5_native')]
FILES += ['lcl/'+p+'.py' for p in ('__init__','model','verify')]
DOCS = ['D407_ACCEPTANCE.md','D408_ISSUED_PACKET.txt','DECISION.md','PROOFS.md','MATH_REVIEW.md',
        'FROZEN_PUBLIC.json','ROSTER_REVIEW.md','ADMISSION.md','CONTROLS.json','READINESS.md','RECOVERY.md']


def identities():
    runtime = Path(sys.executable).resolve().parent
    paths = [ROOT / p for p in FILES] + [DOC / p for p in DOCS] + runtime_files()
    paths += [runtime / p for p in ('Lib/argparse.py','Lib/collections/__init__.py','Lib/subprocess.py',
                                   'Lib/pathlib/__init__.py','Lib/shutil.py')]
    return {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
             'runtime/'+p.relative_to(runtime).as_posix()):sha(p) for p in paths}


def launch(freeze, out, purpose='science', *, controlled=None, admitted=None):
    freeze, out = freeze.resolve(), out.resolve()
    require(all(p.is_relative_to(ROOT/'runs') for p in (freeze,out)) and not out.exists(),
            'Fresh exact local paths required')
    import hashlib
    raw = freeze.read_bytes()
    binding = hashlib.sha256(raw).hexdigest()
    if purpose == 'science':
        require(binding == admitted, 'Frozen bytes changed after release admission')
    role_count = len(json.loads(raw)['roles'])
    lanes = role_count*2
    require(1 <= lanes <= min(22,os.process_cpu_count() or 1), 'Unsupported independent native concurrency')
    limits = LIMITS | {'processes':lanes+2} | (controlled or {})
    memory = host_memory()
    require(memory['available'] >= 12*GIB and memory['page_available'] >= 12*GIB, 'Host reserve too low')
    require(shutil.disk_usage(out.parent).free >= 25*GIB+128*MIB, 'Storage reserve too low')
    out.mkdir()
    ctl = Controller()
    start = ctl.read()
    tick = time.monotonic()
    native = {}; peak = 0; pausing = None; pause_reason = None

    def observe(value):
        nonlocal peak
        native.update(value)
        peak = max(peak,value['active_processes'])

    def combined(s):
        return dict(cpu_100ns=s['cpu_100ns']-start['cpu_100ns']+native['user_100ns']+native['kernel_100ns'],
                    read=s['read']-start['read']+native['read_bytes'],
                    write=s['write']-start['write']+native['write_bytes'])

    def stop():
        nonlocal pausing, pause_reason
        if purpose == 'force' and any(out.glob('*/force_ready')):
            return 'disposable hard drain'
        now = time.monotonic()
        sample = ctl.read()
        mixed = combined(sample)
        if sample['peak_commit'] >= 256*MIB or native['active_processes'] > limits['processes']:
            return 'controller/process containment guard'
        if pausing is not None and now-pausing >= EARLY['drain']:
            return 'orderly drain could not finish'
        if pausing is None:
            if now-tick >= EARLY['wall'] or mixed['cpu_100ns'] >= EARLY['cpu']*10**7:
                pause_reason = 'time reservation'
            elif mixed['read'] >= EARLY['read'] or mixed['write'] >= EARLY['write']:
                pause_reason = 'I/O reservation'
            elif (out/'stdout.txt').stat().st_size + (out/'stderr.txt').stat().st_size >= EARLY['log']:
                pause_reason = 'log reservation'
            elif host_memory()['available'] < 8*GIB or shutil.disk_usage(out).free < 24*GIB+128*MIB:
                pause_reason = 'host resource reservation'
            if pause_reason:
                (out/'pause').touch(exist_ok=False)
                pausing = now
        return None

    result = execute([sys.executable,'-I','-B',str(ROOT/'tools/d408_worker.py'),'dispatch',
                      str(freeze),binding,str(out),purpose,str(lanes)],limits,out/'stdout.txt',out/'stderr.txt',
                     cwd=out,env=os.environ.copy(),stop=stop,observe=observe)
    last = ctl.read()
    native.update(result['measured'])
    aggregate = combined(last)
    committed = native['peak_tree_commit']+last['peak_commit']
    written = sum(p.stat().st_size for p in out.rglob('*') if p.is_file())
    limit_ok = (aggregate['cpu_100ns'] <= 40_000*10**7 and result['wall_ms'] <= 5_400_000
                and aggregate['read'] <= 4*GIB and aggregate['write'] <= GIB
                and written <= GIB-MIB and committed <= 12*GIB and not native['active_processes']
                and peak <= limits['processes'] and native['total_processes'] <= lanes+2)
    result.update(aggregate=aggregate,peak_commit=committed,active_sample_peak=peak,
                  evidence_before_seal=written,available_at_start=memory,limits=limits,early=EARLY,
                  freeze=binding,purpose=purpose,orderly_pause_reason=pause_reason,within_packet=limit_ok,
                  mathematical_lanes=lanes,available_logical=os.process_cpu_count())
    (out/'NATIVE.json').write_bytes(wire(result))
    return result


def validate(release, freeze, out):
    remote = subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()
    local = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    require(remote == [local,'refs/heads/main'] and local == release['main'],
            'Stale or unreadable live release')
    require(not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT), 'Dirty release boundary')
    require(release['allocation'] == 'I' and release['sources'] == identities()
            and release['freeze'] == sha(freeze) and release['output'] == out.relative_to(ROOT).as_posix()
            and release['limits'] == LIMITS and release['early'] == EARLY and not out.exists(),
            'Native, source, roster or exclusive output identity drift')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('freeze',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--release',type=Path)
    parser.add_argument('--fixture',choices=('qualification','cap','force'))
    args = parser.parse_args()
    freeze, out = args.freeze.resolve(),args.output.resolve()
    if args.fixture:
        require(args.release is None, 'Qualification cannot share a release')
        result = launch(freeze,out,args.fixture,controlled={'wall_ms':30_000,'cpu_ms':60_000,
                        'memory_bytes':GIB,'read_stop_bytes':128*MIB,'write_stop_bytes':32*MIB})
    else:
        require(args.release is not None, 'Actual D408 release required')
        released = json.loads(args.release.read_bytes())
        validate(released,freeze,out)
        result = launch(freeze,out,admitted=released['freeze'])
    print(json.dumps(result))
    require(result['within_packet'] and (result['exit_code'] == 0 or result['stop']),
            'Unclassified native failure')


if __name__ == '__main__':
    main()
