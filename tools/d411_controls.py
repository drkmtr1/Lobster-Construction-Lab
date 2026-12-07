"""Isolated D411 literal geometry, reconstruction and native controls."""
from copy import deepcopy
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import digest, graceful, require, wire
from d409_controls import fixtures, path
from d410_controls import Count, rejected
from d411_freeze import schedules
from d411_gap import Geometry, families, gaps, occupied, raw_lift
from d411_run import GIB, INDIVIDUAL, Lease, launch
from d411_worker import run
from v5_native import Job


def fixture(row):
    q = row['model']
    n = len(row['original']['vertices'])
    return row|dict(order=n,auxiliary_order=2*len(q['pairs']),matching_sha=digest(row['matching']),
                    banks=[schedules(q,n,p) for p in (0,1)])


def strict(graceful_c=False):
    row = fixture(path('strict-boundary',4,[(0,1),(2,3)]))
    bank = row['banks'][0]
    s = bank['schedules'][0]
    s['relative'] = [0,2] if graceful_c else [0,1]
    s['span'] = s['relative'][-1]
    bank['schedules'] = [s]
    row['banks'] = [bank]
    return row


def literal_oracle(row,bank,group,lane):
    names = row['original']['vertices']
    edges = row['original']['edges']
    n = row['order']
    s = group[0]
    order = s['order']
    out = set()
    for perm in permutations(range(n)):
        labels = dict(zip(names,perm,strict=True))
        x = [labels[v] for v in order]
        if x!=sorted(x):
            continue
        fixed = set(order)
        word = [v in fixed for v in sorted(labels,key=labels.__getitem__)]
        if sum(word[i-1]!=word[i] for i in range(n))<2*row['model']['m']:
            continue
        if [abs(labels[u]-labels[v]) for u,v in bank['fixed_edges']]!=s['weights']:
            continue
        if lane=='C' and [i-x[0] for i in x]!=s['relative']:
            continue
        if sorted(abs(labels[u]-labels[v]) for u,v in edges)==list(range(1,n)):
            out.add(perm)
    return out


def math_controls():
    trials,oracle_maps,anchors = 0,0,set()
    for row in [strict(),strict(True),*(fixture(r) for r in fixtures())]:
        names = row['original']['vertices']
        for lane in ('C','G'):
            for bank,group in families(row,lane):
                g = Geometry(row,bank,group,lane,Count(),{})
                positives = [x for kind,x in g.events() if kind=='positive']
                actual = {tuple(c['labels'][v] for v in names) for c in positives}
                require(actual==literal_oracle(row,bank,group,lane) and len(actual)==len(positives),
                        'Literal tiny C/G oracle or anchor partition failed')
                for w in positives:
                    anchors.add(tuple(int(v in w['fixed']) for v in w['maximum_edge']))
                trials += 1
                oracle_maps += len(actual)
    require(anchors=={(0,0),(0,1),(1,0),(1,1)},'All anchor classes must be exercised')
    row = strict()
    expected=(0,3,1,2)
    bank,group=next(families(row,'G'))
    good=[x for k,x in Geometry(row,bank,group,'G',Count(),{}).events() if k=='positive']
    require(expected in [tuple(p['labels'][v] for v in row['original']['vertices']) for p in good],
            'Strict independently constructed G control missing')

    impossible = fixture(path('unit-prescription',5,[(1,2),(3,4)]))
    small = next(b for b in impossible['banks'] if len(b['schedules'][0]['order'])==2)
    compact = small['schedules'][0]
    require(compact['weights']==[1] and compact['span']<=2*len(compact['order'])-2,
            'D293 smaller-bank compact control changed')
    require(Geometry(impossible,small,[compact],'G',Count(),{}).screen() is not None,
            'Impossible prescribed interval/support condition passed')

    for path_fixed in fixtures()[:3]:
        path_fixed = fixture(path_fixed)
        bank,group = next(families(path_fixed,'G'))
        g = Geometry(path_fixed,bank,group,'G',Count(),{})
        literal = {x for x in combinations(range(g.n),g.k)
                   if all(abs(x[g.order_index[u]]-x[g.order_index[v]])==w for (u,v),w in
                          zip(bank['fixed_edges'],group[0]['weights'],strict=True))
                   and occupied(gaps(g.n,x))>=g.m}
        got = {x for kind,x in g.released() if kind=='geometry' and occupied(gaps(g.n,x))>=g.m}
        require(literal==got,'Translation and support oracle disagrees')
        if literal:
            require(max(occupied(gaps(g.n,x)) for x in literal)>=g.m,'Integer support optimum control')

    even = (2,6)
    first,second = (1,3,7),(1,5,7)
    compress = lambda s: tuple(sorted((*even,*s)).index(i) for i in even)
    require(compress(first)==compress(second)==(1,3),'Equal-gap raw deletion equivalence')
    words = 0
    for n in range(2,8):
        for word in product((0,1),repeat=n):
            if len(set(word))<2:
                continue
            k = word.count(0)
            coords = tuple(i for i,b in enumerate(word) if b==0)
            minimum = min(word[0]+sum(a==b for a,b in zip(word,word[1:]))+1-word[-1],
                          1-word[0]+sum(a==b for a,b in zip(word,word[1:]))+word[-1])
            require(minimum==n-2*occupied(gaps(n,coords)) and k==len(coords),'Gap-word converse')
            words += 1

    # D410 exact separate-Hall example, represented in original-sized coordinates.
    from d409_controls import mapped
    hall=fixture(mapped('hall',['a','U','b','V','w','x','y'],
        [('a','U'),('b','V'),('U','V'),('U','w'),('b','x'),('a','y')],[('a','U'),('b','V')]))
    from d411_gap import Allocation
    a=Allocation(hall,['a','x','y','b'],(1,2,3,5),Count(),{})
    require(not any(kind=='positive' for kind,_ in a.events()),'Hall counterexample changed')
    return dict(menu_oracles=trials,positive_fixture_occurrences=oracle_maps,phase_words=words,
                anchor_classes=sorted(anchors),raw_equal_gap=True,strict_G=True,hall_adverse=True)


def native(folder):
    rows = [strict()|dict(role='strict-G'),strict(True)|dict(role='canonical-positive')]
    frozen = folder/'fixture.json'
    frozen.write_bytes(wire(dict(purpose='D411 disposable fixture',roles=rows)))
    reports = {}
    for test in ('pair','partial-pair','cap','read-guard','force'):
        out = folder/test
        result = launch(frozen,out,test,fixture_guards={'read':1} if test=='read-guard' else None)
        require(result['within_allocation'],'Native fixture violated its envelope')
        receipts = {(r['role'],r['lane']):r for p in out.glob('*/RECEIPT.json')
                    for r in [json.loads(p.read_bytes())]}
        if test=='pair':
            a,b = sorted(out.glob('*-G/RECEIPT.json'))
            r1,r2 = (json.loads(p.read_bytes()) for p in (a,b))
            require(r1['status']=='FIRST_POSITIVE' and r1['parent_status']=='COMPLETE'
                    and r2['status']=='MATCHED_REUSED_C_POSITIVE','Matched native C/G positive or reuse failed')
        elif test=='partial-pair':
            rec = receipts['canonical-positive','G']
            require(rec['parent_status']=='INCOMPLETE' and rec['status']=='FIRST_POSITIVE'
                    and rec['disposition_counts']['unresolved-C-geometry']==1,
                    'Partial C geometry was replayed or removed as a proved negative')
        elif test=='cap':
            require(receipts and any(r['reason']=='precharge-states' and r['counts']['states']==0
                                     for r in receipts.values()),'State precharge failed')
        elif test=='read-guard':
            require(result['reason']=='shared-I/O-guard' and len(receipts)==len(rows)
                    and all(r['status']=='INCOMPLETE' for r in receipts.values()),'I/O drain failed')
        else:
            require(all(r['killed'] for r in result['roles'].values()),'Forced drain failed')
        rejected(lambda:launch(frozen,out,test))
        reports[test] = result
    per_job_out = folder/'per-job-io'
    per_job = launch(frozen,per_job_out,'read-guard',fixture_guards={'job_read':1})
    require(per_job['within_allocation'] and per_job['reason'] is None
            and len(per_job['roles'])==len(rows)
            and all(r['reason']=='per-role native guard' for r in per_job['roles'].values()),
            'Per-job native I/O guard did not drain')
    reports['per_job_io'] = per_job
    model_bad = deepcopy(rows[0])
    model_bad['original']['edges'][0][1] = 'absent'
    rejected(lambda:run(model_bad,'C',folder,reports['pair']['freeze'],'pair'))
    model_bad = deepcopy(rows[0])
    model_bad['model']['even'][0] = 'absent'
    rejected(lambda:run(model_bad,'C',folder,reports['pair']['freeze'],'pair'))
    model_bad = fixture(fixtures()[1])
    model_bad['model']['temporary'][next(iter(model_bad['model']['temporary']))] = 'absent'
    rejected(lambda:run(model_bad,'C',folder,reports['pair']['freeze'],'pair'))
    rejected(lambda:graceful(rows[0]['original'],dict(q0=0,q1=0,q2=2,q3=3),rows[0]['id']))
    rejected(lambda:graceful(rows[0]['original'],dict(q0=0,q1=1,q2=2,q3=3),rows[0]['id']))
    rejected(lambda:run(rows[0],'G',folder/'pair/00-G',reports['pair']['freeze'],'pair','a'*64))
    code = ("import sys; assert sys.stdin.buffer.readline()==b'contained\\n'; "
            "a=bytearray(4*1024**3)")
    with Job(memory=GIB,processes=1,user_cpu_ms=40_000) as parent:
        lease=Lease(parent,folder/'memory',[sys.executable,'-I','-B','-c',code],
                    INDIVIDUAL|dict(memory=64*2**20,user_cpu_ms=30_000))
        reports['memory']=lease.seal(0)
    require(reports['memory']['exit_code']==1 and 'MemoryError' in
            (folder/'memory/stderr.txt').read_text(),'Hard commit rejection failed')
    return reports


if __name__=='__main__':
    folder=Path(sys.argv[1]).resolve()
    folder.mkdir(exist_ok=False)
    started,cpu=time.monotonic(),time.process_time()
    result=dict(math=math_controls(),native=native(folder))
    result.update(controller_wall=time.monotonic()-started,controller_cpu=time.process_time()-cpu)
    (folder/'CONTROLS.json').write_bytes(wire(result))
