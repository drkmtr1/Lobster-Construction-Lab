"""Independent literal reconstruction and bounded direct comparator."""
from itertools import product

from research.d314_mirror import audit as literal
from research.d315_independent import audit as physical


def validate_frames(row, mask, frames, budget):
    best = None
    for state in literal.direct_matchings(row,budget):
        used = {frozenset(pair) for pair in state["pairs"]}
        bits = tuple(int(frozenset(edge) in used) for edge in row["core_edges"])
        if best is None or bits < best[0]:
            best = bits,used,state
    physical.need(best is not None and best[0] == tuple(mask),"independent lex first named matching")
    _,used,state = best
    names = [tuple(sorted(pair)) for pair in state["pairs"]]
    k = len(names)
    adj = [set() for _ in names]
    for i,j in state["edges"]:
        adj[i].add(j)
        adj[j].add(i)
    paths = []
    for root in range(k):
        queue = [(root,)]
        for path in queue:
            budget.charge(17*k)
            paths.append(path)
            queue.extend(path+(i,) for i in adj[path[-1]] if i not in path)
    longest = min(paths,key=lambda path:(-len(path),tuple(names[i] for i in path)))
    order = [None]*k
    order[0] = longest[0]
    free = list(range(1,k))
    for i,v in enumerate(longest):
        budget.charge(20*k)
        following = sorted(adj[v]-set(longest),key=names.__getitem__)
        if i+1 < len(longest):
            following.append(longest[i+1])
        for child in following:
            order[free.pop(-1 if i%2 == 0 else 0)] = child
    extremes = []
    for hosts in (row["core"][::-1],row["core"]):
        budget.charge(24+15*len(hosts))
        rest = [sum(len(state["pool"][v]) for v in hosts if state["phase"][v] == lane)
                - state["need"][lane] for lane in (0,1)]
        vector = {}
        for host in hosts:
            lane = state["phase"][host]
            vector[host] = min(len(state["pool"][host]),rest[lane])
            rest[lane] -= vector[host]
        physical.need(rest == [0,0],"independent phase-capacity extrema")
        if vector not in extremes:
            budget.charge(10+len(vector),"surplus")
            extremes.append(vector)
    expected = []
    for vector in extremes:
        zigzag = []
        left = list(range(k))
        while left:
            zigzag.append(left.pop(0 if len(zigzag)%2 == 0 else -1))
        walked = [order[i] for i in zigzag]
        is_large = lambda i: any(vector.get(v,0) for v in state["pairs"][i])
        rearranged = sorted(walked,key=lambda i:not is_large(i))
        reordered = order.copy()
        for i,g in zip(zigzag,rearranged,strict=True):
            reordered[i] = g
        for candidate in (order,reordered):
            value = (tuple(names[i] for i in candidate),tuple(vector[v] for v in row["core"]))
            if value not in expected:
                expected.append(value)
    seen = []
    for frame in frames:
        budget.charge(20*k)
        physical.need({frozenset(pair) for pair in frame["pairs"]} == used,"identical actual matching")
        physical.frame_data(row,frame,budget)
        seen.append((tuple(tuple(sorted(pair)) for pair in frame["pairs"]),
                     tuple(len(frame["opposite"][v]) for v in row["core"])))
    physical.need(seen == expected,"independent extremal count and folded-order frame readback")


def unit_data(data, B, C):
    state,_,_,_,widths,_,starts = data
    c = 2*state["K"]-1
    units = sorted((B[i],C[i],starts[i],i) for i,r in enumerate(widths) if r == 0)
    X = [x for x,_,_,_ in units]
    sequence = [y for _,y,_,_ in units]
    Y = sorted(sequence)
    ranks = [(c-abs(c-2*(x+y)))//2 for x,y,_,_ in units]
    required = sorted((c-abs(c-2*s))//2 for _,_,s,_ in units)
    target = sum((x-y)*(x-y) for x,y,_,_ in units)
    costs = [sum((x-y)*(x-y) for x,y in zip(X,yy,strict=True)) for yy in (Y,Y[::-1])]
    return X,Y,sequence,ranks,required,target,costs


def check_witness(row, frame, cert, receipt, region, budget):
    full = physical.certify(row,frame,cert,budget)
    data = physical.frame_data(row,frame,budget)
    X,Y,sequence,ranks,required,target,(low,high) = unit_data(data,cert["B"],cert["C"])
    budget.charge(40+10*(len(X)**2+len(cert["slots"])))
    inv = sum(a>b for j,a in enumerate(sequence) for b in sequence[j+1:])
    holes = [[j for lane,j in cert["slots"] if lane == i] for i in (0,1)]
    special = [i for i,r in enumerate(data[4]) if r]
    expected = dict(X=X,Y=Y,paired=sequence,ranks=ranks,Q=required,M=target,minimum=low,maximum=high,
                    slack=target-low,inversions=inv,holes=holes,special=special)
    physical.need(expected == receipt and sorted(ranks) == required and len(ranks) == len(set(ranks)),
                  "direct named unit ranks, moment, inversion and isolate receipt")
    physical.need((target-low)%2 == 0 and ((target-low <= 8) == (region == "L")),
                  "correct moment region")
    return full | dict(unit_receipt=expected)


def direct_geometry(data,budget):
    """Direct D315 oracle: independently choose both blocks for each actual pair."""
    state,_,_,sizes,widths,_,S = data
    K,eps = state["K"],state["eps"]
    c = 2*K-1
    B,C,turns,corners = [],[],[],[]

    def visit(i,left,right):
        budget.charge(10+len(B),"expanded")
        if i == len(S):
            yield B.copy(),C.copy(),turns.copy(),corners.copy()
            return
        a,b = sizes[i]
        for x,y in product(range(K+eps-a+1),range(K-b+1)):
            budget.charge(13+a+b,"trials")
            if x+y == S[i]:
                flag = 0
            elif x+y == c-S[i]-widths[i]:
                flag = 1
            else:
                continue
            even,odd = set(range(x,x+a)),set(range(y,y+b))
            if left & even or right & odd:
                continue
            for turn in (0,1) if widths[i] else (0,):
                budget.charge(10,"generated")
                B.append(x)
                C.append(y)
                turns.append(flag)
                corners.append(turn)
                yield from visit(i+1,left|even,right|odd)
                B.pop()
                C.pop()
                turns.pop()
                corners.pop()
    budget.charge(5,"generated")
    yield from visit(0,set(),set())


def audit_low_nonfinding(row,frame,budget):
    data = physical.frame_data(row,frame,budget)
    checked = 0
    for B,C,turn,corners in direct_geometry(data,budget):
        budget.charge(30+10*len(B))
        _,_,_,_,_,value,(low,_) = unit_data(data,B,C)
        if value-low <= 8:
            checked += 1
            result = physical.literal_geometry(row,data,corners,turn,B,C,budget)
            if len(set(result["even"])) == len(result["even"]):
                physical.need(literal.direct_allocate(result,budget) is None,
                              "independent direct L audit found missed positive")
    return checked
