"""Disposable literal and native controls for D412."""
from collections import Counter
from copy import deepcopy
from itertools import combinations, permutations
import json
from math import factorial, prod
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import digest, graceful, require, wire
from d409_controls import mapped
from d410_controls import Count, rejected
from d412_freeze import anchored, orders, source
from d412_gap import Fiber
from d412_run import GIB, INDIVIDUAL, Lease, launch
from d412_worker import run
from v5_native import Job


def fixture(n,hosts,sequence=None,role='fixed'):
    base=[f'q{i}' for i in range(n)]
    leaves=[f'z{i}' for i in range(len(hosts))]
    target=mapped(role,base+leaves,[*zip(base,base[1:]),*zip(leaves,[base[i] for i in hosts],strict=True)],
                  list(zip(base[::2],base[1::2],strict=True)))
    r=target|dict(order=n+len(hosts), matching_sha=digest(target['matching']))
    prepared=orders(r)
    r.update(prepared)
    if sequence is not None:
        f=dict(zip(base,sequence,strict=True))
        weights=[abs(f[u]-f[v]) for u,v in r['base']['edges']]
        defect=len(weights)-len(set(weights))
        kind=('defective' if defect else ('strong' if all(f[u]+f[v]==n-1 for u,v in r['matching']) else 'nonstrong'))
        r['attempts']=[dict(index=0,duplicate_of=None,order=sorted(f,key=f.__getitem__),
                            weights=weights,defect=defect,category=kind,lane='control')]
    return r


def oracle(row,seed):
    order=seed['order']
    gone=sorted(row['hosts'])
    n=row['order']
    factor=prod(factorial(q) for q in Counter(row['hosts'].values()).values())
    counts=Counter()
    for holes in combinations(range(n),len(gone)):
        retained=dict(zip(order,sorted(set(range(n))-set(holes)),strict=True))
        for new in permutations(holes):
            f=retained|dict(zip(gone,new,strict=True))
            if sorted(abs(f[u]-f[v]) for u,v in row['original']['edges'])==list(range(1,n)):
                counts[holes]+=1
    require(all(c%factor==0 for c in counts.values()),'Literal within-host factor changed')
    return {p:c//factor for p,c in counts.items()}


def maths():
    rows=[fixture(2,[0,0,1,1],[0,1]),
          fixture(2,[0,1],[0,1]),
          fixture(2,[0],[0,1]),
          fixture(4,[0,3],[0,3,1,2]),
          fixture(6,[0,0],[0,5,3,2,4,1]),
          fixture(6,[3,3,2],[1,5,0,3,4,2]),
          fixture(4,[0,0],[0,2,3,1])]
    even=False
    inversion=False
    defective=False
    structural=False
    for row in rows:
        seed=row['attempts'][0]
        fiber=Fiber(row,seed,Count(),{})
        actual={}
        for stage,ordinal,reason,count,frame,detail in fiber.events():
            if stage is None:
                structural=True
            if count:
                w=fiber.witness(frame)
                holes=tuple(sorted(w['labels'][v] for v in row['hosts']))
                require(holes not in actual,'Tail factor counted the same geometry twice')
                actual[holes]=count
                even |= count%2==0
                inversion |= frame['ordering']=='inversion'
                defective |= bool(seed['defect'])
        expected=oracle(row,seed)
        reflected=seed|dict(order=seed['order'][::-1])
        other=oracle(row,reflected)
        require(actual==expected,'Exact factorized coefficient differs from literal named oracle')
        require(other=={tuple(sorted(row['order']-1-x for x in holes)):c
                        for holes,c in expected.items()},'Complement count did not transport')
    require(even and inversion and defective and structural,'Required positive/adverse class absent')
    # For the two-host edge, every orientation and tail quota is covered by an
    # independent direct enumeration above. The all-interior count is even.
    require(oracle(rows[0],rows[0]['attempts'][0])[(1,2,3,4)]==2,'Even-positive literal control')
    require((1,2) not in oracle(rows[1],rows[1]['attempts'][0]),'Required exact zero absent')
    require(sum(oracle(rows[2],rows[2]['attempts'][0]).values())==2,'Tail factor sum')
    new,witness=anchored(rows[6]['original'])
    require(tuple(sorted(witness[:2])) in {tuple(e) for e in new},'Forced terminal matching control')
    from d409_aux import model
    require(model(rows[6]['original'],new)['m']==2,'Forced saturated maximum control')
    elementary={'vertices':['a','b'],'edges':[['a','b']]}
    require(anchored(elementary)[0]==[['a','b']],'Elementary anchored edge')
    return dict(literal_orders=len(rows),reflections=len(rows),even_positive=True,
                exact_zero=True,defective_source=True,strict_inversion=True,
                double_exterior=True,structural_zero=True,anchored=True)


def native(folder):
    rows=[fixture(2,[0,0,1,1],[0,1],role='literal-even'),
          fixture(4,[0,0],[0,3,1,2],role='literal-path')]
    f=folder/'FIXTURE.json'
    f.write_bytes(wire(dict(purpose='D412 disposable fixture',roles=rows)))
    results={}
    for test,overrides,label in [
        ('normal',None,'normal'),('cap',None,'state_cap'),
        ('read-guard',{'read':1},'global_io'),('read-guard',{'job_read':1},'job_io'),
        ('force',None,'force')]:
        out=folder/label
        result=launch(f,out,test,fixture_guards=overrides)
        require(result['within_allocation'] and result['measured']['active_processes']==0,'Fixture drain or resources failed')
        receipts=[json.loads(p.read_bytes()) for p in out.glob('*/RECEIPT.json')]
        if label=='normal':
            require(len(receipts)==2 and all(x['status']=='COMPLETE' for x in receipts),'Normal contained test')
        elif label=='state_cap':
            require(any(x['reason']=='precharge-states' and x['counts']['states']==0
                        and x['coefficient'] is None and not x['cursor']['pool_cursor_charged'] for x in receipts),
                    'State precharge or unfinished cursor')
        elif label in ('global_io','job_io'):
            require(len(receipts)==2 and all(x['status']=='INCOMPLETE' for x in receipts),'Native I/O guard')
        else:
            require(all(x['killed'] for x in result['roles'].values()),'Force control did not kill actual Jobs')
        rejected(lambda:launch(f,out,test))
        results[label]=result
    stale=deepcopy(rows[0])
    stale['hosts']['z0']='q1'
    rejected(lambda:run(stale,0,folder,results['normal']['freeze'],'normal'))
    stale=deepcopy(rows[0])
    stale['original']['edges'][0][1]='changed'
    rejected(lambda:run(stale,0,folder,results['normal']['freeze'],'normal'))
    stale=deepcopy(rows[0])
    stale['attempts'][0]['duplicate_of']=1
    rejected(lambda:run(stale,0,folder,results['normal']['freeze'],'normal'))
    from d409_worker import verified
    rejected(lambda:verified(f,'0'*64))
    code=("import sys; assert sys.stdin.buffer.readline()==b'contained\\n'; "
          "a=bytearray(4*1024**3)")
    with Job(memory=GIB,processes=1,user_cpu_ms=40_000) as outer:
        lease=Lease(outer,folder/'memory',[sys.executable,'-I','-B','-c',code],
                    INDIVIDUAL|dict(memory=64*2**20,user_cpu_ms=30_000))
        results['memory']=lease.seal(0)
    require(results['memory']['exit_code']==1 and 'MemoryError' in (folder/'memory/stderr.txt').read_text(),
            'Individual native commitment denial failed')
    return results


if __name__=='__main__':
    folder=Path(sys.argv[1]).resolve()
    folder.mkdir(exist_ok=False)
    start,cpu=time.monotonic(),time.process_time()
    r=dict(math=maths(),native=native(folder))
    r.update(controller_wall=time.monotonic()-start,controller_cpu=time.process_time()-cpu)
    (folder/'CONTROLS.json').write_bytes(wire(r))
