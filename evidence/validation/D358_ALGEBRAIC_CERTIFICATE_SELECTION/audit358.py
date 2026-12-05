"""Read back retained D358 evidence without generating a core, FE, P or N trial."""

from collections import Counter
from hashlib import sha1, sha256
import json
from math import factorial, perm
from pathlib import Path, PurePosixPath
import sys
from types import ModuleType
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = ROOT / "runs" / "d358-20261205-r1"
ACCEPTANCE = "57ad16734b8015c8cb0c0a44dd59448cfe1a464d"
CHECKER_BLOB = "d008f35f0843e1a5c770db3e7f42ed7d987360d7"
CHECKER_DIGEST = "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"
REVIEWED_DRIVER = "d580810e703834200f0f673e896a1109a058ad4144cbffbeb2ee237aae13471d"
REVIEWED_WORKER = "08e78b039cbcf08e87a78b672e980f642cb178aa9e811b92a2c8bf9b10db9ecb"
CHECKPOINT_STRIDE = 128
IDS = ["case-{:02d}".format(i) for i in range(1, 9)]
DIMS = [(10, 4, 6), (10, 6, 4), (10, 6, 4), (10, 5, 5), (10, 6, 4), (11, 6, 5), (11, 5, 6), (9, 4, 5)]
PLACEMENTS = [5040, 151200, 151200, 30240, 151200, 332640, 55440, 3024]
GIB, MIB = 1 << 30, 1 << 20
CUSTODY = 2*MIB
LIMITS = dict(cpu=3600, wall=5400, read=8*GIB, write=2*GIB, raw=256*MIB, memory=2*GIB,
              attempts=3_000_000_000, events=4_000_000_000_000)
CAMPAIGN = dict(read_bytes=64*GIB, write_bytes=16*GIB, raw_bytes=2048*MIB,
                cpu_seconds=28800, wall_seconds=43200, attempts=24_000_000_000, events=32_000_000_000_000)
BINDINGS = {"SOURCE_FREEZE.json", "REGISTRATION.json", "ISSUED_ROSTER.json", "ISSUED_PACKET.md", "FIXTURES.json",
            "EXECUTION_ALLOWLIST.md", "QUALIFICATION.json", "MATH_REVIEW.md",
            "IMPLEMENTATION_REVIEW.md", "ADMISSION.md"}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    need(len(obj) == len(pairs), "Repeated JSON field")
    return obj


def reject_constant(value):
    raise ValueError("Nonfinite JSON constant " + value)


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject_constant)


def record(obj):
    return (json.dumps(obj, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n").encode()


def read(path):
    return decode(path.read_bytes())


def streamed_digest(stream):
    digest = sha256()
    for chunk in iter(lambda: stream.read(1 << 20), b""):
        digest.update(chunk)
    return digest.hexdigest()


def sha(path):
    with path.open("rb") as stream:
        return streamed_digest(stream)


def checked_checker():
    path = ROOT / "lcl" / "verify.py"
    source = path.read_bytes()
    need(sha256(source).hexdigest() == CHECKER_DIGEST
         and sha1(f"blob {len(source)}\0".encode() + source).hexdigest() == CHECKER_BLOB,
         "Unchanged original-target checker identity failed")
    module = ModuleType("d358_readback_checker")
    exec(compile(source, str(path), "exec"), module.__dict__)
    return module


def canonical(edges):
    result = {tuple(sorted(e)) for e in edges}
    need(len(result) == len(edges) and all(len(e) == 2 and e[0] != e[1] for e in result),
         "Invalid literal edge inventory")
    return result


def check_spine(graph, path):
    names = set(graph["vertices"])
    adjacency = {v: set() for v in names}
    for u, v in graph["edges"]:
        adjacency[u].add(v)
        adjacency[v].add(u)
    need(bool(path) and len(path) == len(set(path)) and set(path) <= names
         and all(v in adjacency[u] for u, v in zip(path, path[1:])), "Wrong declared actual spine")
    within = set(path)
    for _ in range(2):
        within = within | {u for v in within for u in adjacency[v]}
    need(within == names, "Actual graph outside the witnessed lobster domain")
    return adjacency


def check_registry(row, ordinal, roster, checker):
    graph, reverse = row["original"], row["reversal"]
    names, reversal_map = set(graph["vertices"]), row["reversal_map"]
    need(set(reversal_map) == names and len(set(reversal_map.values())) == len(names)
         and set(reversal_map.values()) == set(reverse["vertices"])
         and {tuple(sorted((reversal_map[u], reversal_map[v]))) for u, v in graph["edges"]}
         == canonical(reverse["edges"]), "Wrong literal reversal transport")
    profile = roster["profiles"][ordinal-1]
    need(graph["profile"] == profile and reverse["profile"] == profile[::-1]
         and row["original_spine"] == graph["spine"] and row["reversal_spine"] == reverse["spine"],
         "Wrong literal profile")
    for v, w in reversal_map.items():
        role, section, *tail = v.split(":")
        need(w == ":".join((role, str(len(profile)-1-int(section)), *tail)), "Wrong profile name reversal")
    for side, operand in (("original", graph), ("reversal", reverse)):
        verdict = checker.verify_graph(operand)
        need(verdict["valid"] is True and verdict["graph_digest"] == row[side+"_sha256"],
             "Frozen target digest or graph failed")
    adj = check_spine(graph, row["original_spine"])
    rev_adj = check_spine(reverse, row["reversal_spine"])
    core = sorted(v for v in adj if len(adj[v]) > 1)
    core_names = set(core)
    reverse_core = {v for v, neighbors in rev_adj.items() if len(neighbors) > 1}
    need({reversal_map[v] for v in core} == reverse_core, "Wrong literal reversal core")
    core_edges = {e for e in canonical(graph["edges"]) if set(e) <= core_names}
    hosts = [v for v in core if adj[v] - core_names]
    pools = [sorted(adj[v] - core_names) for v in hosts]
    quotas = list(map(len, pools))
    L = sum(quotas)
    for v, leaves in zip(hosts, pools, strict=True):
        need({reversal_map[x] for x in leaves} == rev_adj[reversal_map[v]] - reverse_core,
             "Wrong literal reversal quota pool transport")
    n, k = len(names), len(core)
    need(sorted(v for p in pools for v in p) == sorted(names-core_names)
         and (n, k, L) == DIMS[ordinal-1] == (row["order"], row["core_order"], row["pendants"])
         and row["core"] == core and canonical(row["core_edges"]) == core_edges
         and row["hosts"] == hosts and row["pools"] == pools and row["quotas"] == quotas
         and row["placements"] == PLACEMENTS[ordinal-1] == perm(n, k)
         and row["prefixes"] == sum(perm(n, depth) for depth in range(1, k+1)),
         "Frozen core, quota, or structural count mismatch")
    return core_edges


def ordinal(h, n, k):
    need(type(h) is list and len(h) == k and len(set(h)) == k
         and all(type(x) is int and 0 <= x < n for x in h), "Invalid retained core injection")
    # Count skipped prefixes directly from previously used labels.
    return 1 + sum((x - sum(y < x for y in h[:i])) * perm(n-i-1, k-i-1) for i, x in enumerate(h))


def literal_positive(case, item, core_labels, used, checker, stats):
    n = case["order"]
    free = sorted(set(range(n)) - set(item["h"]))
    hosts, pools, quotas, word = (case["hosts"], case["pools"], case["quotas"], item["w"])
    need(type(word) is list and len(word) == len(free)
         and all(type(q) is int and 0 <= q < len(hosts) for q in word)
         and [word.count(j) for j in range(len(hosts))] == quotas, "Wrong reported actual host quotas")
    residual = sorted(abs(x - core_labels[hosts[j]]) for x, j in zip(free, word, strict=True))
    need(residual == sorted(set(range(1, n)) - used), "Positive residual differs from literal weight alphabet")
    labels = dict(core_labels)
    for j, leaf_names in enumerate(pools):
        assigned = [x for x, idx in zip(free, word, strict=True) if idx == j]
        labels.update(zip(leaf_names, assigned, strict=True))
    reversed_labels = {case["reversal_map"][v]: x for v, x in labels.items()}
    for side, assignment in (("original", labels), ("reversal", reversed_labels)):
        graph = case[side]
        actual = [abs(assignment[u] - assignment[v]) for u, v in graph["edges"]]
        need(set(assignment) == set(graph["vertices"]) and set(assignment.values()) == set(range(n))
             and sorted(actual) == list(range(1,n))
             and checker.verify_certificate(graph, assignment, case[side+"_sha256"])["valid"] is True,
             "Unchanged checker or independent literal original/reversal rejected")
        stats[side+"_differences"] += len(actual)
    stats["positive_certificate_pairs"] += 1
    return dict(core_ordinal=item["i"], original=labels, reversal=reversed_labels)


def trace_audit(path, case, core_edges, result, receipt, checker):
    n, k, L = case["order"], case["core_order"], case["pendants"]
    slots = 1
    for q in case["quotas"]:
        slots *= factorial(q)
    count_bound = factorial(L) // slots
    summary = dict(rows=0, R=0, X=0, I=0, F=0, parity_trials=0, first_fe=None, first_odd=None)
    stats = Counter(positive_certificate_pairs=0, original_differences=0, reversal_differences=0)
    literal = {}
    charge, traced_bytes = 4096, 0
    saw_fe = saw_odd = False
    with path.open("rb") as stream:
        for i, raw in enumerate(iter(lambda: stream.readline(513), b""), 1):
            need(len(raw) <= 96, "Retained core record exceeds the reviewed worker ceiling")
            item = decode(raw)
            need(type(item) is dict and set(item) == {"i", "h", "f", "p", "n", "w"}
                 and record(item) == raw and not saw_fe, "Malformed, post-FE or unsealed trace row")
            traced_bytes += len(raw)
            charge += 48*len(raw) + 2304
            need(type(item["i"]) is int and item["i"] == i <= case["placements"]
                 and ordinal(item["h"], n, k) == i, "Missing, duplicated or reordered actual core")
            labels = dict(zip(case["core"], item["h"], strict=True))
            weights = {abs(labels[u] - labels[v]) for u, v in core_edges}
            fe, parity, count, word = (item[key] for key in ("f", "p", "n", "w"))
            if len(weights) < len(core_edges):
                need(fe == "R" and parity is count is word is None, "Wrong repeated-core disposition")
            else:
                need(fe in {"X", "I", "F"}, "Unregistered FE result")
                if fe == "F" or saw_odd:
                    need(parity is None, "Parity trial exceeded issued comparator scope")
                else:
                    need(type(parity) is int and parity in (0, 1), "Missing parity trial before its first odd result")
                    summary["parity_trials"] += 1
                if fe == "F":
                    need(type(count) is int and count == 1, "FE witness lacks its unique checked pool count")
                    branch = "first_fe"
                    saw_fe = True
                elif parity == 1:
                    need(fe == "I" and type(count) is int and 1 <= count <= count_bound and count % 2 == 1,
                         "Reported odd witness conflicts with FE or its integer comparator")
                    branch = "first_odd"
                    saw_odd = True
                else:
                    need(count is None and word is None, "Unvisited integer comparator claims an outcome")
                    branch = None
                if branch is not None:
                    literal[branch] = literal_positive(case, item, labels, weights, checker, stats)
                    summary[branch] = item
                    charge += 800*(2*n-1)
            summary[fe] += 1
            summary["rows"] = i
    rows, full = summary["rows"], case["placements"]
    need(json.dumps(summary, sort_keys=True) == json.dumps(result["summary"], sort_keys=True),
         "Reported job summary differs from retained cores")
    charged_polls = 1 + (rows + CHECKPOINT_STRIDE - 1) // CHECKPOINT_STRIDE
    charge += 1024 * charged_polls
    peak = result["peak_dp_keys"]
    states = 2**L
    for q in case["quotas"]:
        states *= q+1
    need(type(peak) is int and 0 <= peak <= min(states, 4096)
         and (summary["parity_trials"] == 0 or peak >= 1), "Invalid completed DP key peak")
    need(receipt["trace_audit"] == {"lines": rows, "summary": summary, "peak_dp_keys_completed_returns": peak,
                                    "trace_controller_events": charge}
         and type(receipt["terminal_poll_checks"]) is int
         and receipt["terminal_poll_checks"] == charged_polls + 2
         and traced_bytes == result["trace_bytes"] and receipt["counter_basis"] == "WORKER_AND_CONTROLLER"
         and receipt["attempts"] == result["counts"]["attempts"]
         and receipt["events"] == result["counts"]["events"] + charge <= LIMITS["events"],
         "Actual retained trace and controller account differ")
    cursor = result["cursor"]
    if result["status"] == "PROVISIONAL":
        need((saw_fe or rows == full) and cursor is None, "Unfinished original presented as complete")
        expected = "FE_POSITIVE" if saw_fe else "ODD_WITHOUT_FE" if saw_odd else "NO_FE_OR_ODD"
        need(result["outcome"] == expected, "Wrong completed bounded-menu result")
    else:
        terminal_prefix = saw_fe or rows == full
        need(result["status"] == result["outcome"] == "INCOMPLETE"
             and (not terminal_prefix or result.get("native_stop") is True)
             and type(cursor) is dict and set(cursor) == {"next_i", "h"}
             and type(cursor["next_i"]) is int and cursor["next_i"] == rows+1,
             "Malformed incomplete cursor or late stop")
        if terminal_prefix:
            need(cursor["h"] is None, "Late stop cursor reports a new core")
        elif cursor["h"] is not None:
            need(ordinal(cursor["h"], n, k) == rows+1, "Wrong retained next-core identity")
    prefix_lower = 0
    for depth in range(1, k+1):
        block = perm(n-depth, k-depth)
        prefix_lower += (rows + block-1) // block
    need(result["counts"]["attempts"] >= prefix_lower + rows + rows-summary["R"],
         "Charged attempts omit retained prefixes, core proposals or FE trials")
    unchecked = full-rows
    pending = cursor is not None and cursor["h"] is not None
    return dict(summary=summary, stats=dict(stats), literal_first_certificates=literal,
                outcome=result["outcome"], cursor=cursor,
                tested_fe=rows-summary["R"], tested_parity=summary["parity_trials"],
                missing_core_rows=unchecked, pending_core_row=pending, unvisited_core_rows=unchecked-pending,
                parity_not_run_on_retained_admissible=rows-summary["R"]-summary["parity_trials"],
                peak_dp_keys_completed_returns=peak, terminal_poll_checks=receipt["terminal_poll_checks"],
                resolved_issued_predicate=result["status"] == "PROVISIONAL",
                full_core_menu=unchecked == 0)


def read_release():
    release_file, freeze_file = HERE / "RELEASE.json", HERE / "SOURCE_FREEZE.json"
    release, frozen = read(release_file), read(freeze_file)
    need(release["task"] == "D358" and release["identity"] == frozen["acceptance"] == ACCEPTANCE
         and release["initial_jobs"] == len(IDS) and Path(frozen["scratch"]) == RUN
         and RUN.resolve() == RUN and RUN.is_dir() and set(release["bindings"]) == BINDINGS
         and frozen["sources"]["driver358.py"] == REVIEWED_DRIVER
         and frozen["sources"]["worker358.py"] == REVIEWED_WORKER
         and frozen["python"] == sys.executable and frozen["version"] == sys.version
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "Wrong frozen release, audit interpreter or actual run")
    for name, expected in release["bindings"].items():
        need(sha(HERE / name) == expected, "Changed mandatory release identity: " + name)
    for group in ("sources", "inputs", "dependencies", "runtime"):
        for name, expected in frozen[group].items():
            need(sha(HERE / name) == expected, "Changed frozen identity: " + name)
    admission = (HERE / "ADMISSION.md").read_text(encoding="utf-8").splitlines()
    need(read(HERE / "QUALIFICATION.json")["status"] == "EXECUTED_PASS"
         and admission[-1] == "**D358_D1_EXECUTED_PASS.**", "No executed release or qualification")
    return sha(release_file), sha(freeze_file), frozen["python"]


def check_job(row, receipt, release, freeze, runtime):
    jid = row["job"]
    folder = RUN / jid
    config = RUN / (jid + ".json")
    disposition = RUN / (jid + "-DISPOSITION.json")
    receipt_file = folder / "receipt.json"
    config_digest = sha(config)
    need(read(config) == dict(id=jid, mode="science", operand=row["original"], release=release,
                              freeze=freeze, limits=LIMITS)
         and read(disposition) == row and read(receipt_file) == receipt
         and receipt["id"] == jid and receipt["config_sha256"] == config_digest,
         "Actual native configuration, result row or receipt identity changed")
    bindings = dict(config_sha256=config_digest, disposition_sha256=sha(disposition), receipt_sha256=sha(receipt_file))
    if row["result"]["status"] == "INCOMPLETE_UNSEALED":
        bindings["unsealed_artifacts"] = {p.name: sha(p) for p in folder.iterdir() if p.is_file()}
        if receipt.get("counter_basis") == "UNSEALED_ALLOCATION":
            need((receipt["attempts"], receipt["events"]) == (LIMITS["attempts"], LIMITS["events"]),
                 "Unsealed scientific attempt allocation not conservatively charged")
        return bindings, None, None
    final, trace = folder / "result.json", folder / "trace.jsonl"
    ready_file, go_file = folder / "ready.json", folder / "go.json"
    ready, result, drain = read(ready_file), read(final), receipt["drain"]
    need(result == row["result"] and result["status"] in {"PROVISIONAL", "INCOMPLETE"}
         and result["id"] == jid and result["config_sha256"] == config_digest
         and sha(final) == receipt["result_sha256"] and sha(trace) == result["trace_sha256"]
         and trace.stat().st_size == result["trace_bytes"]
         and ready == read(go_file) == receipt["ready_identity"]
         and ready["python"] == runtime and ready["config_sha256"] == config_digest
         and type(ready["pid"]) is int and ready["pid"] > 0,
         "Actual native output does not match seals")
    need(type(receipt["returned"]) is int and receipt["returned"] == 0 and drain["job"]["active"] == 0
         and drain["job"]["started"] == 1 and drain["pids"] == []
         and receipt["observed_cap_violation"] is False and receipt["campaign_cap_failure"] is None
         and "controller_error" not in receipt and "terminal_rejection" not in receipt
         and (receipt["termination"] is None or result["status"] == "INCOMPLETE")
         and (result.get("native_stop") is not True or (folder / "stop.request").is_file()),
         "Invalid stop, seal or drained process state")
    controller_pid = None
    for name in ("suspended", "ready"):
        snapshot = receipt[name]
        inside = {item["pid"] for item in snapshot["inner"]["pids"]}
        outside = {item["pid"] for item in snapshot["outer"]["pids"]}
        need(inside == {ready["pid"]} and len(outside) == 2 and inside <= outside
             and snapshot["inner"]["job"]["active"] == 1 and snapshot["inner"]["job"]["started"] == 1
             and snapshot["outer"]["job"]["active"] == 2
             and snapshot["outer"]["job"]["started"] == receipt["outer_before"]["started"]+1,
             "Native launch or ready membership changed")
        owner = next(iter(outside-inside))
        need(controller_pid in (None, owner), "Attributed controller changed between native snapshots")
        controller_pid = owner
    counts = result["counts"]
    need(set(counts) == {"attempts", "events"}
         and all(type(v) is int and 0 <= v <= LIMITS[k] for k, v in counts.items())
         and 0 <= receipt["read_bytes"] <= LIMITS["read"]-CUSTODY
         and 0 <= receipt["write_bytes"] <= LIMITS["write"]-CUSTODY
         and receipt["raw_bytes_before_receipt"]+128*1024 <= LIMITS["raw"]
         and receipt["worker_seconds"]+receipt["controller_seconds"]+0.25 <= LIMITS["cpu"]
         and receipt["wall_seconds"]+0.5 <= LIMITS["wall"] and receipt["free_bytes"] >= 16*GIB
         and drain["job"]["peak_process_commit"] <= 2*GIB
         and receipt["outer_after"]["peak_job_commit"] <= 4*GIB
         and receipt["outer_after"]["peak_process_commit"] <= 2*GIB
         and receipt["outer_after"]["started"] == receipt["outer_before"]["started"]+1
         and receipt["conservative_custody"] == dict(read_bytes=CUSTODY, write_bytes=CUSTODY,
                                                     cpu_seconds=0.25, wall_seconds=0.5),
         "Job exceeded recorded amounts or native scope")
    bindings.update(result_sha256=sha(final), trace_sha256=result["trace_sha256"],
                    ready_sha256=sha(ready_file), go_sha256=sha(go_file), controller_pid=controller_pid)
    return bindings, result, trace


def native_account(start, terminal):
    need(start["initial_limits"] == CAMPAIGN and start["max_core_row_bytes"] == 512
         and start["custody_reserve_per_started_case_bytes_each_direction"] == CUSTODY,
         "Campaign limits or resource boundaries changed")
    result = {}
    for key in ("read_bytes", "write_bytes"):
        end, windows, gaps = 0, 0, []
        for report in terminal["jobs"]:
            if not {"outer_before", "outer_after"} <= set(report):
                continue
            before, after = report["outer_before"][key], report["outer_after"][key]
            need(type(before) is int and type(after) is int and end <= before <= after
                 and report[key] == after-before, "Actual attributed native window differs")
            windows += after-before
            gaps.append({"job": report["id"], "before": before-end})
            end = after
        full = terminal["outer"][key]
        reserve = len(terminal["booked"])*CUSTODY
        need(type(full) is int and full >= end
             and (full+reserve <= CAMPAIGN[key] or terminal["outer_cap_failure"] is not None),
             "Wrong outer native I/O or missing cap disposition")
        tail = full-end
        need(windows+sum(g["before"] for g in gaps)+tail == full, "Native telescope failed")
        result[key] = dict(native=full, job_windows=windows, gaps=gaps, tail=tail,
                           reserved=reserve, charge=full+reserve)
    need(result == terminal["outer_aggregate_io"], "Reported native I/O telescope mismatch")
    charges = Counter(attempts=0, events=0, reserved_raw_bytes=0)
    prior_end = 0
    for report in terminal["jobs"]:
        if {"start_ms", "end_ms"} <= report.keys():
            need(type(report["start_ms"]) is int and type(report["end_ms"]) is int
                 and prior_end-1 <= report["start_ms"] < report["end_ms"],
                 "Native job windows overlap in retained controller clock")
            prior_end = report["end_ms"]
        if "raw_bytes_before_receipt" in report:
            charges["reserved_raw_bytes"] += report["raw_bytes_before_receipt"]+128*1024
        for key in ("attempts", "events"):
            charges[key] += report.get(key, 0)
        if "aggregate_section_accounting" in report:
            need(charges == report["aggregate_section_accounting"], "Counter aggregate changed by job")
    if terminal["outer_cap_failure"] is None and terminal["stop_gate"] is None:
        need(charges["attempts"] <= CAMPAIGN["attempts"] and charges["events"] <= CAMPAIGN["events"]
             and charges["reserved_raw_bytes"] <= CAMPAIGN["raw_bytes"]
             and prior_end/1000+0.5*len(terminal["booked"]) <= CAMPAIGN["wall_seconds"]+0.001
             and terminal["outer"]["peak_process_commit"] <= 2*GIB
             and terminal["outer"]["peak_job_commit"] <= 4*GIB
             and (terminal["outer"]["user_ticks"] + terminal["outer"]["kernel_ticks"])/10_000_000
             + 0.25*len(terminal["booked"]) <= CAMPAIGN["cpu_seconds"],
             "Unrecorded aggregate science cap or memory exceedance")
    return result, dict(charges)


def archives(allow_scratch):
    index_path = HERE / "SCIENCE_R1_RAW_INDEX.json"
    if not index_path.is_file():
        need(allow_scratch, "Science archive index is missing")
        return dict(status="PHYSICAL_SCRATCH_ONLY")
    index = read(index_path)
    need(index["schema"] == 1 and index["scratch"] == RUN.name and index["archives"], "Wrong science index")
    observed = set()
    total_bytes = 0
    for ordinal, part in enumerate(index["archives"], 1):
        need(part["path"] == f"SCIENCE_R1_RAW_{ordinal:02d}.zip", "Unbound science archive part")
        path = HERE / part["path"]
        need(path.stat().st_size == part["bytes"] <= 32*MIB and sha(path) == part["sha256"],
             "Archive hash, length or object limit changed")
        with ZipFile(path) as archive:
            files = {entry.filename: entry for entry in archive.infolist()}
            need(len(files) == len(archive.infolist()) == len(part["members"])
                 and set(files) == {m["path"] for m in part["members"]},
                 "Repeated, missing or extra science archive entry")
            for row in part["members"]:
                token = row["path"]
                relative = PurePosixPath(token)
                need(token not in observed and not relative.is_absolute() and ".." not in relative.parts
                     and "\\" not in token and not files[token].is_dir(), "Unsafe or repeated archive member")
                top = relative.parts[0]
                need((top.startswith("science-") or token in {"DISCOVERY_START.json", "DISCOVERY_RESULT.json"})
                     and ":" not in token, "Archive entry is outside the issued science custody")
                observed.add(token)
                with archive.open(files[token]) as data:
                    raw_digest = streamed_digest(data)
                actual = RUN.joinpath(*relative.parts)
                need(actual.is_relative_to(RUN) and actual.resolve() == actual
                     and row["bytes"] == files[token].file_size == actual.stat().st_size
                     and row["crc32"] == files[token].CRC and sha(actual) == raw_digest == row["sha256"],
                     "Indexed science member, CRC, physical bytes or SHA-256 differs")
                total_bytes += row["bytes"]
    expected = {"DISCOVERY_START.json", "DISCOVERY_RESULT.json"}
    for path in RUN.glob("science-*"):
        if path.is_dir():
            expected.update(p.relative_to(RUN).as_posix() for p in path.rglob("*") if p.is_file())
        else:
            expected.add(path.relative_to(RUN).as_posix())
    need(observed == expected, "Archive does not contain exactly the physical science campaign")
    return dict(status="ARCHIVE_AND_PHYSICAL_SCRATCH", index_sha256=sha(index_path),
                parts=len(index["archives"]), members=len(observed), uncompressed_bytes=total_bytes)


def main():
    opts = sys.argv[1:]
    need(len(opts) == len(set(opts)) and set(opts) <= {"--audit-prefix", "--physical-scratch"},
         "Expected no arguments, --audit-prefix or --physical-scratch")
    release, freeze, runtime = read_release()
    checker = checked_checker()
    registry = HERE / "REGISTRATION.json"
    manifest, issued = read(registry), read(HERE / "ISSUED_ROSTER.json")
    cases = manifest["originals"]
    need(manifest["schema"] == 1 and manifest["task"] == issued["task"] == "D358"
         and [c["id"] for c in cases] == IDS and list(map(tuple, issued["counts"])) == DIMS
         and issued["placements"] == PLACEMENTS, "Wrong issued original inventory")
    core_edges = [check_registry(case, i, issued, checker) for i, case in enumerate(cases, 1)]
    start_path, terminal_path = RUN / "DISCOVERY_START.json", RUN / "DISCOVERY_RESULT.json"
    start, terminal = read(start_path), read(terminal_path)
    need(start["release"] == terminal["release"] == release and start["registry"] == sha(registry)
         and start["originals"] == IDS and terminal["qualifying_reruns"] == 0, "Live campaign identity drift")
    signed_jobs = ["science-"+name for name in IDS]
    booked, rows, jobs = terminal["booked"], terminal["rows"], terminal["jobs"]
    need(booked == signed_jobs[:len(booked)] and [job["id"] for job in jobs] == booked[:len(jobs)]
         and [r["job"] for r in rows] == booked[:len(rows)]
         and [r["original"] for r in rows] == IDS[:len(rows)] and terminal["unvisited"] == IDS[len(booked):]
         and terminal["uncertain_booked"] == booked[len(rows):]
         and all(r["result"]["status"] != "INCOMPLETE_UNSEALED" for r in rows[:-1]),
         "Wrong actual ordered campaigns, booked jobs, or unvisited remainder")
    sealed = (len(rows) == len(IDS) and terminal["stop_gate"] is None and terminal["outer_cap_failure"] is None
              and all(r["result"]["status"] != "INCOMPLETE_UNSEALED" for r in rows))
    need(sealed or "--audit-prefix" in opts, "Partial campaign requires the explicit prefix mode")
    outer, charges = native_account(start, terminal)
    archive = archives("--physical-scratch" in opts)
    reports = {j["id"]: j for j in jobs}
    per_case, totals = [], Counter()
    controller_pid = None
    for i, case in enumerate(cases):
        if i < len(rows):
            row = rows[i]
            native = reports[row["job"]]
            binding, result, trace = check_job(row, native, release, freeze, runtime)
            data = {}
            if result is not None:
                owner = binding["controller_pid"]
                need(controller_pid in (None, owner), "Sequential science jobs used different controllers")
                controller_pid = owner
                data = trace_audit(trace, case, core_edges[i], result, native, checker)
                for field in ("rows", "R", "X", "I", "F", "parity_trials"):
                    totals[field] += data["summary"][field]
                totals["unvisited_core_rows"] += data["unvisited_core_rows"]
                totals["parity_not_run_on_retained_admissible"] += data["parity_not_run_on_retained_admissible"]
                totals.update(data["stats"])
            else:
                data["unverified_core_rows"] = case["placements"]
            per_case.append(dict(original=case["id"], status=row["result"]["status"], **binding, **data))
        else:
            job = signed_jobs[i]
            status, observed = ("UNCERTAIN_BOOKED" if job in booked else "UNVISITED"), {}
            if status == "UNCERTAIN_BOOKED":
                path = RUN / job
                files = [RUN / (job + ".json"), path / "receipt.json", path / "result.json", path / "trace.jsonl"]
                if job in reports:
                    need(read(files[1]) == reports[job], "Uncertain actual native receipt changed")
                observed = {p.relative_to(RUN).as_posix(): sha(p) for p in files if p.is_file()}
            field = "unvisited_core_rows" if status == "UNVISITED" else "unverified_core_rows"
            per_case.append(dict(original=case["id"], status=status, unsealed_artifacts=observed,
                                 **{field: case["placements"]}))
    output = dict(task="D358", schema=1, status="PASS_RETAINED_RECORDS" if sealed else "PARTIAL_RETAINED_RECORDS",
                  evidence_level="PROVISIONAL", all_issued_jobs_sealed=sealed,
                  all_predicates_resolved=sealed and all(row.get("resolved_issued_predicate") for row in per_case),
                  full_core_menus=sum(row.get("full_core_menu", False) for row in per_case),
                  release_sha256=release, freeze_sha256=freeze, checker_sha256=CHECKER_DIGEST,
                  checker_git_blob=CHECKER_BLOB, start_sha256=sha(start_path), terminal_sha256=sha(terminal_path),
                  attributed_controller_pid=controller_pid,
                  archive=archive, outer_io=outer, aggregate_charges=charges, totals=dict(totals),
                  stop_gate=terminal["stop_gate"], rows=per_case,
                  limitations=["Ordinal verification uses retained injections only.",
                               "No core generation, FE peeling/moments, parity recurrence or exact-count replay.",
                               "FE dispositions, counts and parity values receive schema and custody checks only.",
                               "Each positive original and literal reversal is independently verified.",
                               "No inference for an unchecked or missing suffix, or numerical promotion."])
    with (RUN / "AUDIT.json").open("xb") as stream:
        stream.write(record(output))
    print(output["status"], flush=True)


if __name__ == "__main__":
    main()
