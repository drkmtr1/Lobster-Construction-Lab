"""Read back the retained D355 campaign without traversing smaller sources."""

from collections import Counter
from hashlib import sha1, sha256
from itertools import combinations, permutations
import json
from math import comb, factorial, isfinite
from pathlib import Path, PurePosixPath
import sys
from types import ModuleType
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = ROOT / "runs" / "d355-20261205T1308Z-r1"
ACCEPTANCE = "76cf7554d685c22c25a5d5ede129e1bd8dcce4f5"
CHECKER = "d008f35f0843e1a5c770db3e7f42ed7d987360d7"
CHECKER_SHA256 = "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"
IDS = ["case-{:02d}".format(i) for i in range(1, 7)]
EXPECTED = [(8, 4, 2, 12), (10, 5, 1, 16), (10, 3, 3, 9),
            (10, 5, 2, 17), (10, 5, 1, 16), (10, 3, 1, 7)]
GIB, MIB = 1 << 30, 1 << 20
RESERVE = 2 * MIB
LIMITS = dict(cpu=7600, wall=10640, read=2*GIB, write=256*MIB, raw=64*MIB,
              memory=2*GIB, attempts=100_000_000, events=19_000_000_000)
CAPS = dict(attempts=600_000_000, events=114_000_000_000, read_bytes=12*GIB,
            write_bytes=1536*MIB, raw_bytes=384*MIB, cpu_seconds=45_600, wall_seconds=63_840)
SECTION = {"D": (5_000_000, 1_000_000_000, 400, 560),
           "L": (90_000_000, 18_000_000_000, 7200, 10080),
           "U": (10_000_000, 1_000_000_000, 400, 560)}
RELEASE_BINDINGS = {"SOURCE_FREEZE.json", "REGISTRATION.json", "ISSUED_PROFILES.json", "FIXTURES.json",
                    "EXECUTION_ALLOWLIST.md", "QUALIFICATION.json", "MATH_REVIEW.md",
                    "IMPLEMENTATION_REVIEW.md", "ADMISSION.md"}


def need(test, message):
    if not test:
        raise ValueError(message)


def unique(items):
    obj = dict(items)
    need(len(items) == len(obj), "Duplicate JSON keys")
    return obj


def reject_constant(value):
    raise ValueError("Nonfinite JSON constant: " + value)


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject_constant)


def read(path):
    return decode(path.read_bytes())


def sha(path):
    digest = sha256()
    with path.open("rb") as source:
        for data in iter(lambda: source.read(1 << 20), b""):
            digest.update(data)
    return digest.hexdigest()


def record(obj):
    return (json.dumps(obj, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n").encode()


def canonical_edges(rows):
    result = {tuple(sorted(row)) for row in rows}
    need(len(result) == len(rows) and all(len(row) == 2 and row[0] != row[1] for row in result),
         "Invalid named edge inventory")
    return result


def graph_digest(graph, checker):
    verdict = checker.verify_graph(graph)
    need(verdict["valid"] is True, "Unchanged checker rejected the physical graph")
    return verdict["graph_digest"]


def literal_differences(edge_rows, labels):
    return [abs(labels[u] - labels[v]) for u, v in edge_rows]


def alphabet(labels, vertices):
    return (type(labels) is dict and set(labels) == set(vertices)
            and all(type(x) is int for x in labels.values())
            and set(labels.values()) == set(range(len(vertices))))


def literal_graceful(graph, labels):
    n = len(graph["vertices"])
    return alphabet(labels, graph["vertices"]) and sorted(literal_differences(graph["edges"], labels)) == list(range(1, n))


def both(graph_row, labels, checker, stats):
    renaming = graph_row["reversal_map"]
    reversed_labels = {renaming[v]: label for v, label in labels.items()}
    for name, values, digest_field in (("original", labels, "graph_sha256"),
                                       ("reversal", reversed_labels, "reversal_sha256")):
        graph = graph_row[name]
        need(literal_graceful(graph, values)
             and checker.verify_certificate(graph, values, graph_row[digest_field])["valid"] is True,
             "Literal target, reversal or unchanged checker rejected a retained witness")
        stats[name + "_differences"] += len(graph["edges"])
    stats["positive_certificate_pairs"] += 1


def deletion_menu(graph, logs, dims, checker):
    n, leaf_count, terminal_count, count = dims
    names = set(graph["vertices"])
    E = canonical_edges(graph["edges"])
    degree = Counter(v for e in E for v in e)
    admissible = {}
    for k in (1, 2):
        for removed in combinations(sorted(names), k):
            keep = names.difference(removed)
            inside = {e for e in E if set(e) <= keep}
            if len(inside) + 1 != len(keep):
                continue
            # The original is already checked as a tree, so the retained forest is connected.
            kind = ("leaf" if k == 1 else "terminal_chain"
                    if removed in E else "two_leaves")
            need(kind != "leaf" or degree[removed[0]] == 1, "Bad singleton deletion")
            need(kind != "terminal_chain" or sorted(degree[v] for v in removed) == [1, 2],
                 "Bad terminal chain degrees")
            need(kind != "two_leaves" or all(degree[v] == 1 for v in removed), "Bad leaf pair")
            admissible[removed] = kind, keep, inside
    priority = {"leaf": 0, "two_leaves": 1, "terminal_chain": 2}
    ordered = sorted(admissible, key=lambda key: (priority[admissible[key][0]], key))
    classes = Counter(kind for kind, _, _ in admissible.values())
    need(len(names) == n and len(ordered) == len(logs) == count
         and (classes["leaf"], classes["two_leaves"], classes["terminal_chain"])
         == (leaf_count, comb(leaf_count, 2), terminal_count), "Frozen deletion counts changed")
    for ident, (log, removed) in enumerate(zip(logs, ordered, strict=True), 1):
        kind, kept, inside = admissible[removed]
        retained = log["retained"]
        need(log["id"] == ident and log["kind"] == kind and log["removed"] == list(removed)
             and set(retained["vertices"]) == kept and canonical_edges(retained["edges"]) == inside
             and canonical_edges(log["removed_edges"]) == E - inside
             and graph_digest(retained, checker) == log["retained_sha256"], "Wrong actual deletion log")


def check_registry(row, profile, dims, checker):
    original, reversal, rev = row["original"], row["reversal"], row["reversal_map"]
    need(original["profile"] == profile and reversal["profile"] == profile[::-1]
         and row["order"] == dims[0] and row["leaf_degree_two"] == list(dims[1:3])
         and graph_digest(original, checker) == row["graph_sha256"]
         and graph_digest(reversal, checker) == row["reversal_sha256"], "Named issued original changed")
    need(set(rev) == set(original["vertices"]) and set(rev.values()) == set(reversal["vertices"])
         and {tuple(sorted((rev[u], rev[v]))) for u, v in original["edges"]}
         == canonical_edges(reversal["edges"]), "Incorrect original/reversal name transport")
    for v, w in rev.items():
        role, section, *tail = v.split(":")
        need(w == ":".join((role, str(len(profile) - 1 - int(section)), *tail)),
             "Wrong literal reversal name")
    deletion_menu(original, row["logs"], dims, checker)
    deletion_menu(reversal, row["reversal_logs"], dims, checker)
    reversed_logs = row["reversal_logs"]
    for log in row["logs"]:
        other = reversed_logs[log["reversal_log_id"] - 1]
        need(1 <= log["reversal_log_id"] <= len(reversed_logs)
             and other["removed"] == sorted(rev[v] for v in log["removed"])
             and other["kind"] == log["kind"], "Wrong reversed deletion identity")


def merge(source, holes, order):
    """Insert the actual holes by explicit complement of the integer alphabet."""
    unused = set(holes)
    retained_values = [i for i in range(len(source) + len(holes)) if i not in unused]
    return {v: retained_values[r] for v, r in source.items()} | dict(zip(order, holes, strict=True))


def position_records(n, removed):
    for holes in combinations(range(n + len(removed)), len(removed)):
        for order in permutations(sorted(removed)):
            cuts = [hole - i for i, hole in enumerate(holes)]
            yield cuts, list(order), holes


def check_occurrence(case, log, occ, checker, stats):
    retained = log["retained"]
    source, lift = occ["source"], occ["lift"]
    n, k = len(retained["vertices"]), len(log["removed"])
    need(literal_graceful(retained, source) and occ["complete"] is True,
         "Incomplete or nongraceful retained smaller source")
    total = comb(n + k, k) * factorial(k)
    need(type(occ["hole_candidates"]) is int and 0 < occ["hole_candidates"] <= total,
         "Wrong retained fixed-source hole counter")
    if lift is not None:
        need(occ["exhausted_holes"] is False, "Positive occurrence claims full hole traversal")
        cuts, order = lift["cuts"], lift["order"]
        names = sorted(log["removed"])
        need(type(cuts) is list and len(cuts) == k and sorted(cuts) == cuts
             and all(type(c) is int and 0 <= c <= n for c in cuts)
             and order in (names, names[::-1]), "Malformed positive hole positions or names")
        if k == 1:
            index = cuts[0] + 1
        else:
            c, d = cuts
            index = 2 * (c * (n + 1) - c * (c - 1) // 2 + d - c) + 1 + (order != names)
        holes = [c + i for i, c in enumerate(cuts)]
        need(index == occ["hole_candidates"] and merge(source, holes, order) == lift["labels"],
             "Wrong positive insertion or ordinal")
        both(case, lift["labels"], checker, stats)
        return
    need(lift is None and occ["exhausted_holes"] is True and occ["hole_candidates"] == total
         and type(occ["hole_dispositions"]) is list and len(occ["hole_dispositions"]) == total,
         "Incomplete retained B hole grid")
    new_edges = sorted(canonical_edges(log["removed_edges"]))
    spectrum = set(range(1, n+k))
    for (cuts, order, holes), recorded in zip(position_records(n, log["removed"]),
                                               occ["hole_dispositions"], strict=True):
        labels = merge(source, holes, order)
        need(alphabet(labels, case["original"]["vertices"]), "Malformed hole label inventory")
        old = literal_differences(retained["edges"], labels)
        added = literal_differences(new_edges, labels)
        duplicate = len(set(old)) < len(old)
        vacant = None if duplicate else sorted(spectrum - set(old))
        need(duplicate or sorted(added) != vacant, "A retained B grid contains a literal lift")
        status = "DUPLICATE_RETAINED" if duplicate else "MISSING_WEIGHT_MISMATCH"
        exact = dict(cuts=cuts, order=order, new_weights=added, retained_duplicate=duplicate,
                     missing=vacant, status=status)
        need(recorded == exact and recorded["retained_duplicate"] is duplicate,
             "Retained B row differs from literal original differences")
        stats["B_hole_records_checked"] += 1
    stats["B_source_grids_checked"] += 1


def measurement(event, scope):
    m = event["measurement"]
    limits = SECTION[scope]
    need(set(m) == {"attempts", "events", "worker_cpu", "worker_wall"}
         and all(type(m[p]) is int and 0 <= m[p] <= limit
                 for p, limit in zip(("attempts", "events"), limits[:2], strict=True))
         and all(type(m[p]) in (int, float) and isfinite(m[p]) and m[p] >= 0
                 for p in ("worker_cpu", "worker_wall")), "Invalid retained phase measurement")
    return m


def inspect_log(case, event, checker, stats, charge):
    log = case["logs"][event["log_id"] - 1]
    first, yes, no = [event[name] for name in ("first", "liftable", "nonliftable")]
    pending = event.get("unvalidated_lift")
    count, exhausted, state = event["source_count"], event["exhausted"], event["status"]
    n = len(log["retained"]["vertices"])
    need(type(count) is int and 0 <= count <= 2 * factorial(n - 1)
         and type(exhausted) is bool, "Wrong retained source cardinality")
    has_yes, has_no = yes is not None, no is not None
    need(not has_yes or yes["lift"] is not None, "E occurrence lacks a lift")
    need(not has_no or no["lift"] is None, "B occurrence contains a lift")
    if pending is not None:
        need(state == "INCOMPLETE" and yes is None and pending.get("lift") is not None,
             "Unvalidated lift used as complete result")
    if first is not None:
        need(first == (no if first["lift"] is None else yes), "Wrong first-source binding")
    if has_yes and has_no:
        need(count >= 2 and yes["source"] != no["source"], "Both witness types have the same source")
        later = yes if first == no else no
        vertices = sorted(log["retained"]["vertices"])
        need(first is not None
             and tuple(first["source"][v] for v in vertices) < tuple(later["source"][v] for v in vertices),
             "Retained later witness precedes the retained first source in lex order")
    if state == "INCOMPLETE":
        need(not exhausted, "Incomplete log claims graceful-source exhaustion")
    elif state == "MIXED":
        need(not exhausted and has_yes and has_no and first is not None, "Wrong mixed disposition")
    elif state == "ALL_LIFTABLE":
        need(exhausted and has_yes and not has_no and first is not None, "Wrong all-liftable disposition")
    elif state == "ALL_NONLIFTABLE":
        need(exhausted and has_no and not has_yes and first is not None, "Wrong all-nonliftable disposition")
    else:
        need(state == "NO_GRACEFUL_SOURCE" and exhausted and count == 0 and first is None
             and not has_yes and not has_no, "Wrong no-source disposition")
    if count == 0:
        need(first is yes is no is pending is None, "Fixed-source occurrence without a source")
    for key, supplied in (("E", has_yes), ("B", has_no)):
        need(event[key] is supplied or state == "INCOMPLETE" and not supplied and event[key] is None,
             "Existence claim differs from checked retained witness")
    prefix, holes = event.get("prefix_attempts", 0), event.get("hole_attempts", 0)
    m = measurement(event, "D")
    need(type(prefix) is int and type(holes) is int and prefix >= count and holes >= 0
         and m["attempts"] >= prefix + holes
         and (state == "INCOMPLETE" or m["attempts"] == prefix + holes), "Sealed attempt counter mismatch")
    checked = []
    for occ in (first, yes, no):
        if occ is not None and occ not in checked:
            n_records = len(occ.get("hole_dispositions") or [])
            charge((4096 + 256*n_records) * (2*case["order"] - 1))
            check_occurrence(case, log, occ, checker, stats)
            checked.append(occ)
    need(holes >= sum(occ["hole_candidates"] for occ in checked), "Billed holes omit retained attempts")
    return {"id": log["id"], "kind": log["kind"], "k": len(log["removed"]), "status": state,
            "source_count": count, "reported_exhausted": exhausted, "E": event["E"], "B": event["B"],
            "first": None if first is None else ("LIFTABLE" if first["lift"] is not None else "NONLIFTABLE"),
            "measurement": m, "prefix_attempts": prefix, "hole_attempts": holes,
            "unvalidated_lift_preserved": pending is not None}


def check_trace(path, case, terminal, report, checker):
    stats = Counter(original_differences=0, reversal_differences=0, positive_certificate_pairs=0,
                    B_source_grids_checked=0, B_hole_records_checked=0, trace_lines=0)
    controller_charges = Counter()
    active_stage, active_log = None, None
    records, portions = [], []
    l_terminal, u_terminal, u_witness = None, None, None

    def charge(count):
        controller_charges["total"] += count
        if active_stage is not None:
            controller_charges[active_stage] += count
        if active_log is not None:
            controller_charges[active_log] += count

    charge(4096 * len(case["logs"]))
    with path.open("rb") as stream:
        for raw in stream:
            stats["trace_lines"] += 1
            event = decode(raw)
            need(type(event) is dict and record(event) == raw, "Malformed physical trace line")
            charge(48*len(raw) + 256)
            kind = event["kind"]
            if kind == "stage_begin":
                stage = event["stage"]
                need(active_stage is None and active_log is None
                     and (stage == "L" and stats["trace_lines"] == 1
                          or stage == "U" and l_terminal == {"logs": "COMPLETE", "E": False,
                                                           "B": any(r["B"] is True for r in records)}
                          and u_terminal is None
                          and all(r["reported_exhausted"] and r["E"] is False
                                  and r["status"] in {"ALL_NONLIFTABLE", "NO_GRACEFUL_SOURCE"}
                                  for r in records)),
                     "Unissued stage or ordinary fallback before complete source absence")
                active_stage = stage
            elif kind == "log_begin":
                need(active_stage == "L" and active_log is None and type(event["log_id"]) is int
                     and event["log_id"] == len(records)+1 <= len(case["logs"]),
                     "Unbound or repeated actual deletion log")
                active_log = event["log_id"]
            elif kind == "log_end":
                need(active_stage == "L" and active_log == event["log_id"], "Unmatched deletion log end")
                log = inspect_log(case, event, checker, stats, charge)
                records.append(log)
                portions.append(dict(scope="D", log_id=active_log, status=log["status"],
                                     measurement=log["measurement"]))
                active_log = None
            elif kind == "positive":
                need(active_stage == "U" and u_witness is None and event["level"] == "U"
                     and event["literal_both"] is True, "Unbound ordinary retained positive")
                u_witness = event["witness"]
                both(case, u_witness["labels"], checker, stats)
                charge(4096*(2*case["order"]-1))
            else:
                need(kind == "stage_end" and active_stage == event["stage"] and active_log is None,
                     "Unknown or unmatched trace row")
                m = measurement(event, active_stage)
                portions.append(dict(scope=active_stage, measurement=m))
                if active_stage == "L":
                    complete = (len(records) == len(case["logs"])
                                and all(r["status"] != "INCOMPLETE" for r in records))
                    l_terminal = {"logs": "COMPLETE" if complete else "INCOMPLETE",
                                  "E": any(r["E"] is True for r in records),
                                  "B": any(r["B"] is True for r in records)}
                    need(event["outcomes"] == l_terminal and all(type(event["outcomes"][p]) is bool
                         for p in ("E", "B")), "L summary differs from checked logs")
                    summed = sum(r["measurement"]["attempts"] for r in records)
                    need(m["attempts"] == summed, "L attempts do not telescope across recorded logs")
                else:
                    u_terminal = event["status"]
                    need(u_terminal in {"POSITIVE", "NO_POSITIVE_RETAINED", "INCOMPLETE"}
                         and (u_terminal == "POSITIVE") == (u_witness is not None)
                         and event.get("witness") == u_witness, "U summary differs from checked witness")
                active_stage = None
    next_id = len(records) + (active_log is not None)
    unvisited = [log["id"] for log in case["logs"][next_id:]]
    if "outcomes" in terminal:
        need(active_stage is None and active_log is None and l_terminal is not None
             and terminal["outcomes"] == l_terminal | {"U": u_terminal or "UNVISITED"}
             and terminal["unvisited_log_ids"] == unvisited, "Case terminal disagrees with checked trace")
    if terminal["status"] == "PROVISIONAL":
        need("outcomes" in terminal and l_terminal["logs"] == "COMPLETE"
             and (l_terminal["E"] or u_terminal is not None) and u_terminal != "INCOMPLETE"
             and terminal["counts"]["attempts"] == sum(p["measurement"]["attempts"] for p in portions
                                                        if p["scope"] in {"L", "U"}),
             "Science terminal buries incomplete work or mischarges attempts")
    reported = report["trace_audit"]
    scope_events = {k: v for k, v in controller_charges.items() if k in {"L", "U"}}
    log_events = {str(k): v for k, v in controller_charges.items() if type(k) is int}
    need(reported["lines"] == stats["trace_lines"] and reported["sections"] == portions
         and reported["log_statuses"] == [r["status"] for r in records]
         and reported["open_stage"] == active_stage and reported["open_log_id"] == active_log
         and reported["unvisited_log_ids"] == unvisited
         and reported["trace_controller_events"] == controller_charges["total"]
         and reported["log_controller_events"] == log_events and reported["stage_controller_events"] == scope_events
         and report["attempts"] == terminal["counts"]["attempts"]
         and report["events"] == terminal["counts"]["events"] + controller_charges["total"],
         "Controller accounting or trace summaries disagree with retained rows")
    sections = []
    for portion in portions:
        scope, ident, m = portion["scope"], portion.get("log_id"), portion["measurement"]
        ctr = log_events.get(str(ident), 0) if scope == "D" else scope_events.get(scope, 0)
        cpu = m["worker_cpu"] + report["controller_seconds"] + 0.25
        wall = m["worker_wall"] + reported["trace_controller_wall_seconds"] + 0.5
        caps = SECTION[scope]
        need(m["events"] + ctr <= caps[1] and cpu <= caps[2] and wall <= caps[3],
             "A sealed scoped receipt exceeds its caps")
        sections.append(dict(scope=scope, log_id=ident, measurement=m, controller_events=ctr,
                             combined_cpu_upper=cpu, section_wall_upper=wall))
    need(sorted(sections, key=lambda p: (p["scope"], p["log_id"] or 0))
         == report["cumulative_section_totals"], "Scoped controller totals do not reconcile")
    return dict(stats=stats, logs=records, open_stage=active_stage, open_log=active_log,
                unvisited_log_ids=unvisited, L=l_terminal, U=u_terminal)


def frozen_release():
    freeze_path, release_path = HERE / "SOURCE_FREEZE.json", HERE / "RELEASE.json"
    frozen, release = read(freeze_path), read(release_path)
    need(release["task"] == "D355" and release["identity"] == frozen["acceptance"] == ACCEPTANCE
         and release["initial_jobs"] == len(IDS) and Path(frozen["scratch"]) == RUN
         and set(release["bindings"]) == RELEASE_BINDINGS, "Wrong actual release or source freeze")
    for file, digest in release["bindings"].items():
        need(sha(HERE / file) == digest, "Changed release evidence: " + file)
    for key in ("sources", "inputs", "dependencies", "runtime"):
        for file, digest in frozen[key].items():
            need(sha(HERE / file) == digest, "Changed frozen execution binding: " + file)
    need(read(HERE / "QUALIFICATION.json")["status"] == "EXECUTED_PASS"
         and "D355_D1_EXECUTED_PASS" in (HERE / "ADMISSION.md").read_text(encoding="utf-8"),
         "Executed D.1 state is absent")
    return sha(freeze_path), sha(release_path), frozen["python"]


def checker_from_frozen_bytes():
    path = ROOT / "lcl" / "verify.py"
    raw = path.read_bytes()
    blob = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    need(blob == CHECKER and sha256(raw).hexdigest() == CHECKER_SHA256,
         "Unchanged checker Git or physical identity mismatch")
    module = ModuleType("audit355_literal_checker")
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def check_job(row, report, freeze, release, python):
    job = row["job"]
    cfg_path = RUN / (job + ".json")
    disposition = RUN / (job + "-DISPOSITION.json")
    folder = RUN / job
    receipt = folder / "receipt.json"
    config = read(cfg_path)
    need(config == dict(id=job, mode="science", operand=row["original"], freeze=freeze,
                        release=release, limits=LIMITS) and read(disposition) == row
         and read(receipt) == report and report["id"] == job
         and report["config_sha256"] == sha(cfg_path), "Plan, disposition or actual receipt changed")
    identity = dict(plan_sha256=sha(cfg_path), disposition_sha256=sha(disposition),
                    receipt_sha256=sha(receipt))
    if row["result"]["status"] == "INCOMPLETE_UNSEALED":
        identity["unsealed_artifacts"] = {item.name: sha(item) for item in folder.iterdir() if item.is_file()}
        return identity, None
    ready_path, go, result_path, trace = [folder / file for file in
                                         ("ready.json", "go.json", "result.json", "trace.jsonl")]
    result, ready, drain = read(result_path), read(ready_path), report["drain"]
    need(result == row["result"] and result["status"] in {"PROVISIONAL", "INCOMPLETE"}
         and result["id"] == job and result["config_sha256"] == identity["plan_sha256"]
         and sha(result_path) == report["result_sha256"] and sha(trace) == result["trace_sha256"]
         and trace.stat().st_size == result["trace_bytes"]
         and ready == read(go) == report["ready_identity"] and ready["python"] == python
         and ready["config_sha256"] == identity["plan_sha256"] and type(ready["pid"]) is int and ready["pid"] > 0,
         "Sealed native worker artifact identity mismatch")
    need(type(report["returned"]) is int and report["returned"] == 0 and drain["job"]["started"] == 1
         and drain["job"]["active"] == 0 and drain["pids"] == [] and report["observed_cap_violation"] is False
         and report["campaign_cap_failure"] is None and "controller_error" not in report
         and (report["termination"] is None or result["status"] == "INCOMPLETE"),
         "Native stop, seal or drain is inconsistent")
    counts = result["counts"]
    need(set(counts) == {"attempts", "events"}
         and all(type(v) is int and 0 <= v <= LIMITS[k] for k, v in counts.items())
         and 0 <= report["read_bytes"] + RESERVE <= LIMITS["read"]
         and 0 <= report["write_bytes"] + RESERVE <= LIMITS["write"]
         and report["raw_bytes_before_receipt"] + 128*1024 <= LIMITS["raw"]
         and report["worker_seconds"] + report["controller_seconds"] + 0.25 <= LIMITS["cpu"]
         and report["wall_seconds"] + 0.5 <= LIMITS["wall"]
         and report["free_bytes"] >= 16*GIB and drain["job"]["peak_process_commit"] <= 2*GIB
         and report["outer_after"]["peak_process_commit"] <= 2*GIB
         and report["outer_after"]["peak_job_commit"] <= 4*GIB
         and report["outer_after"]["started"] == report["outer_before"]["started"] + 1,
         "Sealed job exceeds an actual native limit")
    identity.update(ready_sha256=sha(ready_path), go_sha256=sha(go), result_sha256=sha(result_path),
                    trace_sha256=result["trace_sha256"], trace_bytes=result["trace_bytes"])
    return identity, result


def outer_account(start, terminal):
    need(start["initial_limits"] == CAPS
         and start["custody_reserve_per_started_case_bytes_each_direction"] == RESERVE,
         "Actual initial or custody limits changed")
    result = {}
    for key in ("read_bytes", "write_bytes"):
        windows, cursor, gaps = 0, 0, []
        for job in terminal["jobs"]:
            if not {"outer_before", "outer_after"} <= set(job):
                continue
            a, b = job["outer_before"][key], job["outer_after"][key]
            need(type(a) is int and type(b) is int and cursor <= a <= b
                 and job[key] == b-a, "Native account windows overlap or have wrong usage")
            gaps.append({"job": job["id"], "before": a-cursor})
            windows += b-a
            cursor = b
        native = terminal["outer"][key]
        reserve = RESERVE*len(terminal["booked"])
        need(type(native) is int and native >= cursor
             and (native+reserve <= CAPS[key] or terminal["outer_cap_failure"] is not None),
             "Native I/O exceeded unreported aggregate limit")
        tail = native-cursor
        need(windows + sum(gap["before"] for gap in gaps) + tail == native,
             "Between-job activity does not telescope")
        result[key] = dict(native=native, job_windows=windows, gaps=gaps, tail=tail,
                           reserved=reserve, charge=native+reserve)
    need(result == terminal["outer_aggregate_io"], "Outer native account is not the actual telescope")
    running = Counter()
    for job in terminal["jobs"]:
        if "raw_bytes_before_receipt" in job:
            running["reserved_raw_bytes"] += job["raw_bytes_before_receipt"] + 128*1024
        for key in ("attempts", "events"):
            running[key] += job.get(key, 0)
        if "aggregate_section_accounting" in job:
            need(job["aggregate_section_accounting"] == running, "Native campaign counters do not accumulate")
    if terminal["outer_cap_failure"] is None and terminal["stop_gate"] is None:
        need(running["attempts"] <= CAPS["attempts"] and running["events"] <= CAPS["events"]
             and running["reserved_raw_bytes"] <= CAPS["raw_bytes"], "Overall native account outside packet")
    return result, running


def archive_readback():
    index_path = HERE / "SCIENCE_R1_RAW_INDEX.json"
    if not index_path.is_file():
        return {"status": "PHYSICAL_SCRATCH_ONLY", "indexes_checked": 0}
    index = read(index_path)
    need(index["schema"] == 1 and index["scratch"] == RUN.name and index["archives"],
         "Wrong D355 science archive index")
    observed = set()
    for ordinal, part in enumerate(index["archives"], 1):
        name = part["path"]
        need(name == f"SCIENCE_R1_RAW_{ordinal:02d}.zip", "Unexpected science archive part")
        archive = HERE / name
        need(archive.stat().st_size == part["bytes"] and sha(archive) == part["sha256"],
             "Archive physical identity differs from index")
        with ZipFile(archive) as source:
            infos = {item.filename: item for item in source.infolist()}
            need(len(infos) == len(source.infolist()) == len(part["members"])
                 and set(infos) == {m["path"] for m in part["members"]}, "Archive member inventory mismatch")
            for member in part["members"]:
                token = member["path"]
                rel = PurePosixPath(token)
                need(not rel.is_absolute() and ".." not in rel.parts and "\\" not in token
                     and token not in observed and not infos[token].is_dir(), "Unsafe or duplicate archived member")
                observed.add(token)
                with source.open(infos[token]) as stream:
                    payload = sha256()
                    for chunk in iter(lambda: stream.read(1 << 20), b""):
                        payload.update(chunk)
                physical = RUN.joinpath(*rel.parts)
                need(infos[token].CRC == member["crc32"] and infos[token].file_size == member["bytes"]
                     and physical.stat().st_size == member["bytes"]
                     and payload.hexdigest() == member["sha256"] == sha(physical),
                     "Archive, index and physical scratch differ")
    physical = {p.relative_to(RUN).as_posix() for p in RUN.glob("science-*") if p.is_file()}
    physical |= {p.relative_to(RUN).as_posix() for p in RUN.glob("science-*/**/*") if p.is_file()}
    physical |= {"DISCOVERY_START.json", "DISCOVERY_RESULT.json"}
    need(observed == physical, "Science archive omits physical scratch artifacts")
    return dict(status="ARCHIVE_AND_PHYSICAL_SCRATCH", indexes_checked=1,
                index_sha256=sha(index_path), archive_parts=len(index["archives"]), members_checked=len(observed))


def main():
    need(sys.argv[1:] in ([], ["--audit-prefix"]), "Expected no arguments or --audit-prefix")
    freeze, release, python = frozen_release()
    checker = checker_from_frozen_bytes()
    registry, issued = read(HERE / "REGISTRATION.json"), read(HERE / "ISSUED_PROFILES.json")
    cases = registry["originals"]
    need(registry["schema"] == issued["schema"] == 1 and issued["task"] == "D355"
         and [c["id"] for c in cases] == IDS and len(issued["profiles"]) == len(IDS)
         and [(n, *lj, k) for n, lj, k in zip(issued["orders"], issued["leaf_degree_two_pairs"],
                                              issued["log_counts"], strict=True)] == EXPECTED,
         "Issued cases or structural counts differ")
    for case, profile, dims in zip(cases, issued["profiles"], EXPECTED, strict=True):
        check_registry(case, profile, dims, checker)
    a, b = RUN / "DISCOVERY_START.json", RUN / "DISCOVERY_RESULT.json"
    start, terminal = read(a), read(b)
    need(start["release"] == terminal["release"] == release and start["originals"] == IDS
         and start["registry"] == sha(HERE / "REGISTRATION.json") and terminal["qualifying_reruns"] == 0,
         "Campaign identity, registration or rerun mismatch")
    ids = ["science-" + key for key in IDS]
    booked, rows, reports = terminal["booked"], terminal["rows"], terminal["jobs"]
    need(booked == ids[:len(booked)] and [j["id"] for j in reports] == booked[:len(reports)]
         and [r["job"] for r in rows] == booked[:len(rows)] and [r["original"] for r in rows] == IDS[:len(rows)]
         and terminal["uncertain_booked"] == booked[len(rows):]
         and terminal["unvisited"] == IDS[len(booked):], "Campaign order, booking or unvisited inventory mismatch")
    complete = (len(rows) == len(IDS) and terminal["stop_gate"] is None
                and terminal["outer_cap_failure"] is None
                and all(row["result"]["status"] != "INCOMPLETE_UNSEALED" for row in rows))
    need(complete or sys.argv[1:] == ["--audit-prefix"], "Partial campaign requires explicit prefix option")
    accounting, usage = outer_account(start, terminal)
    reports = {j["id"]: j for j in reports}
    audited = []
    for i, case in enumerate(cases):
        if i < len(rows):
            row = rows[i]
            evidence, local = check_job(row, reports[row["job"]], freeze, release, python)
            if local is not None:
                evidence.update(check_trace(RUN / row["job"] / "trace.jsonl", case,
                                            local, reports[row["job"]], checker))
            audited.append(dict(original=case["id"], job=row["job"], status=row["result"]["status"], **evidence))
        else:
            job = ids[i]
            status = "UNCERTAIN_BOOKED" if job in booked else "UNVISITED"
            observed = {}
            if status == "UNCERTAIN_BOOKED":
                files = [RUN / (job+".json"), RUN / job / "receipt.json",
                         RUN / job / "trace.jsonl", RUN / job / "result.json"]
                if job in reports:
                    need(read(files[1]) == reports[job], "Uncertain actual receipt changed")
                observed = {p.relative_to(RUN).as_posix(): sha(p) for p in files if p.is_file()}
            audited.append({"original": case["id"], "status": status, "unsealed_artifacts": observed})
    archive = archive_readback()
    output = dict(task="D355", schema=1, evidence_level="PROVISIONAL",
                  status="PASS_RETAINED_RECORDS" if complete else "PARTIAL_RETAINED_RECORDS",
                  all_issued_original_jobs_sealed=complete,
                  all_reached_science_stages_complete=complete and all(
                      row["result"]["status"] == "PROVISIONAL" for row in rows),
                  release_sha256=release, freeze_sha256=freeze, start_sha256=sha(a), terminal_sha256=sha(b),
                  checker_sha256=CHECKER_SHA256, checker_git_blob=CHECKER,
                  outer_io=accounting, usage=usage, archive=archive, stop_gate=terminal["stop_gate"], rows=audited,
                  limitations=["No independent graceful-source or original search replay.",
                               "First-source order and exhaustion are retained operator dispositions.",
                               "Every retained B grid on its actual source was checked literally.",
                               "Unvalidated prefix candidates do not establish E; no numerical promotion."])
    with (RUN / "AUDIT.json").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(record(output).decode("utf-8"))
    print(output["status"], flush=True)


if __name__ == "__main__":
    main()
