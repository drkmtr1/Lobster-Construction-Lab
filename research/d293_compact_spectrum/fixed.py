"""Literal prespecified operands, separate from the 15 scientific targets."""

from itertools import product

from lcl.model import build_graph
from research.d293_compact_spectrum.model import Tree, graph_row, need, normalized
from research.d293_compact_spectrum.search import Case, check_final, forward, inverse


def graph(order, edges):
    names = [f"v:{i}" for i in range(order)]
    return dict(vertices=names, edges=[[names[u], names[v]] for u, v in edges])


def originals():
    fixtures = {
        "singleton": graph(1, []),
        "edge": graph(2, [(0, 1)]),
        "star": graph(5, [(0, i) for i in range(1, 5)]),
        "n159": graph(4, [(i, i+1) for i in range(3)]),
        "n225": graph(5, [(i, i+1) for i in range(4)]),
        "two-host": graph(7, [(0,1),(0,2),(0,3),(1,4),(1,5),(1,6)]),
        "unequal-zero": build_graph([[1,0],[],[2,0,0]]),
    }
    return {key: graph_row(key, value) for key, value in fixtures.items()}


def integrate_path(steps):
    values = [0]
    for step in steps:
        values.append(values[-1] + step)
    return values


def rejected(action, text):
    try:
        action()
    except (ValueError, FileExistsError) as error:
        need(text in str(error), f"unexpected rejection: {error}")
    else:
        raise ValueError(f"missing rejection: {text}")


def historical(roster, meter):
    p4 = Tree(roster["n159"]["graph"])
    screens = [integrate_path((1, 3*a, 2*b)) for a, b in product((1,-1), repeat=2)]
    need(screens == [[0,1,4,6],[0,1,4,2],[0,1,-2,0],[0,1,-2,-4]]
         and all(not p4.valid(normalized(row), 3) for row in screens), "N159 fixed signs")
    modular = integrate_path((1,2,3))
    literal = [x % 4 for x in modular]
    shifted = [(x + 1) % 4 for x in modular]
    need(not p4.valid(tuple(literal), 3) and p4.valid(tuple(shifted), 3), "corrected shifted cut")
    check_final(roster["n159"], tuple(shifted), meter)

    p5 = Tree(roster["n225"]["graph"])
    trap = (3,-2,4,-1)
    def flip(row, at):
        return tuple(-x if i == at else x for i,x in enumerate(row))

    def swap(row, a, b):
        result = list(row)
        result[a], result[b] = result[b], result[a]
        return tuple(result)

    variants = [flip(trap, i) for i in range(4)] + [swap(trap, a, b) for a in range(4) for b in range(a+1,4)]
    table = [integrate_path(row) for row in variants]
    expected = [[0,-3,-5,-1,-2],[0,3,5,9,8],[0,3,1,-3,-4],[0,3,1,5,6],
                [0,-2,1,5,4],[0,4,2,5,4],[0,-1,-3,1,4],[0,3,7,5,4],[0,3,2,6,4],[0,3,1,0,4]]
    need(table == expected, "all ten N225 historical single outcomes")
    fifo = [0]
    for edge in range(1,5):
        fifo.append(fifo[-1]+edge)
    start = (1,2,3,4)
    first = swap(start,0,2)
    second = swap(first,2,3)
    third = flip(second,1)
    plateau = flip(trap,0)
    end = swap(plateau,0,3)
    signed = [start,first,second,third,flip(third,3),plateau,end]
    path = [integrate_path(row) for row in signed]
    need(path[0] == fifo and signed[4] == trap and [max(row)-min(row) for row in path] == [10,10,10,6,5,5,4]
         and all(p5.valid(normalized(row),10) for row in path), "N225 FIFO history, trap and plateau escape")
    check_final(roster["n225"], normalized(path[-1]), meter)
    return dict(n159=screens, literal_residues=literal, shifted_residues=shifted, n225_moves=table,
                n225_legal=[p5.valid(normalized(row),10) for row in table], n225_history=path, n225_signed=signed)


def evaluate(roster, folder, meter):
    for name in ("singleton", "edge", "star", "unequal-zero"):
        row = roster[name]
        tree = Tree(row["graph"])
        labels = tree.sweep()
        source = tree.compact(labels)
        host_max = max((labels[u] for u, group in zip(tree.core, tree.leaves) if group), default=0)
        need(max(source) == tree.m + host_max, "exact compact span and zero quotas")
        meter.charge(tree.n * 4)
        if name != "unequal-zero":
            check_final(row, source, meter)
        else:
            fixed_unequal = dict(labels=source, max_parent=host_max, pools=row["leaf_pools"])

    row = roster["two-host"]
    tree = Tree(row["graph"])
    source = tree.compact({0:0,1:1})
    cuts = (0,2)
    partition = tree.partition(cuts)
    orientations = (1,-1,1)
    signed = (3,1)
    repaired = tree.place(source, partition, orientations, signed, tree.cap)
    need(source == (0,1,2,3,5,6,7) and repaired == (3,6,5,4,2,1,0), "exact unbounded repair instance")
    need(tree.integrate(source,{0:0,2:1},(-1,1),signed,tree.cap) == repaired, "literal independent forward isometry")
    need(tree.place(repaired,partition,orientations,(1,3),tree.cap) == source, "literal inverse")
    need(tree.place(repaired,partition,orientations,(1,3),tree.m) is None, "cap rejection")
    need(tree.place(source,partition,(1,1,1),(1,2),tree.cap) is None, "occupied-set collision")
    check_final(row,repaired,meter)

    p4 = Tree(roster["n159"]["graph"])
    compact = p4.compact(p4.sweep())
    plans = p4.cuts(meter.charge)
    primary = {x for x,_ in p4.transitions(compact,plans,meter.charge)}
    other = {x for x,_ in p4.transitions(compact,plans,meter.charge,independent=True)}
    need(primary == other and compact in primary and normalized(x+9 for x in compact) == compact,
         "exact transitions including nested cuts and translation")
    cf = Case(meter,50_000)
    forward_result = forward(p4,cf)
    cf.flush()
    ci = Case(meter,50_000)
    inverse_result = inverse(p4,ci)
    ci.flush()
    need(forward_result["status"] == "POSITIVE" and inverse_result["status"] == "CONTRADICTION",
         "two independently rooted fixed traversals meet")
    cl = Case(meter,1)
    limited = forward(p4,cl)
    cl.flush()
    need(limited["status"] == "INCOMPLETE" and cl.events <= 1, "counter refuses pre-operation")

    records = historical(roster,meter) | dict(unequal_zero=fixed_unequal, two_host=dict(source=source,repaired=repaired,
         cuts=cuts,orientations=orientations,signed=signed), explicit_transition_count=len(primary),
         fixed_forward=forward_result,fixed_inverse=inverse_result,capped=limited)
    meter.write(folder/"CONTROL_RESULTS.json",records)
    return dict(fixture_groups=len(roster), named=meter.named, searches=0, comparisons=len(primary))
