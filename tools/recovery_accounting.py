"""Revision 9 administrative records. Reported evidence is never runtime enforcement."""
from collections import Counter
from hashlib import file_digest

try:
    from . import governance_metadata as metadata
except ImportError:
    import governance_metadata as metadata

InvalidRecord = metadata.InvalidRecord
SCIENCE_METRICS = {
    "read_bytes": "sum", "write_bytes": "sum", "scratch_bytes": "max",
}
SUPPORT_METRICS = {"workers", "cpu_ms", "wall_ms", "memory_bytes", "output_bytes",
                   "read_bytes", "write_bytes", "scratch_bytes"}
ACCELERATOR = {"gpu_ms", "device_memory_bytes"}
COMBINED = {"workers", "memory_bytes", "scratch_bytes"}
REPAIR_EVIDENCE = {"failed_bytes", "regression", "review", "requalification", "refreeze"}
SUPPORT_OPERATIONS = {"preparation", "fixture", "qualification", "diagnosis", "repair",
                      "review", "checker", "audit", "archive", "publication"}
SCIENCE_OUTCOMES = {"provisional", "validated", "valid_negative", "resource_incomplete",
                    "defect", "unsealed"}


def require(test, message):
    if not test:
        raise InvalidRecord(message)


def number(value, label, minimum=0):
    require(type(value) is int and value >= minimum, f"{label} must be an integer >= {minimum}")
    return value


def exact_keys(obj, keys, label):
    require(isinstance(obj, dict) and set(obj) == set(keys), f"invalid {label} fields")


def plan(packet, active, text_fields):
    require("repair_reviews" not in packet, "revision 9 has no repair reserve allocation")
    ceiling = number(packet.get("invalidation_science_rerun_ceiling"), "rerun ceiling")
    require(ceiling <= 3 and (packet["hybrid"] or ceiling == 0), "shared three-rerun ceiling")
    authority = packet.get("reduced_rerun_authority")
    if packet["hybrid"] and ceiling < 3:
        text_fields(packet, ("reduced_rerun_authority",))
    else:
        require(authority == "", "reduced rerun authority applies only to a narrower hybrid packet")

    recovery = {f"invalidation-rerun-{j}" for j in range(1, ceiling + 1)}
    budgets = packet.get("budget_allocations")
    exact_keys(budgets, {"science"} | recovery, "science allocations")
    for key, allocation in budgets.items():
        exact_keys(allocation, active, f"{key} allocation")
        for metric, amount in allocation.items():
            reserved = key in recovery and metric in {"workers", "cpu_ms", "wall_ms", "memory_bytes", "output_bytes"}
            number(amount, f"{key}.{metric}", int(reserved))
            require(amount <= active[metric]["aggregate"], f"allocation exceeds shared science cap: {key}.{metric}")
    for metric, definition in active.items():
        if definition["aggregation"] in {"sum", "elapsed"}:
            require(sum(a[metric] for a in budgets.values()) <= definition["aggregate"],
                    f"allocations exceed shared science aggregate: {metric}")

    support = packet.get("support_plan")
    exact_keys(support, {"per_job", "estimated_work", "scope_and_permissions", "controls_and_evidence"},
               "support plan")
    text_fields(support, ("estimated_work", "scope_and_permissions", "controls_and_evidence"))
    per_job = support["per_job"]
    require(isinstance(per_job, dict) and set(per_job) in (SUPPORT_METRICS, SUPPORT_METRICS | ACCELERATOR),
            "support needs per-job safety controls, not a support aggregate")
    for metric, limit in per_job.items():
        number(limit, f"support per job {metric}", 1)

    safety = packet.get("safety_limits")
    combined = COMBINED | ({"device_memory_bytes"} if "device_memory_bytes" in (active.keys() | per_job.keys()) else set())
    exact_keys(safety, combined | {"minimum_free_bytes"}, "shared physical safety")
    for metric, limit in safety.items():
        number(limit, f"shared safety {metric}", 1)
    for metric in combined:
        require(per_job.get(metric, 0) <= safety[metric], f"support limit exceeds shared safety: {metric}")
        if metric in active:
            require(active[metric]["aggregate"] <= safety[metric], f"science limit exceeds shared safety: {metric}")
    return budgets


def verify_refs(root, evidence, names):
    exact_keys(evidence, names, "evidence")
    for name, ref in evidence.items():
        exact_keys(ref, {"path", "sha256"}, name)
        path = metadata.safe_file(root, ref["path"])
        with path.open("rb") as stream:
            require(file_digest(stream, "sha256").hexdigest() == ref["sha256"], f"stale evidence: {name}")


def job(event, limits, intervals):
    exact_keys(event["charges"], set(limits) - {"wall_ms"}, "job charges")
    start = number(event["start_ms"], "job start")
    end = number(event["end_ms"], "job end", start + 1)
    amount = event["charges"] | {"wall_ms": end - start}
    for metric, value in amount.items():
        number(value, metric)
        require(value <= limits[metric], f"per-job cap exceeded: {metric}")
    number(event["free_bytes"], "observed free storage")
    intervals.append((start, end, amount))
    return amount


def wall_union(intervals):
    covered, right = 0, 0
    for start, end in sorted(intervals):
        covered += max(0, end - max(start, right))
        right = max(right, end)
    return covered


def physical_peak(intervals, metric):
    deltas = Counter()
    for start, end, amount in intervals:
        deltas[start] += amount[metric]
        deltas[end] -= amount[metric]
    used, peak = 0, 0
    for point in sorted(deltas):
        used += deltas[point]
        peak = max(peak, used)
    return peak


def check_physical(packet, intervals):
    safety = packet["safety_limits"]
    paired = tuple(name for name in safety if name != "minimum_free_bytes")
    events = []
    for start, end, amount in intervals:
        events.append((start, 1, amount))
        events.append((end, -1, amount))
    active, simultaneous = 0, Counter()
    for _, direction, amount in sorted(events, key=lambda item: item[:2]):
        active += direction
        require(active <= packet["campaign"]["max_concurrency"], "max concurrent jobs exceeded")
        for metric in paired:
            simultaneous[metric] += direction * amount.get(metric, 0)
            require(simultaneous[metric] <= safety[metric], f"combined physical safety exceeded: {metric}")


def bound_prefix(root, ledger):
    """Bind the exact prior complete ledger whenever a recorded session changes."""
    current = ledger
    while True:
        exact_keys(current, {"schema", "task_id", "packet_sha256", "previous", "events"}, "v2 ledger")
        require(type(current["schema"]) is int and current["schema"] == 2, "unsupported ledger schema")
        rows = current["events"]
        require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows),
                "ledger events must be an array of records")
        boundaries = [i for i in range(1, len(rows))
                      if rows[i].get("session") != rows[i-1].get("session")]
        prior = current["previous"]
        if not boundaries:
            require(prior is None, "unexpected previous ledger before any session boundary")
            return
        verify_refs(root, {"previous": prior}, {"previous"})
        earlier = metadata.load(root, prior["path"], schemas=(2,), max_bytes=None)
        require(earlier.get("task_id") == current["task_id"] and
                earlier.get("packet_sha256") == current["packet_sha256"] and
                earlier.get("events") == rows[:boundaries[-1]],
                "previous ledger is not the exact retained session prefix; no reset")
        current = earlier


def accounting(root, packet, ledger, active, text_fields):
    bound_prefix(root, ledger)
    budgets = packet["budget_allocations"]
    safety, support_caps = packet["safety_limits"], packet["support_plan"]["per_job"]
    questions = {row["id"]: row["questions"] for row in packet["campaign"]["stages"]}
    ids, initial_questions, releases, invalidations, repairs = set(), set(), {}, {}, {}
    configurations, admissions, used_invalidations = set(), set(), set()
    promoted, consumed, continued = set(), set(), set()
    science, support, intervals, sessions = [], [], [], set()
    last_end, session = 0, None
    generic = {"sequence", "id", "stage", "session", "kind"}
    timed = {"start_ms", "end_ms", "charges", "free_bytes"}
    for ordinal, event in enumerate(ledger["events"], 1):
        require(generic <= event.keys(), "missing event identity")
        require(number(event["sequence"], "sequence", 1) == ordinal, "no event counter reset")
        text_fields(event, ("id", "stage", "session", "kind"))
        key, stage, kind = event["id"], event["stage"], event["kind"]
        require(key not in ids and stage in questions, "duplicate event or unregistered stage")
        ids.add(key)
        if event["session"] != session:
            session = event["session"]
            require(session not in sessions, "reused session identity")
            sessions.add(session)
        if kind == "invalidate":
            exact_keys(event, generic | {"prior", "evidence"}, "invalidation")
            previous = event["prior"]
            require(isinstance(previous, str) and previous in releases and previous not in used_invalidations,
                    "invalidation must identify one previously recorded release")
            require(releases[previous]["outcome"] not in {"valid_negative", "resource_incomplete"},
                    "valid negative or genuine resource INCOMPLETE cannot trigger an invalidation rerun")
            verify_refs(root, event["evidence"], {"failure_record", "invalidation_finding"})
            invalidations[key] = previous
            used_invalidations.add(previous)
            continue
        if kind == "support":
            support_fields = {"operation", "scope", "evidence", "repair"}
            exact_keys(event, generic | timed | support_fields, "support job")
            require(event["scope"] == "support-only" and event["operation"] in SUPPORT_OPERATIONS,
                    "new scientific traversal cannot be charged as support")
            report = event["repair"]
            evidence = {"receipt", "permission_and_scope"}
            if event["operation"] == "repair":
                exact_keys(report, {"operator", "reviewer", "prior_invalidation", "safe_progress"}, "repair")
                text_fields(report, ("operator", "reviewer"))
                require(report["safe_progress"] is True and report["operator"].strip().casefold() !=
                        report["reviewer"].strip().casefold(), "repair requires safe progress and separate review")
                invalidation = report["prior_invalidation"]
                require(invalidation is None or isinstance(invalidation, str) and invalidation in invalidations,
                        "repair does not bind a recorded invalidation")
                evidence |= REPAIR_EVIDENCE
                if "readmission" in event["evidence"]:
                    evidence.add("readmission")
                repairs[key] = (invalidation, event["evidence"], event["end_ms"])
            else:
                require(report is None, "repair evidence belongs to a repair job")
            limits = support_caps
        elif kind == "science":
            fields = {"release", "allocation", "question", "outcome", "prior", "repair", "evidence"}
            exact_keys(event, generic | timed | fields, "science job")
            text_fields(event, ("question", "allocation", "release", "outcome"))
            require(packet["hybrid"] and packet["mode"] != "Administrative",
                    "science outside a hybrid science plan")
            require(event["question"] in questions[stage], "unregistered question for this stage")
            allocation, release = event["allocation"], event["release"]
            require(allocation in budgets and event["outcome"] in SCIENCE_OUTCOMES,
                    "unallocated science or unrecognized outcome")
            source = event["prior"]
            evidence = {"permission", "admission", "freeze", "run_identity", "receipt"}
            if release in {"invalidation_rerun", "uncertain_invalidation_rerun"}:
                slot = len(consumed) + 1
                require(slot <= packet["invalidation_science_rerun_ceiling"] and allocation == f"invalidation-rerun-{slot}",
                        "shared invalidation scientific rerun ceiling or allocation exceeded")
                repair = event["repair"]
                require(isinstance(source, str) and source in invalidations and source not in consumed and
                        isinstance(repair, str) and repair in repairs and repairs[repair][0] == source,
                        "rerun needs an unused documented invalidation and its reviewed repair")
                before = releases[invalidations[source]]
                require(event["question"] == before["question"], "rerun changes the scientific question")
                corrected, repaired_at = repairs[repair][1:]
                refs = event["evidence"]
                require(isinstance(refs, dict) and "readmission" in corrected and
                        refs.get("admission") == corrected["readmission"] and
                        refs.get("freeze") == corrected["refreeze"] and
                        refs["freeze"]["sha256"] != before["evidence"]["freeze"]["sha256"] and
                        refs["admission"]["sha256"] not in admissions and
                        repaired_at <= number(event["start_ms"], "science start"),
                        "fresh affected re-admission or refreeze missing")
                if release == "uncertain_invalidation_rerun":
                    require(event["outcome"] == "unsealed", "uncertain release must retain the unsealed disposition")
                consumed.add(source)
            elif release == "checkpoint_continuation":
                require(event["repair"] is None and isinstance(source, str) and source in releases and
                        source not in continued and source not in used_invalidations and
                        releases[source]["allocation"] == allocation and
                        releases[source]["question"] == event["question"] and
                        releases[source]["outcome"] in {"provisional", "resource_incomplete"} and
                        event["evidence"].get("freeze") == releases[source]["evidence"]["freeze"] and
                        releases[source]["end_ms"] <= number(event["start_ms"], "continuation start"),
                        "continuation needs its checkpoint, remaining scope, unchanged freeze and allocation")
                evidence |= {"checkpoint", "remaining_scope"}
                continued.add(source)
            elif release == "first_certification":
                question = event["question"]
                require(allocation == "science" and event["repair"] is None and isinstance(source, str)
                        and source in releases and question not in promoted and source not in used_invalidations
                        and packet["mode"] in {"Certification", "Mixed"}
                        and releases[source]["outcome"] == "provisional"
                        and releases[source]["question"] == question
                        and event["evidence"].get("admission", {}).get("sha256") not in admissions
                        and releases[source]["end_ms"] <= number(event["start_ms"], "certification start"),
                        "first certification needs a valid retained provisional source and separate authorization")
                evidence.add("certification_qualification")
                promoted.add(question)
            else:
                require(release == "initial" and allocation == "science" and source is None and
                        event["repair"] is None and event["question"] not in initial_questions,
                        "initial release may not replay a question or conceal a rerun")
                initial_questions.add(event["question"])
            limits = {n: row["per_attempt"] for n, row in active.items()}
        else:
            raise InvalidRecord("unrecognized event; no reset or relabeled science")

        verify_refs(root, event["evidence"], evidence)
        charges = job(event, limits, intervals)
        require(event["end_ms"] >= last_end, "observation clock reset")
        last_end = event["end_ms"]
        require(event["free_bytes"] >= safety["minimum_free_bytes"], "storage headroom violated")
        if kind == "support":
            support.append((event["start_ms"], event["end_ms"], charges))
        else:
            identity = event["evidence"]["run_identity"]["sha256"]
            require(identity not in configurations, "science requires a fresh run identity")
            configurations.add(identity)
            admissions.add(event["evidence"]["admission"]["sha256"])
            releases[key] = event
            science.append((allocation, event["start_ms"], event["end_ms"], charges))

    check_physical(packet, intervals)
    def science_total(rows, metric):
        action = active[metric]["aggregation"]
        if action == "elapsed":
            return wall_union((a, b) for _, a, b, _ in rows)
        if metric in COMBINED | {"device_memory_bytes"}:
            return physical_peak(((a, b, cost) for _, a, b, cost in rows), metric)
        amounts = (charges[metric] for _, _, _, charges in rows)
        return sum(amounts) if action == "sum" else max(amounts, default=0)

    totals = {n: science_total(science, n) for n in active}
    for metric, value in totals.items():
        require(value <= active[metric]["aggregate"], f"shared scientific aggregate exceeded: {metric}")
    for slot, caps in budgets.items():
        rows = [row for row in science if row[0] == slot]
        for metric, cap in caps.items():
            require(science_total(rows, metric) <= cap, f"science allocation exceeded: {slot}.{metric}")
    support_used = {}
    for metric in support_caps:
        if metric == "wall_ms":
            support_used[metric] = wall_union((a, b) for a, b, _ in support)
        elif metric in COMBINED | {"device_memory_bytes"}:
            support_used[metric] = physical_peak(support, metric)
        else:
            support_used[metric] = sum(job[metric] for _, _, job in support)
    return {"task_id": packet["task_id"], "event_count": len(ledger["events"]),
            "recorded_invalidation_reruns": len(consumed), "recorded_repairs": len(repairs),
            "recorded_first_certifications": len(promoted),
            "scientific_actuals": totals, "support_actuals": support_used,
            "remaining_scientific_consumable": {n: row["aggregate"] - totals[n]
                                                 for n, row in active.items() if row["aggregation"] != "max"},
            "status": "RECORDED_ARITHMETIC_CONSISTENT"}
