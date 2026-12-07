"""Fixed, unrelated D.1 correctness and adverse controls for the actual worker."""

from itertools import combinations_with_replacement, permutations
import time

from d401_roster import checked, original, v5
from d401_work import atlas_group, edge_update, Journal, repair, reverse_map, supply
from d400_cuts import CutIndex
from lcl.verify import verify_certificate


def path(n):
    return v5.profile_graph([[] for _ in range(n)], prefix="qual-")


def zigzag(graph):
    n = len(graph["names"])
    return {v: i // 2 if i % 2 == 0 else n - 1 - i // 2 for i, v in enumerate(graph["names"])}


def verify_atlas(q, graph, deleted, f):
    target = original(graph)
    ident = checked(graph)["named"]
    idx = CutIndex(target, deleted, f, expected_graph_digest=ident)
    outcomes = {}
    for row in idx.sweep():
        outcomes[(row.placement.cuts, row.placement.slot_names)] = row
    menu = []
    for cuts in combinations_with_replacement(range(len(f) + 1), len(deleted)):
        for names in permutations(deleted):
            menu.append((cuts, names))
            f1 = {v: y + sum(c <= y for c in cuts) for v, y in f.items()}
            holes = [c + i for i, c in enumerate(cuts)]
            f1.update(zip(names, holes, strict=True))
            answer = verify_certificate(target, f1, ident)["valid"]
            hit = outcomes[(cuts, names)]
            if (hit.status == "positive") != answer:
                raise ArithmeticError("Indexed menu differs from literal independent toggle check")
    if set(outcomes) != set(menu) or len(outcomes) != idx.legal_assignment_count:
        raise ArithmeticError("Cut menu is incomplete")
    return sum(r.status == "positive" for r in outcomes.values())


def worker(row, output, pause):
    from d401_native import rpc_score
    import opencl_service
    opencl_service.score_candidates = rpc_score
    t0 = time.process_time()
    n = (12, 48, 96, 126, 128)[row["slot"] % 5]
    if pause.exists():
        return {"id": row["id"], "paused": True, "disposition": "UNVISITED"}
    q = path(n)
    f = zigzag(q)
    names = q["names"]
    rows = [f, dict(zip(names, range(n), strict=True)),
            {v: n - 1 - i for v, i in f.items()}]
    scores, telemetry = rpc_score(q, rows, gpu=True)
    expect = [n - 1 - len({abs(labels[u] - labels[v]) for u, v in q["edges"]}) for labels in rows]
    if scores != expect or not verify_certificate(original(q), f)["valid"]:
        raise ArithmeticError("Independent exact GPU score or source certificate mismatch")
    invalid = dict(f)
    invalid[names[-1]] = invalid[names[0]]
    try:
        rpc_score(q, [invalid], gpu=True)
    except ValueError:
        pass
    else:
        raise ArithmeticError("Duplicate label was accepted at GPU boundary")
    outcome = {"score": scores, "ticket": telemetry["ticket"]}
    j = Journal(output / f'{row["id"]}.jsonl', pause)
    try:
        if not pause.exists() and row["slot"] % 4 == 0:
            p = path(5)
            f0 = dict(zip(p["names"], (1, 4, 0, 2, 3), strict=True))
            adverse = reverse_map(p, f0, p["names"][:1])
            positive = reverse_map(p, f0, p["names"][-2:])
            if adverse["defect"] != {1: 1, 2: -1} or positive["defect"]:
                raise ArithmeticError("D401 reverse compression control")
            j.write("reverse_control", adverse=adverse, positive=positive)
        if not pause.exists() and row["slot"] % 4 == 1:
            p = path(4)
            f0 = zigzag(p)
            points = p["names"]
            spans = [[(points[2], "new-a")], [(points[2], "new-a"), (points[2], "new-b")],
                     [(points[0], "new-a"), (points[3], "new-b")],
                     [(points[2], "new-a"), ("new-a", "new-b")]]
            targets = []
            expected = {}
            for span in spans:
                deleted = [v for _, v in span]
                graph = {**p, "names": points + deleted, "edges": p["edges"] + span}
                positives = verify_atlas(p, graph, deleted, f0)
                if not positives:
                    raise ArithmeticError("Expected a nonempty exact small-menu control")
                ids = checked(graph)
                expected[ids["named"]] = positives
                targets.append({"graph": graph, "removed": deleted, "ids": ids, "kind": "fixture"})
            atlas_group(targets[:1], f0, 0, j)
            atlas_group(targets[1:], f0, 0, j)
            j.out.flush()
            import json
            seals = [json.loads(line) for line in j.path.read_bytes().splitlines()]
            got = {r["target"]: len(r["positives"]) for r in seals if r["type"] == "atlas"}
            if got != expected:
                raise ArithmeticError("Shared cut rows disagree with independent literal comparison")
            if row["slot"] == 1:
                from d401_work import LIMITS
                budget_start = j.counts["work"]
                before_dfs = j.counts["records_dfs_end"]
                saved_limit = LIMITS["B"]
                LIMITS["B"] = 24
                try:
                    with_lifts = supply(path(2), "B", j, seed=10)
                    next(with_lifts)
                    for name in ("work", "cut_assignments"):
                        j.counts[name] += 40_000
                    list(with_lifts)
                finally:
                    LIMITS["B"] = saved_limit
                charged = j.counts["work"] - budget_start - 40_000
                if not 0 < charged <= 24 or j.counts["records_dfs_end"] != before_dfs + 1:
                    raise ArithmeticError("Dependent geometry changed the independent source budget")
                j.write("source_budget_control", synthetic_dependent_units=40_000,
                        charged_source=charged, reached_dfs=True)

        if not pause.exists() and row["slot"] % 4 == 2:
            base = {"names": ["x", "y", "r", "s"], "edges": [["x", "y"], ["x", "r"], ["x", "s"]],
                    "spine": ["x", "y"]}
            f0 = {"x": 0, "y": 3, "r": 1, "s": 2}
            from d401_roster import moved
            edit = [("r", "x", "y"), ("s", "x", "y")]
            receipts = []
            for edits in [[edit[0]], [edit[1]], edit]:
                graph = moved(base, edits)
                receipts.append(edge_update(base, {"changes": edits, "graph": graph, "ids": checked(graph)}, f0))
            if [r["defect"] for r in receipts] != [1, 1, 0]:
                raise ArithmeticError("Two adverse receipts did not cancel")
            j.write("edit_control", receipts=receipts)
        if not pause.exists() and row["slot"] % 4 == 3:
            # One fixed nongraceful alphabet, bounded actual stock move cursor.
            labels = dict(zip(names, range(n), strict=True))
            for _ in repair(q, labels, 32, j, "fixture", 0):
                pass
        if n == 126 and not pause.exists():
            h = {**q, "names": q["names"] + ["max-a", "max-b"],
                 "edges": q["edges"] + [[names[0], "max-a"], ["max-a", "max-b"]]}
            ident = checked(h)["named"]
            idx = CutIndex(original(h), ("max-a", "max-b"), f, expected_graph_digest=ident)
            for cut in (0, 62, 126):
                outcomes = list(idx.sweep(first_row=cut, stop_row=cut + 1))
                assert len(outcomes) == 2 * (127 - cut)
                for hit in (outcomes[0], outcomes[-1]):
                    cuts = hit.placement.cuts
                    labels = {v: y + sum(c <= y for c in cuts) for v, y in f.items()}
                    labels.update(zip(hit.placement.slot_names, hit.holes, strict=True))
                    if verify_certificate(original(h), labels, ident)["valid"] != (hit.status == "positive"):
                        raise ArithmeticError("Order 128 spot-check mismatch")
            j.write("order128_control", source=126, rows=[0, 62, 126])
        # Keep independent workers available during startup so that the native
        # concurrent guard and delayed orderly stop are actually exercised.
        time.sleep(0.7)
    finally:
        j.write("fixture_control", **outcome, paused=pause.exists())
        j.out.close()
    return {"id": row["id"], "control": outcome, "paused": pause.exists(),
            "cpu_seconds": time.process_time() - t0}
