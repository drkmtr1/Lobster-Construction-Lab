"""Fixed quota operands and reconstruction; no discovery or LP engine."""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import ceil

from research.d293_compact_spectrum.fixed import rejected
from research.d293_compact_spectrum.model import need
from research.d293_compact_spectrum.search import check_final
from research.d297_consistent_bases.model import consistent, spectra
from research.d299_marked_sum_pairs.model import pooled_layers, restore, screenings


def fractional(L, ranks, demand, capacity, entries, charge):
    need(type(capacity) is int and capacity >= 0, "nonnegative integer capacity")
    colors, left, right, cells = Counter(), Counter(), Counter(), set()
    clones = 0
    for u, i, j, x in entries:
        charge()
        cell = (u, i, j)
        need(u in ranks and type(i) is int and type(j) is int and 0 <= i < L
             and 0 <= j < L and i + j == ranks[u] - 1, "literal fractional color")
        need(cell not in cells and isinstance(x, Fraction) and 0 < x <= capacity,
             "exact fractional operand")
        cells.add(cell)
        colors[u] += x
        left[i] += x
        right[j] += x
        unit = x / capacity
        for _ in range(capacity):
            charge()
            need(0 < unit <= 1, "unit clone bound")
            clones += 1
        need(unit * capacity == x, "cloned cell mass")
    need(colors == Counter(demand), "exact fractional quotas")
    need(all(v <= capacity for v in (*left.values(), *right.values())), "fractional endpoint budget")
    return dict(max_load=str(max([0, *left.values(), *right.values()])),
                color_totals={u: str(k) for u, k in colors.items()}, clones=clones)


def largest_cases(charge):
    # Reduces the fixed negative to its four possible largest edges, using
    # mandatory edges only. The manuscript supplies the completeness proof.
    cases = []
    for left19 in range(8, 12):
        left, right = set(range(12)), set(range(12))
        left.remove(left19)
        right.remove(19 - left19)
        for target, quota in ((18, 3), (12, 1), (8, 5)):
            charge(len(left))
            legal = [(i, target-i) for i in sorted(left) if target-i in right]
            if target == 12:
                # The largest endpoint cannot use any remaining smaller sum.
                high = max(max(left), max(right))
                legal = [(i,j) for i,j in legal if max(i,j) == high]
            need(len(legal) == quota, "mandatory finite case edges")
            left.difference_update(i for i, _ in legal)
            right.difference_update(j for _, j in legal)
        remaining = [[i, j] for i in sorted(left) for j in sorted(right)]
        charge(len(remaining))
        need(not any(i+j == 3 for i, j in remaining), "sum-three obstruction")
        cases.append([left19, remaining])
    return cases


def plans():
    a = [["B", 1, i, 8-i] for i in range(8)] + [["C", 1, 9, 0]]
    a += [["A", 2, 0, 7], ["C", 2, 1, 8], ["C", 2, 9, 0]]
    a += [["B", 2, i, 8-i] for i in range(2, 8)]
    a += [["C", 3, i, 9-i] for i in range(9)]
    c = [["A", 1, 0, 3], ["B", 2, 0, 4]]
    c += [["C", 1, i, j] for i, j in ((1,7),(2,6),(3,5),(4,4),(6,2))]
    c += [["D",1,11,1],["E",1,5,13],["E",1,7,11],["E",1,8,10],["F",1,10,9]]
    return a, c


def finish(roster, matrix, meter):
    charge = meter.charge
    fa = dict(r=0, A=8, B=9, C=10)
    fb = dict(r=0, A=4, B=8)
    fc = dict(r=0, **dict(zip("ABCDEF", (4,5,9,13,19,20))))
    for key, f in (("A",fa),("B",fb),("C80",fc),("C120",fc)):
        need(consistent(roster[key]["base"], "r", f, charge=charge), "exact star-core base")

    ka = {u:e//2 for u,e in roster["A"]["even"].items()}
    ra = {u:fa[u] for u in ka}
    theta = sum(Fraction(ka[u],ra[u]) for u in ka)
    uniform = [(u,i,ra[u]-1-i,Fraction(ka[u],ra[u])) for u in ka for i in range(ra[u])]
    uniform_result = fractional(10,ra,ka,3,uniform,charge)
    dedicated = sum(ceil(Fraction(ka[u],ra[u])) for u in ka)
    previous, batch = 0, []
    for u in sorted(ka, key=lambda host:4*ra[host]+ka[host]):
        charge()
        batch.append([u,4*ra[u],2*previous+ka[u]])
        previous += ka[u]
    need(theta == Fraction(1037,360) and dedicated == 5 and batch[-1] == ["C",40,42],
         "fixed comparison of sufficient screens")

    subset_screens = []
    for a, b in product(range(4), repeat=2):
        result = screenings(8,1,{4:a,8:b},charge)
        need(result == [True,True], "fixed prefix-and-moment subset")
        subset_screens.append([a,b,result])
    blocked = []
    for i in range(4):
        charge(2)
        # Rank 8 uses one edge at each endpoint of the rank-4 request.
        blocked.append([[i,7-i],[4+i,3-i]])
    need(len({tuple(e) for pair in blocked for e in pair}) == 8, "disjoint two-rank path blocks")

    kc = {u:e//2 for u,e in roster["C80"]["even"].items()}
    rc = {u:fc[u] for u in kc}
    by_rank = {rank:u for u,rank in rc.items()}
    rational = []
    for i, row in enumerate(matrix["quarter_rows"]):
        for paper_column, n in row:
            charge()
            j = 11-paper_column
            rational.append((by_rank[i+j+1],i,j,Fraction(n,4)))
    matrix_result = fractional(20,rc,kc,1,rational,charge)
    need(sum(kc.values()) == 12 and sum(kc[u]*(rc[u]-1) for u in kc) == 132
         and matrix_result["max_load"] == "1", "literal published saturating moment")
    cases = largest_cases(charge)

    a_plan, c_plan = plans()
    certs = {}
    for key, f, d, plan in (("A",fa,10,a_plan),("C120",fc,6,c_plan)):
        spec = roster[key]
        ranks = {u:f[u] for u in spec["even"]}
        demands = {u:e//2 for u,e in spec["even"].items()}
        counts = Counter((u,i,j) for u,_,i,j in plan)
        real = [[*edge,n] for edge,n in counts.items()]
        decomposed = pooled_layers(max(f.values()),d//2-1,ranks,demands,real,charge)
        need(Counter((u,i,j) for u,_,i,j in decomposed) == counts, "dummy and real occurrence accounting")
        for allocation in (plan,decomposed):
            cert = restore(spec,f,d,allocation,charge)
            row = spec["row"]
            check_final(row,[cert["labels"][v] for v in row["graph"]["vertices"]],meter)
            if allocation is plan:
                certs[key] = cert | {"decomposed":decomposed}

    o = roster["O"]
    row = o["row"]
    fo = {"r":0,"A":2,"leaf:A:1":1}
    need(consistent(o["base"],"r",fo,charge=charge) and sum(o["even"].values()) == 0,
         "zero-demand retained actual base")
    unused = [x for x in range(1,row["order"]) if x not in fo.values()]
    tail = list(zip(o["pools"]["r"],unused,strict=True))
    labels = fo | dict(tail)
    reverse = {row["reverse_map"][v]:x for v,x in labels.items()}
    certs["O"] = dict(base_labels=fo,L=2,scale=1,receipts=[],root_receipts=tail,
                       labels=labels,weights=spectra(row["graph"],labels,charge),
                       reverse=reverse,reverse_weights=spectra(row["reversed"],reverse,charge))
    check_final(row,[labels[v] for v in row["graph"]["vertices"]],meter)

    rejected(lambda: restore(roster["C80"],fc,6,c_plan,charge), "exact even scale capacity")
    rejected(lambda: restore(roster["A"],fa,10,[["A",1,0,8]],charge), "literal layer/rank indices")
    rejected(lambda: restore(roster["A"],fa,10,[["B",1,0,8],["A",1,0,7]],charge), "used residue row cell")
    rejected(lambda: restore(roster["A"],fa,10,[["B",1,1,7],["A",1,0,7]],charge), "used residue row cell")
    rejected(lambda: restore(roster["A"],fa,10,a_plan[:-1],charge), "all exact actual nonroot quotas")
    need(pooled_layers(1,0,{"A":1},{"A":0},[],charge) == [], "empty decomposition")
    need(fractional(1,{"A":1},{"A":0},0,[],charge)["clones"] == 0, "zero fractional demand")
    rejected(lambda: fractional(1,{"A":1},{"A":1},0,[("A",0,0,Fraction(1))],charge),
             "exact fractional operand")
    rejected(lambda: pooled_layers(3,1,{"a":1,"b":3},{"a":1,"b":1},
                                   [["a",0,0,1],["b",2,0,1]],charge), "exact pooled row capacity")
    cloned = fractional(2,{"A":2},{"A":2},2,
                         [("A",0,1,Fraction(3,2)),("A",1,0,Fraction(1,2))],charge)
    repeated = pooled_layers(2,2,{"A":2},{"A":2},[["A",0,1,2]],charge)
    need(sorted(repeated) == [["A",1,0,1],["A",2,0,1]], "parallel real copies across layers")
    return dict(certs=certs, restricted_B=dict(subsets=subset_screens,blocked=blocked,max_rank8=2),
                restricted_C=dict(exact_proof_cases=cases,result="EXCLUDED_ONE_LAYER",fractional=matrix_result),
                screen_A=dict(theta=str(theta),uniform=uniform_result,minimum_dedicated=dedicated,batch=batch),
                controls=dict(wrong_color="REJECTED",left_collision="REJECTED",right_collision="REJECTED",
                              missing_pair="REJECTED",original_too_small="REJECTED",zero_demand="PASS",
                              integer_parallel_copies=repeated,fractional_clones=cloned),
                bases=dict(A=fa,B=fb,C80=fc,C120=fc,O=fo),science_starts=0)
