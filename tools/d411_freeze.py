"""Freeze original-sized fixed-bank schedules without querying solved targets."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT, digest, graph_id, require, wire
from d406_slots import sweep
from d409_aux import model
from d410_freeze import d384

PRIOR = ROOT/'runs/d410-bank-4c72/FROZEN.json'
PRIOR_SHA = '6a09f1ea5af7cb02f609c0255761c7b6d77d71512df232beeacd578acb948312'
ROLES = ('F00','F02','F04','F12','F15','F18','CPS462','CPS880','CPS2507')
PURPOSE = 'D411 frozen named originals, matchings and independent coordinate schedules'


def adjacency(names,edges):
    adj = {v:set() for v in names}
    for u,v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def paths_from(adj,root):
    stack = [(root,None,(root,))]
    while stack:
        u,parent,path = stack.pop()
        yield path
        stack.extend((v,u,path+(v,)) for v in sorted(adj[u]-{parent},reverse=True))


def witness(adj,radius):
    def covers(path):
        covered = set(path)
        for _ in range(radius):
            covered.update(v for u in sorted(covered) for v in adj[u])
        return len(covered)==len(adj)
    return min((path for root in sorted(adj) for path in paths_from(adj,root) if covers(path)),
               key=lambda p:(-len(p),p),default=None)


def overlay(adj):
    remaining = set(adj)
    paths = []
    while remaining:
        vertices = {p[-1] for p in paths_from(adj,min(remaining))}
        remaining -= vertices
        paths.append(witness({u:adj[u] for u in vertices},2))
    require(all(paths),'A fixed-bank component is not a lobster')
    joins = [(u[-1],v[0]) for u,v in zip(paths,paths[1:])]
    out = {u:set(nb) for u,nb in adj.items()}
    for u,v in joins:
        out[u].add(v)
        out[v].add(u)
    return out,tuple(v for path in paths for v in path),joins


def sweep_names(adj,path):
    names = sorted(adj)
    index = {v:i for i,v in enumerate(names)}
    contree = dict(pairs=names,connectors=[[index[u],index[v],u,v]
                    for u in names for v in sorted(adj[u]) if u<v])
    numbers,_ = sweep(contree,[index[v] for v in path])
    return {v:numbers[index[v]] for v in names}


def compact(adj,path):
    if len(adj)<=2:
        return {v:i for i,v in enumerate(path)}
    core = {u for u in adj if len(adj[u])>1}
    c = sweep_names({v:adj[v]&core for v in core},[v for v in path if v in core])
    weight = len(c)
    labels = dict(c)
    for u in sorted(c,key=c.__getitem__):
        for v in sorted(adj[u]-core):
            labels[v] = c[u]+weight
            weight += 1
    require(weight==len(adj),'D293 pendant supply failed')
    return labels


def schedules(q,n,phase):
    names = [v for i,pair in enumerate(q['pairs']) for v in pair
             if v not in q['temporary'].values() and int(v!=q['even'][i])==phase]
    edges = [sorted((u,v)) for _,_,p,u,v in q['connectors'] if phase==p]
    adj = adjacency(names,edges)
    joined,path,joins = overlay(adj)
    independent = [('D293',d,compact(joined,d)) for d in (path,path[::-1])]
    cat = witness(joined,1)
    if cat:
        independent += [('D290 doubled',d,{v:2*x for v,x in sweep_names(joined,d).items()})
                        for d in (cat,cat[::-1])]
    else:
        names = sorted(adj)
        index = {v:i for i,v in enumerate(names)}
        corepath = [v for v in path if len(joined[v])>1]
        for d in (corepath,corepath[::-1]):
            ranks = d384({index[v]:{index[u] for u in joined[v]} for v in names},[index[v] for v in d])
            independent.append(('D384 doubled',d,{v:2*ranks[i] for i,v in enumerate(names)}))
    seen = {}
    attempts = []
    for method,d,labels in independent:
        names = sorted(labels,key=labels.__getitem__)
        coords = [labels[v] for v in names]
        weights = [abs(labels[u]-labels[v]) for u,v in edges]
        require(coords[0]==0 and len(set(coords))==len(adj),'Incorrect independent seed inventory')
        if method=='D293':
            full = sorted(abs(labels[u]-labels[v]) for u in joined for v in joined[u] if u<v)
            require(full==list(range(1,len(adj))) and coords[-1]<=2*len(adj)-2,'D293 spectrum failed')
        key = tuple(zip(names,coords))
        duplicate = seen.get(key)
        if duplicate is None:
            seen[key] = len(attempts)
        attempts.append(dict(index=len(attempts),duplicate_of=duplicate,method=method,path=list(d),
                             order=names,relative=coords,weights=weights,
                             weight_status='REPEATED' if len(set(weights))!=len(weights) else
                             ('OUT_OF_RANGE' if any(w>=n for w in weights) else 'ELIGIBLE'),
                             span=coords[-1],canonical_translations=max(0,n-coords[-1])))
    return dict(phase=phase,fixed_edges=edges,joins=[list(e) for e in joins],schedules=attempts)


def build():
    raw = PRIOR.read_bytes()
    require(sha256(raw).hexdigest()==PRIOR_SHA,'D410 roster identity changed')
    prior = {r['role']:r for r in json.loads(raw)['roles']}
    roles,seen = [],set()
    for key in ROLES:
        old = prior[key]
        q = model(old['original'],old['matching'])
        require(q==old['model'] and old['id']==graph_id(old['original'])
                and old['matching_sha']==digest(old['matching']),'D410 topology or matching changed')
        n = len(old['original']['vertices'])
        require(old['id'] not in seen and n<=40 and 2*len(q['pairs'])<=80,'Issued roster limit')
        seen.add(old['id'])
        roles.append({k:old[k] for k in ('role','id','order','original','matching','matching_sha',
                                      'private','ancestry','auxiliary_order')}|
                     dict(model=q,banks=[schedules(q,n,p) for p in (0,1)]))
    ctl = prior['F14']
    return dict(purpose=PURPOSE,predecessor=PRIOR_SHA,roles=roles,control_F14={
        k:ctl[k] for k in ('role','id','order','original','matching','matching_sha','model')})


def public(freeze):
    projection = []
    for row in freeze['roles']:
        item = {k:row[k] for k in ('role','id','order','matching_sha','private','ancestry','auxiliary_order')}
        item['banks_sha256'] = digest(row['banks'])
        if row['private']:
            item['banks'] = [{k:b[k] for k in ('phase',)}|dict(schedules=[
                {k:s[k] for k in ('index','duplicate_of','method','weight_status','span','canonical_translations')}
                for s in b['schedules']]) for b in row['banks']]
        else:
            item.update({k:row[k] for k in ('original','matching','banks')})
        projection.append(item)
    return dict(purpose=PURPOSE,predecessor=PRIOR_SHA,local_freeze_sha256=sha256(wire(freeze)).hexdigest(),
                roles=projection,control_F14=freeze['control_F14'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('local',type=Path)
    parser.add_argument('public',type=Path)
    opts = parser.parse_args()
    require(opts.local.resolve().is_relative_to(ROOT/'runs'),'Raw freeze must remain ignored')
    row = build()
    for path,data in ((opts.local,row),(opts.public,public(row))):
        with path.open('xb') as out:
            out.write(wire(data))


if __name__=='__main__':
    main()
