"""Independent D361 retained-record checks, with no worker or selector imports."""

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
RUN = ROOT / "runs" / "d361-20261205-r1"
CHECKER = ROOT / "lcl" / "verify.py"
CHECKER_SHA = "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"
RESERVE = 2 << 20
FIRST_FIELDS = ("first_g3", "first_odd")
BINDINGS = {"SOURCE_FREEZE.json", "REGISTRATION.json", "ISSUED_ROSTER.json", "ISSUED_PACKET.md",
            "FIXTURES.json", "EXECUTION_ALLOWLIST.md", "QUALIFICATION.json", "MATH_REVIEW.md",
            "IMPLEMENTATION_REVIEW.md", "ADMISSION.md"}
LIMITS = {"cpu": 7200, "wall": 10800, "read": 8 << 30, "write": 2 << 30, "raw": 256 << 20,
          "memory": 2 << 30, "attempts": 8_000_000_000, "events": 8_000_000_000_000}


def require(predicate, message):
    if not predicate:
        raise ValueError(message)


def pairs(items):
    result = dict(items)
    require(len(result) == len(items), "duplicate JSON key")
    return result


def nonfinite(value):
    raise ValueError("nonfinite retained JSON " + value)


def decode(raw):
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=nonfinite)


def read(path):
    require(path.stat().st_size <= 8 << 20, "administrative record is oversized")
    return decode(path.read_bytes())


def stream_identity(stream):
    hashed, crc, size = sha256(), 0, 0
    while chunk := stream.read(65536):
        hashed.update(chunk)
        crc = crc32(chunk, crc)
        size += len(chunk)
    return hashed.hexdigest(), crc, size


def sha(path):
    with path.open("rb") as stream:
        return stream_identity(stream)[0]


def archive_identity():
    index = HERE / "SCIENCE_R1_RAW_INDEX.json"
    bundle = read(index)
    require(bundle["schema"] == 1 and bundle["scratch"] == RUN.name, "archive/index run scope")
    expected = {p.relative_to(RUN).as_posix() for p in RUN.rglob("*") if p.is_file()
                and (p.relative_to(RUN).parts[0].startswith("science-") or p.name in
                     {"DISCOVERY_START.json", "DISCOVERY_RESULT.json"})}
    retained = set()
    archives = []
    for part, record in enumerate(bundle["archives"], 1):
        path = HERE / f"SCIENCE_R1_RAW_{part:02d}.zip"
        require(record["path"] == path.name and record["bytes"] == path.stat().st_size <= 32 << 20
                and record["sha256"] == sha(path), "archive digest or byte ceiling")
        members = record["members"]
        with ZipFile(path) as archive:
            require(archive.namelist() == [item["path"] for item in members], "archive member order")
            for info, item in zip(archive.infolist(), members, strict=True):
                member = item["path"]
                require(member in expected and member not in retained, "member outside exact run scope")
                retained.add(member)
                identity = item["sha256"], item["crc32"], item["bytes"]
                with archive.open(info) as stored, (RUN / member).open("rb") as actual:
                    require(info.file_size == identity[2] <= 31 << 20 and info.CRC == identity[1]
                            and stream_identity(stored) == identity == stream_identity(actual),
                            "physical ZIP/scratch custody " + member)
        archives.append({"path": path.name, "sha256": record["sha256"], "members": len(members),
                         "bytes": record["bytes"], "uncompressed": sum(item["bytes"] for item in members)})
    require(retained == expected, "complete archive member inventory")
    return {"index_sha256": sha(index), "parts": archives}


def rank_by_ordinal(n, k, ordinal):
    """Locate a retained normalized row using exact lexicographic suffix counts."""
    require(type(ordinal) is int and 1 <= ordinal <= k * perm(n - 1, k - 1), "retained normalized ordinal")
    available = list(range(n))
    result = []
    offset = ordinal - 1
    for position in range(k):
        width = k - position - 1
        for rank in available:
            remaining = len(available) - 1
            if 0 in available and rank != 0:
                count = width * perm(remaining - 1, width - 1) if width else 0
            else:
                count = perm(remaining, width)
            if offset < count:
                result.append(rank)
                available.remove(rank)
                break
            offset -= count
        else:
            raise ValueError("retained ordinal outside its exact alphabet")
    require(offset == 0 and 0 in result, "retained ordinal normalization residue")
    return result


def weights(edges, labels):
    return [abs(labels[u] - labels[v]) for u, v in edges]


def checker_module():
    require(sha(CHECKER) == CHECKER_SHA, "changed original-target checker")
    spec = importlib.util.spec_from_file_location("independent_d361_original_check", CHECKER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def graph_inventories(case, checker):
    original, reversal = case["original"], case["reversal"]
    names = set(original["vertices"])
    n = len(names)
    require(n == case["order"] == len(original["vertices"]) <= 15, "named original order")
    edges = {tuple(sorted(edge)) for edge in original["edges"]}
    require(len(edges) == len(original["edges"]) == n - 1, "named original edge inventory")
    adjacency = {v: set() for v in names}
    for u, v in edges:
        require(u != v and u in names and v in names, "named original incidence")
        adjacency[u].add(v)
        adjacency[v].add(u)
    core = sorted(v for v in names if len(adjacency[v]) > 1)
    core_edges = sorted((u, v) for u, v in edges if u in core and v in core)
    pools = {v: sorted(adjacency[v] - set(core)) for v in core}
    hosts = [v for v in core if pools[v]]
    quotas = [len(pools[v]) for v in hosts]
    k, L = len(core), sum(quotas)
    require(core == case["core"] and 2 <= k == case["core_order"] <= 6
            and L == case["pendants"] <= 11 and n == k + L
            and core_edges == sorted(tuple(sorted(e)) for e in case["core_edges"])
            and len(core_edges) == k - 1 and hosts == case["hosts"] and quotas == case["quotas"]
            and [pools[v] for v in hosts] == case["pools"], "actual named core and pool inventories")
    require(case["placements"] == k * perm(n - 1, k - 1)
            and case["dp_keys"] == (1 << L) * prod(q + 1 for q in quotas) <= 131072,
            "registered placement and DP envelopes")
    rmap = case["reversal_map"]
    require(set(rmap) == names and len(set(rmap.values())) == n and set(rmap.values()) == set(reversal["vertices"])
            and {tuple(sorted((rmap[u], rmap[v]))) for u, v in edges}
            == {tuple(sorted(edge)) for edge in reversal["edges"]}, "literal reversal transport")
    for side, graph in (("original", original), ("reversal", reversal)):
        verified = checker.verify_graph(graph)
        require(verified["valid"] and verified["graph_digest"] == case[side + "_sha256"],
                "unchanged checker graph binding")
    return edges, core_edges, pools


def prune_reason(core, core_edges, pools, n, ranks):
    h = dict(zip(core, ranks, strict=True))
    if len(set(weights(core_edges, h))) < len(core_edges):
        return "R"
    zero = core[ranks.index(0)]
    highest = max(ranks)
    if n - 1 - highest > len(pools[zero]):
        return "E"
    other = core[ranks.index(highest)]
    if tuple(sorted((zero, other))) not in core_edges:
        return "D"
    return None


def literal_pool(case, h, pools, descending):
    assigned = dict(h)
    unused = iter(sorted(set(range(case["order"])) - set(h.values())))
    for v in sorted(h, key=h.__getitem__, reverse=descending):
        for leaf in pools[v]:
            assigned[leaf] = next(unused)
    return assigned


def inventory_ok(case, labels):
    return type(labels) is dict and set(labels) == set(case["original"]["vertices"]) and \
        all(type(value) is int for value in labels.values()) and \
        sorted(labels.values()) == list(range(case["order"])) and \
        sorted(weights(case["original"]["edges"], labels)) == list(range(1, case["order"]))


def check_witnesses(checker, case, pools, result, first, orientation):
    records = []
    pool_bound = factorial(case["pendants"]) // prod(factorial(q) for q in case["quotas"])
    for field in FIRST_FIELDS:
        ordinal, item = first[field], result[field]
        if ordinal is None:
            require(item is None, "unbound retained witness " + field)
            continue
        require(type(item) is dict and set(item) == {"ordinal", "core", "labels", "integer_count"}
                and type(item["ordinal"]) is int and item["ordinal"] == ordinal, "first witness shape and locator")
        vector = rank_by_ordinal(case["order"], case["core_order"], ordinal)
        labels = item["labels"]
        require(inventory_ok(case, labels) and type(item["core"]) is list
                and all(type(rank) is int for rank in item["core"])
                and item["core"] == vector == [labels[v] for v in case["core"]],
                "original label, difference and core-rank inventories")
        count = item["integer_count"]
        require(type(count) is int and 0 < count <= pool_bound and count % 2 == 1
                and (field == "first_odd" or count == 1), "recorded first exact integer/parity receipt")
        h = dict(zip(case["core"], vector, strict=True))
        increasing = literal_pool(case, h, pools, False)
        decreasing = literal_pool(case, h, pools, True)
        in_ok, de_ok = inventory_ok(case, increasing), inventory_ok(case, decreasing)
        if field == "first_g3":
            require((in_ok, de_ok) == (orientation in ("M", "B"), orientation in ("T", "B")),
                    "literal extremal orientation of first G3")
            chosen = increasing if in_ok else decreasing
            require(all({labels[x] for x in leaves} == {chosen[x] for x in leaves} for leaves in pools.values()),
                    "literal actual extremal pools")
        else:
            require(not in_ok and not de_ok, "first odd witness scope relative to G3")
        reversed_labels = {case["reversal_map"][v]: value for v, value in labels.items()}
        for side, certificate in (("original", labels), ("reversal", reversed_labels)):
            graph, digest = case[side], case[side + "_sha256"]
            require(checker.verify_certificate(graph, certificate, digest)["valid"]
                    and sorted(weights(graph["edges"], certificate)) == list(range(1, case["order"])),
                    "unchanged certificate checker and literal differences " + side)
        records.append({"predicate": field, "ordinal": ordinal, "integer_count": count,
                        "increasing_ok": in_ok, "decreasing_ok": de_ok})
    return {"occurrences": records, "distinct_checker_pairs": len(records),
            "differences_per_direction": (case["order"] - 1) * len(records)}


def phase_sidecars(folder, result, receipt, placements):
    ready_path, go_path = (folder / name for name in ("phase-a-ready.json", "phase-b-go.json"))
    review, release = receipt.get("phase_review"), receipt.get("phase_b_release")
    if not ready_path.is_file():
        require(review is None and release is None and not go_path.exists(), "unbound A review or B release")
        return None, None, False
    require(ready_path.stat().st_size <= 4096, "bounded A sidecar")
    ready = read(ready_path)
    require(set(ready) == {"id", "config_sha256", "rows", "trace_bytes", "trace_sha256", "counts", "literal_checks"}
            and ready["id"] == result["id"] and ready["config_sha256"] == result["config_sha256"]
            and type(ready["rows"]) is int and ready["rows"] == placements
            and type(ready["trace_bytes"]) is int and 0 < ready["trace_bytes"] <= result["trace_bytes"]
            and type(ready["literal_checks"]) is int and 0 <= ready["literal_checks"] <= placements
            and type(ready["trace_sha256"]) is str and len(ready["trace_sha256"]) == 64
            and set(ready["counts"]) == {"attempts", "events"}
            and all(type(value) is int and 0 <= value <= result["counts"][k]
                    for k, value in ready["counts"].items())
            and ready["counts"]["attempts"] >= placements, "committed A sidecar and counter scope")
    approved = go_path.is_file()
    if review is not None:
        require(type(review) is dict and set(review) == {"rows", "events", "status"}
                and type(review["rows"]) is int and 0 <= review["rows"] <= placements
                and type(review["events"]) is int and review["events"] >= 20_000
                and review["status"] == ("VERIFIED" if approved else "INCOMPLETE"), "review receipt shape")
    if approved:
        ready_hash = sha(ready_path)
        expected = {"id": result["id"], "config_sha256": result["config_sha256"], "ready_sha256": ready_hash}
        require(go_path.stat().st_size <= 4096 and read(go_path) == expected
                and release == {"ready": ready, "ready_sha256": ready_hash}
                and review is not None and review["rows"] == placements, "authenticated B gate")
    else:
        require(release is None, "B release missing committed receipt")
    return ready, review, approved


def inspect_trace(folder, case, result, receipt, checker, core_edges, pools):
    n, k, cap = case["order"], case["core_order"], case["placements"]
    ready, review, approved = phase_sidecars(folder, result, receipt, cap)
    a = dict.fromkeys(("R", "E", "D", "X", "M", "T", "B"), 0)
    b = dict.fromkeys(("R", "E", "D", "X", "O"), 0)
    a_count = b_count = byte_count = longest = review_bytes = 0
    first = dict.fromkeys(FIRST_FIELDS)
    orientation = None
    full_hash, a_hash = sha256(), sha256()
    a_bytes = 0
    with (folder / "trace.jsonl").open("rb") as stream:
        while raw := stream.readline(129):
            require(raw.endswith(b"\n") and len(raw) <= 128, "retained row byte bound")
            row = decode(raw)
            require(type(row) is list and len(row) == 3 and type(row[1]) is int and type(row[2]) is str
                    and json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n" == raw,
                    "canonical three-field trace row")
            stage, ordinal, reason = row
            if a_count < cap:
                require(stage == "a" and first["first_g3"] is None
                        and ordinal == a_count + 1 and reason in a, "exact A order or G3 stop")
                a_count += 1
                a[reason] += 1
                a_bytes += len(raw)
                a_hash.update(raw)
                if review is not None and a_count == review["rows"]:
                    review_bytes = a_bytes
                if reason in ("M", "T", "B"):
                    first["first_g3"], orientation = ordinal, reason
            else:
                require(stage == "b" and approved and first["first_g3"] is None and first["first_odd"] is None
                        and ordinal == b_count + 1 <= cap and reason in b, "exact B gate, order or odd stop")
                b_count += 1
                b[reason] += 1
                if reason == "O":
                    first["first_odd"] = ordinal
            vector = rank_by_ordinal(n, k, ordinal)
            inferred = prune_reason(case["core"], core_edges, pools, n, vector)
            require((reason if reason in ("R", "E", "D") else None) == inferred,
                    "literal R/E/D reason at retained normalized ordinal")
            byte_count += len(raw)
            longest = max(longest, len(raw))
            full_hash.update(raw)
    require(result["trace_sha256"] == full_hash.hexdigest() and result["trace_bytes"] == byte_count,
            "complete trace byte identity")
    if ready is not None:
        require(a_count == cap and first["first_g3"] is None and ready["trace_bytes"] == a_bytes
                and ready["trace_sha256"] == a_hash.hexdigest() and ready["literal_checks"] == a["X"],
                "reviewed A mathematical scope and retained-prefix binding")
    if review is not None:
        rows = review["rows"]
        reached = 20_000 + 131072 + 20_000 * rows + 48 * review_bytes + 1024 * ((rows + 127) // 128)
        if approved:
            require(review["events"] == reached + 1024, "complete live A review event charge")
        else:
            admissible = {reached}
            if rows == 0:
                admissible.add(20_000)
            if rows == cap or rows % 128 == 0:
                admissible.add(reached + 1024)
            require(review["events"] in admissible, "charged interrupted live A review prefix")
    cursor = None
    if a_count < cap and first["first_g3"] is None:
        cursor = ["a", a_count + 1]
    elif first["first_g3"] is None and first["first_odd"] is None and b_count < cap:
        cursor = ["b", b_count + 1]
    if first["first_g3"] is not None:
        outcome = "G3_POSITIVE"
    elif first["first_odd"] is not None:
        outcome = "ODD_WITHOUT_G3"
    elif cursor is None:
        outcome = "NO_G3_OR_ODD"
    else:
        outcome = "INCOMPLETE"
    stop = result.get("native_stop", False)
    require(result["cursor"] == cursor and type(stop) is bool
            and (result["cursor"] is None or type(result["cursor"][1]) is int),
            "exact terminal cursor and native-stop type")
    if result["status"] == "PROVISIONAL":
        require(cursor is None and not stop and result["outcome"] == outcome, "provisional status and actual stop")
    else:
        require(result["status"] == result["outcome"] == "INCOMPLETE" and (cursor is not None or stop),
                "incomplete status and actual stop")
    summary = {"phase_a": {"rows": a_count, "unvisited": cap - a_count, "reasons": a,
                           "literal_checks": a["X"] + a["M"] + a["T"] + a["B"]},
               "phase_b": {"rows": b_count, "unvisited": cap - b_count, "reasons": b,
                           "approved": approved, "unvisited_due_to_g3": first["first_g3"] is not None},
               **first, "first_g3_orientation": orientation, "next_row": cursor}
    return summary, longest, check_witnesses(checker, case, pools, result, first, orientation)


def verify_native_job(case, job, occurrence, checker, freeze_sha, release_sha):
    named = "science-" + case["id"]
    allocation = "initial-" + case["id"][-2:]
    folder = RUN / named
    plan = RUN / (named + ".json")
    result_file = folder / "result.json"
    configuration, result = read(plan), read(result_file)
    require(job == read(folder / "receipt.json") and occurrence == read(RUN / (named + "-DISPOSITION.json"))
            == {"original": case["id"], "job": named, "allocation": allocation, "result": result},
            "native job disposition and retained worker result")
    identity = read(folder / "ready.json")
    require(configuration["mode"] == "science" and configuration["operand"] == case["id"]
            and configuration["id"] == named and job["allocation"] == allocation and job["release"] == release_sha
            and configuration["freeze"] == freeze_sha and configuration["release"] == release_sha
            and configuration["limits"] == LIMITS and identity == read(folder / "go.json") == job["ready_identity"]
            and sha(plan) == result["config_sha256"] == job["config_sha256"] == identity["config_sha256"]
            and sha(result_file) == job["result_sha256"] and job["id"] == result["id"] == named,
            "exact plan, freeze, release and ready/go bindings")
    require(job["returned"] == 0 and job["drain"]["job"]["active"] == 0
            and job["drain"]["job"]["started"] == 1 and job["drain"]["pids"] == []
            and not job["observed_cap_violation"] and job["counter_basis"] == "WORKER_AND_CONTROLLER"
            and (job["termination"] is None or result["status"] == "INCOMPLETE"), "native exit and drain")
    stop_on_disk = (folder / "stop.request").exists()
    require((not stop_on_disk or result["status"] == "INCOMPLETE")
            and (not result.get("native_stop") or stop_on_disk), "sticky native stop custody")
    require(job["limits"]["process_slots"] == 1 and job["limits"]["process_memory"] == 2 << 30
            and job["limits"]["job_memory"] == 4 << 30, "native per-job limits")
    for phase in ("suspended", "ready"):
        require(job[phase]["inner"]["job"]["active"] == 1 and job[phase]["outer"]["job"]["active"] == 2
                and {p["pid"] for p in job[phase]["inner"]["pids"]} == {identity["pid"]}
                and identity["pid"] in {p["pid"] for p in job[phase]["outer"]["pids"]}, "native process attribution")
    _, core_edges, pools = graph_inventories(case, checker)
    summary, longest, checked = inspect_trace(folder, case, result, job, checker, core_edges, pools)
    line_count = summary["phase_a"]["rows"] + summary["phase_b"]["rows"]
    checkpoints = (line_count + 127) // 128 + 1
    charge = 393216 + 20000 * line_count + 48 * result["trace_bytes"] + 1024 * checkpoints
    phase_charge = job.get("phase_review", {}).get("events", 0)
    require(job["terminal_poll_checks"] == checkpoints + 2 and
            job["trace_audit"] == {"lines": line_count, "summary": summary,
                                   "peak_dp_keys_completed_returns": result["peak_dp_keys"],
                                   "trace_controller_events": charge}, "retained trace and event charges")
    require(set(result["counts"]) == {"attempts", "events"} and
            all(type(v) is int and 0 <= v <= LIMITS[key] for key, v in result["counts"].items())
            and type(result["peak_dp_keys"]) is int and 0 <= result["peak_dp_keys"] <= case["dp_keys"] <= 131072
            and line_count <= result["counts"]["attempts"] == job["attempts"] <= LIMITS["attempts"]
            and result["counts"]["events"] + charge + phase_charge == job["events"] <= LIMITS["events"]
            and job["worker_seconds"] + job["controller_seconds"] + .25 <= LIMITS["cpu"]
            and job["wall_seconds"] + .5 <= LIMITS["wall"] and job["read_bytes"] + RESERVE <= LIMITS["read"]
            and job["write_bytes"] + RESERVE <= LIMITS["write"] and job["raw_bytes_before_receipt"] + 131072 <= LIMITS["raw"]
            and job["outer_after"]["peak_process_commit"] <= 2 << 30
            and job["outer_after"]["peak_job_commit"] <= 4 << 30 and job["free_bytes"] >= 16 << 30,
            "actual joint native and science job limits")
    return {"original": case["id"], "status": result["status"], "outcome": result["outcome"], "trace": summary,
            "longest_row": longest, "trace_bytes": result["trace_bytes"], "trace_charge": charge,
            "phase_review_charge": phase_charge, "checked_witnesses": checked}


def telescopes(jobs, outer):
    totals = {}
    for field in ("read_bytes", "write_bytes"):
        current = windows = 0
        gaps = []
        for job in jobs:
            before, after = (job[key][field] for key in ("outer_before", "outer_after"))
            require(current <= before <= after and job[field] == after - before, "native I/O window")
            windows += after - before
            gaps.append({"job": job["id"], "before": before - current})
            current = after
        tail = outer[field] - current
        require(tail >= 0 and outer[field] == windows + sum(gap["before"] for gap in gaps) + tail, "native overlap")
        reserve = len(jobs) * RESERVE
        totals[field] = {"native": outer[field], "job_windows": windows, "gaps": gaps, "tail": tail,
                         "reserved": reserve, "charge": outer[field] + reserve}
    return totals


def main():
    require(len(sys.argv) == 1 and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            "exact independent retained audit invocation")
    release_file, freeze_file = (HERE / name for name in ("RELEASE.json", "SOURCE_FREEZE.json"))
    release_sha, freeze_sha = sha(release_file), sha(freeze_file)
    release, freeze = read(release_file), read(freeze_file)
    require(release["task"] == "D361" and release["initial_jobs"] == 4 and
            release["identity"] == freeze["acceptance"] and set(release["bindings"]) == BINDINGS and
            all(sha(HERE / path) == value for path, value in release["bindings"].items()), "exact release bindings")
    require(freeze["python"] == sys.executable and freeze["version"] == sys.version and freeze["scratch"] == str(RUN),
            "runtime and scratch identity")
    for group in ("sources", "inputs", "dependencies", "runtime"):
        require(all(sha(HERE / path) == value for path, value in freeze[group].items()), "changed freeze " + group)
    start_file, end_file = (RUN / name for name in ("DISCOVERY_START.json", "DISCOVERY_RESULT.json"))
    start, terminal = read(start_file), read(end_file)
    register = HERE / "REGISTRATION.json"
    cases = read(register)["originals"]
    ids = [case["id"] for case in cases]
    jobs = terminal["jobs"]
    require(start["release"] == terminal["release"] == release_sha and start["registry"] == sha(register) and
            ids == start["originals"] and terminal["booked"] == ["science-" + name for name in ids[:len(jobs)]] and
            terminal["unvisited"] == ids[len(jobs):] and not terminal["uncertain_booked"] and
            terminal["qualifying_reruns"] == 0, "initial admitted prefix and sealed scope")
    archives = archive_identity()
    checker = checker_module()
    results = [verify_native_job(case, job, occurrence, checker, freeze_sha, release_sha)
               for case, job, occurrence in zip(cases[:len(jobs)], jobs, terminal["rows"], strict=True)]
    for index, job in enumerate(jobs, 1):
        prefix = jobs[:index]
        expected_prefix = {"attempts": sum(item["attempts"] for item in prefix),
                           "events": sum(item["events"] for item in prefix),
                           "reserved_raw_bytes": sum(item["raw_bytes_before_receipt"] + 131072 for item in prefix)}
        require(job["aggregate_section_accounting"] == expected_prefix, "actual aggregate booking prefix")
    outer = terminal["outer"]
    io = telescopes(jobs, outer)
    caps = start["initial_limits"]
    require(caps == {"read_bytes": 32 << 30, "write_bytes": 8 << 30, "raw_bytes": 1 << 30,
                     "cpu_seconds": 28800, "wall_seconds": 43200, "attempts": 32_000_000_000,
                     "events": 32_000_000_000_000} and start["max_core_row_bytes"] == 128
            and start["normalized_counts_each_phase"] == [case["placements"] for case in cases]
            and start["dp_key_bounds"] == [case["dp_keys"] for case in cases]
            and start["custody_reserve_per_started_case_bytes_each_direction"] == RESERVE,
            "issued initial allocations and exact menu identity")
    counters = {"attempts": sum(job["attempts"] for job in jobs), "events": sum(job["events"] for job in jobs),
                "read_bytes": io["read_bytes"]["charge"], "write_bytes": io["write_bytes"]["charge"],
                "raw_bytes": sum(job["raw_bytes_before_receipt"] + 131072 for job in jobs)}
    cpu = (outer["user_ticks"] + outer["kernel_ticks"]) / 10_000_000 + len(jobs) / 4
    last_job_wall = max((job["end_ms"] for job in jobs), default=0) / 1000 + len(jobs) / 2
    require(io == terminal["outer_aggregate_io"] and all(n <= caps[field] for field, n in counters.items()) and
            cpu <= caps["cpu_seconds"] and last_job_wall <= caps["wall_seconds"] and
            outer["active"] == 1 and outer["started"] == len(jobs) + 1 and not terminal["outer_cap_failure"],
            "whole native and scientific account")
    report = {"status": "PASS_RETAINED_RECORDS", "scope": "retained boundaries and literal witnesses; no count replay",
              "release_sha256": release_sha, "freeze_sha256": freeze_sha, "start_sha256": sha(start_file),
              "terminal_sha256": sha(end_file), "checker_sha256": CHECKER_SHA, "archive": archives,
              "results": results, "outer_aggregate_io": io, "outer_native": outer, "charged_counters": counters,
              "charged_native_cpu_seconds": cpu, "charged_wall_through_last_job_window_seconds": last_job_wall,
              "unvisited": terminal["unvisited"], "stop_gate": terminal["stop_gate"]}
    output = RUN / "AUDIT.json"
    with output.open("x", encoding="utf-8", newline="\n") as file:
        json.dump(report, file, ensure_ascii=False, indent=2, allow_nan=False)
        file.write("\n")
    print(report["status"], len(results), sha(output), flush=True)


if __name__ == "__main__":
    main()
