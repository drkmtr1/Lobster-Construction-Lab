"""Literal disposable joint selection oracles and pre-release native controls."""
from collections import Counter
from itertools import combinations, permutations
import json
from math import comb, factorial
import os
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))

from d403_signed import ROOT, graceful, graph_id, require, wire
from d404_core import data, graph
from d405_batch import reverse_operation, transports
from d406_slots import contree, eligible_paths
from d408_run import launch
from d408_select import Frame, certificate, compile_mode, geometry_stream, historical_filter, initial_support, slot_matching
from d408_worker import verified
from v5_native import execute


def specimen(name, ops):
    vs = [f'q{i}' for i in range(6)]
    q = t = graph(vs,zip(vs,vs[1:]))
    for op in ops:
        t = reverse_operation(t,op)
    model = contree(q)
    modes = list(transports(q,t,ops))
    n,k = len(t['vertices']),len(ops)
    return dict(id=name,source=q,source_id=graph_id(q),target=t,target_id=graph_id(t),model=model,
                modes=modes,ops=ops,paths=eligible_paths(model),k=k,sweeps_complete=False,
                historical_G=[],geometry_cells=len(modes)*comb(n,k)*factorial(k))


def cases():
    leaf = dict(removed='z',kind='pendant',neighbors=['q1'])
    middle = dict(removed='z',kind='internal',neighbors=['q1','q2'])
    terminal = dict(removed='z',kind='terminal',neighbors=['q1','q0'])
    surplus = dict(removed='y',kind='pendant',neighbors=['z'])
    return [specimen('fixed-pendant',[leaf]),specimen('fixed-exterior',[middle]),
            specimen('fixed-restored-middle',[middle,surplus]),specimen('fixed-rename',[terminal,surplus])]


def interval_oracle():
    checks = 0
    for width in range(7):
        for old in ((2,4),(2,6,8),(2,4,6,8),(2,6,10)):
            for final in combinations(range(2,14),len(old)):
                perms = [w for w in permutations(final)
                         if all(a <= b <= a+width for a,b in zip(old,w,strict=True))]
                support = initial_support(old,final,width)
                require((support is not None) == bool(perms),'Bad numerical interval support')
                if perms:
                    for i, v in enumerate(old):
                        require(support[v//2] == sum(1 << w for w in {row[i] for row in perms}),
                                'Bad exact extendible connector slot')
                    if width <= 2:
                        require(perms == [final], 'Small width ambiguity')
                    if width == 3:
                        for row in perms:
                            exchange = [i for i in range(len(row)) if row[i]!=final[i]]
                            for a,b in zip(exchange[::2],exchange[1::2],strict=True):
                                require(b==a+1 and row[a]-old[a]==3 and row[b]==old[b],
                                        'Unexpected three-shift inversion')
                checks += 1
    return checks


def literal(role, mode, geometry, ranks, lane):
    b = len(role['source']['edges'])
    even = set(role['model']['even'])
    f = {v:(2*i if v in even else b-2*i)
         for i,pair in zip(ranks,role['model']['pairs'],strict=True) for v in pair}
    old = sorted(abs(f[u]-f[v]) for u,v in role['source']['edges'])
    _,_,cuts,_,assigned = geometry
    g = {v:f[u]+sum(c<=f[u] for c in cuts) for u,v in mode['image'].items()}
    g.update(zip(mode['inserted'],assigned,strict=True))
    new = sorted(abs(g[u]-g[v]) for u,v in role['target']['edges'])
    return new == list(range(1,len(g))) and (old == list(range(1,b+1))) == (lane=='G')


def fixture_check(roles):
    counts,reasons = Counter(),Counter()
    charge = lambda **kw: counts.update(kw)
    note = lambda reason,*_: reasons.update([reason])
    samples = {}
    for role in roles:
        for geo in geometry_stream(role,charge):
            mode = role['modes'][geo[1]]
            physical = compile_mode(role,mode)
            for lane in 'GD':
                oracle = {rs for rs in permutations(range(3)) if literal(role,mode,geo,rs,lane)}
                exact = {rs for rs in Frame(physical,geo,lane,charge,lambda _:None,note).solve() if rs is not None}
                require(exact == oracle,'Joint selector diverges from literal tiny spectrum')
                counts['fixed_comparisons'] += 1
                if exact:
                    counts['positive-'+lane] += len(exact)
                    samples.setdefault((role['id'],lane),(geo,min(exact)))
    require(counts['positive-G'] and counts['positive-D'],'Both lane positives must be exercised')
    middle = roles[1]
    by_name = dict(zip((f'q{i}' for i in range(6)),(0,5,3,2,4,1),strict=True))
    ranks = tuple(by_name[v]//2 for v in middle['model']['even'])
    check = certificate(middle,(0,0,(0,),(0,),(0,)),ranks,'D',charge)
    require(check['source_labels']==by_name and check['missing']==[4] and check['repeats']=={2:2}
            and [check['target_labels'][v] for v in ('q0','q1','z','q2','q3','q4','q5')] == [1,6,0,4,3,5,2]
            and data(middle['source'])[5]['mu']==0 and data(middle['target'])[5]['mu']==1,
            'Exact exterior control changed')
    gr = roles[0]
    geo,ranks = samples[(gr['id'],'G')]
    known = historical_filter(gr|{'historical_G':[ranks]},charge)
    require(known(ranks)=='D407-identical-source' and ranks not in
            {rs for rs in Frame(compile_mode(gr,gr['modes'][geo[1]]),geo,'G',charge,known,note).solve()},
            'Retained historical exclusion failed')
    require(not slot_matching({0:1,1:1,2:6}) and slot_matching({0:3,1:3,2:4}),'Rank Hall soundness')
    require(reasons['interval-transport'] or reasons['old-connector-collision'],'Missing joint adverse control')
    fixed = certificate(gr,geo,ranks,'G',charge)
    reflected = {v:len(gr['target']['edges'])-x for v,x in fixed['target_labels'].items()}
    graceful(gr['target'],reflected,gr['target_id'])
    try:
        compile_mode(gr,gr['modes'][0]|{'old':gr['modes'][0]['old'][:-1]})
    except ValueError:
        counts['malformed_owner_rejected'] += 1
    else:
        raise AssertionError('Altered owner mode admitted')
    return dict(counters=dict(counts),reasons=dict(reasons))


def c00_fixed():
    previous = ROOT/'runs/d407-rigidity-9d30'
    doc = ROOT/'evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY'
    custody = json.loads((doc/'CUSTODY_I.json').read_bytes())['local_files']

    def check(name):
        path = previous/name
        identity = custody[path.relative_to(ROOT).as_posix()]
        require(path.stat().st_size==identity['bytes'],'Fixed retained file length drift')
        return verified(path,identity['sha256'])

    role = check('FROZEN.json')['roles'][13]
    witness = check('I/13-A/RECEIPT.json')['witness']
    require(role['id']=='L13' and role['corpus']=='D401','Wrong public fixed role')
    f = witness['source_labels']
    ranks = tuple(f[v]//2 for v in role['model']['even'])
    geo = (witness['index'],witness['mode'],witness['cuts'],witness['holes'],witness['assignment'])
    fixed = certificate(role,geo,ranks,'G',lambda **_:None)
    require(fixed['source_labels']==f and fixed['target_labels']==witness['target_labels'],
            'Fixed retained C00 reconstruction drift')
    return dict(role='L13-A',source=role['source_id'],target=role['target_id'],scope='one retained witness')


def native_controls(out,roles):
    fixture = out/'FIXED.json'
    parallel = out/'PARALLEL.json'
    fixture.write_bytes(wire(dict(purpose='D408 disposable controls',roles=roles[:1])))
    parallel.write_bytes(wire(dict(purpose='D408 disposable controls',
                                  roles=[roles[i%len(roles)]|{'id':f'fixed-{i:02d}'} for i in range(11)])))
    bounds = dict(wall_ms=30_000,cpu_ms=60_000,memory_bytes=2**30,
                  read_stop_bytes=128*2**20,write_stop_bytes=32*2**20,log_stop_bytes=2*2**20)
    native = {}
    for name,path in [('qualification',parallel),('cap',fixture),('force',fixture)]:
        result = launch(path,out/name,name,controlled=bounds)
        require(result['within_packet'] and result['measured']['active_processes']==0,
                'Native control did not drain')
        if name=='force':
            require(result['stop']=='disposable hard drain' and list((out/name).glob('*/force_ready')),
                    'Actual interruption did not retain its checkpoint')
        else:
            require(result['exit_code']==0 and not result['stop'],'Disposable native process did not seal')
            sealed = [json.loads(p.read_bytes()) for p in (out/name).glob('*/RECEIPT.json')]
            require(len(sealed)==result['mathematical_lanes'],'Missing isolated native disposition')
            if name=='cap':
                require(all(r['status']=='INCOMPLETE' and r['reason']=='precharge-states'
                            and not r['charged'].get('states') and r['frontier'] for r in sealed),
                        'Zero-state precharge did not retain a sealed frontier')
        native[name]=result
    code = "import sys; assert sys.stdin.buffer.readline()==b'contained\\n';\ntry: bytearray(96*2**20)\nexcept MemoryError: sys.exit(0)\nsys.exit(7)"
    memory = execute([sys.executable,'-I','-B','-c',code],bounds|{'memory_bytes':64*2**20,'processes':2},
                     out/'mem.out',out/'mem.err',cwd=out,env=os.environ.copy())
    require(memory['exit_code']==0 and memory['measured']['active_processes']==0,
            'Disposable allocation did not meet its hard Job commitment limit')
    native['hard_commit']=memory
    try:
        verified(fixture,'0'*64)
    except ValueError:
        native['altered_identity_rejected']=True
    else:
        raise AssertionError('Wrong frozen identity accepted')
    try:
        launch(fixture,out/'cap','cap',controlled=bounds)
    except ValueError:
        native['existing_output_rejected']=True
    else:
        raise AssertionError('Existing output accepted')
    return native


def main():
    out = Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT/'runs') and not out.exists(),'Fresh independent disposable group required')
    out.mkdir()
    roles = cases()
    checks = dict(interval_oracle=interval_oracle(),literal_oracle=fixture_check(roles),
                  retained_fixed=c00_fixed(),native=native_controls(out,roles))
    (out/'CONTROLS.json').write_bytes(wire(checks))
    print(json.dumps(checks))


if __name__ == '__main__':
    main()
