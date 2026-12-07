"""Named D401 analysis and V5 engine adapters. A worker owns one roster job."""

import base64
from collections import Counter
from dataclasses import asdict
import os
import random
import time
import zlib

from d401_roster import canonical, checked, deletion_class, digest, original, v5
from d400_cuts import CutIndex, Outcome, Placement
import engine
import engine_search
import opencl_service
from lcl.verify import verify_certificate

OPTIONS = {"depth": 3, "beam": 8, "per_family": 96, "batch": 32, "gpu": True}
LIMITS = {"A": 16_384, "B": 32_768, "C": 16_384}
SKU = {"retained_collision": 0, "inner_weight_reject": 1, "host_reject": 2, "positive": 3}


class BudgetReached(Exception):
    pass


class Journal:
    def __init__(self, path, pause):
        self.path = path
        self.out = path.open("xb")
        self.pause = pause
        self.size = 0
        self.counts = Counter()

    def write(self, record_type, **fields):
        raw = canonical({"type": record_type, **fields}) + b"\n"
        if self.size + len(raw) > (64 << 20) - (4096 if record_type != "seal" else 0):
            raise BudgetReached("per-job custody guard")
        self.out.write(raw)
        self.size += len(raw)
        self.counts[f"records_{record_type}"] += 1

    def checkpoint(self):
        self.out.flush()
        os.fsync(self.out.fileno())
        if self.pause.exists():
            raise BudgetReached("orderly native stop")


def exact(graph, labels, identity=None):
    verdict = verify_certificate(original(graph), labels, identity)
    if not verdict["valid"]:
        raise ArithmeticError(verdict["errors"])


def distinct(graph, labels, siblings=False):
    direct = tuple(labels[v] for v in graph["names"])
    n = len(direct)
    if not siblings:
        return direct
    locations = {v: i for i, v in enumerate(graph["names"])}
    adj = v5.adjacency(graph)
    blocks = [[locations[v] for v in nbr if len(adj[v]) == 1] for nbr in adj.values()]
    def normalize(row):
        rs = list(row)
        for block in blocks:
            for i, value in zip(sorted(block), sorted(rs[k] for k in block), strict=True):
                rs[i] = value
        return tuple(rs)
    return min(normalize(direct), normalize(tuple(n - 1 - x for x in direct)))


def repair(graph, initial, budget, journal, phase, seed_index):
    """Run the stock finite beam cursor; charge raw move attempts separately."""
    cursor = None
    spent = 0
    original_move = engine_search._move_at

    def counted(*args):
        nonlocal spent
        if spent == budget:
            raise BudgetReached("raw move allowance")
        spent += 1
        journal.counts["work"] += 1
        journal.counts["move_attempts"] += 1
        return original_move(*args)

    while spent < budget:
        try:
            journal.checkpoint()
        except BudgetReached:
            journal.write("repair_end", phase=phase, seed=seed_index, attempts=spent,
                          cursor=cursor, disposition="orderly stop")
            raise
        engine_search._move_at = counted
        try:
            result = engine.repair_step(graph, initial, cursor, min(32, budget - spent), options=OPTIONS)
        except BudgetReached:
            journal.write("repair_end", phase=phase, seed=seed_index, attempts=spent,
                          cursor=cursor, disposition="raw move allowance")
            break
        finally:
            engine_search._move_at = original_move
        cursor = result["state"]
        journal.counts["scored_moves"] += result["spent"]
        for event in result["events"]:
            if event["graceful"]:
                exact(graph, event["labels"])
            journal.write("repair_event", phase=phase, seed=seed_index, event=event)
            yield spent, event
        if result["done"] or spent == budget:
            journal.write("repair_end", phase=phase, seed=seed_index, attempts=spent,
                          cursor=cursor, disposition="cursor complete" if result["done"] else "allowance")
            break


def supply(graph, branch, journal, seed, reserved=0, initial_maps=()):
    """Interleave independent V5 constructions, repair, and exact ordinary trials."""
    budget = LIMITS[branch] - reserved
    goal = (8 if branch == "A" else 4) - len(initial_maps)
    retained, initials = [], []
    seen = {distinct(graph, f) for f in initial_maps}
    def source_work():
        return journal.counts["work"] - journal.counts["reverse_removals"] - journal.counts["cut_assignments"]
    initial_work = source_work()

    def available():
        return budget - (source_work() - initial_work)

    def select(labels, ancestry):
        identity = distinct(graph, labels, siblings=(branch == "A"))
        if identity in seen:
            journal.counts["redundant_maps"] += 1
            return False
        exact(graph, labels)
        seen.add(identity)
        retained.append(labels)
        journal.write("map", map_index=len(retained) - 1, labels=labels, ancestry=ancestry)
        return True

    for i in range(6):
        journal.checkpoint()
        journal.counts["work"] += 1
        if i < 4:
            item = engine.d384(graph, reverse=bool(i % 2), branch_order=0 if i < 2 else -1)
            initials.append(item["labels"])
        else:
            item = engine.direct_construction(graph, reverse=bool(i % 2))
        journal.write("start", slot=i, result=item)
        if item is not None and item["graceful"] and select(item["labels"], {"start": i}):
            yield len(retained) - 1, item["labels"]
        if len(retained) == goal:
            return
    # Reserve ordinary trials alongside the coordinated beam. Unlike partial
    # forward lifts, these engines see only the supplied graph.
    unique = list({tuple(labels[v] for v in graph["names"]): labels for labels in initials}.values())
    for i, start in enumerate(unique):
        if not available():
            return
        amount = min(2048, available() // (len(unique) - i + 1))
        for _, event in repair(graph, start, amount, journal, "supply", i):
            if event["graceful"] and select(event["labels"], {"repair_start": i, "moves": event["moves"]}):
                yield len(retained) - 1, event["labels"]
            if len(retained) == goal:
                return
    # Whole-graph exact trials account for the actual visited rank candidates.
    # Stop this stream at a bounded fraction to leave seeded GPU work.
    cursor = None
    direct_budget = available() * 2 // 3
    while direct_budget:
        try:
            journal.checkpoint()
        except BudgetReached:
            journal.write("dfs_end", cursor=cursor, disposition="orderly stop")
            raise
        allotment = min(64, direct_budget)
        journal.counts["work"] += allotment
        result = engine.direct_step(graph, cursor, allotment)
        journal.counts["work"] -= allotment - result["spent"]
        journal.counts["dfs_trials"] += result["spent"]
        direct_budget -= result["spent"]
        cursor = result["state"]
        for event in result["events"]:
            if select(event["labels"], {"direct_trial_end": cursor["trials"]}):
                yield len(retained) - 1, event["labels"]
            if len(retained) == goal:
                journal.write("dfs_end", cursor=cursor, disposition="map slots filled")
                return
        if result["done"]:
            break
    journal.write("dfs_end", cursor=cursor, disposition="complete" if cursor and cursor["done"] else "partial")
    # Deterministic literal candidate batches. The resident Radeon scores these
    # once. Graceful scores always receive the independent exact CPU check.
    rng = random.Random(seed)
    ordinal = 0
    while available() and len(retained) < goal:
        journal.checkpoint()
        take = min(256, available())
        journal.counts["work"] += take
        journal.counts["seeded_proposals"] += take
        names = graph["names"]
        candidates = [dict(zip(names, rng.sample(range(len(names)), len(names)), strict=True))
                      for _ in range(take)]
        scores, info = opencl_service.score_candidates(graph, candidates, gpu=True)
        journal.write("score_batch", first=ordinal, count=take, score_counts=Counter(scores),
                      scores_sha256=digest(scores), device=info)
        for j, (labels, defect) in enumerate(zip(candidates, scores, strict=True)):
            if len(retained) == goal:
                journal.counts["positive_slots_unselected"] += int(defect == 0)
                continue
            if defect == 0 and select(labels, {"seeded_ordinal": ordinal + j}):
                yield len(retained) - 1, labels
        ordinal += take


def reverse_map(graph, labels, omitted):
    deleted = set(omitted)
    holes = sorted(labels[v] for v in omitted)
    q = v5.smaller(graph, omitted)
    qlabels = {v: labels[v] - sum(x < labels[v] for x in holes) for v in q["names"]}
    edges = q["edges"]
    old = [abs(labels[u] - labels[v]) for u, v in edges]
    new = [abs(qlabels[u] - qlabels[v]) for u, v in edges]
    histogram = Counter(new)
    defect = {w: histogram[w] - 1 for w in range(1, len(edges) + 1) if histogram[w] != 1}
    boundaries = [[v if u in deleted else u, u if u in deleted else v]
                  for u, v in graph["edges"] if (u in deleted) != (v in deleted)]
    removed = [[u, v, abs(labels[u] - labels[v])] for u, v in graph["edges"] if deleted.intersection((u, v))]
    if not defect:
        exact(q, qlabels)
    return {"lineage": "TARGET_DERIVED", "kind": deletion_class(graph, omitted), "omitted": omitted, "holes": holes,
            "removed_edges": removed, "boundary": [[u, v, qlabels[u]] for u, v in boundaries],
            "compressed_weights": new, "crossed": [[i, a, b] for i, (a, b) in enumerate(zip(old, new)) if a != b],
            "defect": defect, "extremes": [min(qlabels, key=qlabels.get), max(qlabels, key=qlabels.get)]}


def atlas_group(targets, labels, map_index, journal):
    """Share the indexed numerical cut row across actual attachments of one size."""
    indices = [CutIndex(original(t["graph"]), t["removed"], labels,
                        expected_graph_digest=t["ids"]["named"]) for t in targets]
    anchor = indices[0]
    if any(index.intervals != anchor.intervals or index.legal_assignment_count != anchor.legal_assignment_count
           for index in indices):
        raise ArithmeticError("Atlas group lacks an identical physical retained bank")
    width = len(targets[0]["removed"])
    contrasts = [{} for _ in targets]
    positives = [[] for _ in targets]
    offset = 0
    for row in range(anchor.row_count):
        journal.checkpoint()
        units = 1 if width == 1 else 2 * (anchor.row_count - row)
        journal.counts["work"] += units * len(targets)
        journal.counts["cut_assignments"] += units * len(targets)
        journal.counts["shared_cut_cells"] += units // width
        raw_rows = [bytearray() for _ in targets]
        for source in anchor.sweep(first_row=row, stop_row=row + 1):
            if source.ordinal != offset:
                raise ArithmeticError("Cut assignment identity is discontinuous")
            missing = source.missing_weights or ()
            for i, (index, packed) in enumerate(zip(indices, raw_rows, strict=True)):
                if i == 0:
                    result = source
                else:
                    slot = index._slots[offset % width]
                    placement = Placement(source.placement.cuts, slot)
                    if missing:
                        result = index._outcome(offset, placement, source.holes, missing)
                    else:
                        result = Outcome(offset, placement, source.holes, "retained_collision")
                packed.extend([SKU[result.status], *missing, *([0] * (2 - len(missing)))])
                journal.counts["cut_" + result.status] += 1
                if result.status == "positive":
                    positives[i].append(offset)
                else:
                    contrasts[i].setdefault(result.status, asdict(result))
            offset += 1
        for target, raw in zip(targets, raw_rows, strict=True):
            if len(raw) != 3 * units:
                raise ArithmeticError("Cut row custody does not match its precharge")
            journal.write("cut_row", target=target["ids"]["named"], map_index=map_index, row=row,
                          matrix=base64.b64encode(zlib.compress(raw)).decode())
    if offset != anchor.legal_assignment_count:
        raise ArithmeticError("Cut menu coverage is incomplete")
    for target, hits, adverse in zip(targets, positives, contrasts, strict=True):
        journal.write("atlas", target=target["ids"]["named"], kind=target["kind"], map_index=map_index,
                      positives=hits, adverse=adverse, total=offset)


def atlas(target, labels, map_index, journal):
    atlas_group([target], labels, map_index, journal)


def edge_update(base, variant, labels):
    start = [abs(labels[u] - labels[v]) for u, v in base["edges"]]
    end = [abs(labels[u] - labels[v]) for u, v in variant["graph"]["edges"]]
    signed = Counter()
    receipts = []
    for r, x, y in variant["changes"]:
        w0, w1 = abs(labels[r] - labels[x]), abs(labels[r] - labels[y])
        signed[w0] -= 1
        signed[w1] += 1
        receipts.append([r, x, y, w0, w1])
    literal = Counter(end)
    literal.subtract(start)
    delta = {w: v for w, v in signed.items() if v}
    if delta != {w: v for w, v in literal.items() if v}:
        raise ArithmeticError("Named edge edit did not reproduce the signed spectrum")
    defect = len(end) - len(set(end))
    if not defect:
        exact(variant["graph"], labels, variant["ids"]["named"])
    return {"moves": receipts, "delta": delta, "defect": defect, "base_defect": len(start) - len(set(start))}


def run_job(row, output, pause):
    from d401_native import rpc_score
    opencl_service.score_candidates = rpc_score
    branch, graph = row["branch"], row["graph"]
    file = output / f'{row["id"]}.jsonl'
    journal = Journal(file, pause)
    start = time.process_time()
    reason = "completed registered policy"
    try:
        if checked(graph) != row["ids"]:
            raise ArithmeticError("Frozen base or source identity changed")
        journal.write("job", id=row["id"], graph=row["ids"], branch=branch)
        journal.checkpoint()
        if branch == "A":
            for i, labels in supply(graph, branch, journal, row["seed"]):
                for omitted in row["deletions"]:
                    journal.counts["work"] += 1
                    journal.counts["reverse_removals"] += 1
                    result = reverse_map(graph, labels, omitted)
                    journal.write("reverse", map_index=i, **result)
                journal.checkpoint()
        elif branch == "B":
            for i, labels in supply(graph, branch, journal, row["seed"]):
                for k in (1, 2):
                    group = [target for target in row["targets"] if len(target["removed"]) == k]
                    if group:
                        atlas_group(group, labels, i, journal)
        else:
            maps = []
            for i in (0, 1):
                journal.checkpoint()
                journal.counts["work"] += 1
                seed = engine.d384(graph, reverse=bool(i))["labels"]
                if seed not in maps:
                    maps.append(seed)
            for _, labels in supply(graph, branch, journal, row["seed"], reserved=2, initial_maps=maps):
                if labels not in maps and len(maps) < 4:
                    maps.append(labels)
            journal.write("transport_maps", labels=maps, lineage="independent base")
            for variant in row["variants"]:
                g = variant["graph"]
                if checked(g) != variant["ids"]:
                    raise ArithmeticError("Frozen edit identity changed")
                vid = variant["ids"]["named"]
                for i, labels in enumerate(maps):
                    journal.counts["work"] += 1
                    journal.counts["fixed_edits"] += 1
                    journal.write("edit", variant=vid, map_index=i, **edge_update(graph, variant, labels))
                journal.checkpoint()
                journal.counts["work"] += 4
                journal.counts["edited_starts"] += 4
                arms = {"inherited": maps, "independent": [
                    engine.d384(g, reverse=bool(i), branch_order=-int(i >= 2))["labels"] for i in range(4)]}
                for arm, candidates in arms.items():
                    # Equal raw allocations per arm and per available seed.
                    seeds = list({tuple(labels[v] for v in g["names"]): labels for labels in candidates}.values())
                    for i, labels in enumerate(seeds):
                        allocation = (8192 - (4 if arm == "independent" else 0)) // len(seeds)
                        phase = f"{vid}:{arm}"
                        graceful = engine.spectrum(g, labels)["graceful"]
                        if graceful:
                            exact(g, labels, vid)
                        journal.write("edit_start", phase=phase, seed=i, labels=labels, allowed=allocation,
                                      graceful=graceful)
                        for _ in repair(g, labels, allocation, journal, phase, i):
                            pass
    except BudgetReached as exc:
        reason = f"INCOMPLETE: {exc}"
    except BaseException as exc:
        reason = f"INVALID LEASE: {exc!r}"
        raise
    finally:
        report = {"id": row["id"], "reason": reason, "counts": dict(journal.counts),
                  "cpu_seconds": time.process_time() - start, "pid": os.getpid()}
        journal.write("seal", **report)
        journal.out.flush()
        os.fsync(journal.out.fileno())
        journal.out.close()
    return report
