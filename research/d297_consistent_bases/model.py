"""Frozen named parity bases and exact equal-palette restoration."""

from collections import Counter
from fractions import Fraction
from math import isqrt

from lcl.model import graph_digest
from research.d293_compact_spectrum.model import graph_row, need


def original(case, names, edge_codes, root, odd, extra=True, root_quota=None):
    names = list(names)
    edges = [list(edge) for edge in edge_codes.split()]
    odd = list(odd)
    degree = Counter(v for edge in edges for v in edge)
    quota = {v: 1 if v in odd else 2 if degree[v] == 1 else 0 for v in names if v != root}
    if extra:
        quota[next(iter(quota))] += 2
    s, k = len(edges), len(odd)
    b = s + k
    other = sum(quota.values())
    even = other - k
    quota[root] = root_quota if root_quota is not None else ((2*(b+s)-1)*(s+other) if even else s)
    need(all(v != root and v in quota and quota[v] % 2 for v in odd), "exact actual parity")
    pools = {v: [f"leaf:{v}:{j}" for j in range(1, quota[v]+1)] for v in names}
    retained = {v: pools[v][0] for v in odd}
    base = dict(vertices=names+list(retained.values()), edges=edges+[[v, leaf] for v, leaf in retained.items()])
    full = dict(vertices=names+[leaf for v in names for leaf in pools[v]],
                edges=edges+[[v, leaf] for v in names for leaf in pools[v]])
    row = graph_row(case, full)
    need(row["core"] == names and row["leaf_pools"].keys() == pools.keys()
         and all(set(row["leaf_pools"][v]) == set(pools[v]) for v in names), "literal original nonleaf core")
    need(even >= 0 and even % 2 == 0 and len(base["edges"]) == b, "even nonroot remainder")
    return dict(row=row, base=base, digest=graph_digest(base), root=root, retained=retained,
                quotas=quota, pools=pools, s=s, b=b, other=other, even=even, cap=b+s)


def registry():
    return {"rows": [
        original("A", "01234", "01 12 23 34", "2", "0134", extra=False),
        original("B", "012345", "01 02 03 34 45", "1", ""),
        original("C", "012345", "01 02 03 34 45", "1", "0245"),
        original("D", "rtabce", "rt ra rb tc te", "a", "rbce"),
        original("E", "01234567", "01 12 23 14 15 26 37", "4", "01267"),
    ]}


def consistent(base, root, f, cap=None, charge=lambda _: None):
    names = base["vertices"]
    charge(2*len(names) + len(base["edges"]) + 1)
    if (set(f) != set(names) or type(f[root]) is not int or f[root] != 0
            or any(type(f[v]) is not int or f[v] <= 0 for v in names if v != root)
            or len(set(f.values())) != len(names) or (cap is not None and max(f.values()) > cap)):
        return False
    weights = sorted(abs(f[u]-f[v]) for u, v in base["edges"])
    return weights == sorted(f[v] for v in names if v != root)


def spectra(graph, labels, charge):
    charge(len(graph["vertices"])+len(graph["edges"]))
    return sorted(abs(labels[u]-labels[v]) for u, v in graph["edges"])


def reconstruct(spec, f, charge):
    row, root = spec["row"], spec["root"]
    need(consistent(spec["base"], root, f, charge=charge), "consistent base required")
    b, even = spec["b"], spec["even"]
    d = 2*(b+even) if even else 1
    m = row["order"]-1
    need(d*max(f.values()) <= m, "original capacity")
    charge(2*len(f)+1)
    labels = {v: d*x for v, x in f.items()}
    used = set(labels.values())
    receipts = []
    for host, pool in spec["pools"].items():
        if host == root:
            continue
        missing = [v for v in pool if v not in labels]
        charge(len(pool)+1)
        need(len(missing) % 2 == 0, "actual even leaf remainder")
        height = labels[host]
        candidates = iter(range(1, height//2)) if missing else iter(())
        for first, second in zip(missing[::2], missing[1::2]):
            for x in candidates:
                charge(1)
                y = height-x
                if x not in used and y not in used:
                    used.update((x,y))
                    labels[first], labels[second] = x, y
                    receipts.append([host, first, second, x, y])
                    break
            else:
                raise ValueError("actual reflected pair capacity")
    charge(m+1)
    residual = [x for x in range(1, m+1) if x not in used]
    names = spec["pools"][root]
    need(len(residual) == len(names), "exact root quota")
    labels.update(zip(names, residual))
    reverse = {row["reverse_map"][v]: x for v, x in labels.items()}
    return dict(base_labels=f, base_max=max(f.values()), scale=d, pairs=receipts,
                root_receipts=[[v, x] for v, x in zip(names, residual)],
                labels=labels, weights=spectra(row["graph"], labels, charge),
                reverse_labels=reverse, reverse_weights=spectra(row["reversed"], reverse, charge))


def integer_point(rows, rhs, charge):
    """Exact small fixture exercise of the tight-row determinant construction."""
    n = len(rows)
    need(len(rhs) == n and all(len(row) == n for row in rows), "square tight constraints")
    charge(n*(n+1))
    tableau = [[Fraction(x) for x in row]+[Fraction(y)] for row,y in zip(rows,rhs)]
    determinant = Fraction(1)
    for col in range(n):
        charge(n-col)
        pivot = next((i for i in range(col,n) if tableau[i][col]), None)
        if pivot is None:
            return None
        if pivot != col:
            tableau[col],tableau[pivot] = tableau[pivot],tableau[col]
            determinant = -determinant
        factor = tableau[col][col]
        determinant *= factor
        tableau[col] = [x/factor for x in tableau[col]]
        charge(n+1)
        for i in range(n):
            if i != col:
                coefficient = tableau[i][col]
                charge(n+1)
                tableau[i] = [x-coefficient*y for x,y in zip(tableau[i],tableau[col])]
    magnitude = abs(determinant)
    solution = [row[-1]*magnitude for row in tableau]
    need(magnitude.denominator == 1 and all(x.denominator == 1 for x in solution)
         and all(abs(x) <= isqrt(5**n) for x in solution), "exact numerator scaling")
    return int(magnitude), [int(x) for x in solution]
