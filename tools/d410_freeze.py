"""Freeze D410 named roles and rank orders without reading target labelings."""
import argparse
import json
from math import comb, factorial
from pathlib import Path
import sqlite3

from d403_signed import ROOT, digest, graph_id, named, require, wire
from d409_aux import model, saturating
from d406_slots import eligible_paths, sweep
from d397_freeze import longest_core_spine

OLD = ROOT / 'runs/d409-aux-5e3a/FROZEN.json'
CPS = (ROOT / 'runs/retained-evidence/a7-cps' /
       '7b3121493f04dd2fe048c567c207d61aa65d48f046af0cde2d2cab24ffd44fda/index.sqlite')
D409 = ('F00', 'F02', 'F04', 'F12', 'F14', 'F15', 'F18')
STEPS = (462, 880, 2507)
PURPOSE = 'D410 authorized original, matching and topology-only bank seed freeze'


def d384(adj, path):
    """Independent sparse-defect ranks, exactly the D384 descending pivot recipe."""
    ranks = {path[0]: 0}
    on_path = set(path)
    branches, directs = {}, {}
    for u in path:
        branches[u] = [(v, sorted(adj[v]-{u})) for v in sorted(adj[u]-on_path)
                       if len(adj[v]) > 1]
        directs[u] = [v for v in sorted(adj[u]-on_path) if len(adj[v]) == 1]
    sizes = [1+len(directs[u])+sum(1+len(leaves) for _,leaves in branches[u]) for u in path]
    sign, rest = 1, len(adj)
    for pos,u in enumerate(path):
        start = ranks[u]
        rest -= sizes[pos]
        pendant = 0
        quotas = sum(len(x) for _,x in branches[u])
        p = rest-1 if rest else 0
        shift = int(bool(rest))
        for j,(v,leaves) in enumerate(branches[u]):
            ranks[v] = start+sign*(quotas+p+shift+len(branches[u])-j)
            for w in leaves:
                pendant += 1
                ranks[w] = start+sign*pendant
        first_direct = quotas+len(branches[u])+rest+1
        for j,v in enumerate(directs[u], first_direct):
            ranks[v] = start+sign*j
        if rest:
            ranks[path[pos+1]] = start+sign*(quotas+1 if branches[u] else rest)
            if not branches[u]:
                sign = -sign
    require(set(ranks)==set(adj) and sorted(ranks.values())==list(range(len(adj))),
            'D384 did not supply the complete rank inventory')
    return [ranks[i] for i in range(len(adj))]


def seed_orders(q):
    m,h = q['m'],q['h']
    r = m+h
    adj = {g:set() for g in range(r)}
    for g,j,p,u,v in q['connectors']:
        adj[g].add(j)
        adj[j].add(g)
    base = dict(pairs=q['pairs'][:m],
                connectors=[[g,j,u,v] for g,j,p,u,v in q['connectors'] if g<m and j<m])
    path = longest_core_spine(adj)
    candidates = [dict(method='D384', path=d, ranks=d384(adj,d))
                  for d in (path,path[::-1])]
    routes = eligible_paths(base)
    require(routes,'Genuine backbone must be a caterpillar')
    backbone = routes[0]
    by_host = {}
    for g in range(m,r):
        j, = adj[g]
        require(j<m,'Auxiliary group must attach directly to the genuine backbone')
        _, owner, leaf = next((p,v,u) if a==g else (p,u,v)
                              for a,b,p,u,v in q['connectors']
                              if g in (a,b))
        by_host[g] = (j,owner,leaf)
    aux = sorted(by_host, key=lambda g:by_host[g][1:])
    for d in (backbone,backbone[::-1]):
        ranks,_ = sweep(base,d)
        order = sorted(ranks, key=ranks.get)
        append = order+aux
        insert = [g for j in order for g in [j,*[i for i in aux if by_host[i][0]==j]]]
        for method,slots in [('D290_append',append),('D290_host_insert',insert)]:
            candidates.append(dict(method=method,path=d,ranks=[slots.index(g) for g in range(r)]))
    seen = {}
    for rec in candidates:
        ranks = tuple(rec['ranks'])
        rec['duplicate_of'] = seen.get(ranks)
        if ranks not in seen:
            seen[ranks] = len(seen)
            rec['seed'] = seen[ranks]
    return candidates


def cps_rows():
    require(CPS.stat().st_size==74_543_104,'Previously verified CPS file size changed')
    with sqlite3.connect(CPS.as_uri()+'?mode=ro&immutable=1',uri=True) as db:
        db.execute('PRAGMA query_only=ON')
        for step in STEPS:
            hit = db.execute('''
                SELECT s.occurrence, o.job, o.line, s.verdict, g.id, g.vertices, g.named_graph
                FROM steps s JOIN occurrences o ON o.id=s.occurrence
                JOIN labelings l ON l.id=s.target JOIN graphs g ON g.id=l.graph_id
                WHERE s.id=?
            ''',(step,)).fetchall()
            require(len(hit)==1,'Missing or ambiguous CPS target identity')
            occurrence,job,line,verdict,gid,n,graph = hit[0]
            original = json.loads(graph)
            require(len(original['vertices'])==n,'CPS target vertex count')
            yield dict(role=f'CPS{step}', original=original, corpus='CPS',
                       id=graph_id(original), matching=saturating(original,True),
                       ancestry=dict(occurrence=occurrence,job=job,line=line,verdict=verdict,
                                     cps_graph_id=gid,step=step))


def build():
    from hashlib import sha256
    raw = OLD.read_bytes()
    require(len(raw)==57834 and sha256(raw).hexdigest()==
            '431e9123de28258394ce9b176ad204c90904af549c46a3830cf510cc197faa4c','D409 freeze changed')
    old = {role['role']:role for role in json.loads(raw)['roles']}
    rows, seen = [], set()
    for record in [*[old[k] for k in D409],*cps_rows()]:
        graph = record['original']
        q = model(graph,record['matching'])
        require(graph_id(graph)==record['id'] and ('model' not in record or record['model']==q),
                'Named original or physical matching model changed')
        role = record['role']
        n = len(graph['vertices'])
        r = len(q['pairs'])
        matching = [sorted(p) for p in q['pairs'][:q['m']]]
        equivalence = (record['id'],digest(matching))
        require(equivalence not in seen,'Duplicate original-matching role')
        seen.add(equivalence)
        eligibility = 'ORDER_GATE' if 2*r>40 else (
            'NONIDENTITY_NOT_APPLICABLE' if q['h']==0 else 'ACTIVE')
        options = seed_orders(q) if eligibility=='ACTIVE' else []
        unique = [s for s in options if s['duplicate_of'] is None]
        sizes = []
        for seed in unique:
            for direction in (0,1):
                free_temp = sum((q['even'][g]==q['pairs'][g][0]) != bool(direction)
                                for g in range(q['m'],r))
                sizes.append(dict(seed=seed['seed'],fixed_phase=direction,
                                  S=1+comb(r+1,3),F=factorial(r)//factorial(free_temp),
                                  slot_sets=comb(r,free_temp),free_temporary=free_temp))
        rows.append(dict(role=role,original=graph,matching=matching,model=q,
                         private=record['corpus']=='CPS',id=record['id'],
                         matching_sha=digest(matching),order=n,auxiliary_order=2*r,
                         eligibility=eligibility,seed_attempts=options,context_sizes=sizes,
                         ancestry=record.get('ancestry',dict(D409_role=role,origin=record.get('origin')))))
    require(len(rows)==10 and sum(row['eligibility']=='ACTIVE' for row in rows)<=10,'Frozen role envelope')
    return dict(purpose=PURPOSE,roles=rows)


def project(frozen):
    from hashlib import sha256
    rows = []
    for row in frozen['roles']:
        keys = ('role','private','id','matching_sha','order','auxiliary_order',
                'eligibility','context_sizes','ancestry')
        info = {key:row[key] for key in keys}
        info['m'],info['h'] = row['model']['m'],row['model']['h']
        info['seed_sha'] = digest(row['seed_attempts'])
        if not row['private']:
            info.update({key:row[key] for key in ('original','matching','seed_attempts')})
        rows.append(info)
    return dict(purpose=frozen['purpose'],roles=rows,local_freeze_sha256=sha256(wire(frozen)).hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('local',type=Path)
    parser.add_argument('public',type=Path)
    args = parser.parse_args()
    require(args.local.resolve().is_relative_to(ROOT/'runs'),'Local freeze must be in ignored custody')
    frozen = build()
    with args.local.open('xb') as out:
        out.write(wire(frozen))
    with args.public.open('xb') as out:
        out.write(wire(project(frozen)))


if __name__=='__main__':
    main()
