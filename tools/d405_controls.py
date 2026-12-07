"""Fixed support fixtures, separate from retained D405 science."""
from itertools import permutations
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import digest, graceful, graph_id, require, wire
from d404_core import graph
from d405_batch import (bind_context, compile_mode, factors, gap_menu, legal_orders, lost_prefix,
                        matching_modes, named_map, old_palette, shifted, transports)
from d405_run import BASE, ROOT, Controller, launch, release_check, sha


def fixture(id_,q,f,logs,t):
    modes = json.loads(wire(list(transports(q,t,logs))))
    c = dict(id=id_,source=q,source_id=graph_id(q),labels=f,logs=logs,target=t,target_id=graph_id(t),
             modes=modes,modes_sha256=digest(modes),lineage={'kind':'fixture'},
             legal_orders=[list(o) for o,_ in legal_orders(q,t,logs)])
    bind_context(c)
    return c


def log(kind,name,*adj):
    return dict(kind=kind,removed=name,neighbors=list(adj))


def cases():
    q = graph('ab',['ab'])
    f = {'a':0,'b':1}
    first = fixture('unit',q,f,[log('pendant','x','a')],graph('abx',['ab','ax']))
    second = fixture('split',q,f,[log('internal','x','a','b')],graph('abx',['ax','bx']))
    q = graph('yabt',['ya','ab','bt'])
    f = dict(y=1,a=2,b=0,t=3)
    t = graph('yabthz',['yh','ha','ab','bt','hz'])
    third = fixture('dependency',q,f,[log('terminal','h','a','y'),log('pendant','z','h')],t)
    q = graph('yabrzt',['ya','ar','rb','bz','rt'])
    f = dict(y=0,a=5,r=1,b=3,z=2,t=4)
    t = graph('yabrzthj',['yh','ha','ar','rb','bj','jz','rt'])
    fourth = fixture('terminal-composition',q,f,[log('terminal','h','a','y'),log('terminal','j','b','z')],t)
    return [first,second,third,fourth]


def oracle(c):
    """Disposable literal target oracle, deliberately separate from palette scoring."""
    n = len(c['target']['vertices'])
    k = len(c['logs'])
    tape = bytearray()
    for m in c['modes']:
        for _,holes in gap_menu(n,k):
            survivors = sorted(set(range(n))-set(holes))
            for a in permutations(holes):
                labels = {x:survivors[c['labels'][v]] for v,x in m['image'].items()}
                labels.update(zip(m['inserted'],a,strict=True))
                old = [abs(labels[x]-labels[y]) for _,(x,y) in m['old']]
                weights = [abs(labels[x]-labels[y]) for x,y in c['target']['edges']]
                tape.append(0 if len(old)!=len(set(old)) else (2 if sorted(weights)==list(range(1,n)) else 1))
    return bytes(tape)


def fixed_math():
    # D355 c=3,b=7. The exact observed inverted rows are d=2,3.
    q = graph('01234567',['01','04','05','06','07','24','36'])
    t = graph('01234567pq',['01','04','05','06','07','24','36','1p','7q'])
    f = {v:int(v) for v in q['vertices']}
    graceful(q,f,graph_id(q))
    logs = [log('pendant','p','1'),log('pendant','q','7')]
    mode, = transports(q,t,logs)
    c = dict(source=q,target=t,labels=f,logs=logs)
    ranks = shifted(8,(3,4))
    final = named_map(c,mode,ranks,(3,4))
    graceful(t,final,graph_id(t))
    pairs,_ = compile_mode(c,mode)
    shifted_weights,collision = old_palette(ranks,pairs)
    require(not collision and shifted_weights[1:3]==(4,3),'D355 weight-order inversion drift')
    for v,e in [(('p',),['1p']),(('q',),['7q'])]:
        only = set(q['vertices'])|set(v)
        labels = {x:i for i,x in enumerate(sorted(only,key=final.__getitem__))}
        weights = [abs(labels[a]-labels[b]) for a,b in graph(only,q['edges']+e)['edges']]
        require(len(set(weights))<len(weights),'D355 literal intermediate unexpectedly factors')
    # The dependency control has one removed old row and a genuine nonempty loss prefix.
    c = cases()[2]
    require(c['legal_orders']==[[0,1]],'Restored middle dependency not enforced')
    mode = c['modes'][0]
    f = named_map(c,mode,shifted(4,(1,2)),(1,2))
    graceful(c['target'],f,c['target_id'])
    shifts = {abs(c['labels'][u]-c['labels'][v]):abs(f[a]-f[b])-abs(c['labels'][u]-c['labels'][v])
              for (u,v),(a,b) in mode['old']}
    removed = set(range(1,4))-set(shifts)
    new = [abs(f[a]-f[b]) for a,b in mode['new']]
    require(all(lost_prefix(3,t,shifts,removed)==sum(w<=t for w in new) for t in range(1,6)),
            'Missing row conservation disagreement')
    # Fixed mixed-terminal witness: both orders fail in one mode; another matching mode factors.
    q = graph(['p0','p1','p2','y0','y1','y2'],[['p0','p1'],['p1','p2'],['p0','y0'],['p1','y1'],['p2','y2']])
    t = graph(q['vertices']+['h0','h2'],[['p0','p1'],['p1','p2'],['p1','y1'],
                                       ['p0','h0'],['h0','y0'],['p2','h2'],['h2','y2']])
    c = fixture('mixed-transport',q,dict(p0=0,p1=4,p2=2,y0=5,y1=1,y2=3),
                [log('terminal','h0','p0','y0'),log('terminal','h2','p2','y2')],t)
    f = dict(p0=0,p1=6,p2=2,h0=7,y0=4,y1=1,h2=3,y2=5)
    graceful(t,f,graph_id(t))
    matches = {i:[r['graceful'] for r in factors(c,m,f,bind_context(c),lambda **_:None)] for i,m in matching_modes(c,f)}
    require(matches[2]==[False,False] and any(matches[3]),'Cross-mode factorization imprecision')
    malformed = c | {'lineage':{'kind':'target-conditioned'}}
    try:
        bind_context(malformed)
    except ValueError:
        pass
    else:
        raise ValueError('Malformed ancestry admitted')
    return dict(D355_nonfactorable=True,cumulative_missing_row=True,cross_mode=matches,malformed_ancestry_rejected=True)


def main():
    out = Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT/'runs'),'Control evidence stays under runs')
    ctr,started = Controller(),time.monotonic()
    a = ctr.read()
    out.mkdir()
    fixed = fixed_math()
    fixtures = cases()
    qpath = out/'FIXTURES.json'
    lanes = [fixtures[i%4] | {'id':f'fixture-{i:02d}'} for i in range(24)]
    qpath.write_bytes(wire(dict(purpose='D405 disposable controls',contexts=lanes)))
    full = launch('parallel-fixture',qpath,out/'parallel',24)
    require(full['exit_code']==0 and full['within_packet'] and full['active_sample_peak']==26,
            'Actual full concurrency fixture did not pass')
    for i,c in enumerate(lanes):
        p=out/'parallel'/f'{i:02d}'
        row=json.loads((p/'receipt.json').read_bytes())
        require(row['status']=='complete' and (p/'outcomes.bin').read_bytes()==oracle(c),'Independent fixture oracle mismatch')
    qpath2 = out/'ONE.json'
    qpath2.write_bytes(wire(dict(purpose='D405 disposable controls',contexts=[fixtures[2]])))
    capped = launch('cap-fixture',qpath2,out/'cap',1)
    part = json.loads((out/'cap/00/receipt.json').read_bytes())
    require(capped['within_packet'] and part['status']=='INCOMPLETE' and part['evaluated_prefix']==2 and
            part['charged']['candidates']==2,'Capped ordinal prefix mismatch')
    ordinary = launch('cap-fixture',qpath2,out/'orderly',1,pause=True)
    planned = json.loads((out/'orderly/dispatch.json').read_bytes())
    require(ordinary['exit_code']==0 and planned['unlaunched']==[0],'Orderly pause dispatched an unissued context')
    hard = launch('forced-fixture',qpath2,out/'force',1,limits=BASE|{'processes':3,'wall_ms':3000},force=True)
    hard_prefix = json.loads((out/'force/00/receipt.json').read_bytes())
    require(hard['within_packet'] and hard['stop']=='Forced disposable descendant drain' and
            hard['measured']['active_processes']==0 and hard['active_sample_peak']>=2 and
            hard_prefix['evaluated_prefix']==2 and hard_prefix['status']=='INCOMPLETE','Native forced stop failed')
    bad_identity = False
    try:
        release_check(dict(allocation='I',main='stale'),'stale',qpath,out/'bogus')
    except ValueError as exc:
        bad_identity = str(exc)=='Stale or unauthorized allocation'
    require(bad_identity,'Stale scientific identity admitted')
    occupied = False
    try:
        launch('cap-fixture',qpath2,out/'cap',1)
    except FileExistsError:
        occupied = True
    require(occupied,'Occupied output accepted')
    record = dict(fixed=fixed,expectations=24,parallel=full,cap=capped,orderly=ordinary,forced=hard,
                  stale_rejected=bad_identity,occupied_rejected=occupied,fixture_sha256=sha(qpath),
                  fixture_one_sha256=sha(qpath2),controller=dict(start=a,end=ctr.read(),wall=time.monotonic()-started))
    (out/'CONTROLS.json').write_bytes(wire(record))
    print(json.dumps(record))


if __name__=='__main__':
    main()
