"""Independently check D433 shell and reconstructed original certificates."""
from collections import Counter

from d430_engine import edge, require, same_graph
from lcl.verify import verify_certificate


def rows_for(graph, labels, cut, n):
    rows = []
    for u, v in graph["edges"]:
        a, b = sorted((labels[u], labels[v]))
        crossing = a < cut <= b
        raw = b - a
        rows.append(dict(edge=edge(u, v), raw=raw, crossing=crossing,
                         compensated=raw if crossing else raw-n))
    return sorted(rows, key=lambda row: row["edge"])


def chain_defects(rows, n):
    corrected = {r["compensated"] for r in rows if not r["crossing"]}
    runs = []
    for first in sorted(corrected):
        if first-n in corrected:
            continue
        j = first
        chain = []
        while j in corrected:
            chain.append(j)
            j += n
        runs.append(dict(corrected=chain, missing=first, duplicate=j))
    return runs


def alpha_certificate(graph, witness, donor=None):
    labels = witness["labels"]
    cut = witness["cut"]
    m = len(graph["edges"])
    require(type(cut) is int and 1 <= cut <= m+1, "Invalid alpha cut")
    checked = verify_certificate(graph, labels)
    require(checked["valid"] and all(min(labels[u], labels[v]) < cut <= max(labels[u], labels[v])
                                    for u, v in graph["edges"]), "Independent alpha palette check failed")
    require(donor is None or labels[donor] == cut-1, "Actual donor is not the largest low label")
    return dict(graph_digest=checked["graph_digest"],cut=cut,
                lower=sorted(v for v in labels if labels[v] < cut), alpha=True)


def graft_certificate(shell, donor, n, original, labels, *, strict):
    require(type(n) is int and n >= 1 and original["n"] == n, "Wrong actual inner order")
    inner = original["inner"]
    center = inner["center"]
    inner_labels = inner["labels"]
    inner_check = verify_certificate(inner["graph"], inner_labels)
    require(inner_check["valid"] and inner_labels[center] == n-1 and len(inner_labels) == n,
            "Independent inner extreme-root certificate failed")
    m = len(shell["edges"])
    bound = set(shell["vertices"])
    require(donor in labels and donor in bound and set(labels) == bound and
            all(type(t) is int for t in labels.values()) and set(labels.values()) == set(range(m+1)),
            "Shell labels changed actual names or vertex inventory")
    expected = dict(vertices=sorted([*shell["vertices"], *inner["graph"]["vertices"]]),
                    edges=sorted([*(edge(*e) for e in shell["edges"]),
                                  *(edge(*e) for e in inner["graph"]["edges"]), edge(donor, center)]))
    require(set(inner["graph"]["vertices"]).isdisjoint(bound) and
            edge(*original["bridge"]) == edge(donor, center) and same_graph(original["graph"], expected),
            "Original or actual graft incidence changed")
    cut = labels[donor]+1
    rows = rows_for(shell, labels, cut, n)
    r = sum(not v["crossing"] for v in rows)
    raw = sorted(v["raw"] for v in rows)
    corrected = sorted(v["compensated"] for v in rows)
    moment = sum(raw) - m*(m+1)//2
    require((r > 0 if strict else r == 0) and moment == n*r and
            corrected == list(range(1, m+1)), "Compensated shell spectrum, moment or strictness failed")
    cap = max(0,max(cut-1,m-cut)-n)
    require(r <= cap, "Noncrossing capacity failed")
    runs = chain_defects(rows,n)
    actual_counts = Counter(raw)
    require([x for x in range(1,m+1) if not actual_counts[x]] == sorted(run["missing"] for run in runs)
            and sorted(x for x in actual_counts if actual_counts[x] > 1) == sorted(run["duplicate"] for run in runs)
            and all(count <= 2 for count in actual_counts.values()), "Raw spectrum and residue chains disagree")
    result = {name: value+n*(value >= cut) for name,value in labels.items()}
    result.update({name: cut+value for name,value in inner_labels.items()})
    checked = verify_certificate(original["graph"], result)
    require(checked["valid"], "Independent actual original-target checker rejected graft")
    return dict(shell_labels=labels,cut=cut,n=n,donor=donor,bridge=list(original["bridge"]),
                side_low=sorted(v for v in labels if labels[v] < cut),rows=rows,
                raw=raw,compensated=corrected,noncrossing=r,capacity=cap,moment=moment,runs=runs,
                inner=inner,original_labels=result,original_digest=checked["graph_digest"])

