"""The issued D316 roster and literal reversal check."""
from pathlib import Path

from research.d310_core_edge_split.cohort import identity
from research.d314_mirror.cohort import named
from research.d315_independent.cohort import fixtures as prior_fixtures, identity_code, profile_row

OLD = (
    ("D314_MIRRORED_ODD_COMPONENTS", "8b10856387069b823cde9fc091bca00f0d81d0c0b96535b8509cab3bc8a3e5aa"),
    ("D315_INDEPENDENT_ODD_GEOMETRY", "0888a80c5f2b8093922258f01123070cd9119bf3c33163d357ec15d1e7dd888e"),
)
PROFILES = (
    [[2],[1],[],[0,2],[1]],
    [[1,1],[0],[],[2],[],[1]],
    [[0,1],[2],[],[1,1],[],[]],
    [[2],[],[0,1],[2],[],[0]],
    [[1],[2,0],[],[2],[1],[]],
    [[1,2],[],[1],[0,2],[],[1]],
)


def inspect(row, charge):
    g, rev, mapping = (row[key] for key in ("original", "reverse", "reverse_map"))
    nodes = g["vertices"]
    charge(150 * len(nodes)**2)
    edges = {frozenset(e) for e in g["edges"]}
    degree = {v: sum(v in e for e in edges) for v in nodes}
    core = {v for v in nodes if degree[v] > 1}
    actual = {e for e in edges if e <= core}
    leaves = {v: set().union(*(e - {v} for e in edges - actual if v in e)) for v in core}
    if not (len(nodes) <= 19 and len(actual) <= 12
            and core == set(row["core"]) and actual == {frozenset(e) for e in row["core_edges"]}
            and leaves == {v: set(names) for v, names in row["pools"].items()}
            and row["quotas"] == [len(leaves[v]) for v in row["core"]]
            and len(mapping) == len(nodes) == len(rev["vertices"])
            and set(mapping) == set(nodes) and set(mapping.values()) == set(rev["vertices"])
            and {frozenset(mapping[v] for v in e) for e in edges} == {frozenset(e) for e in rev["edges"]}
            and identity(g) == row["original_digest"] and identity(rev) == row["reverse_digest"]):
        raise ValueError("literal graph, core, pools or reversal")
    if "profile" in g and profile_row(row["id"], g["profile"]) != row:
        raise ValueError("literal original differs from independently reconstructed profile")


def roster(meter):
    prior = {}
    comparisons = {}
    for name, digest in OLD:
        path = Path("evidence/validation") / name / "ORIGINALS.json"
        old, seal, _ = meter.read(path, digest)
        comparisons[name] = seal
        for row in old["scheduled"] if "scheduled" in old else old["rows"]:
            code = identity_code(row["original"], meter.charge)
            prior.setdefault(code, []).append((name, row["id"], row["original_digest"]))
    rows, scheduled, skipped = [], [], []
    for number, profile in enumerate(PROFILES, 1):
        meter.charge(1500)
        row = profile_row(f"H{number}", profile)
        inspect(row, meter.charge)
        code = identity_code(row["original"], meter.charge)
        scheduled.append(row | {"unrooted_code": code})
        if code in prior:
            skipped.append(dict(id=row["id"], reason="equal unrooted tree code", same=prior[code].copy()))
        else:
            rows.append(row)
        prior.setdefault(code, []).append(("D316", row["id"], row["original_digest"]))
    return dict(rows=rows, scheduled=scheduled, skipped=skipped, comparison_sha=comparisons)


def fixtures():
    frozen = prior_fixtures()
    mixed = named("Fmixed",("u","v","w"),(("u","v"),("v","w")),(5,3,1),("u","v","w"))
    return dict(rows=frozen["rows"]+[mixed])
