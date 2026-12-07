"""Fixed literal D409 arithmetic, named reconstruction and native controls."""
from collections import Counter
from itertools import permutations
import json
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))

from d403_signed import ROOT, graph_id, require, wire
from d404_core import graph
from d409_aux import SlotFrame, certificate, menu, model, normalized
from d409_run import GIB, INDIVIDUAL, Lease, launch
from d409_worker import verified
from v5_native import Job


def mapped(role,names,edges,matching):
    original=graph(names,edges)
    q=model(original,matching)
    n=q['m']+q['h']
    count=sum(q['even'][g]==q['pairs'][g][0] for g in range(q['m'],n))
    return dict(role=role,original=original,id=graph_id(original),matching=matching,model=q,
                frames=comb(n,q['h'])*comb(q['h'],count))


def path(role,n,M):
    names=[f'q{i}' for i in range(n)]
    edges=list(zip(names,names[1:]))
    return mapped(role,names,edges,[(names[i],names[j]) for i,j in M])


def fixtures():
    perfect=path('perfect',6,[(0,1),(2,3),(4,5)])
    single=path('one-aux',5,[(1,2),(3,4)])
    defective=path('two-aux',6,[(1,2),(3,4)])
    host=mapped('one-host',['u','z','w','v','m','n'],
                [('u','z'),('u','w'),('u','v'),('u','m'),('m','n')],[('u','z'),('m','n')])
    return perfect,single,defective,host


def literal(row,frame,lane):
    q=row['model']; n=len(q['pairs']); c=2*n-1
    _,X,X0=frame
    h=q['h']; m=q['m']
    allowed={0:set(X0),1:set(X)-set(X0)}
    out=set()
    for ranks in permutations(range(n)):
        if set(ranks[m:])!=set(X):
            continue
        labels={v:2*i if q['even'][g]==v else c-2*i
                for g,(i,pair) in enumerate(zip(ranks,q['pairs'],strict=True)) for v in pair}
        evens=set()
        by_host={}
        for v in q['auxiliary']:
            i=next(g for g,p in enumerate(q['pairs']) if v in p)
            if labels[v]%2==0:
                evens.add(ranks[i])
            hosts=[u for edge in row['original']['edges'] if v in edge for u in edge if u!=v]
            by_host.setdefault(hosts[0],[]).append((v,ranks[i]))
        if evens!=allowed[0] or any([r for _,r in sorted(vs)]!=sorted(r for _,r in vs)
                                    for vs in by_host.values()):
            continue
        old=[abs(labels[u]-labels[v]) for u,v in row['original']['edges']
             if normalized(u,v) not in set(map(tuple,map(sorted,row['matching'])))]
        graceful_quotient=sorted(old)==list(range(2,2*n,2))
        if graceful_quotient!=(lane=='G'):
            continue
        surviving=sorted((labels[v],v) for v in row['original']['vertices'])
        complete={v:i for i,(_,v) in enumerate(surviving)}
        actual=sorted(abs(complete[u]-complete[v]) for u,v in row['original']['edges'])
        if actual==list(range(1,2*n-h)):
            out.add(ranks)
    return out


def lifted_seed(row):
    ranks=(0,3,1,2)
    frame=(0,(1,2),(1,2))
    good=certificate(row,row['model'],frame,ranks,'D',lambda **_:None)
    require([good['original_labeling'][f'q{i}'] for i in range(6)]==[2,0,5,1,4,3]
            and good['missing_half']==[2] and good['repeated_half']=={1:2},
            'P6 exterior defect control changed')
    return frame,ranks


def graft(seed):
    # One q=4 grounded unequal cycle, z in {1,4,2}, on a defective seed.
    names=list(seed['original']['vertices'])
    edges=list(map(tuple,seed['original']['edges']))
    matching=list(seed['matching'])
    expected={v:i+4 for i,pair in zip((0,3,1,2),seed['model']['pairs'],strict=True) for v in pair}
    for side,port,ranks,deleted in [('H','q1',range(8,12),{0}),('L','g:H3:e',range(3,-1,-1),{0,1})]:
        for j,r in enumerate(ranks):
            u,v=f'g:{side}{j}:e',f'g:{side}{j}:o'
            names.append(u); edges.append((port,u)); expected[u]=r
            if j not in deleted:
                names.append(v); edges.append((u,v)); matching.append((u,v)); expected[v]=r
    row=mapped('graft-unequal',names,edges,matching)
    q=row['model']; ranks=tuple(expected[p[0]] for p in q['pairs'])
    X=tuple(sorted(ranks[q['m']:]))
    X0=tuple(sorted(ranks[i] for i in range(q['m'],len(ranks)) if q['even'][i]==q['pairs'][i][0]))
    result=certificate(row,q,(0,X,X0),ranks,'D',lambda **_:None)
    require(result['missing_half']==[2] and result['repeated_half']=={1:2},
            'Unequal cycle changed old defect spectrum')
    return dict(order=len(names),auxiliary=q['h'],old_repeat=result['repeated_half'],
                new_quota_counts=[1,2])


def exact_checks():
    roles=fixtures()
    notes=Counter(); counts=Counter()
    charge=lambda **kw:counts.update(kw)
    note=lambda name,*_:notes.update([name])
    witnesses=Counter()
    checked=0
    for row in roles:
        q=row['model']
        for frame in menu(q,charge):
            for lane in 'GD':
                expected=literal(row,frame,lane)
                obtained={r for r in SlotFrame(q,frame,lane,charge,note).solve() if r is not None}
                require(expected==obtained,'Literal tiny oracle mismatch')
                if q['h']<=1 or row['role']=='one-host':
                    require(lane=='G' or not obtained,'Small-h or one-host structural theorem violated')
                checked+=1
                witnesses[row['role']+'-'+lane]+=len(obtained)
    require(witnesses['perfect-G'] and witnesses['one-aux-G'] and witnesses['two-aux-D'],
            'Issued positive controls absent')
    row=roles[2]
    fixed,ranks=lifted_seed(row)
    require(not literal(row,fixed,'G'),'Fixed-slot G-impossible control changed')
    require(not literal(row,fixed[:2]+((),),'G'),'Opposite fixed-slot G separation drift')
    for bad in [(0,0,1,2),ranks]:
        expect=(fixed if bad!=ranks else (0,(0,1),(0,1)))
        try:
            certificate(row,row['model'],expect,bad,'D',charge)
        except ValueError:
            pass
        else:
            raise AssertionError('Wrong rank multiplicity or deletion slot accepted')
    try:
        model(row['original'],[('q0','q4'),('q2','q3')])
    except ValueError:
        pass
    else:
        raise AssertionError('Wrong named matching owner accepted')
    other=row['model']|{'even':row['model']['even'][:]}
    other['even'][0]=row['model']['pairs'][0][1]
    try:
        certificate(row,other,fixed,ranks,'D',charge)
    except ValueError:
        pass
    else:
        raise AssertionError('Wrong actual phase accepted')
    return dict(oracle_comparisons=checked,witnesses=dict(witnesses),notes=dict(notes),
                counters=dict(counts),graft=graft(row)),roles


def native(out,roles):
    primary=out/'FIXED.json'; maximum=out/'PARALLEL.json'
    primary.write_bytes(wire(dict(purpose='D409 disposable control',roles=[roles[2]])))
    maximum.write_bytes(wire(dict(purpose='D409 disposable control',
                                 roles=[roles[2]|{'role':f'fixed-{i}'} for i in range(16)])))
    receipts={}
    for name,item in [('qualification',maximum),('cap',primary),('force',maximum),('read-guard',primary)]:
        rc=launch(item,out/name,name,fixture_guards={'job_read':256*2**10} if name=='read-guard' else None)
        require(rc['within_allocation'] and not rc['remaining'] and not rc['reason']
                and not rc['measured']['active_processes'],'Nested disposable Job failed containment')
        if name=='force':
            require(rc['peak_in_job']==32 and all(r['killed'] and r['exit_code']==90 for r in rc['roles'].values()),
                    'All 32 overlapping disposable interrupted cursors must drain')
        else:
            require(all(r['exit_code']==0 for r in rc['roles'].values()),'Native fixture did not seal')
            sealed=[json.loads(x.read_bytes()) for x in (out/name).glob('*/RECEIPT.json')]
            require(len(sealed)==len(rc['roles']),'Missing independent lease seal')
            if name=='cap':
                require(all(r['reason']=='precharge-states' and r['status']=='INCOMPLETE'
                            and not r['charged'].get('states') and r['frontier'] for r in sealed),
                        'Exact cap did not stop with a bounded cursor')
            if name=='read-guard':
                require(all(r['status']=='INCOMPLETE' and r['reason']=='native-orderly-pause'
                            and not r['entered'] for r in sealed)
                        and all(r['reason']=='per-role native guard' for r in rc['roles'].values()),
                        'Per-role native read cap did not produce an orderly seal')
        receipts[name]={k:v for k,v in rc.items() if k!='roles'}
    with Job(memory=2*GIB,processes=2,user_cpu_ms=30_000) as root:
        code="import sys; assert sys.stdin.buffer.readline()==b'contained\\n';\ntry: bytearray(1100*2**20)\nexcept MemoryError: sys.exit(0)\nsys.exit(13)"
        lease=Lease(root,out/'hard_commit',[sys.executable,'-I','-B','-c',code],INDIVIDUAL)
        result=lease.seal(0)
        require(result['exit_code']==0 and not result['measured']['active_processes'],'Nested 1 GiB cap failed')
        receipts['hard_commit']=result
    try:
        verified(primary,'0'*64)
    except ValueError:
        receipts['stale_rejection']=True
    else:
        raise AssertionError('Stale identity accepted')
    try:
        launch(primary,out/'cap','cap')
    except ValueError:
        receipts['exclusive_output']=True
    else:
        raise AssertionError('Existing output accepted')
    return receipts


def main():
    out=Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT/'runs') and not out.exists(),'Fresh controls path required')
    out.mkdir()
    maths,roles=exact_checks()
    result=dict(arithmetic=maths,native=native(out,roles))
    (out/'CONTROLS.json').write_bytes(wire(result))
    print(json.dumps(result))


if __name__=='__main__':
    main()
