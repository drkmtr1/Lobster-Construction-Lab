"""Freeze D412 original identities and independently supplied genuine-base orders."""
import argparse
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT, digest, graph_id, named, require, wire
from d406_slots import sweep
from d409_aux import model
from d411_freeze import adjacency, witness
from d397_freeze import longest_core_spine

PRIOR=ROOT/'runs/d411-gaps-6d35/FROZEN.json'
PRIOR_SHA='6a0f86b2d5d9a1635a64eba674f39bb75dd947e1b0fbc9a3855a911473bb1831'
ROLES=('F00','F02','F04','F12','F15','F18','CPS462','CPS2507')
PURPOSE='D412 frozen named originals, matchings and genuine-base source orders'


def anchored(original):
    adj=adjacency(original['vertices'],original['edges'])
    path=witness(adj,2)
    require(len(path)>=2 and len(adj[path[0]])==1 and len(adj[path[-1]])==1,'Witness must end in leaves')
    leaf,root=path[:2]

    @cache
    def visit(v,p,above):
        children=sorted(adj[v]-{p})
        choices=[None] if above else children
        if not above and len(adj[v])<=1:
            choices=[None,*choices]
        if v==root:
            choices=[leaf]
        best=[]
        for pick in choices:
            parts=[visit(u,v,u==pick) for u in children]
            if any(x is None for x in parts):
                continue
            edge=[] if pick is None else [tuple(sorted((v,pick)))]
            best.append(tuple(sorted(edge+[e for x in parts for e in x])))
        return min(best,key=lambda x:(-len(x),x),default=None)
    edges=visit(root,None,False)
    require(edges is not None and tuple(sorted((leaf,root))) in edges,'Forced saturation failed')
    return [list(e) for e in edges],list(path)


def source(row):
    q=row['model']
    m,h=q['m'],q['h']
    gone=set(q['temporary'])
    hosts={v:u for a,b in row['original']['edges'] for v,u in ((a,b),(b,a)) if v in gone}
    base=named(dict(vertices=[v for v in row['original']['vertices'] if v not in gone],
                    edges=[e for e in row['original']['edges'] if not gone.intersection(e)]))
    require(len(base['vertices'])==2*m and len(hosts)==h and all(v not in gone for v in hosts.values()),
            'Unmatched actual leaf recovery failed')
    return base,hosts


def sparse(adj,path,reverse):
    """Literal named D384 with the only varying tie being branch order."""
    out={path[0]:0}
    on=set(path)
    remaining=len(adj)
    sign=1
    for k,u in enumerate(path):
        branches=[(v,sorted(adj[v]-{u})) for v in sorted(adj[u]-on,reverse=reverse) if len(adj[v])>1]
        direct=[v for v in sorted(adj[u]-on) if len(adj[v])==1]
        quota=sum(len(leaves) for _,leaves in branches)
        remaining-=1+len(branches)+quota+len(direct)
        low=0
        for i,(v,leaves) in enumerate(branches):
            out[v]=out[u]+sign*(quota+remaining+len(branches)-i)
            for w in leaves:
                low+=1
                out[w]=out[u]+sign*low
        start=quota+len(branches)+remaining+1
        for j,v in enumerate(direct,start):
            out[v]=out[u]+sign*j
        if remaining:
            out[path[k+1]]=out[u]+sign*(quota+1 if branches else remaining)
            if not branches:
                sign=-sign
    require(sorted(out.values())==list(range(len(adj))),'D384 source alphabet changed')
    return out


def explicit_release(base,q,strong):
    """Literal D407 P6 and its common-maximum matching extension, or arm table."""
    adj=adjacency(base['vertices'],base['edges'])
    m=q['m']
    actual={tuple(e) for e in q['pairs'][:m]}
    # Reverse the published renewal by peeling its uniquely prescribed longest
    # even arm at the degree-three branching name. The first old max is v1.
    center=[v for v in adj if len(adj[v])==3]
    order=None
    tails=[]
    if len(adj)==6 and max(map(len,adj.values()))<=2:
        order=witness(adj,1)
    elif len(adj)>6 and len(center)==1 and max(map(len,adj.values()))==3:
        u=center[0]
        arms=[]
        for w in sorted(adj[u]):
            path=[w]
            parent=u
            while len(adj[path[-1]])==2:
                v,=adj[path[-1]]-{parent}
                parent=path[-1]
                path.append(v)
            arms.append(path)
        lengths=sorted(map(len,arms))
        extra=len(adj)-6
        if lengths==sorted((1,4,extra)) and extra%2==0:
            selection={}
            for size in (1,4,extra):
                arm=next(a for a in arms if len(a)==size and a not in selection.values())
                selection[len(selection)]=arm
            order=(*selection[0],u,*selection[1])
            tails=selection[2]
    out=[]
    if order:
        word=[*order,*tails]
        required={tuple(sorted(e)) for e in zip(word[::2],word[1::2])}
        if required==actual:
            labels=dict(zip(order,(1,5,0,3,4,2),strict=True))
            for u,v in zip(tails[::2],tails[1::2]):
                labels={w:x+1 for w,x in labels.items()}|{u:0,v:len(labels)+1}
            out.append(('D407 P6 maximum-arm template',list(order),labels))
    degree=[0]*m
    for i,j,_,_,_ in q['connectors']:
        if i<m and j<m:
            degree[i]+=1; degree[j]+=1
    b=2*m-1
    for method,path,labels in strong:
        root=next(v for v,x in labels.items() if x==0)
        arm={}
        for i,j,p,u,v in q['connectors']:
            if i<m and j<m and p==0:
                if v==root and degree[i]==1:
                    arm[labels[u]//2]=(u,next(w for w in q['pairs'][i] if w!=u))
                if u==root and degree[j]==1:
                    arm[labels[v]//2]=(v,next(w for w in q['pairs'][j] if w!=v))
        for divisor,keys,values in ((7,(1,2,3),((5,3),(1,4),(6,2))),
                                    (9,(1,2,3),((5,7),(3,4),(6,2))),
                                    (13,(1,2,4),((9,11),(5,2),(8,4)))):
            a,remainder=divmod(b,divisor)
            if not remainder and a%2 and all(a*k in arm for k in keys):
                update={v:a*x for k,row in zip(keys,values) for v,x in zip(arm[a*k],row)}
                out.append((f'D407 {divisor}a arm template',path,labels|update))
    return out[:2]


def orders(row):
    base,hosts=source(row)
    q=row['model']
    m=q['m']
    conn=[[a,b,u,v] for a,b,p,u,v in q['connectors'] if a<m and b<m]
    qadj=adjacency(range(m),[(a,b) for a,b,u,v in conn])
    path=witness(qadj,1)
    require(path,'Actual genuine contree is not a caterpillar')
    strong=[]
    for d in (path,path[::-1]):
        for reverse in (False,True):
            ranks,_=sweep(dict(pairs=q['pairs'][:m],connectors=conn),list(d))
            if reverse:
                for x in d:
                    kids=sorted(qadj[x]-set(d))
                    ranks.update(zip(kids,[ranks[y] for y in kids[::-1]],strict=True))
            f={v:2*ranks[i] if q['even'][i]==v else 2*m-1-2*ranks[i]
               for i,pair in enumerate(q['pairs'][:m]) for v in pair}
            strong.append(('D290/D407',dict(groups=list(d),reverse=reverse),f))
    names=base['vertices']
    indexes={v:i for i,v in enumerate(names)}
    numeric=adjacency(range(len(names)),[(indexes[u],indexes[v]) for u,v in base['edges']])
    path=longest_core_spine(numeric)
    extra=[]
    for d in (path,path[::-1]):
        for reverse in (False,True):
            f=sparse(numeric,d,reverse)
            extra.append(('D384',dict(names=[names[i] for i in d],reverse=reverse),{names[i]:v for i,v in f.items()}))
    releases=explicit_release(base,q,strong)
    attempts=[]; seen={}
    for method,description,f in [*strong,*extra,*releases]:
        require(sorted(f.values())==list(range(len(names))) and set(f)==set(names),'Source inventory changed')
        word=tuple(sorted(f,key=f.__getitem__))
        normalized=min(word,word[::-1])
        fm={v:i for i,v in enumerate(normalized)}
        weights=[abs(fm[u]-fm[v]) for u,v in base['edges']]
        defect=len(weights)-len(set(weights))
        is_strong=not defect and all(fm[u]+fm[v]==2*m-1 for u,v in row['matching'])
        require(method!='D290/D407' or is_strong,'Strong source failed exact spectrum')
        require(not method.startswith('D407 ') or not defect and not is_strong,'D407 release template failed')
        index=len(attempts)
        duplicate=seen.get(normalized)
        if duplicate is None:
            seen[normalized]=index
        attempts.append(dict(index=index,order=list(normalized),reflected=word!=normalized,method=method,
            description=description,duplicate_of=duplicate,weights=weights,defect=defect,
            category=('defective' if defect else ('strong' if is_strong else 'nonstrong')),
            lane='S' if method=='D290/D407' else 'R-extra'))
    return dict(base=base,base_id=graph_id(base),hosts=hosts,
                release_templates=len(releases),attempts=attempts)


def build():
    raw=PRIOR.read_bytes()
    require(sha256(raw).hexdigest()==PRIOR_SHA,'D411 frozen identity changed')
    old=json.loads(raw)
    prior={r['role']:r for r in old['roles']}
    control=old['control_F14']
    rows=[]
    for role in ROLES:
        row=prior[role]
        require(model(row['original'],row['matching'])==row['model']
                and graph_id(row['original'])==row['id']
                and digest(row['matching'])==row['matching_sha'],'Changed named original or matching')
        rows.append({k:row[k] for k in ('role','id','order','matching','model','original','private','matching_sha')}|
                    orders(row))
    proposed=[]
    for role in ('F12','F15'):
        row=prior[role]
        new,path=anchored(row['original'])
        h=len(row['original']['vertices'])-2*len(new)
        identity=digest(new)
        duplicate=next((a['role'] for a in [*rows,control]
                        if (a['id'],a['matching_sha'])==(row['id'],identity)),None)
        require(duplicate and h<=5,'New forced role needs scope reconciliation')
        proposed.append(dict(role=role+'-anchored',duplicate_of=duplicate,matching_sha=identity,
                             h=h,path=path,matching=new))
    return dict(purpose=PURPOSE,prior_sha=PRIOR_SHA,roles=rows,control=control,
                anchored=proposed,excluded=[dict(role='CPS880',h=15,status='UNVISITED')])


def public(frozen):
    rows=[]
    for row in frozen['roles']:
        keep={k:row[k] for k in ('role','id','order','private','matching_sha','base_id','release_templates')}
        if row['private']:
            keep['h']=row['model']['h']
            keep['attempts']=[{k:s[k] for k in ('index','method','duplicate_of','category','defect','lane')}
                              for s in row['attempts']]
            keep['private_source_sha']=digest({k:row[k] for k in ('base','hosts','attempts')})
        else:
            keep.update(row)
        rows.append(keep)
    return frozen|dict(roles=rows,local_freeze_sha256=sha256(wire(frozen)).hexdigest())


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('local',type=Path)
    p.add_argument('public',type=Path)
    a=p.parse_args()
    require(a.local.resolve().is_relative_to(ROOT/'runs'),'Private freeze must remain local')
    f=build()
    for path,data in ((a.local,f),(a.public,public(f))):
        with path.open('xb') as stream:
            stream.write(wire(data))
