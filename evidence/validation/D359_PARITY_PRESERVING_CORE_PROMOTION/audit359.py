"""Independently check sealed D359 records. No coefficient or search imports."""

from hashlib import sha256
import importlib.util
import json
from math import factorial, perm, prod
from pathlib import Path
import sys
from zipfile import ZipFile
from zlib import crc32


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SLUG = "d359-20261205-r3"
RUN = ROOT / "runs" / SLUG
PRIOR_RUN = ROOT / "runs" / "d359-20261205-r2"
PRIOR_TERMINAL_SHA = "99b0b3cdf11a80bcf25708f7ea5c646f37102b99733e2f429e43b79b69fe5de9"
CHECKER_SHA = "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"
RESERVE = 2 << 20
FIELDS = ("read_bytes", "write_bytes")
RELEASE_FILES = {"SOURCE_FREEZE.json", "REGISTRATION.json", "ISSUED_ROSTER.json", "ISSUED_PACKET.md",
                 "FIXTURES.json", "EXECUTION_ALLOWLIST.md", "QUALIFICATION.json", "MATH_REVIEW.md",
                 "IMPLEMENTATION_REVIEW.md", "ADMISSION.md", "RECOVERY_R3_APPROVAL.md"}
LIMITS = {"cpu": 3600, "wall": 5400, "read": 8 << 30, "write": 2 << 30, "raw": 512 << 20,
          "memory": 2 << 30, "attempts": 3_000_000_000, "events": 4_000_000_000_000}
CHARGE_FIELDS = {"read_bytes": "read", "write_bytes": "write", "raw_bytes": "raw",
                 "cpu_seconds": "cpu", "wall_seconds": "wall", "attempts": "attempts", "events": "events"}


def require(predicate, message):
    if not predicate:
        raise ValueError(message)


def unique_pairs(items):
    result = dict(items)
    require(len(items) == len(result), "duplicate JSON key")
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique_pairs)


def read(path):
    require(path.stat().st_size <= 8 << 20, "administrative JSON size")
    return decode(path.read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return identity(stream)[0]


def identity(stream):
    hash_sum, crc, size = sha256(), 0, 0
    while chunk := stream.read(65536):
        hash_sum.update(chunk)
        crc = crc32(chunk, crc)
        size += len(chunk)
    return hash_sum.hexdigest(), crc, size


def archives(run):
    label = "SCIENCE_" + run.name.rsplit("-", 1)[-1].upper()
    index = HERE / (label + "_RAW_INDEX.json")
    document = read(index)
    require(document["schema"] == 1 and document["scratch"] == run.name, "archive index scope")
    expected_files = {p.relative_to(run).as_posix() for p in run.rglob("*") if p.is_file()
                      and (p.relative_to(run).parts[0].startswith("science-") or p.name in
                           {"DISCOVERY_START.json", "DISCOVERY_RESULT.json"})}
    paths = set()
    totals = []
    for index_number, item in enumerate(document["archives"], 1):
        path = HERE / f"{label}_RAW_{index_number:02d}.zip"
        require(item["path"] == path.name and path.stat().st_size == item["bytes"] <= 32 << 20
                and digest(path) == item["sha256"], "archive identity")
        with ZipFile(path) as archive:
            require(archive.namelist() == [x["path"] for x in item["members"]], "ZIP inventory")
            for info, entry in zip(archive.infolist(), item["members"], strict=True):
                name = entry["path"]
                require(name in expected_files and name not in paths, "archive member scope")
                paths.add(name)
                with archive.open(info) as member, (run / name).open("rb") as scratch:
                    expected = entry["sha256"], entry["crc32"], entry["bytes"]
                    require(info.file_size == expected[2] <= 31 << 20 and info.CRC == expected[1]
                            and identity(member) == expected and identity(scratch) == expected,
                            "archive member identity " + name)
        totals.append({"path": path.name, "sha256": item["sha256"], "bytes": item["bytes"],
                       "members": len(item["members"]),
                       "uncompressed": sum(x["bytes"] for x in item["members"])})
    require(paths == expected_files, "incomplete archived science inventory")
    return {"index_sha256": digest(index), "archives": totals}


def unrank(view, ordinal):
    """Rank inversion only for an already retained trace ordinal."""
    n, k = view["order"], len(view["core"])
    require(type(ordinal) is int and 1 <= ordinal <= perm(n, k) == view["placements"], "rank ordinal")
    available = list(range(n))
    rank = ordinal - 1
    ranks = []
    for position in range(k):
        index, rank = divmod(rank, perm(n - position - 1, k - position - 1))
        ranks.append(available.pop(index))
    return dict(zip(view["core"], ranks, strict=True)), available


def core_weights(view, ranks):
    return {abs(ranks[a] - ranks[b]) for a, b in view["core_edges"]}


def checked_row(raw):
    require(len(raw) <= 256 and raw.endswith(b"\n"), "retained trace row bound")
    row = decode(raw)
    require(type(row) is list and row and row[0] in ("s", "p", "c"), "retained trace shape")
    if row[0] == "p":
        require(len(row) == 4 and all(type(x) is int for x in row[1:])
                and row[2] in (0, 1) and row[3] in (0, 1), "retained pivot shape")
    else:
        require(len(row) == (4 if row[0] == "s" else 3)
                and all(type(x) is int for x in row[1:-1]) and row[-1] in ("R", "X", "O"),
                "retained source/comparator shape")
    return row


def positions(view, ordinal, code, totals):
    ranks, unused = unrank(view, ordinal)
    used = core_weights(view, ranks)
    require((code == "R") == (len(used) != len(view["core_edges"])), "literal core difference collision")
    totals["rows"] += 1
    totals[code] += 1
    return ranks, unused, used


def row_totals():
    return dict.fromkeys(("rows", "R", "X", "O"), 0)


def pool_bound(view):
    return factorial(view["pendants"]) // prod(factorial(quota) for quota in view["quotas"])


class Retained:
    def __init__(self, case):
        self.case = case
        self.logs = case["reductions"]
        self.sources = [row_totals() for _ in self.logs]
        self.comparator = row_totals()
        self.pivots = dict.fromkeys(("00", "01", "10", "11"), 0)
        self.first_sources, self.first_classes = {}, {}
        self.log, self.pending_index, self.origin = 0, 0, None
        self.pending = []
        self.joint = self.comp_odd = None

    def next_row(self):
        if self.joint is not None or self.comp_odd is not None:
            return None
        if self.pending_index < len(self.pending):
            log, ordinal = self.origin
            return ["p", log, ordinal, self.pending[self.pending_index]]
        while self.log < len(self.logs):
            count = self.sources[self.log]["rows"]
            if count < self.logs[self.log]["source"]["placements"]:
                return ["s", self.log, count + 1]
            self.log += 1
        count = self.comparator["rows"]
        return ["c", count + 1] if count < self.case["placements"] else None

    def accept(self, raw):
        row = checked_row(raw)
        expect = self.next_row()
        require(expect is not None and row[0] == expect[0], "invalid phase or post-terminal row")
        if row[0] == "p":
            _, b, local, outside = row
            require(b == expect[-1], "skipped/reordered eligible pivot")
            locator = (*self.origin, b)
            key = f"{local}{outside}"
            self.pivots[key] += 1
            self.first_classes.setdefault(key, (*locator, local, outside))
            self.pending_index += 1
            if local != outside:
                self.joint = locator
        else:
            require(row[:-1] == expect, "skipped/reordered core ordinal")
            if row[0] == "s":
                _, log, ordinal, code = row
                view = self.logs[log]["source"]
                ranks, unused, used = positions(view, ordinal, code, self.sources[log])
                self.pending_index, self.pending = 0, []
                self.origin = (log, ordinal)
                if code == "O":
                    self.first_sources.setdefault(log, ordinal)
                    donor = ranks[self.logs[log]["u"]]
                    self.pending = [b for b in unused if abs(b - donor) not in used]
            else:
                _, ordinal, code = row
                positions(self.case, ordinal, code, self.comparator)
                if code == "O":
                    self.comp_odd = ordinal

    def summary(self, line_count, result):
        remainder = self.next_row()
        outcome = ("JOINT_POSITIVE" if self.joint is not None else
                   "COMPARATOR_ODD" if self.comp_odd is not None else
                   "COMPARATOR_NO_ODD" if remainder is None else None)
        if result["status"] == "PROVISIONAL":
            require(outcome is not None and result["outcome"] == outcome and result["cursor"] is None,
                    "provisional disposition or cursor")
        else:
            require(result["status"] == result["outcome"] == "INCOMPLETE" and result["cursor"] == remainder
                    and (remainder is not None or result.get("native_stop") is True), "incomplete disposition")
        return {"rows": line_count, "sources": self.sources, "pivots": self.pivots,
                "comparator": self.comparator, "first_sources": [list(x) for x in self.first_sources.items()],
                "first_classes": [list(x) for x in self.first_classes.values()],
                "joint": list(self.joint) if self.joint is not None else None,
                "comparator_first_odd": self.comp_odd,
                "unvisited_source_by_log": [log["source"]["placements"] - totals["rows"]
                                            for log, totals in zip(self.logs, self.sources, strict=True)],
                "unvisited_terminal_logs": [i for i, counts in enumerate(self.sources) if not counts["rows"]],
                "unvisited_eligible_pivots_of_last_source": len(self.pending) - self.pending_index,
                "unvisited_comparator": self.case["placements"] - self.comparator["rows"],
                "next_row": remainder}


def checker_module():
    path = ROOT / "lcl" / "verify.py"
    require(digest(path) == CHECKER_SHA, "unchanged checker binding")
    spec = importlib.util.spec_from_file_location("original_checker_d359_review", path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    return checker


def physical_pair(checker, view, ranks, labels, totals, kind):
    require(list(ranks) == view["core"] and type(labels) is dict and
            all(labels[v] == rank for v, rank in ranks.items()), "literal core naming/ranks")
    for graph_type, assignment in (("original", labels), ("reversal", {
            view["reversal_map"][v]: value for v, value in labels.items()})):
        graph = view[graph_type]
        identity_value = view[graph_type + "_sha256"]
        require(checker.verify_graph(graph)["graph_digest"] == identity_value,
                "literal graph identity")
        require(checker.verify_certificate(graph, assignment, identity_value)["valid"],
                "unchanged checker rejects literal certificate")
        n = len(graph["vertices"])
        require(set(assignment) == set(graph["vertices"]) and all(type(x) is int for x in assignment.values())
                and sorted(assignment.values()) == list(range(n)) and
                sorted(abs(assignment[a] - assignment[b]) for a, b in graph["edges"]) == list(range(1, n)),
                "independently evaluated literal inventories")
    totals[kind] = totals.get(kind, 0) + 1
    totals["differences_per_direction"] += view["order"] - 1


def inspect_witnesses(checker, retained, result):
    totals = {"differences_per_direction": 0}
    for item, loc in zip(result["first_sources"], retained.first_sources.items(), strict=True):
        log, ordinal = loc
        view = retained.logs[log]["source"]
        ranks, _ = unrank(view, ordinal)
        require((item["log"], item["ordinal"]) == loc and item["core"] == list(ranks.values())
                and type(item["integer_count"]) is int and 0 < item["integer_count"] <= pool_bound(view)
                and item["integer_count"] % 2 == 1, "retained first odd source count and identity")
        physical_pair(checker, view, ranks, item["labels"], totals, "first_source_pairs")
    joint_item = None
    for item, loc in zip(result["first_classes"], retained.first_classes.values(), strict=True):
        log, ordinal, b, local, outside = loc
        require(tuple(item[name] for name in ("log", "ordinal", "b", "local", "nonlocal")) == loc,
                "retained first class identity")
        binding = retained.logs[log]
        source_ranks, _ = unrank(binding["source"], ordinal)
        merged = source_ranks | {binding["v"]: b}
        target_ranks = {v: merged[v] for v in retained.case["core"]}
        require(item["core"] == list(target_ranks.values()), "promoted core rank binding")
        require(all(type(item[name + "_count"]) is int for name in ("local", "nonlocal")) and
                item["local_count"] + item["nonlocal_count"] <= pool_bound(retained.case), "partition count bound")
        for name, parity in (("local", local), ("nonlocal", outside)):
            count, labels = item[name + "_count"], item[name + "_labels"]
            require(type(count) is int and count >= 0 and count % 2 == parity and (labels is None) == (count == 0),
                    "retained first class integer/parity agreement")
            if labels is None:
                continue
            physical_pair(checker, retained.case, target_ranks, labels, totals, name + "_target_pairs")
            before = [abs(labels[u] - labels[binding["u"]]) for u in binding["moved"]]
            after = [abs(labels[u] - b) for u in binding["moved"]]
            require((sorted(before) == sorted(after)) == (name == "local"), "wrong literal promotion class")
            if name == "local":
                physical_pair(checker, binding["source"], source_ranks, labels, totals, "source_merge_pairs")
            if retained.joint == loc[:3] and parity == 1:
                joint_item = {"log": log, "ordinal": ordinal, "b": b,
                              "core": list(target_ranks.values()), "target_labels": labels}
    require(result["joint"] == joint_item and (joint_item is None) == (retained.joint is None),
            "joint retained witness alias")
    if retained.comp_odd is None:
        require(result["comparator"] is None, "unlicensed comparator certificate")
    else:
        item = result["comparator"]
        ranks, _ = unrank(retained.case, retained.comp_odd)
        require(item["ordinal"] == retained.comp_odd and item["core"] == list(ranks.values())
                and type(item["integer_count"]) is int and 0 < item["integer_count"] <= pool_bound(retained.case)
                and item["integer_count"] % 2 == 1, "retained comparator witness binding")
        physical_pair(checker, retained.case, ranks, item["labels"], totals, "comparator_pairs")
    return totals


def ordered_windows(jobs, outer, reserved):
    aggregate = {}
    for key in FIELDS:
        prior, windows = 0, 0
        gaps = []
        for job in jobs:
            start, end = (job[when][key] for when in ("outer_before", "outer_after"))
            require(0 <= prior <= start <= end and end - start == job[key], "native I/O window mismatch")
            windows += end - start
            gaps.append({"job": job["id"], "before": start - prior})
            prior = end
        tail = outer[key] - prior
        require(tail >= 0 and windows + sum(g["before"] for g in gaps) + tail == outer[key], "native telescope")
        aggregate[key] = {"native": outer[key], "job_windows": windows, "gaps": gaps,
                          "tail": tail, "reserved": reserved, "charge": outer[key] + reserved}
    return aggregate


def prior_invalidation(release, ids):
    history = release["recovery"]
    previous = PRIOR_RUN / "DISCOVERY_RESULT.json"
    require(digest(previous) == PRIOR_TERMINAL_SHA and history["scratch"] == str(PRIOR_RUN)
            and history["prior_allocation"] == "initial-01" and history["replacement_allocation"] == "rerun-01"
            and history["original"] == ids[0] and history["job"] == "science-" + ids[0]
            and history["full_individual_charge"] == LIMITS, "dedicated recovery identity and limits")
    require(all(digest(PRIOR_RUN / name) == value for name, value in history["retained_sha256"].items()),
            "invalidated bytes changed")
    terminal = read(previous)
    prior_jobs = terminal["jobs"]
    require(len(prior_jobs) == len(terminal["booked"]) == len(terminal["rows"]) == 1 and
            terminal["unvisited"] == ids[1:] and terminal["uncertain_booked"] == [] and
            terminal["qualifying_reruns"] == 0 and prior_jobs[0]["counter_basis"] == "UNSEALED_ALLOCATION" and
            terminal["rows"][0]["result"]["status"] == "INCOMPLETE_UNSEALED", "invalidated prefix disposition")
    account = ordered_windows(prior_jobs, terminal["outer"], RESERVE)
    require(account == terminal["outer_aggregate_io"] == history["separate_native_observation"]["outer_io"],
            "prior counter window identity")
    return {"terminal_sha256": PRIOR_TERMINAL_SHA, "charged_full_initial_allocation": LIMITS,
            "recovery_count": 1, "native_observation": account, "archives": archives(PRIOR_RUN)}


def inspect_job(checker, case, job, occurrence, frozen, released, allocation):
    named = "science-" + case["id"]
    folder = RUN / named
    plan = RUN / (named + ".json")
    cfg = read(plan)
    result = read(folder / "result.json")
    ready, go = (read(folder / (x + ".json")) for x in ("ready", "go"))
    require(job == read(folder / "receipt.json") and occurrence == read(RUN / (named + "-DISPOSITION.json"))
            and occurrence == {"original": case["id"], "job": named, "allocation": allocation, "result": result}
            and job["allocation"] == allocation, "native receipt/disposition")
    require(cfg["mode"] == "science" and cfg["operand"] == case["id"] and cfg["freeze"] == frozen
            and cfg["limits"] == LIMITS
            and cfg["release"] == released and job["id"] == cfg["id"] == result["id"] == named
            and result["config_sha256"] == job["config_sha256"] == ready["config_sha256"] == digest(plan)
            and job["result_sha256"] == digest(folder / "result.json") and ready == go == job["ready_identity"],
            "identity/freeze/release/ready/go mismatch")
    require(job["returned"] == 0 and job["drain"]["pids"] == []
            and job["drain"]["job"]["active"] == 0 and job["drain"]["job"]["started"] == 1
            and job["counter_basis"] == "WORKER_AND_CONTROLLER" and not job["observed_cap_violation"]
            and (job["termination"] is None or result["status"] == "INCOMPLETE"), "attribution, caps and drain")
    for state in ("suspended", "ready"):
        inner, outer = (job[state][scope] for scope in ("inner", "outer"))
        require(inner["job"]["active"] == inner["job"]["started"] == 1 and outer["job"]["active"] == 2
                and {process["pid"] for process in inner["pids"]} == {ready["pid"]}
                and ready["pid"] in {process["pid"] for process in outer["pids"]}
                and len({process["pid"] for process in outer["pids"]}) == 2,
                "simultaneous process attribution")
    require(job["outer_after"]["peak_process_commit"] <= 2 << 30
            and job["drain"]["job"]["peak_process_commit"] <= 2 << 30
            and job["outer_after"]["peak_job_commit"] <= 4 << 30 and job["free_bytes"] >= 16 << 30,
            "native physical ceilings")
    retained = Retained(case)
    line_count, size, longest, full_trace = 0, 0, 0, sha256()
    with (folder / "trace.jsonl").open("rb") as stream:
        while raw := stream.readline(257):
            retained.accept(raw)
            full_trace.update(raw)
            line_count += 1
            size += len(raw)
            longest = max(longest, len(raw))
    require(full_trace.hexdigest() == result["trace_sha256"] and size == result["trace_bytes"], "trace identity")
    events = 393216 + 20000 * line_count + 48 * size + 1024 * ((line_count + 127) // 128 + 1)
    summary = retained.summary(line_count, result)
    peak = result["peak_dp_keys"]
    require(type(peak) is int and 0 <= peak <= 4096 and job["trace_audit"] == {
        "lines": line_count, "summary": summary, "peak_dp_keys_completed_returns": peak,
        "trace_controller_events": events}, "archived controller audit agreement")
    require(job["terminal_poll_checks"] == (line_count + 127) // 128 + 3,
            "charged parser checks and two terminal integrity polls")
    limits = cfg["limits"]
    require(job["attempts"] == result["counts"]["attempts"] and line_count <= job["attempts"] <= limits["attempts"]
            and job["events"] == result["counts"]["events"] + events <= limits["events"]
            and job["worker_seconds"] + job["controller_seconds"] + .25 <= limits["cpu"]
            and job["wall_seconds"] + .5 <= limits["wall"] and job["read_bytes"] + RESERVE <= limits["read"]
            and job["write_bytes"] + RESERVE <= limits["write"]
            and job["raw_bytes_before_receipt"] + 131072 <= limits["raw"], "individual job resource account")
    return {"original": case["id"], "allocation": allocation, "outcome": result["outcome"], "status": result["status"],
            "trace": summary, "trace_bytes": size, "longest_row": longest, "trace_charge": events,
            "checker_pairs": inspect_witnesses(checker, retained, result)}


def main():
    require(len(sys.argv) == 1 and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            "exact retained audit invocation")
    release_path, freeze_path = (HERE / p for p in ("RELEASE.json", "SOURCE_FREEZE.json"))
    release = read(release_path)
    freeze = read(freeze_path)
    require(release["task"] == "D359" and release["initial_jobs"] == 5 and release["rerun_jobs"] == 1
            and release["identity"] == freeze["acceptance"]
            and set(release["bindings"]) == RELEASE_FILES
            and all(digest(HERE / name) == value for name, value in release["bindings"].items()), "live release bindings")
    require(freeze["python"] == sys.executable and freeze["version"] == sys.version and freeze["scratch"] == str(RUN)
            and RUN.resolve() == RUN, "audit runtime/scratch identity")
    for area in ("sources", "inputs", "dependencies", "runtime"):
        require(all(digest(HERE / name) == value for name, value in freeze[area].items()), "frozen " + area)
    frozen, released = digest(freeze_path), digest(release_path)
    start_path, result_path = (RUN / p for p in ("DISCOVERY_START.json", "DISCOVERY_RESULT.json"))
    start, result = read(start_path), read(result_path)
    register = HERE / "REGISTRATION.json"
    require(start["release"] == result["release"] == released and start["registry"] == digest(register)
            and start["custody_reserve_per_started_case_bytes_each_direction"] == RESERVE
            and not result["uncertain_booked"], "fresh release and custody")
    cases = read(register)["originals"]
    ids = [case["id"] for case in cases]
    launched = result["booked"]
    schedule = {name: "rerun-01" if i == 1 else f"initial-{i:02d}" for i, name in enumerate(ids, 1)}
    require(start["originals"] == ids and launched == ["science-" + name for name in ids[:len(launched)]]
            and result["unvisited"] == ids[len(launched):] and release["allocation_schedule"] == schedule ==
            start["allocation_schedule"] and result["qualifying_reruns"] == int(bool(launched)),
            "sealed rerun then initial roster prefix")
    prior = prior_invalidation(release, ids)
    checked_archives = archives(RUN)
    checker = checker_module()
    jobs = result["jobs"]
    rows = [inspect_job(checker, case, job, row, frozen, released, schedule[case["id"]]) for case, job, row in
            zip(cases[:len(launched)], jobs, result["rows"], strict=True)]
    account = ordered_windows(jobs, result["outer"], len(launched) * RESERVE)
    require(account == result["outer_aggregate_io"], "aggregate I/O account disagreement")
    counters = {"attempts": sum(job["attempts"] for job in jobs), "events": sum(job["events"] for job in jobs),
                "read_bytes": account["read_bytes"]["charge"], "write_bytes": account["write_bytes"]["charge"],
                "raw_bytes": sum(job["raw_bytes_before_receipt"] + 131072 for job in jobs)}
    outer = result["outer"]
    native_cpu_ticks = outer["user_ticks"] + outer["kernel_ticks"]
    charged_native_cpu = native_cpu_ticks / 10_000_000 + len(jobs) / 4
    charged_last_window_wall = max((job["end_ms"] for job in jobs), default=0) / 1000 + len(jobs) / 2
    prior_charge = {field: LIMITS[name] for field, name in CHARGE_FIELDS.items()}
    r3 = start["r3_limits"]
    require(r3 == {name: 6 * value for name, value in prior_charge.items()} and
            all(value <= r3[key] for key, value in counters.items()) and charged_native_cpu <= r3["cpu_seconds"] and
            charged_last_window_wall <= r3["wall_seconds"] and
            outer["active"] == 1 and outer["started"] == len(jobs) + 1 and
            not result["outer_cap_failure"], "r3 science aggregate limit")
    allocation = result["allocation_account"]
    combined_reserved = {field: (len(launched) + 1) * value for field, value in prior_charge.items()}
    combined_limits = {field: 9 * value for field, value in prior_charge.items()}
    require(start["recovery"] == release["recovery"] and
            allocation["prior_invalidated"] == start["opening_allocation_account"]["prior_invalidated"] ==
            {"release": release["recovery"]["release_sha256"], "job": "science-" + ids[0],
             "allocation": "initial-01", "charged": prior_charge} and
            allocation["current_bookings"] == {"science-" + name: schedule[name] for name in ids[:len(launched)]} and
            allocation["current_reserved_maxima"] == {field: len(launched) * value for field, value in prior_charge.items()}
            and allocation["packet_charged_plus_reserved_maxima"] == combined_reserved and
            allocation["packet_combined_limits"] == combined_limits and
            allocation["packet_initial_slots_booked"] == max(1, len(launched)) and
            allocation["packet_rerun_slots_booked"] == result["qualifying_reruns"] and
            all(value <= combined_limits[field] for field, value in combined_reserved.items()),
            "prior full individual charge and reserved combined limits")
    report = {"status": "PASS_RETAINED_RECORDS", "scope": "retained records, no coefficient or candidate replay",
              "freeze_sha256": frozen, "release_sha256": released, "start_sha256": digest(start_path),
              "terminal_sha256": digest(result_path), "archives": checked_archives, "rows": rows,
              "invalidated_prior": prior, "allocation_schedule": schedule, "allocation_account": allocation,
              "stop_gate": result["stop_gate"], "unvisited": result["unvisited"], "outer_aggregate_io": account,
              "outer_native": outer, "charged_counters": counters, "checker_sha256": CHECKER_SHA,
              "charged_native_cpu_seconds": charged_native_cpu,
              "charged_wall_through_last_job_window_seconds": charged_last_window_wall}
    path = RUN / "AUDIT.json"
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    print(report["status"], len(rows), sum(row["trace"]["rows"] for row in rows), digest(path), flush=True)


if __name__ == "__main__":
    main()
