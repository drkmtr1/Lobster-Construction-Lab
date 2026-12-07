"""Retained-only verification. No V5 search, generation, lift or scorer imports."""

from argparse import ArgumentParser
import base64
from collections import Counter, defaultdict
import hashlib
from itertools import combinations_with_replacement
import json
from pathlib import Path
import sys
import zlib

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_certificate

NAMES = ["retained_collision", "inner_weight_reject", "host_reject", "positive"]


def check(g, f, expected=None):
    certificate = verify_certificate({"vertices": g["names"], "edges": g["edges"]}, f, expected)
    assert certificate["valid"], certificate
    return certificate["edge_differences"]


def lift(target, source, cuts, ordered):
    holes = [c + i for i, c in enumerate(cuts)]
    f = {v: y + sum(c <= y for c in cuts) for v, y in source.items()}
    f.update(zip(ordered, holes, strict=True))
    g = target["graph"]
    return f, holes, [abs(f[u] - f[v]) for u, v in g["edges"]]


def literal_key(g, removed, end):
    deleted = set(removed)
    old = {v: x for v, x in end.items() if v not in deleted}
    return {"names": [v for v in g["names"] if v in old],
            "edges": [(u, v) for u, v in g["edges"] if u in old and v in old]}, old


def reverse(g, label, event):
    sub, old = literal_key(g, event["omitted"], label)
    removed = sorted(label[v] for v in event["omitted"])
    f = {v: x - sum(a < x for a in removed) for v, x in old.items()}
    weights = [abs(f[u] - f[v]) for u, v in sub["edges"]]
    counts = Counter(weights)
    defect = {str(w): counts[w] - 1 for w in range(1, len(weights) + 1) if counts[w] != 1}
    assert weights == event["compressed_weights"] and defect == event["defect"]
    if not defect:
        check(sub, f)
    return f


def movement(g, event):
    f = event["start_labels"].copy()
    prev = len(g["edges"]) - len({abs(f[u] - f[v]) for u, v in g["edges"]})
    for move in event["moves"]:
        old = f.copy()
        for cycle in move["cycles"]:
            for i, v in enumerate(cycle):
                f[v] = old[cycle[i - 1]]
        next_ = len(g["edges"]) - len({abs(f[u] - f[v]) for u, v in g["edges"]})
        assert move["before_defect"] == prev and move["defect"] == next_
        prev = next_
    assert f == event["labels"] and prev == event["defect"]


def read_job(root, job):
    g = job["graph"]
    role = job["branch"]
    path = root / (job["id"] + ".jsonl")
    local = {"id": job["id"], "branch": role, "order": job["order"], "family": job["family"]}
    if not path.is_file():
        return local | {"status": "UNVISITED"}
    data = path.read_bytes()
    events = [json.loads(line) for line in data.splitlines()]
    seal = events[-1]
    assert seal["type"] == "seal" and seal["id"] == job["id"]
    assert events[0]["graph"] == job["ids"]
    assert json.loads((root / (job["id"] + ".seal.json")).read_bytes())["counts"] == seal["counts"]
    maps = {}
    retained = Counter()
    contrasts = defaultdict(list)
    samples = {}
    matrix = {}
    atlas_scope = {}
    fixed = defaultdict(dict)
    phase_events = defaultdict(Counter)
    method = {}
    targets = {t["ids"]["named"]: t for t in job.get("targets", [])}
    edits = {t["ids"]["named"]: t for t in job.get("variants", [])}
    candidates = {k: Counter() for k in ("reverse", "compatible", "edit", "repair")}
    for event in events[1:-1]:
        t = event["type"]
        if t == "start" and event["result"] and event["result"]["graceful"]:
            check(g, event["result"]["labels"], job["ids"]["named"])
            retained["start_positives"] += 1
        elif t == "map":
            index = event["map_index"]
            maps[index] = event["labels"]
            method[index] = next(iter(event["ancestry"]))
            check(g, maps[index], job["ids"]["named"])
            retained["maps"] += 1
        elif t == "reverse":
            assert role == "A" and event["lineage"] == "TARGET_DERIVED" and event["omitted"] in job["deletions"]
            key = tuple(event["omitted"])
            positive = not event["defect"]
            candidates["reverse"][event["kind"]] += 1
            candidates["reverse"][event["kind"] + ":graceful"] += int(positive)
            contrasts[key].append((event["map_index"], positive))
            choice = ("positive" if positive else "adverse") + ":" + event["kind"]
            if positive or choice not in samples:
                comp = reverse(g, maps[event["map_index"]], event)
                retained["graceful_compressions" if positive else "adverse_compressions"] += 1
                samples.setdefault(choice, {"record": event, "target_labels": maps[event["map_index"]],
                                             "compressed": comp})
        elif t == "cut_row":
            assert role == "B"
            target = targets[event["target"]]
            k, row = len(target["removed"]), event["row"]
            expected_rows = len(g["names"]) + 1
            width = 1 if k == 1 else 2 * (expected_rows - row)
            assert 0 <= row < expected_rows
            mkey = event["target"], event["map_index"]
            grouped = matrix.setdefault(mkey, {"next": 0, "hits": [], "exposure": 0})
            assert row == grouped["next"]
            grouped["next"] += 1
            palette = zlib.decompress(base64.b64decode(event["matrix"], validate=True))
            assert len(palette) == 3 * width
            ordered = sorted(target["removed"])
            slots = (ordered, ordered[::-1]) if k == 2 else (ordered,)
            cut_cells = [(row, j) for j in range(row, expected_rows)] if k == 2 else [(row,)]
            for i in range(width):
                status,u,v = palette[3*i:3*i+3]
                name = NAMES[status]
                missing = tuple(x for x in (u,v) if x)
                assert len(missing) == (0 if status == 0 else k)
                candidates["compatible"][target["kind"] + ":" + name] += 1
                choice = f"{target['kind']}:{name}"
                if status == 3 or choice not in samples:
                    f, holes, weights = lift(target, maps[event["map_index"]],
                                            cut_cells[i//k], slots[i%k])
                    old_graph, _ = literal_key(target["graph"], target["removed"], f)
                    old_weights = {abs(f[a]-f[b]) for a,b in old_graph["edges"]}
                    if status == 0:
                        assert len(old_weights) != len(old_graph["edges"])
                    else:
                        assert missing == tuple(sorted(set(range(1,len(weights)+1)) - old_weights))
                    if status == 3:
                        check(target["graph"], f, event["target"])
                        grouped["hits"].append(grouped["exposure"] + i)
                        retained["target_positives"] += 1
                    else:
                        assert not verify_certificate(
                            {"vertices": target["graph"]["names"], "edges": target["graph"]["edges"]}, f
                        )["valid"]
                        retained["adverse_cuts"] += 1
                    samples.setdefault(choice, {"target": event["target"], "map": event["map_index"],
                                               "cuts": cut_cells[i//k], "holes": holes, "missing": missing,
                                               "ordinal": grouped["exposure"] + i, "slot_names": slots[i%k],
                                               "target_labels": f, "weights": weights})
            grouped["exposure"] += width
        elif t == "atlas":
            key = event["target"], event["map_index"]
            grouped = matrix[key]
            assert grouped["hits"] == event["positives"] and grouped["exposure"] == event["total"]
            atlas_scope.setdefault(event["map_index"], []).append(
                {"target": event["target"], "kind": event["kind"], "hits": len(grouped["hits"])})
            retained["complete_target_menus"] += 1
        elif t == "transport_maps":
            assert len(event["labels"]) <= 4
            base_maps = event["labels"]
        elif t == "edit":
            variant = edits[event["variant"]]
            f = base_maps[event["map_index"]]
            delta = Counter()
            delta.update(abs(f[u]-f[v]) for u,v in variant["graph"]["edges"])
            delta.subtract(abs(f[u]-f[v]) for u,v in g["edges"])
            assert {str(w): d for w,d in delta.items() if d} == event["delta"]
            candidates["edit"]["tested"] += 1
            candidates["edit"]["graceful"] += int(event["defect"] == 0)
            fixed[event["map_index"]][len(variant["changes"]), event["variant"]] = event
            if not event["defect"]:
                check(variant["graph"], f, event["variant"])
                retained["edit_positives"] += 1
            if not event["defect"] or "adverse_edit" not in samples:
                samples.setdefault("edit_positive" if not event["defect"] else "adverse_edit", event | {"labels": f})
        elif t == "edit_start":
            variant, arm = event["phase"].split(":")
            assert variant in edits and arm in ("inherited","independent")
            phase_events[event["phase"]]["seeds"] += 1
            if event["graceful"]:
                check(edits[variant]["graph"], event["labels"], variant)
                retained["graceful_edited_starts"] += 1
                phase_events[event["phase"]]["graceful_start"] += 1
        elif t == "repair_end":
            phase_events[event["phase"]]["raw_attempts"] += event["attempts"]
        elif t == "repair_event":
            phase = event["phase"]
            target = edits[phase.split(":")[0]] if ":" in phase else job
            f = event["event"]["labels"]
            if event["event"]["graceful"]:
                check(target["graph"], f, target["ids"]["named"])
                movement(target["graph"], event["event"])
                retained["repair_positives"] += 1
                phase_events[phase]["positive_events"] += 1
                samples.setdefault("repair_positive:" + phase.split(":")[-1], event)
            elif "adverse_repair" not in samples:
                movement(target["graph"], event["event"])
                samples["adverse_repair"] = event
    matched = [{ "omitted": k, "scopes": values } for k, values in contrasts.items()
               if {hit for _, hit in values} == {False, True}]
    if matched:
        selected=matched[0]
        selected["operands"]=[{"map":e["map_index"],"labels":maps[e["map_index"]],"record":e}
                             for e in events if e.get("type")=="reverse" and tuple(e["omitted"])==selected["omitted"]]
        samples["same_log_mixed"] = selected
    for i, effects in fixed.items():
        single = [v for (count, _), v in effects.items() if count == 1]
        both = [v for (count, _), v in effects.items() if count == 2]
        if len(single) == 2 and both:
            if all(e["delta"] for e in single) and not both[0]["delta"]:
                candidates["edit"]["literal_cancellation"] += 1
                samples.setdefault("cancellation", {"base_map":base_maps[i], "single":single,"joint":both[0]})
            if both[0]["defect"] < min(e["defect"] for e in single):
                candidates["edit"]["combined_beats_singles"] += 1
                samples.setdefault("constructive_interaction", {"base_map":base_maps[i], "single":single,"joint":both[0]})
    if role == "A":
        assert seal["counts"].get("reverse_removals",0) == sum(candidates["reverse"][k] for k in ("single","siblings","separate","arm"))
    if role == "B":
        assert seal["counts"].get("cut_assignments",0) == sum(candidates["compatible"].values())
    return local | {"status": seal["reason"], "audit": retained, "counts": candidates,
                    "mixed_reverse": len(matched), "atlas": atlas_scope, "maps": method,
                    "phases": phase_events, "samples": samples, "sha256": hashlib.sha256(data).hexdigest()}


def main():
    parser = ArgumentParser()
    parser.add_argument("raw",type=Path)
    parser.add_argument("result",type=Path)
    args=parser.parse_args()
    roster=json.loads(Path(__file__).with_name("FROZEN_ROSTER.json").read_bytes())
    jobs=[read_job(args.raw, row) for row in roster["jobs"]]
    with args.result.open("x", encoding="utf-8") as f:
        json.dump({"jobs":jobs},f,separators=(",",":"),ensure_ascii=False)
    print(f"Retained-only named audit validated {len(jobs)} frozen job roles")


if __name__ == "__main__":
    main()
