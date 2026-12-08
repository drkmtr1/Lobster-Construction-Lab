"""D426 source-only graceful maps for a frozen named tree, without target data."""

from collections import Counter
from hashlib import sha256

from d423_inputs import core_path, encode, require, sweeps
from d424_engine import Cap
from lcl.verify import _check_graph, verify_certificate


SOURCE_OPS = 50_000_000
SOURCE_STATES = 2_000_000
SOURCE_LIMIT = 2


class ReservedSweep:
    """Reconcile the unchanged D290 sweep charges against a prepaid block."""

    def __init__(self, ceiling):
        self.work = 0
        self.ceiling = ceiling

    def tick(self, work):
        self.work += work
        require(self.work <= self.ceiling, "D290 exceeded its exact prepaid sweep bound")


def canonical_complement(labels, names, b):
    """Fix the literal lesser endpoint of the unique maximum edge at zero."""
    if b == 0:
        return (0,), False
    values = tuple(labels[v] for v in names)
    flipped = values.index(0) > values.index(b)
    return (tuple(b - rank for rank in values) if flipped else values), flipped


def generate_sources(graph, prior_maps, meter):
    """Freeze up to two additional exact old maps, reporting a sealed prefix.

    A known source may contain a literal named labeling or a record with a
    ``labels`` field. Only those labels are read. The source tree and excluded
    complement orbits are the only operands. No target graph, restoration,
    cuts or numerical lift outcome enters this interface.
    """
    names = tuple(sorted(graph["vertices"]))
    b = len(names) - 1
    known = tuple(prior_maps)
    maps, offers = [], []
    counts = Counter()
    excluded, selected = set(), set()
    spent = 0
    anchor = None
    trace = []
    interrupted = None
    applicable = None

    def save_cursor(action, fields):
        nonlocal interrupted
        interrupted = dict(action=action, anchor=anchor, decisions=list(trace), **fields)

    def charge(work, action, **fields):
        nonlocal spent
        try:
            if spent + work > SOURCE_OPS:
                raise Cap("source primitive transitions")
            meter.tick(work)
        except Cap:
            save_cursor(action, fields)
            raise
        spent += work

    def enter_state(wanted):
        charge(16, "dfs_state_bookkeeping", next_weight=wanted)
        try:
            if counts["states"] >= SOURCE_STATES:
                raise Cap("source state visits")
            meter.state()
        except Cap:
            save_cursor("dfs_state", dict(next_weight=wanted, entered=False))
            raise
        counts["states"] += 1

    def retain(values, provenance):
        charge(14 * (b + 1) ** 2, "source_map", provenance=provenance["method"])
        counts["complete_maps"] += 1
        if values in excluded:
            counts["prior_complement_orbit"] += 1
            return "PRIOR_ORBIT"
        if values in selected:
            counts["duplicate_generated_orbit"] += 1
            return "DUPLICATE_ORBIT"
        labels = dict(zip(names, values))
        require(verify_certificate(graph, labels)["valid"], "The exact old source checker rejected a supplied map")
        selected.add(values)
        maps.append(dict(labels=labels, digest=sha256(encode(labels)).hexdigest(), provenance=provenance))
        return "RETAINED"

    def search(edges, neighbors):
        nonlocal anchor
        whole = (1 << (b + 1)) - 2
        at_rank = [-1] * (b + 1)
        label = [-1] * (b + 1)

        def try_edge(d, x, y, u, v, owned):
            entry = (d, x, names[u], names[v])
            charge(20 + 6 * (len(neighbors[u]) + len(neighbors[v])), "edge_rank_candidate",
                   candidate=entry, entered=False)
            counts["edge_rank_candidates"] += 1
            if ((label[u] >= 0 and label[u] != x) or (label[v] >= 0 and label[v] != y) or
                    (at_rank[x] >= 0 and at_rank[x] != u) or (at_rank[y] >= 0 and at_rank[y] != v)):
                return False
            new = [(w, rank) for w, rank in ((u, x), (v, y)) if label[w] < 0]
            require(new, "An owned rank pair cannot realize a still-unowned difference")
            trace.append(entry)
            for w, rank in new:
                label[w] = rank
                at_rank[rank] = w
            try:
                pay = owned
                for w, rank in new:
                    for z in neighbors[w]:
                        if label[z] < 0 or (z, label[z]) in new and z < w:
                            continue
                        bit = 1 << abs(rank - label[z])
                        if pay & bit:
                            counts["repeated_old_payments"] += 1
                            return False
                        pay |= bit
                require(pay & (1 << d), "The named edge did not own the selected old weight")
                return visit(pay)
            finally:
                for w, rank in new:
                    label[w] = at_rank[rank] = -1
                trace.pop()

        def visit(owned):
            d = (whole & ~owned).bit_length() - 1
            enter_state(d)
            if d < 0:
                require(all(rank >= 0 for rank in label), "Complete old palette left an unnamed vertex")
                retain(tuple(label), dict(method="DFS", anchor=anchor, decisions=list(trace)))
                return len(maps) == SOURCE_LIMIT
            for x in range(b - d + 1):
                y = x + d
                charge(14, "rank_pair", difference=d, lower_rank=x, entered=False)
                counts["rank_pairs"] += 1
                u, v = at_rank[x], at_rank[y]
                if u >= 0 and v >= 0:
                    continue
                if u >= 0:
                    for z in neighbors[u]:
                        if try_edge(d, x, y, u, z, owned):
                            return True
                elif v >= 0:
                    for z in neighbors[v]:
                        if try_edge(d, x, y, z, v, owned):
                            return True
                else:
                    for w, z in edges:
                        if try_edge(d, x, y, w, z, owned) or try_edge(d, x, y, z, w, owned):
                            return True
            return False

        for u, v in edges:
            anchor = [names[u], names[v]]
            charge(24, "maximum_edge_anchor", entered=False)
            counts["anchors_entered"] += 1
            label[u] = 0
            label[v] = b
            at_rank[0], at_rank[b] = u, v
            if visit(1 << b):
                return
            label[u] = label[v] = at_rank[0] = at_rank[b] = -1
            counts["anchors_exhausted"] += 1

    status = "EXHAUSTED"
    reason = None
    try:
        charge(24 * (b + 1) ** 2 + 256, "source_scope")
        require(_check_graph(graph)["valid"], "D426 source generation requires an actual named tree")
        for ordinal, prior in enumerate(known):
            charge(14 * (b + 1) ** 2, "prior_source", ordinal=ordinal)
            labels = prior["labels"] if isinstance(prior.get("labels"), dict) else prior
            require(verify_certificate(graph, labels)["valid"], "A sealed source exclusion is not graceful on Q")
            values, _ = canonical_complement(labels, names, b)
            excluded.add(values)
            counts["prior_named_maps"] += 1
        applicable = core_path(graph) is not None
        if applicable:
            prepaid = 96 * (b + 1) ** 2
            charge(prepaid + 16 * (b + 1) ** 2 + 256, "D290_sweeps")
            d290_meter = ReservedSweep(prepaid)
            old_maps = sweeps(graph, d290_meter)
            require(d290_meter.work == prepaid, "D290 sweep count changed")
            for ordinal, old in enumerate(old_maps):
                charge(12 * (b + 1), "D290_map", ordinal=ordinal)
                values, flipped = canonical_complement(old["labels"], names, b)
                info = dict(method="D290", ordinal=ordinal, direction=old["direction"],
                            reverse_leaves=old["reverse_leaves"], complemented=flipped,
                            cut=(b + 1 - old["cut"]) if flipped else old["cut"])
                outcome = "UNSELECTED_LIMIT" if len(maps) == SOURCE_LIMIT else retain(values, info)
                offers.append(info | dict(outcome=outcome))
        if len(maps) < SOURCE_LIMIT and b:
            charge(12 * (b + 1) ** 2, "dfs_setup")
            index = {v: i for i, v in enumerate(names)}
            edges = tuple(sorted(tuple(sorted(index[v] for v in e)) for e in graph["edges"]))
            neighbors = [[] for v in names]
            for u, v in edges:
                neighbors[u].append(v)
                neighbors[v].append(u)
            search(edges, tuple(tuple(sorted(N)) for N in neighbors))
        if len(maps) == SOURCE_LIMIT:
            status = "SUPPLIED_TWO"
    except Cap as failure:
        reason = str(failure)
        status = "INCOMPLETE" if len(maps) < SOURCE_LIMIT else "SUPPLIED_TWO"
    return dict(maps=maps, status=status, reason=reason, cursor=interrupted, ops=spent,
                counts=dict(counts), prior_orbits=len(excluded),
                d290=dict(applicable=applicable, offers=offers),
                normalization="literal lesser maximum-edge endpoint has old rank zero")
