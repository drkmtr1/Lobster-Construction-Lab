"""D409 supervisor with hard nested per-role and shared Windows Job limits."""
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
from v5_native import Job

GIB,MIB=2**30,2**20
# Detached workers use explicit byte pipes and file handles without allocating a console.
DETACHED_PROCESS=0x00000008
SHARED=dict(memory=28*GIB,processes=33,user_cpu_ms=59_000_000)
INDIVIDUAL=dict(memory=GIB,processes=1,user_cpu_ms=2_450_000)
GUARDS=dict(cpu=58_000,wall=7_050,read=7600*MIB,write=1700*MIB,
            job_cpu=2390,job_wall=3490,job_read=224*MIB,job_write=31*MIB,drain=20)
DOC=ROOT/'evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT'
FILES=['tools/'+p+'.py' for p in ('d409_run','d409_worker','d409_aux','d409_freeze','d409_controls',
        'd408_select','d405_run','d405_batch','d404_core','d403_run','d403_signed','v5_native')]
FILES+=['lcl/'+p+'.py' for p in ('__init__','model','verify')]
DOCS=['D408_ACCEPTANCE.md','D409_ISSUED_PACKET.txt','DECISION.md','PROOFS.md','MATH_REVIEW.md',
      'FROZEN_PUBLIC.json','ROSTER_REVIEW.md','ADMISSION.md','CONTROLS.json','READINESS.md','RECOVERY.md']


def identities():
    runtime=Path(sys.executable).resolve().parent
    paths=[ROOT/p for p in FILES]+[DOC/p for p in DOCS]+runtime_files()
    paths += [runtime/p for p in ('Lib/argparse.py','Lib/functools.py','Lib/collections/__init__.py',
                                  'Lib/subprocess.py','Lib/pathlib/__init__.py','Lib/shutil.py','Lib/bisect.py')]
    return {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
             'runtime/'+p.relative_to(runtime).as_posix()):sha(p) for p in paths}


def validate(release,freeze,out):
    remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()
    current=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    require(remote==[current,'refs/heads/main'] and current==release['main'],'Stale or unavailable live release')
    require(not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT),'Dirty checkout')
    require(release['allocation']=='I' and release['sources']==identities() and release['freeze']==sha(freeze)
            and release['output']==out.relative_to(ROOT).as_posix() and not out.exists()
            and release['shared']==SHARED and release['individual']==INDIVIDUAL and release['guards']==GUARDS,
            'Invalid, stale or already used scientific release')


def total_cpu(sample):
    return (sample['user_100ns']+sample['kernel_100ns'])/10**7


class Lease:
    def __init__(self,parent,output,command,limits):
        output.mkdir()
        self.path=output
        self.clock=time.monotonic()
        self.reason=None
        self.paused=None
        self.killed=False
        self.job=Job(**limits)
        self.proc=None
        try:
            with (output/'stdout.txt').open('xb') as sout,(output/'stderr.txt').open('xb') as serr:
                self.proc=subprocess.Popen(command,cwd=output,stdout=sout,stderr=serr,stdin=subprocess.PIPE,
                                           creationflags=DETACHED_PROCESS)
                self.job.check(parent.assign(parent.handle,int(self.proc._handle)))
                self.job.check(self.job.assign(self.job.handle,int(self.proc._handle)))
                self.proc.stdin.write(b'contained\n')
                self.proc.stdin.close()
        except BaseException:
            if self.proc is not None and self.proc.poll() is None:
                self.proc.kill()
                self.proc.wait(timeout=15)
            self.job.close(self.job.handle)
            raise

    def pause(self,reason):
        if self.paused is None:
            self.paused=time.monotonic()
            self.reason=reason
            (self.path/'pause').touch(exist_ok=False)

    def terminate(self,reason):
        self.reason=reason
        self.killed=True
        self.job.check(self.job.kill(self.job.handle,90))

    def seal(self,start_sample):
        self.proc.wait(timeout=15)
        end=self.job.sample()
        deadline=time.monotonic()+5
        while end['active_processes'] and time.monotonic()<deadline:
            time.sleep(.01)
            end=self.job.sample()
        require(not end['active_processes'],'Per-role Job did not drain')
        self.job.close(self.job.handle)
        now=time.monotonic()
        custody=sum(p.stat().st_size for p in self.path.iterdir() if p.is_file())
        record=dict(exit_code=self.proc.returncode,reason=self.reason,killed=self.killed,measured=end,
                    supervisor_initial_commit=start_sample,elapsed=now-self.clock,evidence_before_seal=custody)
        record['within_job']=(total_cpu(end)<=2500 and record['elapsed']<=3600
                              and end['read_bytes']<=256*MIB and end['peak_tree_commit']<=GIB
                              and custody<=32*MIB-65536)
        (self.path/'NATIVE.json').write_bytes(wire(record))
        return record


def launch(freeze,out,test='science',*,admitted=None,fixture_workers=None,fixture_guards=None):
    freeze,out=freeze.resolve(),out.resolve()
    require(all(p.is_relative_to(ROOT/'runs') for p in (freeze,out)) and not out.exists(),
            'Exclusive local paths required')
    payload=freeze.read_bytes()
    identity=hashlib.sha256(payload).hexdigest()
    if test=='science':
        require(identity==admitted and fixture_guards is None,'Frozen roster or production guards changed after admission')
    guards=GUARDS|(fixture_guards or {})
    data=json.loads(payload)
    science='D409 authorized original and matching freeze'
    require(data['purpose']==(science if test=='science' else 'D409 disposable control'),
            'Fixture and science rosters cannot be substituted')
    tasks=deque((i,l) for i,row in enumerate(data['roles']) for l in 'GD' if l=='G' or row['model']['h']>=2)
    if test=='science':
        require(len(tasks)==39,'Incorrect registered science lane count')
    width=min(len(tasks),32,os.process_cpu_count() or 1)
    if fixture_workers is not None:
        require(test!='science' and 1<=fixture_workers<=width,'Invalid fixture concurrency')
        width=fixture_workers
    memory=host_memory()
    require(memory['available']>=34*GIB and memory['page_available']>=36*GIB,'Insufficient native headroom')
    require(shutil.disk_usage(out.parent).free>=18*GIB,'Insufficient pre-release storage headroom')
    ctl=Controller()
    start=ctl.read()
    tick=time.monotonic()
    out.mkdir()
    perjob=INDIVIDUAL if test=='science' else INDIVIDUAL|{'user_cpu_ms':30_000}
    shared=SHARED if test=='science' else SHARED|{'user_cpu_ms':90_000,'memory':4*GIB}
    jobs={}; sealed={}; peak=0; active_workers=0; pause=None; reason=None

    def combined(native,sample):
        return dict(cpu_100ns=sample['cpu_100ns']-start['cpu_100ns']+native['user_100ns']+native['kernel_100ns'],
                    read=sample['read']-start['read']+native['read_bytes'],
                    write=sample['write']-start['write']+native['write_bytes'])

    with Job(**shared) as all_jobs:
        while jobs or (tasks and pause is None):
            while tasks and len(jobs)<width and pause is None:
                i,l=tasks.popleft()
                key=f'{i:02d}-{l}'
                folder=out/key
                command=[sys.executable,'-I','-B',str(ROOT/'tools/d409_worker.py'),str(freeze),identity,
                         str(folder),str(i),l,test]
                jobs[key]=Lease(all_jobs,folder,command,perjob)
                active_workers=max(active_workers,len(jobs))
            now=time.monotonic()
            current=all_jobs.sample()
            peak=max(peak,current['active_processes'])
            sup=ctl.read()
            totals=combined(current,sup)
            if pause is None:
                if current['active_processes']>shared['processes']:
                    reason='observed native process ceiling'
                elif totals['cpu_100ns']>=guards['cpu']*10**7 or now-tick>=guards['wall']:
                    reason='shared-time-guard'
                elif totals['read']>=guards['read'] or totals['write']>=guards['write']:
                    reason='shared-I/O-guard'
                elif (host_memory()['available']<6*GIB or shutil.disk_usage(out).free<16*GIB+256*MIB
                      or sup['peak_commit']>=256*MIB):
                    reason='native host reserve guard'
                if reason:
                    pause=now
            for key,lease in list(jobs.items()):
                if lease.proc.poll() is not None:
                    result=lease.seal(start['peak_commit'])
                    sealed[key]=result
                    del jobs[key]
                    if (not result['within_job'] or (result['exit_code'] and not result['killed'])) and pause is None:
                        reason='unclassified per-role failure'
                        pause=now
                    continue
                sample=lease.job.sample()
                if test=='force' and (lease.path/'force_ready').exists():
                    lease.terminate('disposable interruption')
                    continue
                if pause is not None:
                    lease.pause(reason)
                elif (sample['read_bytes']>=guards['job_read'] or sample['write_bytes']>=guards['job_write']
                      or total_cpu(sample)>=guards['job_cpu'] or now-lease.clock>=guards['job_wall']
                      or (lease.path/'stdout.txt').stat().st_size+(lease.path/'stderr.txt').stat().st_size>=MIB):
                    lease.pause('per-role native guard')
                if ((lease.paused is not None and now-lease.paused>=guards['drain'])
                    or sample['read_bytes']>=248*MIB or sample['write_bytes']>=32*MIB
                    or total_cpu(sample)>=2470 or now-lease.clock>=3580):
                    lease.terminate(lease.reason or 'hard per-role safeguard')
            if jobs:
                time.sleep(.025)
        final=all_jobs.sample()
        require(final['active_processes']==0,'Aggregate native Job did not drain')
    sup=ctl.read()
    totals=combined(final,sup)
    elapsed=time.monotonic()-tick
    evidence=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())
    commit=final['peak_tree_commit']+sup['peak_commit']
    within=(totals['cpu_100ns']<=60000*10**7 and elapsed<=7200 and totals['read']<=8*GIB
            and totals['write']<=2*GIB and evidence<=2*GIB-MIB and commit<=34*GIB
            and peak+1<=34 and all(x['within_job'] for x in sealed.values()))
    result=dict(purpose=test,freeze=identity,shared=shared,individual=perjob,guards=guards,
                measured=final,combined=totals,peak_in_job=peak,peak_worker_leases=active_workers,
                available_logical=os.process_cpu_count(),peak_commit=commit,elapsed=elapsed,
                evidence_before_seal=evidence,within_allocation=within,reason=reason,remaining=list(tasks),
                roles=sealed,available_at_start=memory)
    (out/'NATIVE.json').write_bytes(wire(result))
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('freeze',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--release',type=Path)
    args=parser.parse_args()
    require(args.release is not None,'D409 actual release required')
    data=json.loads(args.release.read_bytes())
    freeze,out=args.freeze.resolve(),args.out.resolve()
    validate(data,freeze,out)
    result=launch(freeze,out,admitted=data['freeze'])
    print(json.dumps({k:v for k,v in result.items() if k!='roles'}))
    require(result['within_allocation'],'Native resource envelope failed verification')
    require(not result['remaining'] and not result['reason']
            and all(r['exit_code']==0 for r in result['roles'].values()),'Affected native stop requires reconciliation')


if __name__=='__main__':
    main()
