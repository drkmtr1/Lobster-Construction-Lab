"""Exact sparse blocks inside support-only outer bridges."""

from collections import Counter, defaultdict

from research.d270_reflected_allocation import algebra as a
from research.d271_parity_shells import shell


def low_block(host, delta):
    j = shell.d(host, delta)
    return shell.block("sparse-low",j+1,[("L",0),("L",1)],[host,f"L{delta+j+2}"],delta)


def high_block(k,l,r,delta):
    lo,hi=sorted((k,l))
    return shell.block("sparse-high",r,[("L",0),("U",lo-r),("U",hi-r)],
                       [f"H{lo}",f"L{delta+r+hi-lo}",f"H{hi}"],delta)


def independent_seed(demand, support, delta, anchored):
    a.require(shell.complete_invariant(demand,delta),"complete actual moment")
    p,h,_=shell.invariant(demand,delta)
    synthetic=dict.fromkeys(support,0)
    if h:
        choices=(2,4) if p else (1,3,5)
        candidates=[f"H{k}" for k in choices if f"H{k}" in synthetic]
        a.require(candidates,"support diagonal parity")
        synthetic[candidates[0]]=1
    a.require(f"L{delta}" in synthetic,"support neutral seed")
    synthetic[f"L{delta}"]=p^h
    result=shell.seed(synthetic,delta,anchored)
    a.require(shell.invariant(Counter(row[0] for row in result),delta)==shell.invariant(demand,delta),
              "independent seed atom matching")
    return result


def construct(demand, base, sparse_blocks, delta, limit, family, charge, *, anchored=False, cap=None):
    support=[h for h in demand if h not in sparse_blocks]
    for h in sparse_blocks:
        a.require(h in demand,"sparse role in roster")
    placeholders=dict.fromkeys(support,1)
    if family=="cap":
        a.require(cap is not None and list(sparse_blocks)==[f"H{cap}"],"suppressed endpoint excursion")
        raw,_=a.plan(list(demand),delta,limit,family,placeholders,anchored)
        operations=[(kind,args) for kind,args in raw if kind!="negative" or f"H{cap}" not in args[3:]]
    else:
        operations,_=a.plan(support,delta,limit,family,placeholders,anchored)

    fixed=Counter(base)
    bridges=Counter()
    blocks=defaultdict(list)
    for kind,args in operations:
        if kind!="loop":
            moves,_=a.emit([(kind,args)],delta)
            bridges.update(r[0] for r in moves)
    a.require(set(bridges)<=set(support),"bridge charged only to support")
    fixed.update(bridges)
    insertions=Counter()
    for host,recipe in sparse_blocks.items():
        one=Counter(row[0] for row in recipe[3])
        a.require(one[host]==1 and set(one)-{host}<=set(support),"each block pays exactly one sparse row only")
        needed=demand[host]-fixed[host]
        a.require(needed>=0,"sparse seed fits actual quota")
        blocks[recipe[1]].append((recipe,needed))
        insertions.update({r:needed*n for r,n in one.items()})
    fixed.update(insertions)
    remaining={h:demand[h]-fixed[h] for h in support}
    corrections=shell.select(shell.basis(support,delta,cap),remaining,delta)
    parity=Counter()
    for recipe in corrections:
        blocks[recipe[1]].append((recipe,1))
        parity.update(row[0] for row in recipe[3])
    fixed.update(parity)
    loops={}
    for h in support:
        q=demand[h]-fixed[h]
        a.require(q>=0 and q%2==0,"componentwise support budget")
        loops[h]=q//2
    a.require(all(demand[h]==fixed[h] for h in sparse_blocks),"exact sparse exhaustion")
    output=[]
    c=0
    def append(rows,width):
        nonlocal c
        output.extend((h,u,x+c,v,y+c) for h,u,x,v,y in rows)
        charge(len(rows))
        c+=width
    for kind,args in operations:
        if kind!="loop":
            moves,width=a.emit([(kind,args)],delta)
            append(moves,width)
        else:
            host=args[0]
            r=shell.d(host,delta)
            for (_,_,width,rows),count in blocks.pop(r,[]):
                translated=[(h,u,x,v,y+(r if v=="U" else -r)) for h,u,x,v,y in rows]
                for _ in range(count):
                    append(translated,width)
            for _ in range(loops.pop(host,0)):
                append(a.loop(host,delta,0),1)
    a.require(not blocks and not loops,"all required support marks visited")
    result=Counter(base)
    result.update(h for h,*_ in output)
    a.require(result==demand,"exact support-separated quota vector")
    return output,c,{"seed_counts":dict(base),"bridge_counts":dict(bridges),"sparse_counts":dict(insertions),
                     "parity_counts":dict(parity),"sparse_roles":list(sparse_blocks),"columns":c}


def complete(demand,sparse,delta,limit,family,charge,anchored=False):
    base=independent_seed(demand,[h for h in demand if h not in sparse],delta,anchored)
    tagged,g,trace=construct(demand,Counter(r[0] for r in base),sparse,delta,limit,family,charge,anchored=anchored)
    rows=a.outside(base,tagged,g)
    a.audit(rows,len(rows),delta,demand,charge)
    return rows,trace|{"base_rows":base}
