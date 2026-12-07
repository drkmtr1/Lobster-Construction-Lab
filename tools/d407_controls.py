"""D407 disposable literal oracles and native two-phase qualification."""
from itertools import combinations,permutations
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import graceful,graph_id,require,wire
from d403_run import Controller,sha
from d404_core import graph
from d405_batch import transports
from d406_slots import contree,eligible_paths,labels,sweep
from d407_run import ROOT,BASE,launch,validate_release
from d407_sources import apply_release,bind,changed_owner_table,in_sweeps,orbit,rigidity


def fixture(size):
    v=[f'v{i:02d}' for i in range(size+2)]
    path=[list(e) for e in zip(v[:size],v[1:size])]
    q=graph(v[:size],path); model=contree(q)
    if size==6:
        ops=[dict(kind='terminal',removed=v[6],neighbors=[v[1],v[0]],merge=[v[1]]),
             dict(kind='pendant',removed=v[7],neighbors=[v[4]],merge=[])]
        t=graph(v,path[1:]+[[v[0],v[6]],[v[6],v[1]],[v[4],v[7]]])
    else:
        ops=[dict(kind='pendant',removed=v[10],neighbors=[v[1]],merge=[]),
             dict(kind='pendant',removed=v[11],neighbors=[v[8]],merge=[])]
        t=graph(v,path+[[v[1],v[10]],[v[8],v[11]]])
    return dict(id=f'P{size}',source=q,source_id=graph_id(q),model=model,paths=eligible_paths(model),cap=16,
                target=t,target_id=graph_id(t),modes=list(transports(q,t,ops)),ops=ops,k=2)


def fixed(a,b):
    v=a['source']['vertices']; old=dict(zip(v,(0,5,1,4,2,3))); new=dict(zip(v,(1,5,0,3,4,2)))
    check=lambda **_:None
    graceful(a['source'],old,a['source_id']); graceful(a['source'],new,a['source_id'])
    old_r=rigidity(a['model'],old,5,check); new_r=rigidity(a['model'],new,5,check)
    require(old_r['moment']==0 and new_r['moment']==6 and new_r['cycles']==[[0,3,2,4,1,5]],'P6 rigidity example drift')
    pairs=a['model']['pairs']
    two=0
    for pair_choice in combinations(pairs,2):
        names=[v for p in pair_choice for v in p]
        w=changed_owner_table(a['source'],old,names,check)
        for trial in permutations(old[v] for v in names):
            candidate,_=apply_release(old,names,trial,w,check)
            actual=old|dict(zip(names,trial))
            full=sorted(abs(actual[u]-actual[v]) for u,v in a['source']['edges'])==list(range(1,6))
            require((candidate is not None)==full,'Changed owner palette disagrees with literal P6 checker')
            if full: require(rigidity(a['model'],actual,5,check)['moment']==0,'Two-pair nonstrong hit')
            two+=1
    outsider=[1,2,4,0,3]; maps=[sweep(b['model'],path) for path in b['paths']]
    independent=labels(b['model'],dict(enumerate(outsider)))
    graceful(b['source'],independent,b['source_id'])
    require(not in_sweeps(outsider,maps) and in_sweeps(maps[0][0],maps),'Arbitrary-contree and sweep membership')
    require(all(independent[x]+independent[y]==9 for x,y in b['model']['pairs']),'P10 strong lift malformed')
    complement={v:9-x for v,x in independent.items()}
    require(orbit(complement,9)==orbit(independent,9),'Complement identity drift')
    source={k:a[k] for k in ('id','source','source_id','model','paths','cap')}
    bind(source)
    try: bind(source|{'target':a['target']})
    except ValueError: pass
    else: raise ValueError('Target-conditioned input entered source generation')
    ta=dict(zip(a['target']['vertices'],[6,7,0,4,5,3,1,2]))
    da=dict(zip(a['target']['vertices'],[1,4,2,7,0,6,5,3]))
    graceful(a['target'],ta,a['target_id']);graceful(a['target'],da,a['target_id'])
    return dict(two_pair_assignments=two,p6_strong_moment=0,p6_nonstrong_moment=6,p6_cycle=new_r['cycles'],
                independent_quotient=outsider,complement_exclusion=True,mixed_literal_and_rename=True,
                source_only_rejects_target=True)


def fixtures(out,roles):
    g=out/'GEN.json'; t=out/'TARGETS.json'
    sr=[{k:r[k] for k in ('id','source','source_id','model','paths','cap')} for r in roles]
    g.write_bytes(wire(dict(purpose='D407 disposable sources',roles=sr)))
    t.write_bytes(wire(dict(purpose='D407 disposable targets',roles=roles)))
    return g,t


def main():
    out=Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT/'runs'),'Disposable local output')
    out.mkdir(); ctrl=Controller(); before=ctrl.read(); clock=time.monotonic()
    a,b=fixture(6),fixture(10); body=fixed(a,b)
    cases=[(a,b)[i%2]|{'id':f'fixture-{i}'} for i in range(15)]
    g,t=fixtures(out,cases)
    good=launch('parallel',g,t,out/'parallel',30)
    require(good['within_packet'] and good['exit_code']==0 and good['active_sample_peak']==32 and
            good['measured']['total_processes']==62,'Two-phase native lane count or drain failed')
    success=0
    barrier=json.loads((out/'parallel/BANK_FREEZE.json').read_bytes())
    for i,r in enumerate(cases):
        for lane in ('A','B'):
            key=f'{i:02d}-{lane}'; folder=out/'parallel'/key
            require(sha(folder/'BANK.json')==barrier['banks'][key],'Immutable fixture bank changed')
            c=json.loads((folder/'RECEIPT.json').read_bytes())
            if c['witness']:
                graceful(r['target'],c['witness']['target_labels'],r['target_id']); success+=1
            require(c['status']!='INCOMPLETE','Unplanned fixture scope')
    require(success>0,'No physical fixture reconstruction was exercised')
    one=out/'one'; one.mkdir(); sg,st=fixtures(one,[a])
    capped=launch('cap',sg,st,out/'source-cap',2)
    capped_a=json.loads((out/'source-cap/00-A/BANK.json').read_bytes())
    require(capped['within_packet'] and capped_a['status']=='INCOMPLETE' and capped_a['charged']['trials']==3 and
            (out/'source-cap/BANK_FREEZE.json').is_file(),'Source-only cap failed to seal both banks')
    desc=launch('rec-cap',sg,st,out/'reconstruction-cap',2)
    prefix=json.loads((out/'reconstruction-cap/00-B/RECEIPT.json').read_bytes())
    require(desc['within_packet'] and prefix['status']=='INCOMPLETE' and prefix['entered']==2,
            'Exact reconstruction cap and retention failed')
    orderly=launch('cap',sg,st,out/'orderly',2,pause=True)
    require(orderly['exit_code']==0 and not (out/'orderly/BANK_FREEZE.json').is_file(),'Pause incorrectly released target phase')
    force=launch('force',sg,st,out/'force',2,caps={'wall_ms':3000},force=True)
    require(force['within_packet'] and force['stop']=='Forced disposable bank-prefix drain' and
            force['measured']['active_processes']==0 and list((out/'force').glob('*/BANK.json')) and
            not (out/'force/BANK_FREEZE.json').is_file(),'Native forced drain did not preserve separation')
    stale=occupied=False
    try:validate_release(dict(allocation='I',main='old'),'old',sg,st,out/'bogus')
    except ValueError as exc:stale=str(exc)=='Stale or unauthorized allocation'
    try:launch('cap',sg,st,out/'source-cap',2)
    except FileExistsError:occupied=True
    require(stale and occupied,'Stale/occupied identifier accepted')
    rec=dict(fixed=body,native=good,reconstructed_positive=success,source_cap=capped,reconstruction_cap=desc,
             orderly=orderly,forced=force,stale=stale,occupied=occupied,source_fixture=sha(g),target_fixture=sha(t),
             controller=dict(start=before,end=ctrl.read(),wall=time.monotonic()-clock))
    (out/'CONTROLS.json').write_bytes(wire(rec))
    print(json.dumps(rec))


if __name__=='__main__':main()
