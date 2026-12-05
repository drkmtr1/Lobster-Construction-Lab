"""Independent D360 retained-record checks, with no worker or selector imports."""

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
RUN = ROOT / "runs" / "d360-20261205-r1"
CHECKER = ROOT / "lcl" / "verify.py"
CHECKER_SHA = "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"
RESERVE = 2 << 20
FIRST_FIELDS = ("first_g1", "first_g2", "first_g3", "first_odd")
BINDINGS = {"SOURCE_FREEZE.json", "REGISTRATION.json", "ISSUED_ROSTER.json", "ISSUED_PACKET.md",
            "FIXTURES.json", "EXECUTION_ALLOWLIST.md", "QUALIFICATION.json", "MATH_REVIEW.md",
            "IMPLEMENTATION_REVIEW.md", "ADMISSION.md"}
LIMITS = {"cpu": 7200, "wall": 10800, "read": 8 << 30, "write": 2 << 30, "raw": 256 << 20,
          "memory": 2 << 30, "attempts": 3_000_000_000, "events": 4_000_000_000_000}


def require(predicate, message):
    if not predicate:
        raise ValueError(message)


def pairs(items):
    result = dict(items)
    require(len(result) == len(items), "duplicate JSON key")
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=pairs)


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


def rank_by_ordinal(n, k, ordinal, with_zero):
    """Invert a retained lexicographic ordinal by counting suffixes."""
    available = list(range(n))
    offset = ordinal - 1
    result = []
    require(type(ordinal) is int and ordinal > 0, "bad retained rank ordinal")
    for position in range(k):
        width = k - position - 1
        choice_count = len(available) - 1
        all_suffixes = perm(choice_count, width)
        for rank in available:
            count = all_suffixes
            if with_zero and 0 in available and rank != 0:
                count -= perm(choice_count - 1, width) if choice_count else 1
            if offset < count:
                result.append(rank)
                available.remove(rank)
                break
            offset -= count
        else:
            raise ValueError("retained rank outside its exact alphabet")
    require(offset == 0 and (not with_zero or 0 in result), "rank normalization residue")
    return result


def weights(edges, labels):
    return [abs(labels[a] - labels[b]) for a, b in edges]


def stretch(case, ordinal, g1):
    k = case["core_order"]
    ranks = rank_by_ordinal(k, k, ordinal, False)
    core_rank = dict(zip(case["core"], ranks, strict=True))
    quotas = dict(zip(case["hosts"], case["quotas"], strict=True))
    ordered = sorted(case["core"], key=core_rank.__getitem__)
    widths = [1 + quotas.get(host, 0) for host in reversed(ordered)]
    border = [0]
    for width in widths:
        border.append(border[-1] + width)
    stretched = {host: border[index] for host, index in core_rank.items()}
    if g1:
        raw = weights(case["core_edges"], core_rank)
        require(sorted(raw) == list(range(1, k)) and
                weights(case["core_edges"], stretched) == [border[d] for d in raw], "retained G1 rank alignment")
        quota_by_rank = list(reversed(widths))
        for i, width in enumerate(quota_by_rank):
            require(width == quota_by_rank[min(2 * i, 2 * k - 1 - 2 * i)], "retained G1 orbit alignment")
    return stretched


def alphabetical_word(case, h, descending):
    labels = h.copy()
    tail = iter(sorted(set(range(case["order"])) - set(h.values())))
    named_pools = dict(zip(case["hosts"], case["pools"], strict=True))
    for host in sorted(case["hosts"], key=h.__getitem__, reverse=descending):
        for leaf in named_pools[host]:
            labels[leaf] = next(tail)
    return labels


def complete(case, labels):
    graph = case["original"]
    return set(labels) == set(graph["vertices"]) and sorted(labels.values()) == list(range(case["order"])) and \
        sorted(weights(graph["edges"], labels)) == list(range(1, case["order"]))


def checker_module():
    require(sha(CHECKER) == CHECKER_SHA, "changed original checker")
    spec = importlib.util.spec_from_file_location("independent_d360_original_check", CHECKER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def witnesses(checker, case, first, g3_mode, result):
    records = []
    named_pairs = set()
    for key in FIRST_FIELDS:
        item, ordinal = result[key], first[key]
        if ordinal is None:
            require(item is None, "extra first witness " + key)
            continue
        require(type(item) is dict and set(item) == {"ordinal", "core", "labels", "integer_count"}
                and type(item["ordinal"]) is int and item["ordinal"] == ordinal, "retained first witness locator")
        if key in ("first_g1", "first_g2"):
            h = stretch(case, ordinal, key == "first_g1")
        else:
            h = dict(zip(case["core"], rank_by_ordinal(case["order"], case["core_order"], ordinal, True), strict=True))
        labels, count = item["labels"], item["integer_count"]
        require(type(labels) is dict and all(type(x) is int for x in labels.values()) and complete(case, labels)
                and [labels[v] for v in case["core"]] == item["core"] == [h[v] for v in case["core"]],
                "retained literal physical certificate")
        pool_bound = factorial(case["pendants"]) // prod(factorial(q) for q in case["quotas"])
        require(type(count) is int and 0 < count <= pool_bound and count % 2 == 1
                and (key == "first_odd" or count == 1), "retained exact integer/parity receipt")
        increasing = alphabetical_word(case, h, False)
        decreasing = alphabetical_word(case, h, True)
        increasing_ok, decreasing_ok = complete(case, increasing), complete(case, decreasing)
        if key in ("first_g1", "first_g2"):
            require(decreasing_ok and labels == decreasing, "retained reverse-gap host word")
        elif key == "first_g3":
            require((increasing_ok, decreasing_ok) == (g3_mode in ("M", "B"), g3_mode in ("T", "B"))
                    and labels == (increasing if increasing_ok else decreasing), "retained G3 orientation")
        else:
            require(not increasing_ok and not decreasing_ok, "retained parity-only witness scope")
        pair_identity = tuple(sorted(labels.items()))
        if pair_identity not in named_pairs:
            named_pairs.add(pair_identity)
            reversal = {case["reversal_map"][v]: label for v, label in labels.items()}
            for kind, assignment in (("original", labels), ("reversal", reversal)):
                graph, digest = case[kind], case[kind + "_sha256"]
                require(checker.verify_graph(graph)["graph_digest"] == digest and
                        checker.verify_certificate(graph, assignment, digest)["valid"] and
                        sorted(weights(graph["edges"], assignment)) == list(range(1, case["order"])),
                        "unchanged checker or literal reversal inventory")
        records.append({"predicate": key, "ordinal": ordinal, "integer_count": count,
                        "increasing_ok": increasing_ok, "decreasing_ok": decreasing_ok})
    return {"occurrences": records, "distinct_checker_pairs": len(named_pairs),
            "differences_per_direction": (case["order"] - 1) * len(named_pairs)}


def inspect_trace(path, case, result, checker):
    rank_cap, normalized_cap = case["phase_a"], case["placements"]
    require(rank_cap == factorial(case["core_order"]) and
            normalized_cap == case["core_order"] * perm(case["order"] - 1, case["core_order"] - 1),
            "registered menu counts")
    modes = dict.fromkeys(("R", "X", "M", "T", "B"), 0)
    first = dict.fromkeys(FIRST_FIELDS)
    a_count = b_count = g1 = g2 = parity = skips = byte_count = longest = 0
    g3_mode = None
    hashed = sha256()
    with path.open("rb") as stream:
        while raw := stream.readline(513):
            require(raw.endswith(b"\n") and len(raw) <= 512, "bounded literal trace row")
            row = decode(raw)
            require(type(row) is list and len(row) == 4 and type(row[1]) is int, "literal trace row shape")
            stage, ordinal, mode, bit = row
            if a_count < rank_cap:
                require(stage == "a" and ordinal == a_count + 1 and type(mode) is type(bit) is int
                        and 0 <= mode <= bit <= 1, "complete A rank menu and G1 implication")
                a_count += 1
                g1 += mode
                g2 += bit
                if mode and first["first_g1"] is None:
                    first["first_g1"] = ordinal
                if bit and first["first_g2"] is None:
                    first["first_g2"] = ordinal
            else:
                require(stage == "b" and g2 == 0 and g3_mode is None and
                        ordinal == b_count + 1 <= normalized_cap and mode in modes, "B phase/order gate")
                b_count += 1
                h = dict(zip(case["core"], rank_by_ordinal(case["order"], case["core_order"], ordinal, True), strict=True))
                core_ds = weights(case["core_edges"], h)
                require((mode == "R") == (len(set(core_ds)) != len(core_ds)), "actual repeated-core status")
                modes[mode] += 1
                evaluate = mode == "X" and first["first_odd"] is None
                require((type(bit) is int and bit in (0, 1)) if evaluate else bit is None, "exact parity route")
                if evaluate:
                    parity += 1
                    if bit:
                        first["first_odd"] = ordinal
                elif mode == "X":
                    skips += 1
                if mode in ("M", "T", "B"):
                    g3_mode = mode
                    first["first_g3"] = ordinal
            hashed.update(raw)
            byte_count += len(raw)
            longest = max(longest, len(raw))
    cursor = None
    if a_count < rank_cap:
        cursor = ["a", a_count + 1]
    elif not g2 and g3_mode is None and b_count < normalized_cap:
        cursor = ["b", b_count + 1]
    if cursor is not None:
        logical_outcome = "INCOMPLETE"
    elif g2:
        logical_outcome = "G2_POSITIVE"
    elif g3_mode is not None:
        logical_outcome = "G3_POSITIVE"
    else:
        logical_outcome = "ODD_WITHOUT_G3" if first["first_odd"] else "NO_G2_G3_OR_ODD"
    require(result["cursor"] == cursor, "stopped cursor")
    if result["status"] == "PROVISIONAL":
        require(cursor is None and result["outcome"] == logical_outcome and not result.get("native_stop"),
                "terminal result claimed before its exact boundary")
    else:
        require(result["status"] == result["outcome"] == "INCOMPLETE" and
                (cursor is not None or result.get("native_stop") is True), "sealed incomplete scope")
    require(result["trace_sha256"] == hashed.hexdigest() and result["trace_bytes"] == byte_count, "trace identity")
    data = {"phase_a": {"rows": a_count, "unvisited": rank_cap - a_count,
                        "g1_positive": g1, "g2_positive": g2},
            "phase_b": {"rows": b_count, "unvisited": normalized_cap - b_count, "modes": modes,
                        "parity_trials": parity, "parity_skipped_after_first_odd": skips,
                        "unvisited_due_to_g2": a_count == rank_cap and g2 > 0},
            "first_ordinals": first, "first_g3_mode": g3_mode, "next_row": cursor}
    return data, longest, witnesses(checker, case, first, g3_mode, result)


def verify_native_job(case, job, occurrence, checker, freeze_sha, release_sha):
    named = "science-" + case["id"]
    folder = RUN / named
    plan = RUN / (named + ".json")
    configuration = read(plan)
    result_file = folder / "result.json"
    result = read(result_file)
    require(job == read(folder / "receipt.json") and occurrence == read(RUN / (named + "-DISPOSITION.json"))
            and occurrence == {"original": case["id"], "job": named, "allocation": "initial-" + case["id"][-2:],
                               "result": result}, "native disposition and raw custody")
    identity = read(folder / "ready.json")
    require(configuration["mode"] == "science" and configuration["operand"] == case["id"] and
            configuration["freeze"] == freeze_sha and configuration["release"] == release_sha and
            configuration["limits"] == LIMITS and identity == read(folder / "go.json") == job["ready_identity"] and
            sha(plan) == result["config_sha256"] == job["config_sha256"] == identity["config_sha256"] and
            sha(result_file) == job["result_sha256"] and job["id"] == result["id"] == named,
            "plan / freeze / release / ready / go custody")
    require(job["returned"] == 0 and job["drain"]["job"]["active"] == 0 and
            job["drain"]["job"]["started"] == 1 and job["drain"]["pids"] == [] and
            not job["observed_cap_violation"] and job["counter_basis"] == "WORKER_AND_CONTROLLER" and
            (job["termination"] is None or result["status"] == "INCOMPLETE"), "actual Job and drain")
    for phase in ("suspended", "ready"):
        require(job[phase]["inner"]["job"]["active"] == 1 and job[phase]["outer"]["job"]["active"] == 2 and
                {p["pid"] for p in job[phase]["inner"]["pids"]} == {identity["pid"]} and
                identity["pid"] in {p["pid"] for p in job[phase]["outer"]["pids"]}, "native process attribution")
    summary, longest, checked = inspect_trace(folder / "trace.jsonl", case, result, checker)
    line_count = summary["phase_a"]["rows"] + summary["phase_b"]["rows"]
    checkpoints = (line_count + 127) // 128 + 1
    charge = 393216 + 20000 * line_count + 48 * result["trace_bytes"] + 1024 * checkpoints
    require(job["terminal_poll_checks"] == checkpoints + 2 and
            job["trace_audit"] == {"lines": line_count, "summary": summary,
                                   "peak_dp_keys_completed_returns": result["peak_dp_keys"],
                                   "trace_controller_events": charge}, "retained trace and event charges")
    require(type(result["peak_dp_keys"]) is int and 0 <= result["peak_dp_keys"] <= case["dp_keys"] <= 4096 and
            line_count <= result["counts"]["attempts"] == job["attempts"] <= LIMITS["attempts"] and
            result["counts"]["events"] + charge == job["events"] <= LIMITS["events"] and
            job["worker_seconds"] + job["controller_seconds"] + .25 <= LIMITS["cpu"] and
            job["wall_seconds"] + .5 <= LIMITS["wall"] and job["read_bytes"] + RESERVE <= LIMITS["read"] and
            job["write_bytes"] + RESERVE <= LIMITS["write"] and job["raw_bytes_before_receipt"] + 131072 <= LIMITS["raw"]
            and job["outer_after"]["peak_process_commit"] <= 2 << 30 and
            job["outer_after"]["peak_job_commit"] <= 4 << 30 and job["free_bytes"] >= 16 << 30,
            "joint native and science job limits")
    return {"original": case["id"], "status": result["status"], "outcome": result["outcome"], "trace": summary,
            "longest_row": longest, "trace_bytes": result["trace_bytes"], "trace_charge": charge,
            "checked_witnesses": checked}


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
    require(release["task"] == "D360" and release["initial_jobs"] == 6 and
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
    outer = terminal["outer"]
    io = telescopes(jobs, outer)
    caps = start["initial_limits"]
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
