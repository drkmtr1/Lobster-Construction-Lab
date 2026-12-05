"""Read back sealed D353 evidence and literally check only retained witnesses."""

import argparse
from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import Path
import time
import types


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = ROOT / "runs" / "d353-20261205T0654Z-r1"
ACCEPTANCE = "f9d6b9ec286a65bad116b7076b3a36c89869f6b6"
CHECKER_BLOB = "d008f35f0843e1a5c770db3e7f42ed7d987360d7"
CASES = [f"case-{number:02}" for number in range(1, 9)]
LEVELS = {"R0", "R", "U"}
RELEASE_BINDINGS = {
    "SOURCE_FREEZE.json", "REGISTRATION.json", "FIXTURES.json", "EXECUTION_ALLOWLIST.md",
    "QUALIFICATION.json", "MATH_REVIEW.md", "IMPLEMENTATION_REVIEW.md", "ADMISSION.md",
}


def require(test, detail):
    if not test:
        raise ValueError(detail)


def unique_object(items):
    result = {}
    for key, value in items:
        require(key not in result, f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"nonfinite JSON constant {value!r}")


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)


def digest(raw):
    return sha256(raw).hexdigest()


def load(path):
    raw = path.read_bytes()
    return decode(raw), digest(raw)


def edges_of(rows):
    require(all(len(row) == 2 and row[0] != row[1] for row in rows), "invalid named edge row")
    result = {tuple(sorted(row)) for row in rows}
    require(len(result) == len(rows), "repeated named edge")
    return result


def force_bijection(labels, names, order):
    require(type(labels) is dict and set(labels) == set(names) and len(labels) == order and
            all(type(value) is int for value in labels.values()) and
            set(labels.values()) == set(range(order)), "wrong label alphabet or names")


def literal_weights(edges, labels):
    return [abs(labels[u] - labels[v]) for u, v in edges]


def unchanged_checker():
    path = ROOT / "lcl" / "verify.py"
    raw = path.read_bytes()
    blob = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    require(blob == CHECKER_BLOB, "unchanged checker Git identity did not match")
    module = types.ModuleType("d353_retained_original_checker")
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module, digest(raw)


def originals(row, checker):
    actual, reverse, names = row["original"], row["reversal"], row["reversal_map"]
    require(set(names) == set(actual["vertices"]) and
            len(set(names.values())) == len(names) and
            set(names.values()) == set(reverse["vertices"]), "wrong literal reversal names")
    require({tuple(sorted((names[u], names[v]))) for u, v in edges_of(actual["edges"])} ==
            edges_of(reverse["edges"]), "literal reversal changed actual incidences")
    for graph, key in ((actual, "graph_sha256"), (reverse, "reversal_sha256")):
        checked = checker.verify_graph(graph)
        require(checked["valid"] and checked["graph_digest"] == row[key],
                f"wrong independent input identity: {row['id']} {key}")
    return actual, reverse, names


def compare_shell(row, witness):
    slot = witness["shell_id"]
    require(type(slot) is int and 1 <= slot <= len(row["shells"]), "unregistered shell ordinal")
    registration = row["shells"][slot - 1]
    actual = row["original"]
    original_edges = edges_of(actual["edges"])
    shell = edges_of(witness["shell"])
    require(len(shell) == 3 and shell <= original_edges and
            shell == edges_of(registration["edges"]), "wrong actual shell edges")
    shell_names = {name for edge in shell for name in edge}
    root = registration["root"]
    require(len(shell_names) == 4 and shell_names == set(registration["names"]) and
            root not in actual["vertices"], "bad shell names or synthetic root")
    outside = set(actual["vertices"]) - shell_names
    forward = {}
    attachments = set()
    for edge in original_edges - shell:
        retained_edge = tuple(sorted(root if v in shell_names else v for v in edge))
        require(retained_edge[0] != retained_edge[1], "extra internal original shell edge")
        hosts = shell_names.intersection(edge)
        host = next(iter(hosts), None)
        forward[edge] = (retained_edge, host)
        if host is not None:
            outside_name, = set(edge) - {host}
            attachments.add((host, outside_name))
    goal = {edge for edge, _ in forward.values()}
    require(len(goal) == len(forward), "quotient collapsed actual incidences")
    inverse = {tuple(sorted(x["original"])): (tuple(sorted(x["quotient"])), x["host"])
               for x in registration["inverse"]}
    require(inverse == forward and len(inverse) == len(registration["inverse"]),
            "wrong frozen inverse incidence log")
    retained = witness["quotient"]
    for q in (registration["quotient"], retained):
        require(set(q["vertices"]) == outside | {root} and len(q["vertices"]) == len(outside) + 1 and
                edges_of(q["edges"]) == goal, "wrong quotient vertices or original incidences")
    claimed_attachments = [tuple(x) for x in retained["attachments"]]
    require(retained["root"] == root and set(retained["shell"]) == shell_names and
            set(claimed_attachments) == attachments and len(claimed_attachments) == len(attachments),
            "wrong retained quotient root or actual attachment")

    fixed = witness["shell_labels"]
    m = len(original_edges)
    found = edges_of([[fixed[u], fixed[v]] for u, v in shell])
    expected = {
        "A": {(0, m), (0, m - 1), (0, m - 2)},
        "B": {(0, m), (0, m - 1), (1, m - 1)},
        "C": {(0, m), (0, m - 1), (2, m)},
    }
    require(set(fixed) == shell_names and all(type(x) is int for x in fixed.values()) and
            found == expected[witness["pattern"]], "wrong normalized literal shell")
    return root, outside, goal, fixed


def verify_positive(row, level, event, graphs, checker, work):
    require(level in LEVELS and event["literal_both"] is True, "unverified positive event marker")
    witness = event["witness"]
    original, reverse, names = graphs
    labels = witness["labels"]
    for graph, values, key in (
        (original, labels, "graph_sha256"),
        (reverse, {names[v]: x for v, x in labels.items()}, "reversal_sha256"),
    ):
        n = len(graph["vertices"])
        force_bijection(values, graph["vertices"], n)
        require(sorted(literal_weights(graph["edges"], values)) == list(range(1, n)),
                "literal original or reversal spectrum discrepancy")
        result = checker.verify_certificate(graph, values, row[key])
        require(result["valid"], "unchanged checker rejected an actual certificate")
    work["original_differences"] += len(original["edges"])
    work["reversal_differences"] += len(reverse["edges"])
    if level == "U":
        require(set(witness) == {"labels"}, "unexpected restriction on unrestricted witness")
        return {"level": level, "labels_sha256": digest(json.dumps(labels, sort_keys=True).encode())}

    root, outside, q_edges, fixed = compare_shell(row, witness)
    ranks = witness["ranks"]
    n = len(outside) + 1
    force_bijection(ranks, outside | {root}, n)
    require(ranks[root] == 0, "unnormalized actual root rank")
    cuts = []
    for cut in range(n):
        shifted = {v: (x - cut) % n for v, x in ranks.items()}
        if sorted(literal_weights(q_edges, shifted)) == list(range(1, n)):
            cuts.append(cut)
        work["retained_rotation_differences"] += len(q_edges)
    t = witness["cut"]
    require(all(type(x) is int for x in witness["valid_cuts"]) and cuts == witness["valid_cuts"] and
            cuts and type(t) is int and t == cuts[0] and
            (level != "R0" or t <= 1), "wrong valid cuts, chosen cut, or root condition")
    source = witness["source_labels"]
    force_bijection(source, outside | {root}, n)
    require(source == {v: (x - t) % n for v, x in ranks.items()},
            "wrong carried quotient source")
    alphabet = sorted(set(range(len(original["vertices"]))) - set(fixed.values()))
    require(labels == (fixed | {v: alphabet[ranks[v] - 1] for v in outside}),
            "outside literal labels differ from the shell deletion inventory")
    return {"level": level, "shell_id": witness["shell_id"], "pattern": witness["pattern"],
            "chosen_cut": t, "valid_cuts": cuts,
            "labels_sha256": digest(json.dumps(labels, sort_keys=True).encode())}


def trace_check(raw, row, graphs, checker, partial, work):
    positives = {}
    summaries = []
    quote = None
    stage = None
    endings = {}
    closed = []
    inventory = False
    unfinished_tail = 0
    lines = raw.splitlines(keepends=True)
    for index, line in enumerate(lines, 1):
        if index == len(lines) and not line.endswith(b"\n") and partial:
            unfinished_tail = len(line)
            break
        require(line.endswith(b"\n"), "unterminated sealed trace line")
        event = decode(line)
        kind = event["kind"]
        if kind == "stage_begin":
            require(stage is None and event["stage"] not in endings and event["stage"] in {"R", "U"},
                    "overlapping or unknown stage")
            stage = event["stage"]
            if stage == "U":
                require(endings["R"]["outcomes"]["R"]["status"] == "NONFINDING",
                        "unrestricted fallback preceded R exhaustion")
        elif kind == "shell_inventory":
            require(stage == "R" and not inventory and not closed and quote is None and
                    event["shell_count"] == len(row["shells"]),
                    "trace shell inventory differs from frozen registration")
            inventory = True
        elif kind == "quotient_begin":
            slot = event["shell_id"]
            require(stage == "R" and inventory and quote is None and type(slot) is int and
                    slot == len(closed) + 1 and slot <= len(row["shells"]), "bad quotient start")
            quote = slot
        elif kind == "positive":
            level = event["level"]
            require(level not in positives and
                    (stage == "U" and level == "U" or stage == "R" and level in {"R", "R0"} and
                     quote is not None and event["witness"]["shell_id"] == quote),
                    "positive is duplicated or outside its actual trace scope")
            positives[level] = event["witness"]
            summaries.append(verify_positive(row, level, event, graphs, checker, work) |
                             {"trace_line": index})
        elif kind == "quotient_end":
            require(stage == "R" and quote == event["shell_id"] and quote is not None and
                    event["status"] in {"COMPLETE", "POSITIVE_STOP", "INCOMPLETE"}, "bad quotient end")
            closed.append(event["status"])
            quote = None
        elif kind == "stage_end":
            require(stage == event["stage"] and quote is None and stage is not None, "bad stage end")
            endings[stage] = event
            if stage == "R":
                opts = event["outcomes"]
                require(set(opts) == {"R", "R0"} and
                        (not event["exhausted"] or closed == ["COMPLETE"] * len(row["shells"])),
                        "unsupported trace exhaustion")
                for level, obj in opts.items():
                    require(obj["status"] in {"POSITIVE", "NONFINDING", "INCOMPLETE"} and
                            (obj["status"] != "NONFINDING" or event["exhausted"]) and
                            (obj["status"] == "POSITIVE") == (level in positives) and
                            obj.get("witness") == positives.get(level), "inconsistent R or R0 trace")
            else:
                require(event["status"] in {"POSITIVE", "NO_POSITIVE_RETAINED", "INCOMPLETE"} and
                        (event["status"] == "POSITIVE") == ("U" in positives) and
                        event.get("witness") == positives.get("U"), "inconsistent U trace")
            stage = None
        else:
            raise ValueError(f"unknown scientific trace event {kind!r}")
    require(partial or stage is None and quote is None, "completed trace has an open scope")
    require("R0" not in positives or "R" in positives, "R0 trace omitted R")
    work["trace_lines"] += len(lines) - bool(unfinished_tail)
    return positives, summaries, endings, {
        "quotient_closes": dict(Counter(closed)), "open_stage": stage, "open_shell_id": quote,
        "unfinished_tail_bytes": unfinished_tail,
    }


def job_audit(row, checker, prefix, release_sha, freeze_sha, summary, native_summary, work):
    job = f"science-{row['id']}"
    folder = RUN / job
    summary_path = RUN / f"{job}-DISPOSITION.json"
    plan = RUN / f"{job}.json"
    if not folder.exists() and not plan.exists() and not summary_path.exists():
        require(prefix and summary is None and native_summary is None, f"missing registered release: {job}")
        return {"original": row["id"], "audit_disposition": "NO_START_ARTIFACT",
                "positive_records": []}
    require(folder.is_dir() and folder.resolve() == folder and plan.is_file(), f"bad run binding {job}")
    config, config_sha = load(plan)
    require(config["id"] == job and config["operand"] == row["id"] and config["mode"] == "science" and
            config["release"] == release_sha and config["freeze"] == freeze_sha, "stale case plan")
    disposition = None
    if summary_path.is_file():
        disposition, _ = load(summary_path)
        require(disposition["job"] == job and disposition["original"] == row["id"] and
                (summary is None and prefix or disposition == summary), "case disposition mismatch")
    else:
        require(prefix and summary is None, f"missing case disposition {job}")

    receipt_path = folder / "receipt.json"
    result_path = folder / "result.json"
    trace_path = folder / "trace.jsonl"
    receipt, receipt_sha = load(receipt_path) if receipt_path.is_file() else (None, None)
    result, result_sha = load(result_path) if result_path.is_file() else (None, None)
    require(prefix or receipt is not None, f"missing native receipt {job}")
    recorded = disposition["result"] if disposition is not None else None
    sealed = recorded is not None and recorded["status"] != "INCOMPLETE_UNSEALED"
    if receipt is not None:
        require(receipt["id"] == job and receipt["config_sha256"] == config_sha,
                "receipt plan binding mismatch")
        require(native_summary is None and prefix or receipt == native_summary,
                "native receipt differs from campaign index")
        if receipt.get("result_sha256") is not None:
            require(receipt["result_sha256"] == result_sha, "receipt result hash mismatch")
        identity = receipt.get("ready_identity")
        if identity is not None:
            require(identity["config_sha256"] == config_sha and load(folder / "ready.json")[0] == identity,
                    "receipt ready identity mismatch")
            if (folder / "go.json").is_file():
                require(load(folder / "go.json")[0] == identity, "receipt go identity mismatch")
            else:
                require(not sealed, "sealed receipt lacks its go envelope")
    if sealed:
        require(receipt is not None and receipt.get("ready_identity") is not None and
                receipt["returned"] == 0 and receipt["drain"]["job"]["active"] == 0 and
                receipt["drain"]["job"]["started"] == 1 and receipt["drain"]["pids"] == [] and
                receipt["observed_cap_violation"] is False and "controller_error" not in receipt and
                "terminal_rejection" not in receipt and recorded == result and
                receipt.get("result_sha256") == result_sha, "inconsistent sealed terminal")
        require(result["status"] in {"PROVISIONAL", "INCOMPLETE"} and
                (receipt["termination"] is None or result["status"] == "INCOMPLETE"),
                "native stop or provisional state mismatch")

    raw = trace_path.read_bytes() if trace_path.is_file() else b""
    work["trace_bytes"] += len(raw)
    if result is not None:
        require(result["id"] == job and result["config_sha256"] == config_sha and
                trace_path.is_file() and result["trace_bytes"] == len(raw) and
                result["trace_sha256"] == digest(raw), "terminal trace bytes mismatch")
        require(set(result["counts"]) == {"attempts", "events"} and
                all(type(value) is int and 0 <= value <= config["limits"][key]
                    for key, value in result["counts"].items()), "bad terminal charged counters")
    if raw:
        ready = load(folder / "ready.json")[0]
        go = load(folder / "go.json")[0]
        require(ready == go and ready["config_sha256"] == config_sha,
                "retained trace lacks matching actual ready/go")
    graphs = originals(row, checker)
    partial = not sealed or result["status"] == "INCOMPLETE"
    positives, validated, endings, trace_info = trace_check(raw, row, graphs, checker, partial, work)
    if sealed and "outcomes" in result:
        outcomes = result["outcomes"]
        require(set(outcomes) == LEVELS and endings["R"]["outcomes"] ==
                {key: outcomes[key] for key in ("R", "R0")}, "terminal R comparison mismatch")
        for level, outcome in outcomes.items():
            require((outcome["status"] == "POSITIVE") == (level in positives) and
                    outcome.get("witness") == positives.get(level), "terminal retained-positive mismatch")
        if "U" in endings:
            require(all(endings["U"].get(key) == value for key, value in outcomes["U"].items()),
                    "terminal U comparison mismatch")
        else:
            require(outcomes["U"]["status"] == "UNVISITED", "undeclared U state")
    elif sealed:
        require(result["status"] == "INCOMPLETE", "missing completed predicate dispositions")
    return {"original": row["id"], "job": job,
            "audit_disposition": "SEALED_READBACK" if sealed else "UNSEALED_PREFIX",
            "native_termination": receipt.get("termination") if receipt is not None else None,
            "recorded_status": recorded["status"] if recorded is not None else None,
            "predicate_status": {k: v["status"] for k, v in result.get("outcomes", {}).items()}
            if sealed else None, "receipt_sha256": receipt_sha, "result_sha256": result_sha,
            "trace_sha256": digest(raw) if trace_path.is_file() else None,
            "positive_records": validated, **trace_info}


def main():
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--audit-prefix", action="store_true",
                         help="retain a partial audit when the issued tranche ended without all receipts")
    args = options.parse_args()
    start_cpu, start_wall = time.process_time(), time.monotonic()
    release, release_sha = load(HERE / "RELEASE.json")
    require(release["task"] == "D353" and release["identity"] == ACCEPTANCE and
            release["initial_jobs"] == len(CASES) and set(release["bindings"]) == RELEASE_BINDINGS,
            "wrong D353 release inventory")
    for path, expected in release["bindings"].items():
        require(digest((HERE / path).read_bytes()) == expected, f"stale release binding: {path}")
    register, register_sha = load(HERE / "REGISTRATION.json")
    rows = register["originals"]
    require([row["id"] for row in rows] == CASES, "wrong frozen registered case sequence")
    checker, checker_sha = unchanged_checker()
    start_path, final_path = RUN / "DISCOVERY_START.json", RUN / "DISCOVERY_RESULT.json"
    if start_path.is_file():
        require(load(start_path)[0] == {"release": release_sha, "registry": register_sha,
                                      "originals": CASES}, "wrong Discovery start identity")
    else:
        require(args.audit_prefix and not final_path.exists() and
                not any(RUN.glob("science-case-*")), "missing Discovery start")
    completed = []
    native_jobs = {}
    scientific_stop = None
    if final_path.is_file():
        final, _ = load(final_path)
        require(final["release"] == release_sha, "wrong Discovery terminal release")
        completed = final["rows"]
        require([row["original"] for row in completed] == CASES[:len(completed)] and
                final["unvisited"] == CASES[len(completed):], "nonserial scientific case accounting")
        job_ids = [job["id"] for job in final["jobs"]]
        require(job_ids == [f"science-{case}" for case in CASES[:len(job_ids)]] and
                len(job_ids) >= len(completed), "nonserial native campaign accounting")
        native_jobs = {job["id"]: job for job in final["jobs"]}
        scientific_stop = final["stop_gate"]
    require(args.audit_prefix or len(completed) == len(CASES),
            "incomplete tranche requires explicit --audit-prefix")
    by_case = {row["original"]: row for row in completed}
    work = Counter()
    cases = [job_audit(row, checker, args.audit_prefix, release_sha,
                       release["bindings"]["SOURCE_FREEZE.json"], by_case.get(row["id"]),
                       native_jobs.get(f"science-{row['id']}"), work)
             for row in rows]
    status = "COMPLETE_RETAINED_READBACK" if all(
        case["audit_disposition"] == "SEALED_READBACK" for case in cases
    ) else "PARTIAL_RETAINED_READBACK"
    report = {"schema": 1, "status": status, "scope": "retained records only",
              "release_sha256": release_sha, "registration_sha256": register_sha,
              "checker_git_blob": CHECKER_BLOB, "checker_sha256": checker_sha,
              "scientific_stop": scientific_stop,
              "positive_occurrences": sum(len(case["positive_records"]) for case in cases),
              "case_audits": cases, "work": dict(work),
              "audit_process_cpu_seconds": time.process_time() - start_cpu,
              "audit_elapsed_seconds": time.monotonic() - start_wall}
    with (HERE / "AUDIT.json").open("x", encoding="utf-8", newline="\n") as output:
        json.dump(report, output, indent=2, allow_nan=False)
        output.write("\n")


if __name__ == "__main__":
    main()
