"""D399 retained-only audit and per-job immutable custody. No search or production writes."""

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys
from time import perf_counter, process_time
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d396_custody import (canonical, checked, context, cycle_receipt, digest, lcl,
                          map_operand, named, old_triplets, verify_graph)
from d397_run import Controller
from lcl_v5 import APP, PRODUCTION, REPO, database, read_json, write_new

CAPSULE = REPO / "evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY"
BUDGETS = {
    "A": {"sources": 1024, "lifts": 2048},
    "B": {"starts": 32, "repair": 4096, "direct": 2048},
    "C": {"sources": 512, "source_only": 1024, "screens": 512, "fixed": 2048, "free": 2048},
}
POSITIVE = {"source", "witness", "lift", "repair"}
ADVERSE = {"collision", "screen", "capacity", "near_miss", "exhausted", "incomplete", "unvisited"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(path):
    with path.open("rb") as stream:
        sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"bytes": path.stat().st_size, "sha256": sha256}


def literal_verifier(app):
    # Only the standalone checker is imported, and only its fixed-receipt functions are called.
    spec = importlib.util.spec_from_file_location("d399_v5_literal", app / "verify.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def finite_sample(row):
    return {k: row[k] for k in ("id", "kind", "scope", "source_id", "source_original", "marks", "removed",
                                "cuts", "assignment", "omitted", "anchor_ids", "context_index", "visited",
                                "fixed_pairs", "collision", "host", "quota", "eligible_rows") if k in row}


def local_repeats(row, target):
    labels = row["labels"]
    bins = defaultdict(list)
    for u, v in target["edges"]:
        bins[abs(labels[u] - labels[v])].append([u, v])
    return {str(d): group for d, group in sorted(bins.items()) if len(group) > 1}


def separation(row, target):
    # D398 separation shell on the recorded D384 geometry. Each section is the local
    # physical edges and the child block is the actual descendant subtree in that seed.
    formula = row.get("formula")
    if row.get("method") != "D384" or not formula:
        return []
    labels = row["labels"]
    adjacent = defaultdict(set)
    for u, v in target["edges"]:
        adjacent[u].add(v)
        adjacent[v].add(u)
    qualifying = []
    for section in formula:
        host, child, branch, direct = (section[k] for k in ("host", "continuation", "branches", "directs"))
        local = [(host, u) for u in branch + direct] + [(u, v) for u in branch for v in sorted(adjacent[u] - {host})]
        child_cuts = set()
        if child is not None:
            local.append((host, child))
            child_sign = section["sign"] if branch else -section["sign"]
            end = labels[child] + child_sign * section["p"]
            lo, hi = sorted((labels[child], end))
            child_cuts = set(range(lo + 1, hi + 1))
        groups = defaultdict(list)
        for edge in local:
            a, b = sorted(labels[v] for v in edge)
            interval = set(range(a+1, b+1))
            inside = interval & child_cuts
            require(not inside or inside == child_cuts, "D384 local edge partly penetrates the contiguous child interior")
            groups[b-a, bool(inside)].append((edge, interval))
        for (weight, _), family in sorted(groups.items()):
            if len(family) > 1:
                (e, left), (f, right) = family[:2]
                support = sorted(left ^ right)
                require(support and not (set(support) & child_cuts), "Wrong local separation support")
                qualifying.append({"host": host, "weight": weight, "edges": [e, f], "support": support})
                break
    counts = Counter(c for section in qualifying for c in section["support"])
    require(not counts or max(counts.values()) == 1, "D384 qualifying section supports overlap")
    return qualifying


def checked_allocation_context(row, source, target, graphs, born):
    anchor_ids = row.get("anchor_ids")
    require(type(row.get("context_index")) is int and isinstance(anchor_ids, list),
            "Allocation terminal frame lacks exact context keys")
    marks = row["placement"] if row["kind"] == "lift" else row["marks"]
    if not anchor_ids:
        require(row["omitted"] is None and row.get("fixed_pairs") is None, "Unanchored cell makes a fixed claim")
        return None
    require(len(anchor_ids) == 1 and anchor_ids[0] in born, "Unexpected allocation anchor set")
    _, anchor, anchor_stage = born[anchor_ids[0]]
    require(anchor["origin"] == "independent-search" and anchor_stage == "sources", "Unqualified anchor")
    anchor_graph = graphs[anchor["original_id"]]
    if row["omitted"] is not None:
        missing = set(target["names"]) - set(anchor_graph["names"])
        require(len(missing) == 1 and row["omitted"] not in {anchor["labels"][v] for v in marks}
                and type(row["omitted"]) is int and 0 <= row["omitted"] < len(anchor_graph["names"]),
                "Invalid projected source lane")
        p = row["omitted"]
        require(all(anchor["labels"][v] - (anchor["labels"][v] > p) == y for v, y in marks.items()),
                "Projected marks differ from the literal anchor")
        require(row.get("fixed_pairs") is None, "Projection asserted frozen pairings")
        return None
    mapping = map_operand(anchor_graph, source)
    base = {mapping[v]: y for v, y in anchor["labels"].items()}
    require(all(base[v] == y for v, y in marks.items()), "Exact supplied marks disagree with their anchor")
    return base, mapping


def matched_receipt(key, fixed, free, graphs, target):
    v, actual, base, mapping, seq = free
    if v["kind"] != "lift":
        return None
    q = graphs[key[2]]
    before = old_triplets(q, v["placement"], base)
    after = old_triplets(q, v["placement"], actual)
    require(set(before) == set(after), "Matched cells have different exact residual label resources")
    required = {str(x): d for x, (d, _) in before.items()}
    require(fixed["fixed_pairs"] == required, "Fixed context does not hold literal base pairings")
    cross = lambda x, y: sum((x < c) != (y < c) for c in v["cuts"])
    word = {abs(actual[u] - actual[w]): cross(actual[u], actual[w]) for u, w in q["edges"]}
    bad = {x for x, (d, h) in before.items() if cross(x, base[h]) != word[d]}
    cycles = cycle_receipt(before, after, bad)
    stretch = lambda x: x + sum(x >= c for c in v["cuts"])
    bound = {u: stretch(x) for u, x in v["placement"].items()}
    bound.update({u: v["cuts"][i] + i for i, u in enumerate(v["assignment"])})
    taken = {abs(bound[u] - bound[w]) for u, w in target["edges"] if u in bound and w in bound}
    hosts = {h for _, h in before.values()}
    empty = sorted(x for x, (d, _) in before.items() if not any(
        abs(x - base[h]) == d and abs(stretch(x) - stretch(base[h])) not in taken for h in hosts))
    require(not empty or fixed["kind"] != "lift", "Exact fixed-row obstruction contradicts verified fixed lift")
    return {"context": key, "fixed": finite_sample(fixed), "free_id": v["id"], "free_row": seq,
            "independent_anchor": key[7][0], "anchor_map": mapping, "crossing_word": word,
            "cycles": cycles, "exact_unrestricted_word_empty_fixed_rows": empty}


def factorization(target, source, row):
    local = {row["mapping"][u]: y for u, y in source["labels"].items()}
    out = []
    for i in range(2):
        first, last = row["assignment"][i], row["assignment"][1-i]
        cut = row["cuts"][i]
        parents = [next(iter(set(e) - {first})) for e in target["edges"] if first in e and last not in e]
        if len(parents) != 1 or parents[0] not in local:
            continue
        retained = {u: y + (y >= cut) for u, y in local.items()}
        retained[first] = cut
        graph = {k: [v for v in target[k] if v != last] for k in ("names", "spine")}
        graph["edges"] = [e for e in target["edges"] if last not in e]
        if not graph["spine"]:
            # A D355 leaf/arm deletion at these orders preserves a nonempty witness path.
            raise ValueError("Missing witnessing spine for actual factorization")
        weights = {abs(retained[a] - retained[b]) for a, b in graph["edges"]}
        if weights == set(range(1, len(graph["names"]))):
            checked(graph, retained)
            next_cut = row["cuts"][1-i] + (i == 0)
            restored = {u: rank + (rank >= next_cut) for u, rank in retained.items()}
            restored[last] = next_cut
            require(restored == row["labels"], "Literal two-name factorization final map differs")
            out.append({"first": first, "parent": parents[0], "first_cut": cut, "second_cut": next_cut,
                        "first_weight": abs(cut - retained[parents[0]])})
    return out


class JobAudit:
    def __init__(self, literal, target, original, wave):
        self.literal = literal
        self.target = target
        self.target_id = original["original"]["id"]
        self.graphs = {self.target_id: target}
        self.trees = {self.target_id: literal.Tree(target)}
        self.logs = {tuple(log["removed"]): log for log in original["deletion_logs"]}
        self.source_graphs = {log["actual_source_named_id"]: log["source"] for log in self.logs.values()}
        self.removed_by_source = {log["actual_source_named_id"]: names for names, log in self.logs.items()}
        self.wave = wave
        self.sources = {}
        self.born = {}
        self.counts = Counter()
        self.frames = Counter()
        self.stage_counts = Counter()
        self.samples = {}
        self.leads = {}
        self.starts = {}
        self.literal_positive = 0
        self.adverse_checked = Counter()
        self.matched = {"fixed": {}, "free": {}}
        self.cut_cases = defaultdict(dict)
        self.exposure = defaultdict(Counter)
        self.literal_sources = defaultdict(set)

    def record(self, frame, seq):
        row = frame["data"]
        stage = frame.get("stage")
        if stage:
            self.frames[stage] += 1
        if frame["table"] == "originals":
            graph, rid = row["graph"], row["id"]
            require(rid in self.graphs or self.wave in ("A", "C") and self.source_graphs.get(rid) == graph,
                    "New operand is outside the frozen physical deletion menu")
            require(rid not in self.graphs or self.graphs[rid] == graph, "Literal named graph changed")
            if rid not in self.graphs:
                require(named(graph) == rid and verify_graph(lcl(graph))["valid"], "Invalid named operand")
                tree = self.literal.Tree(graph)
                require(tree.shape_id() == row["shape_id"], "Smaller source shape differs")
                self.graphs[rid], self.trees[rid] = graph, tree
            return
        rid, kind, gid = row["id"], row["kind"], row["original_id"]
        require(frame["table"] == "records" and row["status"] == "PROVISIONAL", "Unexpected evidence frame")
        require(row["target_id"] == self.target_id and gid in self.graphs, "Receipt detached from its named job")
        require(rid == digest({k: v for k, v in row.items() if k != "id"}), "Literal record identity mismatch")
        if kind in ADVERSE and stage is None:
            stage = row["scope"].partition(":")[0]
        self.counts[kind] += 1
        self.stage_counts[f"{stage}/{kind}"] += 1
        sampled = kind in ADVERSE and (str(stage), kind) not in self.samples
        if sampled:
            self.samples[str(stage), kind] = {"seq": seq, "receipt": finite_sample(row)}
        if kind in POSITIVE:
            checked(self.graphs[gid], row["labels"])
            self.literal_positive += 1
        if kind == "source":
            self.check_source(row, seq, stage)
        elif kind in ("lift", "collision"):
            self.check_lift(row, seq, stage, kind == "lift" or sampled)
        elif kind == "start":
            self.check_start(row, seq, stage)
        elif kind == "witness":
            target = self.graphs[gid]
            self.literal._check_inventory(row, self.trees[gid], row["labels"])
            self.leads.setdefault(f"{stage}:{row['method']}", {"seq": seq, "receipt": row})
            require(gid == self.target_id and target == self.target, "Ordinary witness for other graph")
        elif kind in ("repair", "near_miss"):
            self.check_repair(row, seq, stage, kind == "repair" or sampled)
        elif kind in ("screen", "capacity") and sampled:
            require(tuple(row["removed"]) in self.logs, "Adverse screen for an unregistered physical deletion")
            check = self.literal._screen if kind == "screen" else self.literal._capacity
            check(row, self.trees[gid], self.trees)
        elif kind in ("exhausted", "incomplete", "unvisited"):
            self.literal._finite_search_scope(row)
            if "source_original" in row and stage in self.matched:
                self.collect_cell(row, seq, stage, None)
        else:
            require(kind in ADVERSE, f"Unexpected D399 stage output {kind}")
        if sampled:
            self.adverse_checked[f"{stage}/{kind}"] += 1

    def check_source(self, row, seq, stage):
        gid, origin, parents = row["original_id"], row["origin"], row["parents"]
        require(gid in self.source_graphs and all(p in self.born and self.born[p][0] < seq for p in parents),
                "Positive source is not from independently frozen smaller-tree ancestry")
        if origin == "independent-search":
            require(not parents and stage in ("sources", "source_only") and row["selected_before_target"] is True,
                    "Direct source chronology or target independence fails")
            self.literal.check_source_generation(self.trees[gid], row)
        elif origin == "derived-source-only":
            require(parents and stage == "source_only" and row["selected_before_target"] is True and all(
                self.sources[p]["selected_before_target"] is True for p in parents), "Derived source-only lineage fails")
            self.literal.check_source_generation(self.trees[gid], row)
        else:
            require(origin == "joint-allocation" and stage in self.matched and row["selected_before_target"] is False,
                    "A target-conditioned operand appears as independent")
            require(all(self.sources[p]["origin"] == "independent-search" for p in parents),
                    "Target-conditioned allocation anchors another target")
        self.born.setdefault(row["id"], (seq, row, stage))
        self.sources[row["id"]] = row
        method = row.get("source_search", {}).get("method", origin)
        self.counts["source:" + method] += 1
        self.leads.setdefault("source:" + method, {"seq": seq, "receipt": row})
        gone = self.removed_by_source[gid]
        self.exposure[gone]["source:" + origin] += 1
        if row["selected_before_target"]:
            self.literal_sources[gone].add(tuple(sorted(row["labels"].items())))

    def check_lift(self, row, seq, stage, inspect):
        gid, removed, kind = row["original_id"], tuple(row["removed"]), row["kind"]
        require(gid == self.target_id and removed in self.logs and row["source_id"] in self.born,
                "Restoration is outside the frozen actual deletion or lacks a source")
        at, source, _ = self.born[row["source_id"]]
        require(at < seq, "Restoration precedes its smaller source")
        self.exposure[removed][f"{stage}:{kind}"] += 1
        if row["method"] == "fixed-source cut":
            require(stage == "lifts" and source["selected_before_target"] is True,
                    "The independent lift lane uses a target-conditioned source")
            key = (row["source_id"], removed, tuple(row["assignment"]), tuple(sorted(row["mapping"].items())))
            self.cut_cases[key].setdefault(kind, (seq, row))
        else:
            require(stage in self.matched and source["origin"] == "joint-allocation",
                    "Allocation restoration lineage differs")
        if not inspect:
            return
        self.literal._verify_lift(row, self.trees[gid], self.trees, self.sources)
        if kind != "lift":
            return
        log = self.logs[removed]
        if stage in self.matched:
            self.collect_cell(row, seq, stage, source["labels"])
        cut = "single" if len(removed) == 1 else "coincident" if len(set(row["cuts"])) == 1 else "distinct"
        button = f"lift:{stage}/{log['kind']}/{cut}"
        self.counts[button] += 1
        old = {receipt["old_weight"]: receipt["stretch"] for receipt in row["old_edges"]}
        inversion = any(old.get(d) == 2 and old.get(d+1) == 0 for d in old)
        if inversion:
            self.counts[f"20 inversion:{stage}/{cut}"] += 1
        # Retain one literal example per mechanism. Prefix, old owners and all actual names remain on it.
        key = button + (":20" if inversion else "")
        receipt = {"seq": seq, "receipt": row, "source": source}
        if len(removed) == 2:
            choices = factorization(self.target, source, row)
            self.counts[f"factorable:{stage}/{cut}" if choices else f"nonfactorable:{stage}/{cut}"] += 1
            receipt["factorization"] = choices
            key += ":factorable" if choices else ":nonfactorable"
        self.leads.setdefault(key, receipt)

    def check_start(self, row, seq, stage):
        gid = row["original_id"]
        require((stage == "starts" and self.wave == "B" and gid == self.target_id) or
                (stage == "sources" and self.wave in ("A", "C") and gid in self.source_graphs
                 and row["role"] == "smaller source start"), "Start outside registered lane")
        tree = self.trees[gid]
        self.literal._check_inventory(row, tree, row["labels"])
        if row["method"] == "D384":
            self.literal._d384(row, tree)
        elif row["method"] in ("caterpillar interval", "L007", "L010", "H010"):
            self.literal._direct_recipe(tree, row["labels"], row["method"], row["orientation"] == "reverse")
        graph = self.graphs[gid]
        shell = separation(row, graph)
        item = {"seq": seq, "id": row["id"], "method": row["method"], "orientation": row["orientation"],
                "branch_order": row["branch_order"], "defect": row["defect"], "missing": row["missing"],
                "separation": shell}
        self.starts.setdefault((gid, digest(row["labels"])), item)
        key = f"start:{stage}:{row['method']}"
        if key not in self.leads or row["defect"] < self.leads[key]["receipt"]["defect"]:
            self.leads[key] = {"seq": seq, "receipt": row, "shell": shell,
                               "literal_repeated_owners": local_repeats(row, graph)}

    def check_repair(self, row, seq, stage, inspect):
        gid = row["original_id"]
        require((stage == "repair" and self.wave == "B" and gid == self.target_id) or
                (stage == "sources" and self.wave in ("A", "C") and gid in self.source_graphs
                 and row["role"] == "smaller source repair"), "Repair outside registered lane")
        anchor = self.starts.get((gid, digest(row["start_labels"])))
        require(anchor is not None and anchor["seq"] < seq, "Repair start not retained before target-conditioned moves")
        if inspect:
            self.literal._repair(row, self.trees[row["original_id"]])
            key = f"{stage}:{row['kind']}"
            self.leads.setdefault(key, {"seq": seq, "repair_anchor": anchor, "receipt": row})

    def collect_cell(self, row, seq, stage, local):
        require(tuple(row["removed"]) in self.logs, "Allocation cell uses unregistered actual deletion")
        log = self.logs[tuple(row["removed"])]
        q = log["source"]
        qid = log["actual_source_named_id"]
        require((self.sources[row["source_id"]]["original_id"] if row["kind"] == "lift" else row["source_original"]) == qid,
                "Allocation cell changes its literal retained tree")
        checked_base = checked_allocation_context(row, q, self.target, self.graphs, self.born)
        # Projected and unanchored streams never establish fixed/free contrasts.
        if checked_base is None:
            self.counts[f"{stage}:projection_or_unanchored:{row['kind']}"] += 1
            return
        base, mapping = checked_base
        require(self.born[row["anchor_ids"][0]][0] < seq, "Allocation anchor appears after its target context")
        key = context(row, self.sources, self.graphs, outcome=row["kind"] != "lift")
        if stage == "fixed":
            marks = row["placement"] if row["kind"] == "lift" else row["marks"]
            require(row["fixed_pairs"] == {str(x): d for x, (d, _) in old_triplets(q, marks, base).items()},
                    "Fixed lane pairings do not come from exact independent anchor")
        else:
            require(row["fixed_pairs"] is None, "Free lane holds fixed pairings")
        if key not in self.matched[stage] or row["kind"] == "lift":
            # An incomplete receipt can coexist with a retained positive on the same context.
            self.matched[stage][key] = (row, local, base, mapping, seq)

    def result(self):
        for pair in self.cut_cases.values():
            if {"lift", "collision"} <= pair.keys():
                self.counts["same_operand_cut_contrast"] += 1
                if "same_operand_cut_contrast" not in self.leads:
                    seq, negative = pair["collision"]
                    self.literal._verify_lift(negative, self.trees[negative["original_id"]], self.trees, self.sources)
                    self.leads["same_operand_cut_contrast"] = {
                        k: {"seq": s, "receipt": r} for k, (s, r) in pair.items()
                    }
                    self.adverse_checked["matched-cut/collision"] += 1
        matches = Counter()
        for key in sorted(self.matched["fixed"].keys() & self.matched["free"].keys(), key=repr):
            fixed = self.matched["fixed"][key][0]
            free = self.matched["free"][key]
            mechanism = f"{fixed['kind']}/{free[0]['kind']}"
            matches[mechanism] += 1
            if fixed["kind"] == "lift" and free[0]["kind"] == "exhausted" and not free[0]["pool_witnesses"]:
                matches["fixed_witness_against_reported_free_exhaustion"] += 1
                self.leads.setdefault("fixed_witness_against_reported_free_exhaustion",
                                      {"context": key, "fixed": fixed, "free": finite_sample(free[0])})
            receipt = matched_receipt(key, fixed, free, self.graphs, self.target)
            if receipt:
                nontrivial = any(len(c["rows"]) > 1 for c in receipt["cycles"])
                if nontrivial:
                    matches["free_with_nontrivial_cycle"] += 1
                if receipt["exact_unrestricted_word_empty_fixed_rows"]:
                    matches["exact_empty_fixed_row_with_free_witness"] += 1
                    require(nontrivial, "Free positive at exact impossible pairing lacks a real reassignment cycle")
                k = f"matched:{mechanism}" + (":nontrivial_cycles" if nontrivial else "")
                if k not in self.leads or receipt["exact_unrestricted_word_empty_fixed_rows"]:
                    self.leads[k] = receipt
        matches["fixed_anchored"] = len(self.matched["fixed"])
        matches["free_anchored"] = len(self.matched["free"])
        matches["fixed_only_exposure"] = len(self.matched["fixed"].keys() - self.matched["free"].keys())
        matches["free_only_exposure"] = len(self.matched["free"].keys() - self.matched["fixed"].keys())
        return {"all_positive_records_independently_checked": self.literal_positive, "tallies": dict(self.counts),
                "phase_record_counts": dict(self.stage_counts), "exact_matched_contexts": dict(matches),
                "sample_counts": dict(self.adverse_checked), "adverse_samples": [
                    dict(sample, stage=k[0], kind=k[1]) for k, sample in self.samples.items()],
                "deletion_exposure": [{"removed": removed, "kind": log["kind"],
                                       "independent_literal_maps": len(self.literal_sources[removed]),
                                       "record_counts": dict(self.exposure[removed])}
                                      for removed, log in self.logs.items()] if self.wave != "B" else [],
                "literal_mechanism_leads": self.leads, "start_inventory": list(self.starts.values())}


def ordered_rows(db, table, cid, jid, indexes):
    if indexes is None:
        yield from db.execute(f"SELECT * FROM {table} WHERE campaign=? AND job=? ORDER BY seq", (cid, jid))
        return
    seqs = indexes[table].get(jid, ())
    for lo in range(0, len(seqs), 256):
        batch = seqs[lo:lo+256]
        binds = ",".join("?" for _ in batch)
        rows = db.execute(f"SELECT * FROM {table} WHERE seq IN ({binds}) AND campaign=? AND job=? ORDER BY seq",
                          (*batch, cid, jid))
        for seq, row in zip(batch, rows, strict=True):
            require(row["seq"] == seq, "Read-only row index and raw custody disagree")
            yield row


def archive_job(db, cid, job, frozen, original, literal, root, wave, indexes=None):
    jid, payload = job["id"], frozen["payload"]
    require(jid == frozen["id"] == original["job"] and re.fullmatch(r"\d{5}-single", jid), "Frozen job ID mismatch")
    require(job["ordinal"] == original["ordinal"] and json.loads(job["payload"]) == payload,
            "Job ordinal or payload differs from exact freeze")
    require(job["cap"] == frozen["limit"] == sum(BUDGETS[wave].values()), "Wrong wave or job cap")
    require(not payload.get("bank") and payload["arm"] == "single", "Nonempty historical bank or unexpected arm")
    require(payload["cohort"] == original["cohort"], "Campaign cohort differs from independent topology freeze")
    target = original["original"]["graph"]
    require(all(payload["original"][k] == v for k, v in original["original"].items()) and
            named(target) == original["original"]["id"] and verify_graph(lcl(target))["valid"],
            "Campaign original differs from independent named freeze")
    audit = JobAudit(literal, target, original, wave)
    cursor = json.loads(job["cursor"])
    charge_scope, committed, states, phase = {}, Counter(), Counter(), Counter()
    bounds = BUDGETS[wave]
    retained_bytes = counters_bytes = last_seq = 0
    repair_progress = []
    path = root / f"{jid}.zip"
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=4) as archive:
        archive.writestr("job.json", canonical(job))
        with archive.open("charges.jsonl", "w") as f:
            for row in ordered_rows(db, "charges", cid, jid, indexes):
                raw = canonical(dict(row)) + b"\n"
                f.write(raw)
                counters_bytes += len(raw)
                state = row["state"]
                used, reserved = row["used"], row["reserved"]
                require(state in ("committed", "uncertain", "reserved") and 0 <= used <= reserved <= 8,
                        "Charge falls outside qualified lease envelope")
                require(state != "uncertain" or reserved == used, "Uncertain lease did not debit its full reserve")
                require(state != "reserved" or used == 0, "Pending charge already reported use")
                require(row["seq"] not in charge_scope, "Duplicate charge identity")
                charge_scope[row["seq"]] = row["state"]
                states[state] += 1
                committed[state] += reserved if state == "reserved" else used
                if state != "committed":
                    continue
                detail = json.loads(row["detail"])
                trace = detail["lcl_trace"]
                charged = trace["stage_charge"]
                require(set(charged) <= bounds.keys() and all(type(v) is int and v > 0 for v in charged.values())
                        and sum(charged.values()) == used, "Lease trace disagrees with actual committed units")
                phase.update(charged)
                if "repair_cursor" in trace:
                    r = trace["repair_cursor"]
                    require(wave == "B" and charged.get("repair") and
                            0 <= r["depth"] <= 3 and 0 <= r["beam_size"] <= 8 and 0 <= r["next_size"] <= 8,
                            "Repair frontier absent or outside exact beam envelope")
                    repair_progress.append({"attempt": row["seq"], **r})
        with archive.open("records.jsonl", "w") as f:
            for row in ordered_rows(db, "records", cid, jid, indexes):
                raw = canonical(dict(row)) + b"\n"
                f.write(raw)
                require(row["seq"] > last_seq and charge_scope.get(row["attempt"]) == "committed",
                        "Receipt is detached from an ordered committed lease")
                last_seq = row["seq"]
                retained_bytes += len(row["body"].encode())
                audit.record(json.loads(row["body"]), row["seq"])
    require(sum(committed.values()) <= job["cap"] and job["spent"] == sum(
        n for state, n in committed.items() if state != "reserved"), "Job debit differs from actual charge rows")
    require(phase == Counter({s: d["charged"] for s, d in cursor.get("account", {}).items()})
            and audit.frames == Counter({s: d["retained_frames"] for s, d in cursor.get("account", {}).items()}),
            "Committed stage ledger or emitted record frames differ from the retained cursor")
    require(all(phase[s] <= cap for s, cap in bounds.items()), "Stage used work reserved to another stage")
    exact = audit.result()
    exact.update(status=job["status"], spent=job["spent"], units=dict(phase), cap=job["cap"],
                 charge_states=dict(states), work_by_charge_disposition=dict(committed),
                 cursor={"stage": cursor.get("stage"), "at": cursor.get("at"),
                         "retained_stage_frames": {stage: d["retained_frames"]
                                                  for stage, d in cursor.get("account", {}).items()}},
                 profile=original["structural_features"], original=named(target),
                 order=original["order"], cohort=original["cohort"], family=original["family"],
                 latest_repair_cursor=repair_progress[-1] if repair_progress else None,
                 repair_trajectory_chunks=len(repair_progress),
                 retained_record_bytes=retained_bytes, archive_charge_bytes=counters_bytes)
    return exact, identity(path)


def local_inputs(path, wave):
    plan = read_json(path / "PLAN.json")
    frozen = read_json(path / "FROZEN.json")
    require(identity(path / "FROZEN.json")["sha256"] == plan["frozen_sha256"], "Frozen preparation changed")
    require(identity(path / "CONFIG.json")["sha256"] == plan["config_sha256"], "Frozen config changed")
    release_path = path.with_name(path.name + "-RELEASE.json")
    release = read_json(release_path)
    registration = read_json(path / "REGISTERED.json")
    require(registration["campaign"] == plan["campaign"]
            and identity(release_path)["sha256"] == registration["release_sha256"]
            and release["investigation"] == wave and release["disposition"] == "RELEASED",
            "Registration without the exact prior wave release")
    controls = [path / name for name in ("PLAN.json", "CONFIG.json", "FROZEN.json", "NAMED.json", "REGISTERED.json")]
    controls.append(release_path)
    launches = sorted(path.glob("launch-*.json"))
    require(0 < len(launches) <= 3, "No released native launch or launch allowance exceeded")
    native = []
    for i, launch in enumerate(launches, 1):
        require(launch.stem == f"launch-{i:04d}", "Nonconsecutive native launch identity")
        disposition = read_json(path / launch.stem / "DISPOSITION.json")
        require(disposition["native"]["measured"]["active_processes"] == 0,
                "Native worker has not drained")
        require(i == len(launches) or disposition["status"] == "PAUSED", "Unadmitted follow-on launch")
        require(disposition["after"]["id"] == plan["campaign"], "Disposition belongs to another campaign")
        controls += [launch] + [path / launch.stem / name for name in
                                ("native.json", "DISPOSITION.json", "stdout.txt", "stderr.txt")]
        native.append(disposition)
    m = frozen["manifest"]
    require({k: v for k, v in m["budget"].items() if v} == BUDGETS[wave]
            and m["workers"] == 1 and m["gpu"] is False, "Unexpected effective campaign settings")
    return plan, frozen, native, controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wave", choices=BUDGETS)
    args = parser.parse_args()
    wave = args.wave
    control = REPO / "runs" / f"d399-{wave}"
    root = REPO / "runs" / "d399-archive" / wave
    compact = CAPSULE / f"AUDIT_{wave}.json"
    wall0, cpu0 = perf_counter(), process_time()
    meter = Controller()
    begin = meter.sample()
    plan, frozen, native, controls = local_inputs(control, wave)
    roster = read_json(CAPSULE / "ROSTER.json")
    require(len(roster["jobs"]) == len(frozen["jobs"]), "Empty or changed independent freeze")
    require(read_json(control / "NAMED.json") == [job["original"]["graph"] for job in roster["jobs"]],
            "Named input drift from independent freeze")
    literal = literal_verifier(APP)
    source_ids = {
        "audit": identity(Path(__file__)),
        "unchanged_lcl_checker": identity(REPO / "lcl" / "verify.py"),
        "v5_standalone_literal_checker": identity(APP / "verify.py"),
    }
    require(source_ids["v5_standalone_literal_checker"]["sha256"] == plan["release"]["files"]["verify.py"],
            "Standalone verifier is not the qualified release file")
    require(not compact.exists(), "Existing compact audit requires preserved predecessor")
    require(shutil.disk_usage(control).free > (24 << 30) + (4 << 30), "Custody archive requires additional storage")
    root.mkdir(parents=True, exist_ok=False)
    summary = {}
    index = {}
    cid = plan["campaign"]
    with closing(database(PRODUCTION.resolve())) as db:
        saved = db.execute("SELECT * FROM campaigns WHERE id=?", (cid,)).fetchone()
        require(saved is not None, "Drained campaign absent from production")
        campaign = dict(saved)
        manifest = json.loads(campaign["manifest"])
        require(all(manifest.get(k) == v for k, v in frozen["manifest"].items()), "Effective manifest drift")
        require(all(campaign[k] == v for k, v in native[-1]["after"].items() if k in campaign and k != "manifest"),
                "Read-only snapshot is newer or older than final native disposition")
        indexes = {}
        expected = {job["id"] for job in frozen["jobs"]}
        for table in ("charges", "records"):
            by_job = defaultdict(list)
            for row in db.execute(f"SELECT job,seq FROM {table} WHERE campaign=? ORDER BY seq", (cid,)):
                require(row["job"] in expected, "Unregistered job in drained campaign")
                by_job[row["job"]].append(row["seq"])
            indexes[table] = by_job
        jobs = db.execute("SELECT * FROM jobs WHERE campaign=? ORDER BY ordinal", (cid,))
        for job, prep, original in zip(jobs, frozen["jobs"], roster["jobs"], strict=True):
            result, file_id = archive_job(db, cid, dict(job), prep, original, literal, root, wave, indexes)
            summary[prep["id"]], index[prep["id"] + ".zip"] = result, file_id
        metrics = [dict(r) for r in db.execute("SELECT * FROM metrics WHERE campaign=? ORDER BY seq", (cid,))]
    retained = sum(r["retained_record_bytes"] for r in summary.values())
    require(retained == native[-1]["after"]["retained_record_bytes"] and retained <= (2 << 30),
            "Raw record body accounting differs from final disposition or ceiling")
    raw_capsule = {"campaign": campaign, "metrics": metrics, "plan": plan, "frozen": frozen, "native": native}
    write_new(root / "CAMPAIGN.json", raw_capsule)
    index["CAMPAIGN.json"] = identity(root / "CAMPAIGN.json")
    contents = {p.relative_to(REPO).as_posix(): identity(p) for p in controls}
    with zipfile.ZipFile(root / "CONTROL.zip", "x", compression=zipfile.ZIP_DEFLATED, compresslevel=4) as archive:
        archive.writestr("CONTROL_IDENTITIES.json", canonical(contents))
        for p in controls:
            archive.write(p, p.relative_to(REPO).as_posix())
    index["CONTROL.zip"] = identity(root / "CONTROL.zip")
    write_new(root / "INDEX.json", index)
    totals, contexts = Counter(), Counter()
    for job in summary.values():
        totals.update(job["tallies"])
        contexts.update(job["exact_matched_contexts"])
    end = meter.sample()
    report = {"wave": wave, "campaign": cid, "campaign_status": campaign["status"],
              "native_disposition": native[-1]["status"], "sources": source_ids,
              "archive_path": root.relative_to(REPO).as_posix(), "archive_identity": identity(root / "INDEX.json"),
              "archive_index": index, "total_work_units_debited": sum(r["spent"] for r in summary.values()),
              "total_positive_records": sum(r["all_positive_records_independently_checked"] for r in summary.values()),
              "total_retained_record_bytes": retained, "record_tallies": dict(totals), "matched_contexts": dict(contexts),
              "support_cpu_s": process_time() - cpu0, "support_wall_s": perf_counter() - wall0,
              "support_native_meter": {k: end[k] - begin[k] for k in end},
              "audit_scope": ("All retained literal positives checked with unchanged LCL checker. Fixed-receipt "
                              "arithmetic and provenance are checked without invoking search. First adverse "
                              "record per job/stage/kind and selected matched contrasts are sampled. "
                              "Solver terminal receipts report only their exact visited scope."),
              "classification": "PROVISIONAL retained numerical evidence", "jobs": summary}
    write_new(compact, report)
    print(json.dumps({k: report[k] for k in ("wave", "campaign", "campaign_status", "native_disposition",
                                           "archive_identity", "total_work_units_debited", "total_positive_records",
                                           "matched_contexts", "support_cpu_s", "support_wall_s")}, sort_keys=True))


if __name__ == "__main__":
    main()
