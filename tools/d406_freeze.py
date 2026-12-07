"""D406 topology-only registration, with explicit local CPS custody."""
from collections import Counter
from functools import lru_cache
from math import comb, factorial, prod
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT, digest, graceful, graph_id, require, wire
from d403_run import Controller, sha
from d404_core import adjacency, data, descend, graph
from d405_batch import transports, legal_orders
from d406_slots import contree, eligible_paths, sweep

E = ROOT/'evidence/validation'
D405 = E/'D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION'
D401 = E/'D401_A7_EXPLORATORY_RECONNAISSANCE'/'FROZEN_ROSTER.json'
FROZEN = ROOT/'runs/d405-retained-7b11/FROZEN.json'
FROZEN_SHA = 'f27463fc00dde032e5ec9f77e5cc296c7c391c4f3a11a7323dae7d6855837fea'
PATH_BUDGET = 2_000_000


def load(p):
    return json.loads(p.read_bytes())


def tree_shape(g):
    adj = adjacency(g)
    @lru_cache(None)
    def rooted(v,prev):
        return '('+''.join(sorted(rooted(w,v) for w in adj[v] if w!=prev))+')'
    return min(rooted(v,None) for v in adj)


def inverse_log(kind,v,neighbors):
    return dict(kind=kind,removed=v,neighbors=neighbors,
                merge=[] if kind=='pendant' else neighbors if kind=='internal' else neighbors[:1])


def forward_options(g):
    adj,core,quotas,_,runs,x = data(g)
    if x['sigma']:
        for u,leaves in sorted(quotas.items()):
            if len(leaves)>=2:
                for v in leaves:
                    yield inverse_log('pendant',v,[u])
        return
    for run in runs:
        if len(run)%2==0:
            continue
        for a in run[::2]:
            for h in sorted(adj[a]&core):
                if len(adj[h]&core)==1:
                    y, = quotas[h]
                    yield inverse_log('terminal',h,[a,y])
            if len(adj[a])==2:
                # A witnessing core path can include both neighbors of this degree-two anchor.
                yield inverse_log('internal',a,sorted(adj[a]))


def apply_forward(g,log):
    v=log['removed']
    rem=[e for e in g['edges'] if v not in e]
    if log['kind']!='pendant': rem.append(log['neighbors'])
    h=graph(set(g['vertices'])-{v},rem)
    graph_id(h)
    require(data(h)[5]['mu']==data(g)[5]['mu']-1,'Malformed deficiency step')
    return h


def structural_key(source,logs):
    # Reordering operations with identical physical incidences does not create a new batch.
    return digest([source,sorted((a['kind'],a['removed'],sorted(a['neighbors'])) for a in logs)])


def candidates(target,k,counter):
    def descend_all(q,path):
        if len(path)==k:
            yield q,list(reversed(path))
            return
        for log in forward_options(q):
            require(counter['paths']<PATH_BUDGET,'Topology preparation reached its issued cap')
            counter['paths']+=1
            yield from descend_all(apply_forward(q,log),path+[log])
    return descend_all(target,[])


def log_rows(target,reference,stats):
    q,logs = reference
    k = len(logs)
    require(data(q)[5]['mu']==0,'Starting source lacks perfect matching')
    first = structural_key(q,logs)
    alternatives = {}
    for base,rows in candidates(target,k,stats):
        have = structural_key(base,rows)
        if have!=first:
            alternatives.setdefault(have,(base,rows))
    chosen=[reference]
    shapes={tree_shape(q)}
    kinds={tuple(sorted(a['kind'] for a in logs))}
    while alternatives and len(chosen)<3:
        key = min(alternatives,key=lambda h:(tree_shape(alternatives[h][0]) in shapes,
                     tuple(sorted(a['kind'] for a in alternatives[h][1])) in kinds,
                     tuple((a['removed'],a['kind'],tuple(a['neighbors'])) for a in alternatives[h][1]),h))
        base,rows = alternatives.pop(key)
        shapes.add(tree_shape(base))
        kinds.add(tuple(sorted(a['kind'] for a in rows)))
        chosen.append((base,rows))
    stats['unselected_distinct_batches'] += len(alternatives)
    return [log_record(target,base,rows) for base,rows in chosen]


def log_record(target,source,ops):
    require(data(source)[5]['mu']==0 and data(target)[5]['mu']==len(ops), 'Fixed perfect-base delta')
    legal = list(legal_orders(source,target,ops))
    require(legal and legal[0][0]==tuple(range(len(ops))), 'Invalid physical reference order')
    model = contree(source)
    paths = eligible_paths(model)
    require(paths,'No contree path covers all nonleaves')
    modes = list(transports(source,target,ops))
    k,n=len(ops),len(target['vertices'])
    geometry = len(paths)*len(modes)*comb(n,k)*factorial(k)
    domains = [sweep(model,p)[1] for p in paths]
    families = [prod(factorial(len(s)) for s in set(d.values())) for d in domains]
    return dict(source=source,source_id=graph_id(source),shape_sha256=digest(tree_shape(source)),ops=ops,
                model=model,paths=paths,modes=modes,geometry=geometry,legal_orders=[list(p) for p,_ in legal],
                rows_per_geometry=max(sum(map(len,d.values())) for d in domains),families=families)


def retained_roles(stats):
    b=FROZEN.read_bytes()
    index=load(D405/'CUSTODY_I.json')['local_files'][FROZEN.relative_to(ROOT).as_posix()]
    require(len(b)==index['bytes']==126402 and hashlib.sha256(b).hexdigest()==index['sha256']==FROZEN_SHA,
            'D405 local freeze identity mismatch')
    scopes={c['id']:c for c in load(D405/'FROZEN_PUBLIC.json')['contexts']}
    outcomes={c['id']:c for c in load(D405/'RESULTS.json')['contexts']}
    for prev in json.loads(b)['contexts']:
        cid=prev['id']; s=scopes[cid]; r=outcomes[cid]
        if prev['start'] or data(prev['source'])[5]['mu']:
            stats['retained_excluded_nonbase']+=1
            continue
        require(s['source_id']==graph_id(prev['source']) and s['target_id']==graph_id(prev['target']), 'Retained names drift')
        require(prev['lineage']['kind']=='retained-perfect-base' and prev['lineage']['base_map_sha256']==digest(prev['labels']),
                'Invalid retained-independent base ancestry')
        graceful(prev['source'],prev['labels'],s['source_id'])
        require(r['status']=='complete' and r['evaluated_prefix']==r['bound'], 'Historical menu not sealed')
        t=prev['target']
        yield dict(id=cid,corpus=prev['corpus'],target=t,target_id=s['target_id'],facts=data(t)[5],
                   shape_sha256=digest(tree_shape(t)),logs=log_rows(t,(prev['source'],prev['logs']),stats),
                   history=dict(role=s['historical']['context'],counts=r['counts'],tape_sha256=r['tape_sha256'],
                                lineage=prev['lineage'],source_map=prev['labels'],
                                mode_keys=[mode_key(m) for m in prev['modes']]))


def mode_key(mode):
    return digest({k:mode[k] for k in ('image','inserted','old','new')})


def graph_roles(stats):
    for j in load(D401)['jobs']:
        if j['branch'] not in ('A','C') or j['order']>41 or 'graph' not in j:
            continue
        roles = [('base',j['graph'],j['ids'])]+[(f'variant-{i+1}',v['graph'],v['ids'])
                                                 for i,v in enumerate(j.get('variants',[]))]
        for loc,g,ids in roles:
            stats['d401_roles_read']+=1
            g=graph(g['names'],g['edges'])
            require(graph_id(g)==ids['named'],'D401 frozen original identity drift')
            x=data(g)[5]
            if x['mu'] not in (2,3):
                stats['excluded_deficiency']+=1
                continue
            yield dict(id=f'{j["id"]}/{loc}',corpus='D401',target=g,target_id=ids['named'],facts=x,
                       shape_sha256=digest(tree_shape(g)),history=None)


def freeze():
    stats = Counter()
    retained=list(retained_roles(stats))
    require(len(retained)==19,'Admitted retained coverage drift')
    shapes={c['shape_sha256'] for c in retained}
    named={c['target_id'] for c in retained}
    strata=set()
    pending=list(graph_roles(stats))
    fresh=[]
    while pending and len(fresh)<5:
        allowed=[c for c in pending if c['target_id'] not in named and c['shape_sha256'] not in shapes]
        if not allowed:
            break
        def key(c):
            x=c['facts']
            return x['caterpillar'],(x['sigma'],x['odd']) in strata,-x['n'],c['target_id'],c['id']
        take=min(allowed,key=key)
        pending.remove(take)
        x=take['facts']; t=take['target']; q=t; forward=[]
        for _ in range(x['mu']):
            q,log=descend(q,0)
            forward.append(log)
        take['logs']=log_rows(t,(q,list(reversed(forward))),stats)
        shapes.add(take['shape_sha256']); named.add(take['target_id']); strata.add((x['sigma'],x['odd']))
        fresh.append(take)
    stats['d401_not_selected']=len(pending)
    contexts=retained+fresh
    for c in contexts:
        require(c['facts']['n']<=41 and c['facts']['mu']<=3 and len(c['logs'])<=3,'Scientific roster exceeded issued shape')
        c['geometry']=sum(l['geometry'] for l in c['logs'])
        for log in c['logs']:
            log['inherited']=[dict(context=r['id'], map=r['history']['source_map'], modes=r['history']['mode_keys'])
                              for r in retained if r['target_id']==c['target_id'] and
                              r['logs'][0]['source_id']==log['source_id']]
    return dict(purpose='D406 retained and independent topology',contexts=contexts,topology=dict(stats),
                bindings=dict(d405_sha=FROZEN_SHA,d401_sha=sha(D401)))


def public(roster,identity):
    rows=[]
    for c in roster['contexts']:
        if c['corpus']=='CPS':
            row={k:c[k] for k in ('id','corpus','target_id','facts','shape_sha256','geometry')}
            row['geometry_logs']=[{k:l[k] for k in ('source_id','shape_sha256','geometry','rows_per_geometry')}|
                                  {'path_count':len(l['paths']),'mode_count':len(l['modes']),
                                   'log_sha256':digest(l)} for l in c['logs']]
            row['history']={k:v for k,v in c['history'].items() if k not in ('source_map','mode_keys')}
        else:
            row=c
        rows.append(row)
    return dict(contexts=rows,frozen_sha256=identity,topology=roster['topology'],bindings=roster['bindings'],
                maximal_geometry=sum(c['geometry'] for c in rows),logs=sum(len(c['logs']) for c in roster['contexts']))


def main():
    out=Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT/'runs') and not out.exists(),'Topology freeze output must be vacant local')
    controller=Controller(); a=controller.read(); t=time.monotonic()
    out.mkdir()
    r=freeze()
    payload=wire(r)
    (out/'FROZEN.json').write_bytes(payload)
    report=public(r,hashlib.sha256(payload).hexdigest())
    (out/'PUBLIC.json').write_bytes(wire(report))
    (out/'FREEZE_SUPPORT.json').write_bytes(wire(dict(before=a,after=controller.read(),wall=time.monotonic()-t)))
    print({k:report[k] for k in ('frozen_sha256','maximal_geometry','logs','topology')})


if __name__=='__main__':
    main()
