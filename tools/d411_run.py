"""Detached Windows Job supervisor for the D411 retained comparison."""
import argparse
from collections import deque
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
from d409_run import GIB, MIB, GUARDS, INDIVIDUAL, Lease, total_cpu
from v5_native import Job

DOC = ROOT/'evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION'
SHARED = dict(memory=24*GIB,processes=18,user_cpu_ms=48_000_000)
BOUND = GUARDS | dict(cpu=47_000,write=1750*MIB,drain=15)
FILES = [
    'tools/d411_gap.py','tools/d411_freeze.py','tools/d411_run.py','tools/d411_worker.py',
    'tools/d411_controls.py','tools/d409_run.py','tools/d409_worker.py','tools/d409_aux.py',
    'tools/d408_select.py','tools/d406_slots.py','tools/d405_run.py','tools/d405_batch.py',
    'tools/d404_core.py','tools/d403_run.py','tools/d403_signed.py','tools/d397_freeze.py',
    'tools/d410_freeze.py','tools/v5_native.py','lcl/__init__.py','lcl/model.py','lcl/verify.py',
]
DOCS = ('D410_ACCEPTANCE.md','D411_ISSUED_PACKET.txt','DECISION.md','PROOFS.md',
        'MATH_REVIEW.md','FROZEN_PUBLIC.json','ROSTER_REVIEW.md','ADMISSION.md',
        'CONTROLS.json','READINESS.md','RECOVERY.md','RELEASE_NAVIGATION.json')


def identities():
    runtime = Path(sys.executable).resolve().parent
    paths = [ROOT/p for p in FILES]+[DOC/p for p in DOCS]+runtime_files()
    paths += [runtime/p for p in ('Lib/argparse.py','Lib/functools.py','Lib/collections/__init__.py',
                                   'Lib/subprocess.py','Lib/pathlib/__init__.py','Lib/shutil.py',
                                   'Lib/bisect.py','Lib/sqlite3/__init__.py','Lib/sqlite3/dbapi2.py')]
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
    purpose = ('D411 frozen named originals, matchings and independent coordinate schedules' if science
               else 'D411 disposable fixture')
    require(frozen['purpose']==purpose and (not science or (admitted==identity and fixture_guards is None)),
            'Science and disposable release scopes differ')
    tasks = deque((i,'C') for i in range(len(frozen['roles'])))
    n_roles = len(tasks)
    if science:
        require(len(frozen['roles'])==9 and n_roles==9,'Actual admitted role count changed')
    width = min(n_roles,os.process_cpu_count() or 1,SHARED['processes'])
    require(width and len(tasks)<=10,'Invalid active role count')
    available = host_memory()
    require(available['available']>=(width+2)*GIB and available['page_available']>=(width+2)*GIB,
            'Insufficient physical or native commit headroom')
    require(shutil.disk_usage(out.parent).free>=18*GIB,'Insufficient native storage headroom')
    guards = BOUND|(fixture_guards or {})
    shared = SHARED if science else SHARED|dict(user_cpu_ms=90_000)
    individual = INDIVIDUAL if science else INDIVIDUAL|dict(user_cpu_ms=30_000)
    ctl = Controller()
    start = ctl.read()
    tick = time.monotonic()
    out.mkdir()
    jobs,sealed,unvisited,parents = {},{},[],{}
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
                i,lane = tasks.popleft()
                folder = out/f'{i:02d}-{lane}'
                command = [sys.executable,'-I','-B',str(ROOT/'tools/d411_worker.py'),
                           str(freeze),identity,str(folder),str(i),lane,fixture,parents.get(i,'-')]
                jobs[(i,lane)] = Lease(container,folder,command,individual)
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
            for (i,lane),lease in list(jobs.items()):
                if lease.proc.poll() is not None:
                    rec = lease.seal(start['peak_commit'])
                    sealed[f'{i:02d}-{lane}'] = rec
                    del jobs[(i,lane)]
                    if (not rec['within_job'] or (rec['exit_code'] and not rec['killed'])) and pause is None:
                        reason,pause = 'native-worker-failure',now
                    if lane=='C' and (science or fixture in ('pair','partial-pair')):
                        receipt = lease.path/'RECEIPT.json'
                        data = receipt.read_bytes() if rec['exit_code']==0 and receipt.exists() else None
                        if data is not None and json.loads(data)['status'] in (
                                'COMPLETE','FIRST_POSITIVE','INCOMPLETE') and pause is None:
                            parents[i] = hashlib.sha256(data).hexdigest()
                            tasks.append((i,'G'))
                        else:
                            unvisited.append([i,'G'])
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
                    or stats['read_bytes']>=248*MIB or stats['write_bytes']>=32*MIB
                    or total_cpu(stats)>=2470 or now-lease.clock>=3580):
                    lease.terminate(lease.reason or 'hard per-role safeguard')
            if jobs:
                time.sleep(.025)
        final = container.sample()
        require(not final['active_processes'],'Native workers failed to drain')
    sup = ctl.read()
    totals = combined(sup,final)
    elapsed = time.monotonic()-tick
    evidence = sum(p.stat().st_size for p in out.rglob('*') if p.is_file())
    commit = final['peak_tree_commit']+sup['peak_commit']
    within = (totals['cpu_100ns']<=50_000*10**7 and elapsed<=7200 and totals['read']<=8*GIB
              and totals['write']<=2*GIB and evidence<=2*GIB-MIB and commit<=34*GIB
              and peak+1<=34 and all(r['within_job'] for r in sealed.values()))
    result = dict(purpose=fixture,freeze=identity,shared=shared,individual=individual,guards=guards,
                  measured=final,combined=totals,peak_in_job=peak,peak_worker_leases=leases,
                  logical_processors=os.process_cpu_count(),peak_commit=commit,elapsed=elapsed,
                  evidence_before_seal=evidence,within_allocation=within,reason=reason,
                  remaining=[*tasks,*unvisited],roles=sealed,available_at_start=available)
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
