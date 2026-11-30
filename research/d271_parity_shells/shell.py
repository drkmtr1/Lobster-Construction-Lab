"""Prescribed parity generators and exact growth; no search or registry."""

from collections import Counter, defaultdict

from research.d270_reflected_allocation import algebra as a


def d(role, delta):
    return -a.shift(role, delta)


def invariant(counts, delta):
    return (
        sum(counts.values()) % 2,
        sum(q for h, q in counts.items() if h.startswith("H")) % 2,
        sum(d(h, delta)*q for h, q in counts.items()) % 2,
    )


def complete_invariant(counts, delta):
    w, high, moment = invariant(counts, delta)
    return moment == (1-w)*high


def block(kind, r, vertices, roles, delta):
    a.require(len(set(vertices)) == len(vertices) == len(roles), "simple tagged cycle")
    g = max(x for _, x in vertices)+1
    rows = [(role, *src, *dst) for role,src,dst in zip(roles,vertices,vertices[1:]+vertices[:1],strict=True)]
    rows.extend((f"L{delta+r}", tag, x, tag, x) for x in range(g) for tag in "LU" if (tag,x) not in vertices)
    a.require(g<=6 and all(abs(d(h,delta)-r)<=4 for h,*_ in rows), "bounded locality")
    for h, u, x, v, y in rows:
        a.require((u==v)==h.startswith("L") and y-x==(r-d(h,delta))*(1 if v=="L" else -1),
                  "exact normalized equation")
    a.require(invariant(Counter(row[0] for row in rows),delta)==(0,0,0), "binary invariants")
    return kind,r,g,rows


def basis(roster, delta, cap=None):
    lows = sorted(d(h,delta) for h in roster if h.startswith("L"))
    highs = sorted(d(h,delta) for h in roster if h.startswith("H"))
    low_set = set(lows)
    result = []
    def low(j):
        return f"L{delta+j}"
    def high(j):
        return f"H{j}"
    def add(kind, r, vs, hs):
        a.require(r in low_set and set(hs)<=set(roster), "active neutral and all actual roles")
        result.append(block(kind,r,vs,hs,delta))

    for parity in (0,1):
        chain = [j for j in lows if j%2==parity]
        for j,k in zip(chain,chain[1:]):
            mid = j+1
            if k-j==2 and mid in low_set:
                add("low-gap-two",mid,[("L",0),("L",1)],[low(j),low(k)])
            elif k-j==4:
                add("low-gap-four",mid,[("L",i) for i in range(4)],[low(j)]*3+[low(k)])
            else:
                a.require(k-j==2 and mid in highs, "omitted midpoint has active high")
                vs = [("L",0),("U",2),("U",5),("L",3),("L",2),("L",1)]
                if delta==1 and mid==1:
                    add("low-mirror",3,[("U" if tag=="L" else "L",x) for tag,x in vs],
                        [high(mid),low(j),high(mid)]+[low(k)]*3)
                else:
                    add("low-midpoint",mid-2,vs,[high(mid),low(k),high(mid)]+[low(j)]*3)
    for k,l in zip(highs,highs[1:]):
        gap = l-k
        if cap is not None:
            r = min(k,cap-4)
        elif gap==2:
            r = k-1
        elif k not in low_set:
            if delta==1 and k==1:
                add("high-mirror",3,[("U",0),("L",3-l),("L",3-k)],[high(l),low(3-gap),high(k)])
                continue
            r = k-2
        else:
            r = k if l in low_set else k-1
        add("high-gap-two" if gap==2 else "high-neighbor",r,[("L",0),("U",k-r),("U",l-r)],
            [high(k),low(r+gap),high(l)])
    a.require(len(result)==len(roster)-3, "generator cardinality")
    return result


def select(generators, demand, delta):
    a.require(invariant(demand,delta)==(0,0,0), "inadmissible shell parity syndrome")
    bits = {h:1<<i for i,h in enumerate(demand)}
    def vector(counts):
        return sum(bits[h] for h,q in counts.items() if q%2)
    pivots = {}
    for j,(_,_,_,rows) in enumerate(generators):
        column, used = vector(Counter(row[0] for row in rows)), 1<<j
        while column and column.bit_length() in pivots:
            other, picked = pivots[column.bit_length()]
            column, used = column^other, used^picked
        a.require(column, "independent binary columns")
        pivots[column.bit_length()] = (column,used)
    remainder, chosen = vector(demand), 0
    while remainder:
        a.require(remainder.bit_length() in pivots, "full invariant kernel")
        column, used = pivots[remainder.bit_length()]
        remainder, chosen = remainder^column, chosen^used
    return [item for j,item in enumerate(generators) if chosen>>j&1]


def seed(demand, delta, anchored):
    a.require(complete_invariant(demand,delta), "complete roster moment parity")
    parity, hp, _ = invariant(demand,delta)
    width = 11 if parity else 12
    rows = [(f"L{delta}",i,i) for i in range(width)]
    if anchored:
        a.require(delta==3 and {"L2","L3","L4"}<=demand.keys(), "actual seeded anchors")
        rows[1:3] = [("L2",1,2),("L4",2,1)]
    if hp:
        allowed = (2,4) if parity else (1,3,5)
        k = next(j for j in allowed if f"H{j}" in demand)
        i = (width-1-k)//2
        a.require(3<=i<width-1,"diagonal clear of anchor and swap")
        rows[i] = (f"H{k}",i,i)
    a.require(invariant(Counter(r[0] for r in rows),delta)==(parity,hp,invariant(demand,delta)[2]),
              "seed parity matches all three atoms")
    return rows


def outer(demand, base, delta, horizon, family, charge, anchored=False, cap=None):
    roster = list(demand)
    difference = {h:demand[h]-base[h] for h in roster}
    corrections = select(basis(roster,delta,cap),difference,delta)
    bridge, placeholder_counts = a.plan(roster,delta,horizon,family,dict.fromkeys(roster,1),anchored)
    cost = Counter({h:placeholder_counts[h]-2 for h in roster})
    blocks = defaultdict(list)
    for item in corrections:
        blocks[item[1]].append(item)
        cost.update(row[0] for row in item[3])
    loops = {}
    for h,q in difference.items():
        rest = q-cost[h]
        a.require(rest>=0 and rest%2==0,"nonnegative exact even remainder")
        loops[h]=rest//2
    output, c = [], 0
    def append(rows, width):
        nonlocal c
        output.extend((h,u,x+c,v,y+c) for h,u,x,v,y in rows)
        charge(len(rows))
        c += width
    for kind,args in bridge:
        if kind!="loop":
            rows,width = a.emit([(kind,args)],delta)
            append(rows,width)
            continue
        h = args[0]
        r = d(h,delta)
        for _,_,g,rows in blocks.pop(r,[]):
            append([(role,u,x,v,y+(r if v=="U" else -r)) for role,u,x,v,y in rows],g)
        for _ in range(loops.pop(h,0)):
            append(a.loop(h,delta,0),1)
    a.require(not blocks and not loops and Counter(row[0] for row in output)==difference,"all bridge marks and exact growth")
    return output,c,{"base":dict(base),"bridge_and_correction":dict(cost),
                     "blocks":[[name,r,g] for name,r,g,_ in corrections]}
