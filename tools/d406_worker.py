"""D406 fair bounded slot traversal, named checks and prefix-safe journals."""
from collections import Counter,deque
import hashlib
from itertools import permutations
from math import comb,factorial
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import digest,graceful,graph_id,require,wire
from d405_batch import gap_menu,shifted,transports
from d406_freeze import mode_key
from d406_slots import compile_cell_family,contree,eligible_paths,evaluate,full_cover,labels,slot_hall,sweep

CAP = dict(geometry=1_000_000,rows=100_000_000,nodes=5_000_000,differences=500_000_000,checks=1000)
BLOCK = 32
CAN, CAN_OK, JOINT, JOINT_OK = 1,2,4,8
FIXED, HALL, COVER, HIT = 16,32,48,64


class Incomplete(Exception):
    """A valid precharge or execution limit."""


def cells(n,k):
    for cuts,holes in gap_menu(n,k):
        y=shifted(n-k,holes)
        for assign in permutations(holes):
            yield cuts,holes,y,assign


def excluded(l,mode,rank,choices):
    b=2*len(rank)-1
    q=mode_key(mode)
    seen=[]
    for entry in l.get('inherited',[]):
        if q not in entry['modes']:
            continue
        f=entry['map']
        flip=f[l['model']['even'][0]]%2
        old={g:(b-f[v] if flip else f[v])//2 for g,v in enumerate(l['model']['even'])}
        if all((old[g] in choices[g] if g in choices else rank[g]==old[g]) for g in rank):
            require(labels(l['model'],old)==({v:b-x for v,x in f.items()} if flip else f),
                    'Inherited source has different matching geometry')
            subset={g:old[g] for g in choices}
            if subset not in seen:
                seen.append(subset)
    return seen


def cell(fixed,groups,rank,restore,assign,do_c,do_j,cap_weights,charge,forbid):
    fixed_weights,fixed_mask=evaluate(fixed,restore,assign,charge)
    code=int(do_c)*CAN+int(do_j)*JOINT
    if fixed_weights and not fixed_mask:
        return code|FIXED,None,None,(fixed_weights,{})
    canonical={g:rank[g] for g in groups}
    rows={}
    for g,options in groups.items():
        rows[g]=[]
        for i,v in options.items():
            if not do_j and i!=rank[g]:
                continue
            charge(rows=1)
            _,bits=evaluate(v,restore,assign,charge)
            if bits and not (bits&fixed_mask):
                rows[g].append((i,bits))
    found_can=None
    if do_c:
        bits=fixed_mask
        for g,group_rows in rows.items():
            hit=next((m for i,m in group_rows if i==rank[g]),0)
            if not hit or (bits&hit):
                break
            bits|=hit
        else:
            if bits==cap_weights:
                code|=CAN_OK
                found_can=canonical
    if not do_j:
        return code|(HIT if found_can is not None else COVER),found_can,None,(fixed_weights,rows)
    if not slot_hall(rows,charge):
        return code|HALL,found_can,None,(fixed_weights,rows)
    joint=full_cover(rows,fixed_mask,cap_weights,charge,forbid)
    if joint is not None:
        return code|JOINT_OK|HIT,found_can,joint,(fixed_weights,rows)
    return code|COVER,found_can,None,(fixed_weights,rows)


class Lane:
    def __init__(self,ctx,out,cap):
        self.ctx,self.out=ctx,out
        self.cap=CAP|cap
        self.n=len(ctx['target']['vertices'])
        self.palette=(1<<self.n)-2
        self.cost=Counter()
        self.ids=[]
        self.slices={}
        self.adverse={}
        self.cursor=None
        self.start_cpu,self.start_wall=time.process_time(),time.monotonic()

    def guard(self):
        if (self.out.parent/'pause').exists():
            raise Incomplete('Orderly allocation pause')
        if time.process_time()-self.start_cpu>=2300 or time.monotonic()-self.start_wall>=2600:
            raise Incomplete('Context time guard')

    def charge(self,**d):
        for k,v in d.items():
            if k in self.cap and self.cost[k]+v>self.cap[k]:
                raise Incomplete('Exact precharge '+k)
        self.cost.update(d)
        if (('geometry' in d and self.cost['geometry']%32==1) or
                ('nodes' in d and self.cost['nodes']%512==1) or 'checks' in d):
            self.guard()

    def bind(self):
        t=self.ctx['target']
        require(graph_id(t)==self.ctx['target_id'] and self.n<=41,'Target identity drift')
        for l in self.ctx['logs']:
            require(graph_id(l['source'])==l['source_id'] and contree(l['source'])==l['model'], 'Source lineage or matching drift')
            require(digest(list(transports(l['source'],t,l['ops'])))==digest(l['modes']), 'Physical transport drift')
            require(eligible_paths(l['model'])==l['paths'],'Oriented sweep identity drift')

    def build(self):
        streams=deque()
        for li,l in enumerate(self.ctx['logs']):
            k=len(l['ops']); limit=comb(self.n,k)*factorial(k)
            own=dict(canonical=dict(entered=0,eligible=0,inherited=0,witness=None),
                     joint=dict(entered=0,eligible=0,inherited=0,witness=None))
            self.ids.append(own)
            for pi,path in enumerate(l['paths']):
                rank,choices=sweep(l['model'],path)
                for mi,mode in enumerate(l['modes']):
                    forbid=excluded(l,mode,rank,choices)
                    can={g:rank[g] for g in choices} not in forbid
                    joint=len(forbid)<l['families'][pi]
                    for name,live in [('canonical',can),('joint',joint)]:
                        own[name]['eligible' if live else 'inherited']+=limit
                    if can or joint:
                        fixed,groups=compile_cell_family(self.ctx['target'],mode,l['model'],rank,choices)
                        key=(li,pi,mi)
                        self.slices[key]=0
                        streams.append((key,rank,fixed,groups,forbid,can,joint,cells(self.n,k)))
        return streams

    def witness(self,key,place,rank,chosen,fixed,groups,ranks,assigned):
        li,_,mi=key
        log=self.ctx['logs'][li]; mode=log['modes'][mi]
        ff=labels(log['model'],rank|chosen)
        nn={v:ranks[ff[u]] for u,v in mode['image'].items()}
        nn.update(zip(mode['inserted'],assigned,strict=True))
        self.charge(checks=2,differences=len(log['source']['edges'])+len(self.ctx['target']['edges']))
        graceful(log['source'],ff,log['source_id'])
        weights=graceful(self.ctx['target'],nn,self.ctx['target_id'])
        self.charge(differences=len(self.ctx['target']['edges']))
        weights_by_edge={tuple(edge):abs(nn[edge[0]]-nn[edge[1]]) for edge in self.ctx['target']['edges']}
        pack=lambda items:[[edge,weights_by_edge[tuple(edge)]] for edge,_,_ in items]
        return place|dict(group_slots=chosen,source_labels=ff,target_labels=nn,weights=weights,
                          fixed=pack(fixed),selected_rows=[dict(group=g,slot=i,owners=pack(groups[g][i]))
                                                           for g,i in sorted(chosen.items())])

    def run(self):
        path=self.out/'tape.jsonl'
        failure=None
        with path.open('xb',buffering=0) as tape:
            try:
                self.guard(); self.bind()
                queue=self.build()
                while queue:
                    data=queue.popleft()
                    key,rank,fixed,groups,forbid,can,joint,stream=data
                    own=self.ids[key[0]]
                    chunk=bytearray(); begin=self.slices[key]
                    try:
                        for _ in range(BLOCK):
                            do_c=can and own['canonical']['witness'] is None
                            do_j=joint and own['joint']['witness'] is None
                            if not (do_c or do_j):
                                break
                            item=next(stream,None)
                            if item is None:
                                break
                            cuts,holes,old,assigned=item
                            self.cursor=dict(stream=key,index=self.slices[key],cuts=cuts,holes=holes,assignment=assigned)
                            self.charge(geometry=1)
                            code,c,j,admitted=cell(fixed,groups,rank,old,assigned,do_c,do_j,self.palette,self.charge,forbid)
                            self.slices[key]+=1
                            chunk.append(code)
                            if do_c: own['canonical']['entered']+=1
                            if do_j: own['joint']['entered']+=1
                            classes=(key[0],code&240)
                            if not (code&(CAN_OK|JOINT_OK)) and classes not in self.adverse:
                                self.adverse[classes]=self.cursor|dict(code=code, fixed=admitted[0], rows=admitted[1],
                                                                       forbidden=forbid,canonical_slots=rank)
                            for lane,chosen in [('canonical',c),('joint',j)]:
                                if chosen is not None:
                                    w=self.witness(key,self.cursor|dict(code=code),rank,chosen,fixed,groups,old,assigned)
                                    own[lane]['witness']=w
                                    tape.write(wire(dict(kind='certificate',lane=lane,**w)))
                    finally:
                        if chunk:
                            tape.write(wire(dict(kind='block',stream=key,start=begin,codes=chunk.hex(),charged=dict(self.cost))))
                    if len(chunk)==BLOCK:
                        queue.append(data)
            except Incomplete as exc:
                failure=str(exc)
        require(all(a['entered']<=a['eligible'] for log in self.ids for a in log.values()),'Lane count discontinuity')
        for log in self.ids:
            for lane in log.values():
                lane['unvisited']=lane['eligible']-lane['entered']
                lane['status']='positive' if lane['witness'] else ('complete' if not lane['unvisited'] else 'INCOMPLETE')
        raw=path.read_bytes()
        record=dict(id=self.ctx['id'],status='INCOMPLETE' if failure else 'sealed',failure=failure,cursor=self.cursor,
                    logs=self.ids,adverse=[dict(reason=k[1],**v) for k,v in self.adverse.items()],
                    prefixes=[dict(stream=k,entered=v) for k,v in sorted(self.slices.items())],charged=dict(self.cost),
                    tape_sha256=hashlib.sha256(raw).hexdigest(),tape_bytes=len(raw),cpu=time.process_time()-self.start_cpu,
                    wall=time.monotonic()-self.start_wall)
        (self.out/'receipt.json').write_bytes(wire(record))


def dispatch(path,out,identity,mode,lanes):
    require(sys.stdin.buffer.readline()==b'contained\n','Missing native containment handoff')
    raw=path.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==identity,'Stale bound roster')
    roster=json.loads(raw)
    require(roster['purpose']==('D406 retained and independent topology' if mode=='science' else 'D406 disposable controls'),
            'Research/fixture boundary')
    contexts=roster['contexts']
    require(1<=lanes<=len(contexts)<=24 and sum(len(c['logs']) for c in contexts)<=72,'Frozen roster count mismatch')
    pending=deque(range(len(contexts))); active={}; exits=[]; timed=[]
    while pending or active:
        while pending and len(active)<lanes and not (out/'pause').is_file():
            i=pending.popleft(); dest=out/f'{i:02d}'; dest.mkdir()
            worker=subprocess.Popen([sys.executable,'-I','-B',str(Path(__file__).resolve()),'lane',str(path),
                                     str(dest),identity,mode,str(i)],cwd=dest)
            active[i]=(worker,time.monotonic())
        if mode=='parallel' and len(list(out.glob('*/started')))==len(contexts):
            (out/'barrier').touch()
        for i,(worker,start) in list(active.items()):
            if worker.poll() is None and time.monotonic()-start>=2685:
                worker.kill(); worker.wait(timeout=2); timed.append(i)
            if worker.poll() is not None:
                exits.append([i,worker.returncode]); del active[i]
        if not active and (out/'pause').is_file(): break
        if active: time.sleep(.015)
    (out/'dispatch.json').write_bytes(wire(dict(exits=sorted(exits),timed=timed,unlaunched=list(pending),lanes=lanes)))
    require(all(code==0 or i in timed for i,code in exits),'Contained lane failed')


def main():
    role,path,dest,identity,mode,arg=sys.argv[1:]
    path,dest=Path(path),Path(dest)
    require(path.is_absolute() and dest.is_absolute(),'Only absolute nested-cwd paths')
    if role=='dispatch':
        dispatch(path,dest,identity,mode,int(arg)); return
    require(role=='lane','Unknown worker role')
    raw=path.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==identity,'Lane roster drift')
    if mode=='parallel':
        (dest/'started').write_bytes(b'waiting\n')
        start=time.monotonic()
        while not (dest.parent/'barrier').exists():
            require(time.monotonic()-start<20,'Disposable barrier did not open')
            time.sleep(.015)
    cap={'geometry':2} if mode in ('cap','force') else {}
    Lane(json.loads(raw)['contexts'][int(arg)],dest,cap).run()
    if mode=='force':
        (dest/'started').write_bytes(b'fixed sealed prefix\n')
        time.sleep(30)


if __name__=='__main__':
    main()
