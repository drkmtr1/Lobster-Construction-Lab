"""Disjoint controls for exact named traversal, accounting and witness capture."""
from itertools import permutations

from lcl.verify import verify_certificate
from research.d310_core_edge_split.cohort import graph, identity
from research.d320_direct_classes.cohort import need
from research.d325_separator_ownership.cohort import adjacency
from research.d325_separator_ownership.search import Budget

from .cohort import make_row, path_row
from .model import membership
from .search import Traversal, witness


def synthetic(key, edges, charge, lone=None):
    names = {v for edge in edges for v in edge} if edges else {lone}
    node = graph(sorted(names), edges)
    return make_row(key, node, node, dict(zip(sorted(names), sorted(names), strict=True)), charge)


def roster(charge):
    chain = [("r", "u"), ("u", "p"), ("u", "q"), ("u", "s"),
             ("r", "v"), ("v", "t"), ("r", "a"), ("r", "b"), ("r", "c")]
    pair = [("r", "u"), ("r", "z"), *(( "u", leaf) for leaf in "abcde")]
    star = [("r", v) for v in "abc"]
    return {"rows": [synthetic("singleton", [], charge, lone="z"),
                     path_row("edge", 2, charge), path_row("path", 5, charge),
                     synthetic("star", star, charge), synthetic("short", chain, charge),
                     synthetic("dyadic", pair, charge)]}


def rejected(operation, message):
    try:
        operation()
    except ValueError as exc:
        need(message in str(exc), "exact expected rejection")
    else:
        raise ValueError("expected adverse " + message)


def direct_choices(reference, pool, adj, charge):
    def same(u, v):
        return u == v or (len(adj[u]) == len(adj[v]) == 1 and adj[u] == adj[v])

    def walk(before, rest):
        charge(24)
        if not rest:
            return True
        match = reference[before]
        return ((same(match, rest[0]) and walk(before + 1, rest[1:])) or
                (same(match, rest[-1]) and walk(before + 1, rest[:-1])))

    return walk(0, tuple(pool))


def fixed(meter, data):
    budget = Budget(meter, 99_800, 19_100_000, 55, 110, 99_000)
    rows = {r["id"]: r for r in data["rows"]}
    mark_counts = {"setup": 0, "state": 0, "transition": 0}

    def mark(kind, count, coordinate=()):
        budget.charge(60 + 18 * count)
        mark_counts[kind] += count

    one = rows["singleton"]
    two = rows["edge"]
    checks = {"singleton": witness(one, {"z": 0}, budget),
              "edge": witness(two, {"p0": 0, "p1": 1}, budget)}
    need(not one["roots"] and not two["roots"], "elementary originals without nonleaf roots")
    star = rows["star"]
    star_labels = {"r": 0, "a": 1, "b": 2, "c": 3}
    checks["star"] = witness(star, star_labels, budget)
    for branch in star["roots"]["r"]:
        for mode in ("F", "B", "C"):
            need(membership(branch["orders"][mode], [branch["first"]], adjacency(star["original"]), mark),
                 "every mode on direct actual branch")

    path = rows["path"]
    p_adj = adjacency(path["original"])
    gentle = dict(zip((f"p{i}" for i in range(5)), (4, 0, 3, 1, 2), strict=True))
    checks["D281"] = witness(path, gentle, budget)
    for branch in path["roots"]["p1"]:
        pool = sorted(branch["parents"], key=gentle.__getitem__)
        need(membership(branch["orders"]["F"], pool, p_adj, mark), "actual caterpillar endpoint F")
    flipped = {v: 4-x for v, x in gentle.items()}
    checks["complement"] = witness(path, flipped, budget)
    need(flipped["p0"] == 0 and "p0" not in path["roots"] and flipped["p1"] == 4,
         "complement toggles exact anchored endpoints and preserves nonleaf boundary")

    short = rows["short"]
    labels = {"r": 0, "u": 3, "p": 8, "q": 5, "s": 2,
              "v": 9, "t": 1, "a": 4, "b": 6, "c": 7}
    checks["short"] = witness(short, labels, budget)
    adj = adjacency(short["original"])
    branches = {b["first"]: b for b in short["roots"]["r"]}
    b_short = {}
    for root_neighbor in ("u", "v"):
        branch = branches[root_neighbor]
        pool = sorted(branch["parents"], key=labels.__getitem__)
        out = membership(branch["orders"]["B"], pool, adj, mark)
        need(out is not None, "B at both actual short branches")
        b_short[root_neighbor] = out
    first = branches["u"]
    pool = sorted(first["parents"], key=labels.__getitem__)
    need(all(membership(first["orders"][mode], pool, adj, mark) is None for mode in ("F", "C"))
         and b_short["u"]["transport"]["u"] == "u"
         and any(u != v for u, v in b_short["u"]["transport"].items()), "interior center and actual siblings")
    checks["short_B_reconstruction"] = b_short

    n = 0
    for placement in permutations(first["parents"]):
        budget.attempt(final=True)
        for mode, reference in first["orders"].items():
            result = membership(reference, placement, adj, mark)
            need(bool(result) == direct_choices(reference, placement, adj, budget.charge),
                 "independent endpoint direct-choice agreement")
            n += 1
    rejects = ("p", "t", "a")
    need(membership(rejects, ("t", "p", "a"), adj, mark) is None
         and not direct_choices(rejects, ("t", "p", "a"), adj, budget.charge),
         "leaves at distinct physical hosts are not interchangeable")
    rejected(lambda: membership(("p", "t", "t"), ("t", "p", "a"), adj, mark),
             "actual branch reference permutation")
    checks["direct_oracle_checks"] = n
    checks["failed_transition"] = {"reference": rejects, "pool": ["t", "p", "a"]}

    rdyadic = rows["dyadic"]
    actual = next(data for data in rdyadic["roots"]["r"] if data["first"] == "u")
    need([x["trial"] for x in actual["trials"]] == [1, 2, 0]
         and actual["source"]["a"] == [3, 8] and actual["source"]["b"] == [5, 8]
         and actual["source"]["c"] == [7, 16] and actual["source"]["d"] == [9, 16]
         and actual["source"]["e"] == [1, 2], "literal rejected dyadic replay and half-step")
    checks["dyadic"] = actual

    moved = [("v", "p") if set(e) == {"u", "p"} else e for e in short["original"]["edges"]]
    other = graph(short["original"]["vertices"], moved)
    budget.charge(4500)
    need(not verify_certificate(other, labels, identity(other))["valid"]
         and not verify_certificate(short["original"], labels, identity(other))["valid"]
         and not verify_certificate(short["original"], labels | {"p": 5}, short["original_digest"])["valid"],
         "wrong physical host, wrong original and repeated resource reject")
    post_capture = witness(short, labels, budget)
    labels.pop("p")
    need(post_capture["labels"]["p"] == 8 and post_capture == checks["short"],
         "D325 immutable original/reversal capture after caller mutation")
    checks["checked_adverses"] = ["wrong host", "wrong original", "repeat", "changed caller after witness"]

    paired = Traversal(path, budget)
    paired.values = dict(zip((f"p{i}" for i in range(5)), (3, 0, 4, 2, 1), strict=True))
    paired.complete()
    need(all(set(paired.roots[root]["positives"]) == {"E", "F", "B", "C", "W"}
             for root in ("p1", "p2")), "actual complete-label path retains both nonleaf orientations")
    checks["dual_eligible_anchor"] = {"p1": paired.roots["p1"]["positives"]["W"],
                                      "p2": paired.roots["p2"]["positives"]["W"]}
    complete_budget = Budget(meter, 10_000, 3_000_000, 30, 60, 1_000)
    integrated = Traversal(path, complete_budget).execute()
    need(integrated["status"] in ("PROVISIONAL_COMPLETED", "PROVISIONAL_SATURATED")
         and all(integrated["union"].values()), "bounded exact integrated fixed positive")
    checks["integrated_traversal"] = {"status": integrated["status"],
                                       "counts": integrated["counts"].copy(), "dp": integrated["dp"]}

    tiny = Budget(meter, 2, 500_000, 12, 18)
    result = Traversal(path, tiny).execute()
    need(result["status"] == "INCOMPLETE" and result["counts"]["generated"] == 2
         and result["cursor"]["stage"] == "assignment" and result["cursor"]["assigned"],
         "exact unattempted assignment on prospective cap")
    checks["soft_cap"] = result["cursor"]
    return {"science_starts": 0, "fixture_groups": 14, "controls": checks,
            "dp": mark_counts, "states": budget.counts["generated"] + complete_budget.counts["generated"] +
            tiny.counts["generated"]}
