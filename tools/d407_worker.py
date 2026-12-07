"""One bounded D407 science Job with an immutable source-bank barrier."""
from collections import Counter,deque
import hashlib
from itertools import permutations
import json
from math import comb,factorial
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import graceful,graph_id,require,wire
from d405_batch import compile_mode,gap_menu,named_map,old_palette,shifted,transports
from d407_sources import BankFull,Limit,bind,lane_a,lane_b

MODES=('A','B')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def loaded(path,expected):
    raw=path.read_bytes()
    require(sha(raw)==expected,'Exact frozen operation identity drift')
    return json.loads(raw)


def emit(stream,**record):
    stream.write(wire(record))


class Meter:
    def __init__(self,out,limits,used=None,elapsed=None):
        self.out=out; self.limits=limits; self.totals=Counter(used or {})
        self.prior=elapsed or {'cpu':0,'wall':0}
        self.start_cpu,self.start_wall=time.process_time(),time.monotonic()
        self.until_guard=0

    def time(self):
        return dict(cpu=self.prior['cpu']+time.process_time()-self.start_cpu,
                    wall=self.prior['wall']+time.monotonic()-self.start_wall)

    def guard(self):
        span=self.time()
        if (self.out.parent/'pause').exists(): raise Limit('Orderly pause')
        if span['cpu']>=1160 or span['wall']>=1730: raise Limit('Role time guard')

    def charge(self,**counts):
        self.until_guard-=1
        if self.until_guard<=0 or 'checks' in counts:
            self.guard(); self.until_guard=512
        for name,amount in counts.items():
            require(name in self.limits,'Unmetered work category')
            if self.totals[name]+amount>self.limits[name]:
                raise Limit('Exact '+name+' precharge cap')
        self.totals.update(counts)


def generate(frozen,out,i,lane,mode,gen_sha):
    require(frozen['purpose'] in ('D407 independent source only','D407 disposable sources') and set(frozen)=={'purpose','roles'},
            'Source generator cannot accept a target roster')
    r=frozen['roles'][i]
    bind(r)
    small=mode in ('cap','force')
    limits=dict(trials=2_000_000,assignments=1_500_000,differences=120_000_000,checks=100)
    if small: limits|={'trials':3,'assignments':720}
    meter=Meter(out,limits)
    kept=[]; status='finite-traversal-complete'; reason=None
    with (out/'source.jsonl').open('xb',buffering=0) as stream:
        def event(**r):emit(stream,**r)
        def save(record):
            kept.append(record)
            emit(stream,kind='source',ordinal=len(kept)-1,identity=sha(wire(record)),charged=dict(meter.totals))
            if len(kept)==r['cap']: raise BankFull
        try:
            meter.guard()
            (lane_a if lane=='A' else lane_b)(r,meter.charge,save,event)
        except BankFull:
            status='sample-bank-cap'
        except Limit as exc:
            status='INCOMPLETE'; reason=str(exc)
        emit(stream,kind='seal',status=status,reason=reason,charged=dict(meter.totals),retained=len(kept))
    bank=dict(id=r['id'],source_id=r['source_id'],lane=lane,generating_roster='source-only',gen_sha256=gen_sha,status=status,
              reason=reason,maps=kept,charged=dict(meter.totals),elapsed=meter.time(),
              journal_sha256=sha((out/'source.jsonl').read_bytes()))
    with (out/'BANK.json').open('xb') as f: f.write(wire(bank))
    if mode=='force':
        (out/'force_ready').write_bytes(b'sealed disposable source prefix\n')
        time.sleep(30)
    if mode=='parallel':
        (out/'barrier_ready').write_bytes(b'sealed source during disposable concurrency check\n')
        start=time.monotonic()
        while not (out.parent/'fixture_barrier').exists():
            require(time.monotonic()-start<20,'Disposable native worker barrier timed out')
            time.sleep(.012)


def reconstruct(frozen,out,i,lane,identity,mode,tsha):
    require(frozen['purpose'] in ('D407 named reconstruction','D407 disposable targets'),'Missing named target release')
    r=frozen['roles'][i]
    barrier=loaded(out.parent/'BANK_FREEZE.json',identity)
    key=out.name
    require(barrier['purpose']=='all-source-banks-sealed' and barrier['target_roster']==tsha and
            len(barrier['banks'])==2*len(frozen['roles']),
            'Both source lanes must seal before reconstruction')
    bank=loaded(out/'BANK.json',barrier['banks'][key])
    require(bank['id']==r['id'] and bank['source_id']==r['source_id'] and bank['lane']==lane and
            bank['generating_roster']=='source-only' and bank['gen_sha256']==barrier['source_roster'],
            'Bank does not match physical role')
    require(graph_id(r['target'])==r['target_id'] and graph_id(r['source'])==r['source_id'] and
            sha(wire(list(transports(r['source'],r['target'],r['ops']))))==sha(wire(r['modes'])),
            'Names or physical transport cannot reproduce freeze')
    limits=dict(trials=2_000_000,assignments=1_500_000,reconstruction=1_500_000,differences=125_000_000,checks=100)
    if mode=='rec-cap': limits['reconstruction']=2
    meter=Meter(out,limits,bank['charged'],bank['elapsed'])
    n=len(r['target']['vertices']); k=r['k']
    potential=len(bank['maps'])*len(r['modes'])*comb(n,k)*factorial(k)
    adverse={}; visited={}; current=None; witness=None; reason=None
    try:
        with (out/'reconstruction.jsonl').open('xb',buffering=0) as log:
            meter.guard()
            for si,solution in enumerate(bank['maps']):
                f=solution['labels']
                for mi,transport in enumerate(r['modes']):
                    meter.charge(differences=len(transport['old']))
                    old,new=compile_mode({'labels':f},transport)
                    visited[(si,mi)]=0
                    closed=False
                    try:
                        block=bytearray(); block_start=0
                        def seal_block():
                            if block:
                                emit(log,kind='block',source=si,mode=mi,start=block_start,codes=block.hex(),
                                     charged=dict(meter.totals))
                                block.clear()
                        for cuts,holes in gap_menu(n,k):
                            current=dict(source=si,mode=mi,cuts=cuts,holes=holes,index=visited[(si,mi)])
                            qty=factorial(k)
                            # Reserve the complete physical hole-name block before testing the shared palette.
                            meter.charge(reconstruction=qty,differences=len(old))
                            shifted_ranks=shifted(n-k,holes)
                            prior,collision=old_palette(shifted_ranks,old)
                            if collision:
                                if not block: block_start=visited[(si,mi)]
                                visited[(si,mi)]+=qty
                                block.extend(bytes([0])*qty)
                                if 'collision' not in adverse: adverse['collision']=current|dict(old=prior)
                            else:
                                missing=set(range(1,n))-set(prior)
                                for assigned in permutations(holes):
                                    current=current|dict(index=visited[(si,mi)],assignment=assigned)
                                    meter.charge(differences=len(new))
                                    y=shifted_ranks+list(assigned)
                                    payments=[abs(y[a]-y[b]) for a,b in new]
                                    positive=len(payments)==len(set(payments)) and set(payments)==missing
                                    if positive:
                                        v=named_map({'labels':f},transport,shifted_ranks,assigned)
                                        meter.charge(checks=1,differences=n-1)
                                        w=graceful(r['target'],v,r['target_id'])
                                        witness=current|dict(bank_map_sha256=sha(wire(solution)),source_labels=f,target_labels=v,
                                                             target_weights=w,old_weights=prior,new_payments=payments,
                                                             restored_owners=transport['new'])
                                        emit(log,kind='checked_target',**witness)
                                    if not block: block_start=visited[(si,mi)]
                                    visited[(si,mi)]+=1
                                    block.append(2 if positive else 1)
                                    if witness:
                                        break
                                    if 'payment' not in adverse:
                                        adverse['payment']=current|dict(old=prior,payments=payments,missing=sorted(missing))
                            if len(block)>=192: seal_block()
                            if witness: break
                        closed=not bool(witness)
                    finally:
                        seal_block()
                        emit(log,kind='stream_seal',source=si,mode=mi,entered=visited[(si,mi)],full=closed)
                    if witness: break
                if witness: break
            emit(log,kind='seal',witness=bool(witness),charged=dict(meter.totals))
    except Limit as exc:
        reason=str(exc)
    entered=sum(visited.values())
    status='positive' if witness else ('INCOMPLETE' if reason else ('empty-bank' if not bank['maps'] else 'bank-menu-complete'))
    receipt=dict(id=r['id'],lane=lane,bank_status=bank['status'],bank_size=len(bank['maps']),
                 status=status,reason=reason,nominal=potential,entered=entered,unvisited=potential-entered,
                 charged=dict(meter.totals),elapsed=meter.time(),witness=witness,adverse=adverse,
                 tape_sha256=sha((out/'reconstruction.jsonl').read_bytes()),last=current)
    (out/'RECEIPT.json').write_bytes(wire(receipt))


def phase(gpath,tpath,out,gensha,tsha,mode,tasks,lanes,phase_name,barrier,elapsed=None):
    waiting=deque(tasks); active={}; exits=[]; timed=[]
    while waiting or active:
        while waiting and len(active)<lanes and not (out/'pause').exists():
            i,l=waiting.popleft(); dest=out/f'{i:02d}-{l}'
            if phase_name=='generate': dest.mkdir()
            p=subprocess.Popen([sys.executable,'-I','-B',str(Path(__file__).resolve()),phase_name,
                                 str(gpath if phase_name=='generate' else tpath),str(dest),
                                 gensha if phase_name=='generate' else tsha,mode,str(i),l,barrier],cwd=dest)
            active[i,l]=(p,time.monotonic())
        if mode=='parallel' and phase_name=='generate' and len(list(out.glob('*/barrier_ready')))==len(tasks):
            (out/'fixture_barrier').touch()
        for key,(p,start) in list(active.items()):
            i,l=key
            prior=0 if phase_name=='generate' else elapsed[i,l]
            if p.poll() is None and time.monotonic()-start+prior>=1770:
                p.kill(); p.wait(timeout=2); timed.append(key)
            if p.poll() is not None:
                exits.append([*key,p.returncode]);del active[key]
        if not active and (out/'pause').exists():break
        if active:time.sleep(.015)
    (out/(phase_name+'_dispatch.json')).write_bytes(wire(dict(exits=sorted(exits),timed=timed,unlaunched=list(waiting))))
    require(all(code==0 or (i,l) in timed for i,l,code in exits),'Contained worker unexpectedly failed')
    return not (waiting or timed)


def dispatch(gpath,tpath,out,gensha,tsha,mode,lanes):
    require(sys.stdin.buffer.readline()==b'contained\n','Missing native containment handoff')
    src=loaded(gpath,gensha); tar=loaded(tpath,tsha)
    num=len(src['roles']); require(num==len(tar['roles']) and 1<=num<=16 and 1<=lanes<=2*num,
                                     'Unfrozen dispatch count')
    require((src['purpose'],tar['purpose'])==(('D407 independent source only','D407 named reconstruction') if mode=='science'
                                             else ('D407 disposable sources','D407 disposable targets')),
            'Science and disposable paths may not mix')
    tasks=[(i,l) for i in range(num) for l in MODES]
    ready=phase(gpath,tpath,out,gensha,tsha,mode,tasks,lanes,'generate','')
    if not ready:return
    bank_hashes={}; elapsed={}
    for i,l in tasks:
        folder=out/f'{i:02d}-{l}'
        raw=(folder/'BANK.json').read_bytes(); b=json.loads(raw)
        require(b['id']==tar['roles'][i]['id'] and b['lane']==l and b['source_id']==src['roles'][i]['source_id'] and
                b['gen_sha256']==gensha,
                'Unsettled or mismatched generation role')
        bank_hashes[folder.name]=sha(raw)
        elapsed[i,l]=b['elapsed']['wall']
    release=wire(dict(purpose='all-source-banks-sealed',banks=bank_hashes,source_roster=gensha,target_roster=tsha))
    with (out/'BANK_FREEZE.json').open('xb') as f:f.write(release)
    phase(gpath,tpath,out,gensha,tsha,mode,tasks,lanes,'reconstruct',sha(release),elapsed)


def main():
    role,*arg=sys.argv[1:]
    if role=='dispatch':
        g,t,out,gsha,tsha,mode,lanes=arg
        require(all(Path(p).is_absolute() for p in (g,t,out)),'Absolute nested-cwd paths only')
        dispatch(Path(g),Path(t),Path(out),gsha,tsha,mode,int(lanes))
    else:
        roster,out,identity,mode,i,lane,barrier=arg
        require(role in ('generate','reconstruct') and lane in MODES,'Unknown phase or lane')
        require(Path(roster).is_absolute() and Path(out).is_absolute(),'Absolute worker paths only')
        r=loaded(Path(roster),identity)
        if role=='generate':generate(r,Path(out),int(i),lane,mode,identity)
        else:reconstruct(r,Path(out),int(i),lane,barrier,mode,identity)


if __name__=='__main__':main()
