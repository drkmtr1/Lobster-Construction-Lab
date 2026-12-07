"""D407 exact source-only quotient DFS and complement-cycle release."""
from collections import Counter
from itertools import combinations,permutations
from math import factorial
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import digest,graceful,graph_id,require
from d406_slots import contree,eligible_paths,labels,quotient_adjacency,sweep

TRIAL_LIMIT=2_000_000
RELEASE_LIMIT=1_500_000
SOURCE_KEYS={'id','source','source_id','model','paths','cap'}


class Limit(Exception):
    """Expected resource or control boundary."""


class BankFull(Exception):
    """The admitted retained-bank cap has been filled."""


def bind(s):
    require(set(s)==SOURCE_KEYS,'Source-only schema rejects target conditioning')
    require(graph_id(s['source'])==s['source_id'] and contree(s['source'])==s['model'],
            'Source identity, genuine matching or phase drift')
    require(eligible_paths(s['model'])==s['paths'] and 1<=s['cap']<=32,'Source-only path or capacity drift')


def orbit(f,b):
    direct=tuple(f[v] for v in sorted(f))
    return min(direct,tuple(b-y for y in direct))


def weights(source,f,charge):
    charge(differences=len(source['edges']))
    return [(edge,abs(f[edge[0]]-f[edge[1]])) for edge in source['edges']]


def checked(s,f,charge):
    charge(checks=1,differences=len(s['source']['edges']))
    return graceful(s['source'],f,s['source_id'])


def cycle_decomposition(matching,b):
    actual={}
    for i,j in matching:
        require(i not in actual and j not in actual and i!=j,'Malformed numerical matching')
        actual[i]=j; actual[j]=i
    require(set(actual)==set(range(b+1)),'Numerical matching misses an actual rank')
    cycles=[]; unseen=set(actual)
    while unseen:
        start=min(unseen); x=start; path=[]
        while True:
            y=actual[x]; path.extend([x,y])
            require(x in unseen and y in unseen,'Matching identities form a malformed alternating component')
            unseen.remove(x);unseen.remove(y)
            x=b-y
            if x==start: break
        cycles.append(path)
    return cycles


def rigidity(model,f,b,charge):
    charge(differences=len(model['pairs']))
    genuine=[dict(owner=p,weight=abs(f[p[0]]-f[p[1]]),deviation=f[p[0]]+f[p[1]]-b) for p in model['pairs']]
    numerical=[(f[u],f[v]) for u,v in model['pairs']]
    delta=sum(r['deviation']**2 for r in genuine)
    require(delta==sum(w*w for w in range(1,b+1,2))-sum(r['weight']**2 for r in genuine),
            'Exact matching moment identity mismatch')
    return dict(matching=genuine,moment=delta,cycles=cycle_decomposition(numerical,b))


def in_sweeps(ranks,families):
    return any(all(ranks[g] in choices[g] if g in choices else ranks[g]==canon[g]
                   for g in canon) for canon,choices in families)


def lane_a(s,charge,save,event):
    model=s['model']; m=len(model['pairs']); b=2*m-1
    adj=quotient_adjacency(model)
    order=sorted(range(m),key=lambda g:(-len(adj[g]),tuple(model['pairs'][g])))
    families=[sweep(model,path) for path in s['paths']]
    rank=[-1]*m
    found=set()
    status=Counter(); trials=0; cursor={}
    def dfs(depth,filled,palette):
        nonlocal trials
        if depth==m:
            status['graceful_contree']+=1
            if in_sweeps(rank,families):
                status['excluded_sweep']+=1
                return
            f=labels(model,dict(enumerate(rank)))
            key=orbit(f,b)
            if key in found: return
            checked(s,f,charge)
            found.add(key)
            save(dict(labels=f,quotient_ranks=list(rank),trial=trials,ancestry='source-only-contree-dfs'))
            return
        g=order[depth]
        previous=[rank[v] for v in sorted(adj[g]) if rank[v]>=0]
        for x in range(m):
            bit=1<<x
            if filled&bit: continue
            cursor.update(depth=depth,group=g,trial_rank=x)
            try:
                charge(trials=1)
            except Limit:
                event(kind='dfs_frontier',trials=trials,order=order,depth=depth,rank=rank,next_rank=x,counts=dict(status))
                raise
            trials+=1
            if trials==1 or trials%8192==0:
                event(kind='dfs_checkpoint',trials=trials,order=order,depth=depth,rank=rank,next_rank=x,counts=dict(status))
            charge(differences=len(previous))
            values=[abs(x-y) for y in previous]
            local=0
            for w in values:
                payment=1<<w
                if (local|palette)&payment:
                    status['collision']+=1
                    break
                local|=payment
            else:
                rank[g]=x
                dfs(depth+1,filled|bit,palette|local)
                rank[g]=-1
    try:
        dfs(0,0,0)
    finally:
        event(kind='dfs_terminal',trials=trials,order=order,rank=rank,cursor=cursor,counts=dict(status))


def triple_options(indices,b):
    """All possible new odd/even matching spectra of a confined 3-cycle."""
    old={abs(b-4*i) for i in indices}
    result=set()
    for j in indices:
        i,k=(x for x in indices if x!=j)
        even=[2*abs(i-j),2*abs(k-j)]
        odd=abs(b-2*(i+k))
        if even[0]!=even[1] and odd in old:
            result.add(tuple(sorted(even+[odd])))
    return result


def same_pair(i,j,b):
    return i+j==b


def changed_owner_table(source,f,names,charge):
    pool=set(names)
    affected=[edge for edge in source['edges'] if pool.intersection(edge)]
    charge(differences=len(affected))
    return [(edge,abs(f[edge[0]]-f[edge[1]])) for edge in affected]


def apply_release(f,names,vector,owners,charge):
    moved=dict(zip(names,vector,strict=True))
    palette={d for _,d in owners}
    receipts=[]
    for (u,v),old in owners:
        charge(differences=1)
        w=abs(moved.get(u,f[u])-moved.get(v,f[v]))
        if w not in palette:
            return None,None
        palette.remove(w)
        receipts.append(dict(owner=[u,v],old=old,new=w))
    require(not palette,'Freed owner palette underfilled')
    return f|moved,receipts


def strong_seeds(s):
    model=s['model']; seen=set()
    for pi,p in enumerate(s['paths']):
        rank,_=sweep(model,p); key=tuple(rank[i] for i in range(len(rank)))
        if key in seen: continue
        seen.add(key)
        yield dict(path=pi,ranks=list(key),labels=labels(model,rank))
        if len(seen)==2: break


def lane_b(s,charge,save,event):
    model=s['model']; pairs=model['pairs']; b=2*len(pairs)-1; found=set()
    for j,seed in enumerate(strong_seeds(s)):
        f=seed['labels']
        checked(s,f,charge)
        event(kind='seed',seed=j,seed_sha256=digest(seed),**seed)
        for groups in combinations(range(len(pairs)),3):
            indices=[seed['ranks'][i] for i in groups]
            charge(differences=12)
            option=triple_options(indices,b)
            if not option:
                charge(assignments=factorial(6))
                event(kind='triple',seed=j,groups=groups,entered=720,excluded_arithmetic=720)
                continue
            names=[v for i in groups for v in pairs[i]]
            owners=changed_owner_table(s['source'],f,names,charge)
            visited=0; counts=Counter()
            try:
                for vector in permutations(sorted(f[v] for v in names)):
                    charge(assignments=1); visited+=1
                    links=[(vector[i],vector[i+1]) for i in (0,2,4)]
                    if any(same_pair(i,k,b) for i,k in links):
                        counts['excluded_fixed_pair']+=1
                        continue
                    charge(differences=3)
                    if tuple(sorted(abs(i-k) for i,k in links)) not in option:
                        counts['excluded_matching_palette']+=1
                        continue
                    candidate,receipts=apply_release(f,names,vector,owners,charge)
                    if candidate is None:
                        counts['excluded_owners']+=1
                        continue
                    key=orbit(candidate,b)
                    if key in found:
                        counts['duplicate_or_complement']+=1
                        continue
                    checked(s,candidate,charge)
                    info=rigidity(model,candidate,b,charge)
                    require(info['moment']>0 and sorted(len(c) for c in info['cycles'] if len(c)>2)==[6],
                            'Only a genuine three-pair release may enter Lane B')
                    found.add(key); counts['new']+=1
                    save(dict(labels=candidate,ancestry='source-only-three-group-release',seed=j,groups=groups,
                              assignment=visited-1,permutation=vector,changed=receipts,**info))
            finally:
                event(kind='triple',seed=j,groups=groups,entered=visited,**dict(counts))
