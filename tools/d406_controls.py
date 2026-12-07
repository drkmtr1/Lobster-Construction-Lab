"""Independent literal checks on disposable fixtures and one retained receipt."""
from itertools import permutations,product
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import graceful,graph_id,require,wire
from d403_run import Controller,sha
from d404_core import graph
from d405_batch import shifted
from d406_freeze import log_record,mode_key
from d406_run import BASE,ROOT,launch,validate_release
from d406_slots import (clean_holes,compile_cell_family,contree,eligible_paths,full_cover,labels,
                        slot_hall,sweep)
from d406_worker import CAN,CAN_OK,JOINT,JOINT_OK,FIXED,HALL,COVER,cell,cells,excluded


def operation(kind,v,*neighbors):
    return dict(kind=kind,removed=v,neighbors=list(neighbors),merge=[] if kind=='pendant' else list(neighbors[:1]))


def fixtures():
    q=graph(['c0','c1','p0','p1','q0','q1'],[['c0','c1'],['p0','p1'],['q0','q1'],['c0','p0'],['c0','q0']])
    n=set(q['vertices']); e=q['edges']
    rows=[('singleton',graph(n|{'x'},e+[['p0','x']]),[operation('pendant','x','p0')]),
          ('slot-swap',graph(n|{'x','y'},e+[['p0','x'],['q0','y']]),
           [operation('pendant','x','p0'),operation('pendant','y','q0')]),
          ('middle',graph(n|{'x','y'},[v for v in e if v!=['p0','p1']]+[['p0','x'],['p1','x'],['x','y']]),
           [operation('terminal','x','p0','p1'),operation('pendant','y','x')])]
    return [dict(id=id_,corpus='fixture',target=t,target_id=graph_id(t),logs=[log_record(t,q,ops)]) for id_,t,ops in rows]


def assignments(rank,choices):
    banks=sorted(set(choices.values()))
    options=[]
    for bank in banks:
        g=sorted(x for x,v in choices.items() if v==bank)
        options.append([dict(zip(g,p,strict=True)) for p in permutations(bank)])
    for allocation in product(*options):
        yield rank|{k:v for d in allocation for k,v in d.items()}


def literal(t,model,rank,mode,old,assign):
    f=labels(model,rank)
    nn={v:old[f[u]] for u,v in mode['image'].items()}
    nn.update(zip(mode['inserted'],assign,strict=True))
    return sorted(abs(nn[u]-nn[v]) for u,v in t['edges'])==list(range(1,len(t['vertices'])))


def numeric_controls(fixtures):
    done=0; hits=0; seen=set()
    for c in fixtures:
        t=c['target']; n=len(t['vertices'])
        l=c['logs'][0]; model=l['model']; k=len(l['ops'])
        for pi,path in enumerate(l['paths']):
            rank,choice=sweep(model,path)
            source_maps=list(assignments(rank,choice))
            for qrank in source_maps:
                graceful(l['source'],labels(model,qrank),l['source_id'])
            for mi,mode in enumerate(l['modes']):
                fixed,groups=compile_cell_family(t,mode,model,rank,choice)
                for cuts,holes,old,ass in cells(n,k):
                    code,can,joint,_=cell(fixed,groups,rank,old,ass,True,True,(1<<n)-2,lambda **_:None,())
                    oracle=[literal(t,model,r,mode,old,ass) for r in source_maps]
                    require((can is not None)==literal(t,model,rank,mode,old,ass) and
                            (joint is not None)==any(oracle),'Exact cover disagrees with literal spectra')
                    done+=1; hits+=int(joint is not None)
                    if path==[0] and c['id']=='singleton' and holes==(1,):
                        require(code&240==COVER and not any(oracle),'Nominal Hall pass/joint obstruction missing')
                        seen.add('joint_obstruction')
                    if path==[0] and c['id']=='singleton' and holes==(3,):
                        require(code&240==HALL and not any(oracle),'Physical Hall obstruction missing')
                        seen.add('hall_obstruction')
                    if path==[0] and c['id']=='slot-swap' and holes==ass==(1,2):
                        require(can is None and joint is not None,'Exact fixed-cell slot rescue missing')
                        seen.add('slot_rescue')
                    if path==[0] and c['id']=='middle' and mi==0 and holes==ass==(2,3):
                        require(joint is not None,'Restored-middle exact control failed')
                        seen.add('middle_host')
    require(len(seen)==4,'Failed to exercise one of four fixed controls')
    for q in (graph('ab',['ab']),graph('abcd',['ab','bc','cd'])):
        m=contree(q)
        for p in eligible_paths(m):
            r,_=sweep(m,p); graceful(q,labels(m,r),graph_id(q))
    rows={0:[(0,2),(1,4)],1:[(0,4),(1,2)]}
    require(slot_hall(rows,lambda **_:None) and full_cover(rows,0,6,lambda **_:None) is None,'Hall versus exact palette')
    rows={0:[(0,2),(1,2)],1:[(0,4),(1,4)]}
    require(full_cover(rows,0,6,lambda **_:None,[{0:0,1:1}])=={0:1,1:0} and
            full_cover(rows,0,6,lambda **_:None,[{0:0,1:1},{0:1,1:0}]) is None,'Historical excluded maps reenter')
    l=fixtures[1]['logs'][0]; m=l['modes'][0]
    r,choices=sweep(l['model'],[0]); f=labels(l['model'],r); b=len(f)-1
    bound=l|{'inherited':[{'map':{v:b-y for v,y in f.items()},'modes':[mode_key(m)]}]}
    require(excluded(bound,m,r,choices)==[{g:r[g] for g in choices}],'Complement-orbit history rejection failed')
    return dict(numeric_fixed_cells=done,positive_fixed_cells=hits,fixtures=sorted(seen),history_exclusion=True)


def retained_example():
    loc=ROOT/'evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION'
    c=next(q for q in json.loads((loc/'FROZEN_PUBLIC.json').read_bytes())['contexts'] if q['id']=='S0-1-1-k2')
    record=json.loads((loc/'RESULTS.json').read_bytes())['public_witnesses'][c['id']]['selected']
    m=next(w for w in record if w['ordinal']==462)
    f=c['labels']; q=c['source']; t=c['target']; b=len(f)-1
    graceful(q,f,c['source_id']); graceful(t,m['labels'],c['target_id'])
    thresholds=[]
    for cap in m['cuts']:
        words=sorted((abs(f[x]-f[y]), min(f[x],f[y])<cap<=max(f[x],f[y])) for x,y in q['edges'])
        w=next((d for d,cross in words if cross),b+1)
        require(all(cross==(d>=w) for d,cross in words),'D405 clean cut drift')
        thresholds.append(w)
    require(clean_holes(thresholds)==m['missing']==m['new']==[2,6],'D405 crossed payments drift')
    return dict(ordinal=462,thresholds=thresholds,payments=m['new'],no_menu_replay=True)


def krop():
    import itertools
    e=[['v0','v1'],['v1','v2'],['v2','v3'],['v3','v4'],['v2','x'],['v2','y']]
    q=graph(['v0','v1','v2','v3','v4','x','y'],e)
    three=[a for a in itertools.combinations(e,3) if len({v for item in a for v in item})==6]
    require(three and all({'v0','v4'}<={v for edge in m for v in edge} for m in three),'Krop endpoint control drift')
    f=dict(v0=3,v1=2,v2=0,v3=4,v4=1,x=5,y=6)
    graceful(q,f,graph_id(q))
    return dict(maximum_matchings=len(three),both_endpoints_covered=True,counterexample_itself_graceful=True)


def main():
    out=Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT/'runs'),'Disposable support locations only')
    ctl=Controller(); a=ctl.read(); t=time.monotonic(); out.mkdir()
    fs=fixtures(); fixed=numeric_controls(fs)
    qpath=out/'FIXTURES.json'
    roster=[fs[i%len(fs)]|{'id':f'fixture-{i:02}'} for i in range(24)]
    qpath.write_bytes(wire(dict(purpose='D406 disposable controls',contexts=roster)))
    p=launch('parallel',qpath,out/'parallel',24)
    require(p['within_packet'] and p['exit_code']==0 and p['active_sample_peak']==26,'Actual 24-worker disposable path failed')
    for i,c in enumerate(roster):
        lane=out/'parallel'/f'{i:02}'
        r=json.loads((lane/'receipt.json').read_bytes())
        req={'canonical','joint'}
        require(r['status']=='sealed' and set(r['logs'][0])==req and r['tape_sha256']==sha(lane/'tape.jsonl'),
                'Fixture seal drift')
        for entry in r['logs'][0].values():
            if entry['witness']:
                graceful(c['target'],entry['witness']['target_labels'],c['target_id'])
    one=out/'ONE.json'; one.write_bytes(wire(dict(purpose='D406 disposable controls',contexts=[fs[2]])))
    cap=launch('cap',one,out/'cap',1)
    part=json.loads((out/'cap/00/receipt.json').read_bytes())
    require(cap['within_packet'] and part['status']=='INCOMPLETE' and part['charged']['geometry']==2 and
            sum(r['entered'] for r in part['prefixes'])==2,'Exact cap did not preserve its two committed cells')
    orderly=launch('cap',one,out/'orderly',1,pause=True)
    require(orderly['exit_code']==0 and json.loads((out/'orderly/dispatch.json').read_bytes())['unlaunched']==[0],
            'Orderly pause dispatched an unused context')
    force=launch('force',one,out/'force',1,caps={'wall_ms':3000},force=True)
    keep=json.loads((out/'force/00/receipt.json').read_bytes())
    require(force['within_packet'] and force['stop']=='Forced disposable prefix drain' and
            force['measured']['active_processes']==0 and keep['charged']['geometry']==2,'Forced stop/drain failed')
    stale=False
    try: validate_release(dict(allocation='I',main='old'),'old',qpath,out/'none')
    except ValueError as exc: stale=str(exc)=='Stale or unauthorized allocation'
    require(stale,'Stale release not denied')
    occupied=False
    try: launch('cap',one,out/'cap',1)
    except FileExistsError: occupied=True
    require(occupied,'Occupied output not denied')
    malformed=fs[0]|{'target_id':'wrong'}
    from d406_worker import Lane
    try: Lane(malformed,out,{}).bind()
    except ValueError as exc: require(str(exc)=='Target identity drift','Wrong ancestry rejection reason')
    else: raise ValueError('Wrong original accepted')
    rec=dict(fixed=fixed,native=p,cap=cap,orderly=orderly,forced=force,stale=stale,occupied=occupied,
             d405_control=retained_example(),krop=krop(),original_identity_rejected=True,
             fixture_sha256=sha(qpath),scope='disposable fixtures and one retained named verification only',
             controller=dict(start=a,end=ctl.read(),wall=time.monotonic()-t))
    (out/'CONTROLS.json').write_bytes(wire(rec))
    print(json.dumps(rec))


if __name__=='__main__': main()
