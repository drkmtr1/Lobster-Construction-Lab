"""D307 frozen original/reversal graphs and width-independent retained trees."""

from research.d293_compact_spectrum.model import need
from research.d305_consistent_band_supply.cohort import literal


FACES = (
    ("X1", (), (2, 0, 0, 0, 2), ("v0", "v4")),
    ("X2", (), (2, 0, 1, 0, 2), ("v0", "v4")),
    ("X3", ("a",), (2, 0, 0, 0, 2, 1), ("v0", "v4")),
    ("X4", ("a0", "a1"), (1, 0, 0, 0, 2, 1, 2), ("v0", "v4", "a0")),
)
SPINE = ("v0", "v1", "v2", "v3", "v4")


def literal_branch(key, core, edges, spine, listed, grow, r, m, charge):
    s = len(edges)
    q = list(listed)
    q[core.index(r)] += m - s - sum(listed)
    need(q[core.index(r)] >= listed[core.index(r)] > 0 and
         (q[core.index(r)] - listed[core.index(r)]) % 2 == 0, "actual positive root minimum and parity")
    spec = literal(key, core, edges, spine, r, q, 64, charge)
    pools = spec["goals"][0]["pools"]
    charge(len(core) + s + 2 * sum(q[v] for v in range(len(core)) if core[v] != r))
    vertices = [*core, *(leaf for u in core if u != r for leaf in pools[u])]
    retained_edges = [list(e) for e in edges] + [[u, leaf] for u in core if u != r for leaf in pools[u]]
    return spec | dict(growing=list(grow), listed=list(listed),
                       retained=dict(vertices=vertices, edges=retained_edges, b=len(retained_edges)))


def freeze(charge):
    result = []
    for key, extra, listed, roots in FACES:
        names = SPINE + extra
        edges = tuple(zip(SPINE[:-1], SPINE[1:], strict=True)) + tuple(("v2", v) for v in extra)
        m = 1024 + (len(edges) + sum(listed)) % 2
        branches = [literal_branch(key + "-" + r, names, edges, SPINE, listed, roots, r, m, charge) for r in roots]
        result.append(dict(key=key, branches=branches))
    return result


def fixed_rows(charge):
    path = ("r", "p", "u", "t")
    triple = ("r", "p", "t")
    out = {}
    for m in (96, 97, 1024):
        key = "F" + str(m)
        q = (1 + (m % 2 == 1), 0, 0, 2)
        out[key] = literal_branch(key, path, tuple(zip(path[:-1], path[1:], strict=True)), path,
                                  q, ("r", "t"), "r", m, charge)
    for m, quotas in ((126, (117, 0, 0, 6)), (129, (120, 0, 0, 6))):
        out["F" + str(m)] = literal("F" + str(m), path, tuple(zip(path[:-1], path[1:], strict=True)), path,
                                     "r", quotas, 5, charge)
    out["P3"] = literal_branch("P3", triple, (("r", "p"), ("p", "t")), triple,
                               (2, 0, 1), ("r", "t"), "r", 97, charge)
    out["OddPath"] = literal_branch("OddPath", ("r", "v", "t", "a"), (("r", "v"), ("v", "t"), ("v", "a")),
                                    ("r", "v", "t"), (2, 0, 2, 1), ("r", "t"), "r", 96, charge)
    out["TwoOffPath"] = literal_branch(
        "TwoOffPath", ("r", "p", "u", "v", "a", "b", "t"),
        (("r", "p"), ("t", "p"), ("p", "u"), ("p", "v"), ("u", "a"), ("v", "b")),
        ("a", "u", "p", "v", "b"), (1, 1, 0, 0, 1, 1, 1), ("r", "t"), "r", 97, charge)
    return out


def barriers(spec, charge):
    """Return actual blocked names and the connected components of the analytical deletion."""
    graph = {v: [] for v in spec["core"]}
    q = dict(zip(spec["core"], spec["listed"], strict=True))
    for u, v in spec["edges"]:
        charge(2)
        graph[u].append(v)
        graph[v].append(u)
    blocked = {v for v in graph if q[v] == 0 and len(graph[v]) % 2 == 0}
    seen = set(blocked)
    components = []
    for v in graph:
        charge()
        if v not in seen:
            row = [v]
            seen.add(v)
            for u in row:
                charge(1 + len(graph[u]))
                for w in graph[u]:
                    if w not in seen:
                        seen.add(w)
                        row.append(w)
            components.append(row)
    return sorted(blocked), components
