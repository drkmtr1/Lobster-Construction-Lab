"""Exact residual unit costs, folded ranks and named reconstruction."""
from itertools import combinations

from research.d315_independent import geometry


def fold(total, c):
    return min(total, c - total)


def phi(x, c):
    return 2*x*x - c*x


def squared(X, Y):
    return sum((x-y)**2 for x, y in zip(X, Y, strict=True))


def moment(X, Y, Q, c):
    target = sum(q*(c-q) for q in Q) + sum(phi(x,c) for x in (*X,*Y))
    low, high = squared(X,Y), squared(X,Y[::-1])
    return target, low, high, target-low


def region_for(target, low, high, slack):
    if not low <= target <= high or slack % 2:
        return None
    return "L" if slack <= 8 else "W"


def folded_positions(k):
    return [(j//2 if j%2 == 0 else k-1-j//2) for j in range(k)]


def folded_partition(order, exceptional):
    slots = folded_positions(len(order))
    folded = [order[i] for i in slots]
    changed = [v for v in folded if v in exceptional] + [v for v in folded if v not in exceptional]
    seed = [None]*len(order)
    for i,v in zip(slots,changed,strict=True):
        seed[i] = v
    return tuple(seed)


def exceptional_placements(F, S, special, budget, report):
    k = len(S)
    B, turns, corners = [None]*k, [0]*k, [0]*k
    c = 2*F["K"]-1

    def visit(depth, occupied0, occupied1):
        base = {key:budget.where[key] for key in ("frame","region") if key in budget.where}
        prefix = [(i,B[i],turns[i],corners[i]) for i in special[:depth]]
        budget.where = base | dict(stage="exceptional depth",exceptional_prefix=prefix)
        budget.charge(12+6*k,"expanded")
        if depth == len(special):
            yield B, turns, corners, occupied0, occupied1
            return
        i = special[depth]
        d0, d1 = F["d0"][i], F["d1"][i]
        for turn in (0,1):
            start = c - S[i] - (d0+d1-2) if turn else S[i]
            lo, hi = max(0,start-F["K"]+d1), min(F["K"]+F["eps"]-d0,start)
            for corner in (0,1):
                budget.where = base | dict(stage="corner",exceptional_prefix=prefix,next_corner=(i,turn,corner))
                budget.charge(12,"trials")
                if lo > hi:
                    report["exceptional_rejections"] += 1
                for b in range(lo,hi+1):
                    budget.where = base | dict(stage="exceptional start",exceptional_prefix=prefix,
                                               next_exceptional=(i,turn,corner,b))
                    budget.charge(20+4*(d0+d1),"trials")
                    e = set(range(b,b+d0))
                    a = start-b
                    o = set(range(a,a+d1))
                    if e & occupied0 or o & occupied1:
                        report["exceptional_rejections"] += 1
                        continue
                    budget.charge(8+d0+d1,"generated")
                    B[i],turns[i],corners[i] = b,turn,corner
                    yield from visit(depth+1,occupied0|e,occupied1|o)
        B[i] = None
    budget.charge(6,"generated")
    yield from visit(0,set(),set())


def exact_pairs(X, Y, Q, c, M, max_inversions, budget, report):
    """Enumerate assignments, leaving exact rank ownership to the final test."""
    picked = []
    base = budget.where.copy()

    def visit(i, left, target, inversions):
        budget.where = base | dict(stage="pair expansion",pair_prefix=list(picked))
        budget.charge(11+6*len(left),"expanded")
        if not squared(X[i:],left) <= target <= squared(X[i:],left[::-1]):
            report["pair_bound_rejections"] += 1
            return
        if i == len(X):
            ranks = [fold(x+y,c) for x,y in zip(X,picked,strict=True)]
            if len(set(ranks)) == len(ranks) and set(ranks) == set(Q):
                yield list(picked), ranks, inversions
            else:
                report["folded_rank_failures"] += 1
            return
        for digit,y in enumerate(left):
            budget.where = base | dict(stage="pair trial",pair_prefix=list(picked),next_pair=(X[i],y))
            budget.charge(10+len(left),"trials")
            inv = inversions+digit
            if max_inversions is not None and inv > max_inversions:
                report["inversion_rejections"] += 1
                continue
            budget.charge(6+len(left),"generated")
            picked.append(y)
            yield from visit(i+1,left[:digit]+left[digit+1:],target-(X[i]-y)**2,inv)
            picked.pop()

    budget.charge(8,"generated")
    yield from visit(0,Y,M,0)


def placements(F, isolate_counts, region, budget, report):
    S = geometry.sum_starts(F)
    c = 2*F["K"]-1
    special = [i for i,(a,b) in enumerate(zip(F["a"],F["b"],strict=True)) if a+b]
    unit = [i for i in range(len(S)) if i not in special]
    owners = {fold(S[i],c):i for i in unit}
    if len(owners) != len(unit):
        raise ValueError("collision in independently supplied folded ownership")
    Q = sorted(owners)
    for B, turns, corners, e, o in exceptional_placements(F,S,special,budget,report):
        base = budget.where | dict(exceptional=[(i,B[i],turns[i],corners[i]) for i in special])
        budget.where = base | dict(stage="remaining lane slots")
        budget.charge(12+5*F["K"])
        left0 = sorted(set(range(F["K"]+F["eps"])) - e)
        left1 = sorted(set(range(F["K"])) - o)
        for holes0 in combinations(left0,isolate_counts[0]):
            budget.where = base | dict(stage="even hole choice",even_holes=holes0)
            budget.charge(12+len(left0),"trials")
            X = [x for x in left0 if x not in holes0]
            for holes1 in combinations(left1,isolate_counts[1]):
                budget.where = base | dict(stage="joint hole choice",holes=(holes0,holes1))
                budget.charge(17+10*len(left1)+9*len(X),"trials")
                Y = [y for y in left1 if y not in holes1]
                M, low, high, slack = moment(X,Y,Q,c)
                requested = region_for(M,low,high,slack)
                if requested is None:
                    report["moment_rejections"] += 1
                    continue
                if requested != region:
                    report["other_region"] += 1
                    continue
                report["moment_admitted"] += 1
                cap = slack//2 if region == "L" else None
                for sequence,ranks,inv in exact_pairs(X,Y,Q,c,M,cap,budget,report):
                    budget.where = base | dict(stage="complete unit pairing",holes=(holes0,holes1),paired=sequence)
                    budget.charge(18+8*len(S),"trials")
                    starts, reflections = B.copy(), turns.copy()
                    for x,y,q in zip(X,sequence,ranks,strict=True):
                        i = owners[q]
                        starts[i] = x
                        reflections[i] = int(x+y != S[i])
                    evidence = dict(X=X,Y=Y,Q=Q,M=M,minimum=low,maximum=high,slack=slack,
                                    paired=sequence,ranks=ranks,inversions=inv,
                                    holes=[list(holes0),list(holes1)],special=special)
                    yield starts, reflections, corners.copy(), evidence
