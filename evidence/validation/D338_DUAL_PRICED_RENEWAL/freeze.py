"""Freeze named originals and reflected-spine graphs before making their seeds."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "D337_CORE_FIBER_REPAIR"
sys.path.insert(0, str(PREVIOUS))
from fiber import make_case, read, require, save, seed_projection, sha, verifier

PROFILES = {
    "A": (6, {}, {f"p{i}": 1 for i in range(6)}, 12),
    "B": (4, {"a": 0, "b": 1, "c": 3}, {"a": 2, "b": 1, "c": 1, "p1": 1, "p2": 1}, 13),
    "C": (5, {"a": 1, "b": 3}, {"p0": 1, "p4": 2, "a": 1, "b": 1, "p2": 1}, 13),
    "D": (6, {"a": 1, "b": 4}, {"p0": 1, "p5": 1, "a": 2, "b": 2}, 14),
}


def originals():
    check = verifier()
    rows = []
    for key, (length, attachments, quotas, order) in PROFILES.items():
        spine = [f"p{i}" for i in range(length)]
        core_edges = list(map(list, zip(spine, spine[1:])))
        core_edges.extend([spine[i], name] for name, i in attachments.items())
        names = spine + sorted(attachments)
        vertices = names + [f"leaf:{host}:{i}" for host in sorted(quotas)
                            for i in range(quotas[host])]
        edges = core_edges + [[host, f"leaf:{host}:{i}"] for host in sorted(quotas)
                              for i in range(quotas[host])]
        original = {"vertices": vertices, "edges": edges}
        reverse_centers = dict(zip(sorted(attachments), sorted(attachments, reverse=True), strict=True))
        rev = dict(zip(spine, reversed(spine), strict=True)) | reverse_centers
        for host in quotas:
            for i in range(quotas[host]):
                rev[f"leaf:{host}:{i}"] = f"leaf:{rev[host]}:{i}"
        reverse = {"vertices": [rev[v] for v in vertices], "edges": [[rev[x], rev[y]] for x, y in edges]}
        row = {"id": key, "original": original, "reverse": reverse, "reversal": rev,
               "digest": check.verify_graph(original)["graph_digest"],
               "reverse_digest": check.verify_graph(reverse)["graph_digest"]}
        case = make_case(row, check)
        require(case["m"] + 1 == order and case["core"] == tuple(sorted(names)) and
                tuple(quotas.get(v, 0) for v in case["core"]) == case["quota"] and
                sum(case["quota"]) == 6, "INCORRECT_PHYSICAL_CORE_OR_QUOTA")
        rows.append(row | {"core": case["core"], "quota": case["quota"], "degrees": case["degrees"],
                           "order": order, "leaf_count": 6})
    return {"rows": rows}


def seeds():
    path = HERE / "ORIGINALS.json"
    original = read(path)
    require(original == read_literal_originals(), "ORIGINAL_FREEZE_CHANGED")
    rows = []
    check = verifier()
    for row in original["rows"]:
        case = make_case(row, check)
        directions = []
        for direction in (0, 1):
            h = seed_projection(case, direction)
            vmax = h.index(max(h))
            if direction == 0:
                require(case["quota"][vmax] > 0 and case["degrees"][vmax]-case["quota"][vmax] == 1,
                        "FIRST_SWEEP_MAX_NOT_POSITIVE_CORE_LEAF")
            directions.append({"core": h, "psi": sum(q*x for q, x in zip(case["quota"], h, strict=True))})
        rows.append({"id": row["id"], "graph_digest": row["digest"], "directions": directions})
    return {"originals_sha256": sha(path), "rows": rows}


def read_literal_originals():
    import json
    return json.loads(json.dumps(originals()))


if __name__ == "__main__":
    if sys.argv[1:] == ["graphs"]:
        save(HERE / "ORIGINALS.json", originals())
    elif sys.argv[1:] == ["seeds"]:
        save(HERE / "SEEDS.json", seeds())
    else:
        raise ValueError("expected graphs or seeds")
