"""Disposable exact donor, source, gap and bounded native controls."""
from copy import deepcopy
from itertools import combinations, permutations
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import graceful, require, wire
from d409_controls import mapped
from d410_controls import rejected
from d411_freeze import adjacency
from d412_controls import fixture, maths as older_gap_maths
from d413_donor import geometry, matchings
from d413_run import GIB, INDIVIDUAL, Lease, launch
from d413_worker import run
from v5_native import Job


def graph(edges):
    return dict(vertices=sorted({v for e in edges for v in e}),edges=sorted(sorted(e) for e in edges))


def literal_matching(original):
    adj=adjacency(original['vertices'],original['edges'])
    core={v for v in adj if len(adj[v])>1}
    edges=[tuple(e) for e in original['edges']]
    candidates=[]
    for k in range(len(original['vertices'])//2,-1,-1):
        maximum_exists=False
        for pairs in combinations(edges,k):
            used={u for e in pairs for u in e}
            if len(used)!=2*k:
                continue
            maximum_exists=True
            if core<=used:
                host={next(iter(adj[v])) for v in adj.keys()-used}
                candidates.append((len(host),pairs))
        if maximum_exists:
            require(candidates,'Literal maximum cannot saturate this control core')
            return k,min(c[0] for c in candidates)
    raise ValueError('No literal saturating matching')


def donor_math():
    path=['a0','p1','p2','p3','a4']
    side=[('p1','z1'),('p2','z2')]
    edges=[*zip(path,path[1:]),*side,('a0','l0'),('a4','l4'),
           ('z1','s1'),('z1','s2'),('z2','s3')]
    a=graph(edges)
    even=graph([('v0','v1'),('v1','v2'),('v2','v3'),('v0','l0'),('v3','l3')])
    star=graph([('h','x'),('h','y'),('h','z')])
    for target in (a,even,star):
        x=matchings(target)
        require((x['nu'],min(r['active'] for r in x['choices']))==literal_matching(target),
                'Exact tiny matching / topology optimum differs')
        for r in x['choices']:
            require(len(r['matching'])==x['nu'],'Constructed matching is not maximum')
    x=matchings(a)
    run=x['runs'][0]
    require(len(run['path'])==3 and ('z2','p2') not in run['eligible']
            and ('z1','p1') in run['eligible'],'Actual even-index donor rejection or off-path support')
    require(x['choices'][1]['active']<x['choices'][0]['active'],'Quota concentration fixture failed')
    require(matchings(even)['runs'][0]['eligible']==[],'Even run has no donor')

    leaves=['a','b','c','d','e']
    names=['r',*leaves]
    coronas=[(u,'mate:'+u) for u in names]
    t=graph([*[('r',u) for u in leaves],*coronas,('c','extra:c'),
             *[('d',f'extra:d:{i}') for i in range(3)]])
    row=matchings(t)['choices'][0]|dict(original=t,order=len(t['vertices']))
    data=geometry(row)
    q=row['model']
    m=q['m']
    ad=adjacency(range(m),[(i,j) for i,j,p,u,v in q['connectors'] if i<m and j<m])
    demand=[sum(row['quota'].get(v,0) for v in pair) for pair in q['pairs'][:m]]
    strict=False
    for d in (0,1):
        c,w=data['attempts'][2*d:2*d+2]
        base=c['ranks']
        path=c['path']
        offset=lambda i:m-1-min(2*i,2*m-1-2*i)
        best=sum(demand[i]*offset(base[i]) for i in path)
        for v in path:
            leaf=sorted(ad[v]-set(path))
            best+=min(sum(demand[u]*offset(i) for u,i in zip(leaf,perm,strict=True))
                      for perm in permutations([base[u] for u in leaf]))
        require(w['charge_offset']==best,'Independent slot permutation optimum disagrees')
        strict|=w['charge_offset']<c['charge_offset']
    require(strict,'Weighted sweep control must exercise changed ranks')
    return dict(literal_matchings=3,odd=3,off_path=True,ineligible_even_position=True,
                literal_slot_optima=2,strict_slot_improvement=True)


def numerical():
    # Two distinct host groups on opposite sides, with sharp moment equality.
    b=[0,7,1,6,2,5,3,4]
    weights=[abs(u-v)+3 for u,v in zip(b,b[1:])]
    require(sorted(weights+[1,2,3])==list(range(1,11)),'Central equality palette')
    edge_path=[(f'q{i}',f'q{i+1}') for i in range(7)]
    target=graph([*edge_path,('q6','x'),('q6','y'),('q3','z')])
    f={f'q{i}':v+3*(v>=4) for i,v in enumerate(b)}|dict(x=4,y=5,z=6)
    from d403_signed import graph_id
    graceful(target,f,graph_id(target))
    require(matchings(target)['nu']==4,'Actual central equality matching must be maximum')
    require(2==1*(3-1)==3**2//4,'sharp moment equality')
    for h in range(2,7):
        for t in range(1,h+1):
            for n in range(1,h):
                exists=any(len({h+1+t-j if j in used else j for j in range(1,h+1)})==h
                           and all(h+1+t-j<=h for j in used)
                           for used in combinations(range(1,h+1),n))
                require(exists==(n<=h-t and (n%2==0 or (h-t)%2==1)),'Shifted reflection orbit exactness')
    # Nonpath-contree fixed distributed construction, no choice of target labels.
    base=dict(u=0,v=6,x=10,y=8,s=2,t=4)
    edges=[('u','v'),('u','x'),('u','y'),('v','s'),('v','t')]
    mates={v:'m:'+v for v in base}
    f=base|{mates[v]:11-a for v,a in base.items()}
    edges.extend((v,m) for v,m in mates.items())
    cuts=(4,5,11)
    for c,theta in zip(cuts,(4,2,11),strict=True):
        crossed=sorted(abs(f[u]-f[v]) for u,v in edges if min(f[u],f[v])<c<=max(f[u],f[v]))
        require(crossed==list(range(theta,12)),'Distributed clean cut fixed arithmetic')
    target=graph([*edges,(mates['t'],'lo'),('v','mid'),('u','hi')])
    stretched={v:x+sum(c<=x for c in cuts) for v,x in f.items()}|dict(lo=4,mid=6,hi=13)
    graceful(target,stretched,graph_id(target))
    require(matchings(target)['nu']==6 and 3>3**2//4,'Central singleton obstruction / distributed supply')
    return dict(central_equality=True,two_host_reflection=True,distributed_nonpath=True,
                retained_gap_controls=older_gap_maths())


def native(folder):
    rows=[fixture(2,[0,0,1,1],[0,1],role='fixed-even'),fixture(4,[0,0],[0,3,1,2],role='fixed-path')]
    reused=deepcopy(rows[0])
    reused['attempts'][0]['reuse']={'fixture':'identity-reuse'}
    roster=folder/'FIXTURE.json'
    roster.write_bytes(wire(dict(purpose='D413 disposable fixture',roles=[*rows,reused])))
    result={}
    for name,case,guard in [('ordinary','normal',None),('cap','cap',None),
                            ('global-read','read-guard',{'read':1}),('job-read','read-guard',{'job_read':1})]:
        out=folder/name
        account=launch(roster,out,case,fixture_guards=guard)
        require(account['within_allocation'] and len(account['roles'])==2 and
                account['measured']['active_processes']==0,'Native control or reuse skip failed')
        receipts=[json.loads(p.read_bytes()) for p in out.glob('*/RECEIPT.json')]
        require(len(receipts)==2,'All fixture journals must seal')
        if case=='normal':
            require(all(r['status']=='COMPLETE' for r in receipts),'Ordinary worker completion')
        elif case=='cap':
            require(any(r['reason']=='precharge-states' and not r['cursor']['pool_cursor_charged']
                        and r['coefficient'] is None for r in receipts),'Exact allocation precharge')
        else:
            require(all(r['status']=='INCOMPLETE' for r in receipts),'Native read-stop drainage')
        result[name]=account
        rejected(lambda:launch(roster,out,case))
    rejected(lambda:run(reused,0,folder,'fixture','normal'))
    bad=deepcopy(rows[0])
    bad['hosts']['z0']='q1'
    rejected(lambda:run(bad,0,folder,'fixture','normal'))
    bad=deepcopy(rows[0])
    bad['attempts'][0]['order'][0]='wrong'
    rejected(lambda:run(bad,0,folder,'fixture','normal'))
    from d409_worker import verified
    rejected(lambda:verified(roster,'0'*64))
    wide=folder/'WIDE.json'
    wide.write_bytes(wire(dict(purpose='D413 disposable fixture',
          roles=[rows[0]|dict(role=f'disposable-{i}') for i in range(32)])))
    stop=launch(wide,folder/'force','force')
    require(stop['within_allocation'] and stop['peak_in_job']==32 and len(stop['roles'])==32
            and all(j['killed'] for j in stop['roles'].values())
            and stop['measured']['active_processes']==0,'Wide hard drain failed')
    result['force']=stop
    code=("import sys; assert sys.stdin.buffer.readline()==b'contained\\n'; "
          "a=bytearray(4*1024**3)")
    with Job(memory=GIB,processes=1,user_cpu_ms=40_000) as outer:
        lease=Lease(outer,folder/'commit',[sys.executable,'-I','-B','-c',code],
                    INDIVIDUAL|dict(memory=64*2**20,user_cpu_ms=30_000))
        result['commit']=lease.seal(0)
    require(result['commit']['exit_code']==1 and 'MemoryError' in
            (folder/'commit/stderr.txt').read_text(),'Native hard commitment test')
    return result


if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    out.mkdir(exist_ok=False)
    wall,cpu=time.monotonic(),time.process_time()
    data=dict(donor=donor_math(),mathematical=numerical(),native=native(out))
    data.update(controller_wall=time.monotonic()-wall,controller_cpu=time.process_time()-cpu)
    (out/'CONTROLS.json').write_bytes(wire(data))
