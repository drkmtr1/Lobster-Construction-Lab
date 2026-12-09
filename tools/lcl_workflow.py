"""Administrative workflow helpers. No command launches, authorizes or accepts science.

Use --help for commands. JSON records are optional aids to the complete S06 packet.
Source hashes detect inconsistent copies; they are not adoption certificates.

Accounting dispatches by the committed packet template at the packet's frozen
checkpoint. Schema 1 retains its single campaign-clock deadlines. Schema 2
separates support job observations from the finite scientific account and
checks combined physical safety. Neither schema meters execution or establishes
sample completeness, reviewer independence or authority.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

# Direct invocation under Python -I still imports the checked-in sibling helpers.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from . import director_package as transfer
    from . import governance_metadata as metadata
    from . import qualification_applicability as applicability
    from . import recovery_accounting as recovery
except ImportError:
    import director_package as transfer
    import governance_metadata as metadata
    import qualification_applicability as applicability
    import recovery_accounting as recovery


NOTICE = ("Administrative structure/identity checks only: no scientific acceptance, "
          "execution authorization, qualification, independent review, or live remote verification.")
SOURCES = (
    "STATE.md", "AGENTS.md", "research/MASTER_THEOREM_ROADMAP.md",
    "docs/RESEARCH_SELECTION.md", "docs/LCL_DIRECTOR_POLICY_BASELINE.md",
    "docs/RESEARCH_EXECUTION.md", "chatgpt_project/PROJECT_INSTRUCTIONS.md",
)
TEXT_FIELDS = (
    "task_id", "accepted_checkpoint", "owner_authority", "decision_record",
    "state_action", "objective", "domain_and_changed_assumptions",
    "premises_and_mathematics", "alternatives_and_leverage", "generalization_bridge",
    "remaining_gap", "exit_criterion", "environment_and_originals",
    "controls_reviews_and_qualification", "deferred_checks_and_forbidden_claims",
    "accounting_and_enforcement", "deliverables", "stop_conditions",
)
MODES = {"Discovery", "Development", "Certification", "Mixed", "Administrative"}
STANDARD_METRICS = {
    "workers": "max", "cases": "sum", "order": "max", "nodes": "sum",
    "states": "sum", "cpu_ms": "sum", "wall_ms": "elapsed",
    "memory_bytes": "max", "output_bytes": "sum", "gpu_ms": "sum",
    "device_memory_bytes": "max",
}
TEMPLATE = "handoffs/templates/packet_fields.json"
BASELINE = "docs/LCL_DIRECTOR_POLICY_BASELINE.md"
RECOVERY_BASELINE = "# LCL — Director policy baseline, revision 9"
CLOSURE_BASELINE = "# LCL — Director policy baseline, revision 10"
CYCLE_BASELINE = "# LCL — Director policy baseline, revision 11"
COMPUTE_BASELINE = "# LCL — Director policy baseline, revision 12"
AUTOMATIC_COMPUTE_BASELINE = "# LCL — Director policy baseline, revision 13"
AUTOMATIC_QUALIFICATION_BASELINE = "# LCL — Director policy baseline, revision 14"
CYCLE_RELEASE_STATUS = "**Status: OWNER-AUTHORIZED TRACK B AMENDMENT, P04 PASSED.**"
SCHEMA_2_SOURCES = SOURCES + (
    "docs/CONTEXT_PROTOCOL.md", "docs/OPERATIONS.md", "docs/KNOWLEDGE_PROTOCOL.md",
    "docs/REPOSITORY_CONTINUITY.md", "docs/QUALIFICATION_REGISTER.md",
    "docs/GOVERNANCE_METADATA.md", "handoffs/RESEARCH_PACKET_TEMPLATE.md", TEMPLATE,
    "tools/lcl_workflow.py", "tools/recovery_accounting.py", "tools/governance_metadata.py",
)
InvalidRecord = metadata.InvalidRecord


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                            check=False, timeout=30)
    if result.returncode:
        raise InvalidRecord("Git source unavailable: " + result.stderr.decode("utf-8", "replace").strip())
    return result.stdout


def checkpoint(root, ref="HEAD"):
    value = git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value):
        raise InvalidRecord("invalid resolved checkpoint")
    return value


def blob(root, commit, path):
    # commit is resolved by checkpoint(); source paths are fixed repository paths.
    return git(root, "show", f"{commit}:{path}")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_paths(root, commit, schema=1):
    paths = SCHEMA_2_SOURCES if schema == 2 else SOURCES
    heading = blob(root, commit, BASELINE).decode("utf-8").splitlines()[:1]
    if heading in ([COMPUTE_BASELINE], [AUTOMATIC_COMPUTE_BASELINE], [AUTOMATIC_QUALIFICATION_BASELINE]):
        return tuple(p for p in paths if p != "chatgpt_project/PROJECT_INSTRUCTIONS.md")
    return paths


def source_bindings(root, commit, schema=1):
    result = {}
    for path in source_paths(root, commit, schema):
        data = blob(root, commit, path)
        text = data.decode("utf-8")
        result[path] = {"sha256": digest(data), "heading": text.splitlines()[0],
                        "bytes": len(data), "unicode_characters": len(text)}
    return result


def section(text, heading):
    match = re.search(r"(?m)^## " + re.escape(heading) + r"\s*$", text)
    if not match:
        raise InvalidRecord(f"STATE section absent: {heading}")
    tail = text[match.end():]
    return re.split(r"(?m)^## ", tail, maxsplit=1)[0].strip()


def status(root):
    commit = checkpoint(root)
    bindings = source_bindings(root, commit)
    dirty_sources = []
    for path in bindings:
        if digest(metadata.safe_file(root, path).read_bytes()) != bindings[path]["sha256"]:
            dirty_sources.append(path)
    state = blob(root, commit, "STATE.md").decode("utf-8")
    return {"notice": NOTICE, "checkpoint": commit, "sources": bindings,
            "modified_governing_sources": dirty_sources,
            "working_tree_status": git(root, "status", "--short").decode("utf-8"),
            "state_next_action_verbatim": section(state, "One next action"),
            "remote_state": "NOT CHECKED; fetch/verify the remote separately"}


def context(root, ref):
    commit = checkpoint(root, ref)
    lines = ["# Exact committed source bundle", "", NOTICE,
             "", f"Checkpoint: {commit}",
             "Local committed bytes only. The Director must still perform E02 live retrieval,",
             "read these sources and reconcile the actual task-dependent primary evidence.", ""]
    for path in source_paths(root, commit):
        data = blob(root, commit, path)
        lines.extend([f"===== SOURCE {path} | sha256 {digest(data)} =====", "",
                      data.decode("utf-8"), f"===== END SOURCE {path} =====", ""])
    return "\n".join(lines)


def committed_template(root, commit):
    packet = json.loads(blob(root, commit, TEMPLATE).decode("utf-8"),
                        object_pairs_hook=metadata.unique,
                        parse_constant=metadata.bad_constant,
                        parse_float=metadata.finite_float)
    if packet.get("kind") != "lcl-workflow-packet":
        raise InvalidRecord("this checkpoint predates the workflow packet template; use its original procedure")
    schema = packet.get("schema")
    if type(schema) is not int or schema not in {1, 2}:
        raise InvalidRecord("unrecognized frozen packet template schema")
    if schema == 2:
        lines = blob(root, commit, BASELINE).decode("utf-8").splitlines()
        header = lines[0] if lines else ""
        if header not in {RECOVERY_BASELINE, CLOSURE_BASELINE, CYCLE_BASELINE, COMPUTE_BASELINE, AUTOMATIC_COMPUTE_BASELINE, AUTOMATIC_QUALIFICATION_BASELINE}:
            raise InvalidRecord("schema 2 requires a released revision 9, 10, 11, 12, 13 or 14 baseline at its checkpoint")
        if header in {CYCLE_BASELINE, COMPUTE_BASELINE, AUTOMATIC_COMPUTE_BASELINE, AUTOMATIC_QUALIFICATION_BASELINE} and (
            len(lines) < 3 or not lines[2].startswith(CYCLE_RELEASE_STATUS)
        ):
            revision = header.rsplit(" ", 1)[-1]
            raise InvalidRecord(f"revision {revision} requires a released baseline at its checkpoint")
        if ("closure_connection" in packet) != (header in {CLOSURE_BASELINE, CYCLE_BASELINE, COMPUTE_BASELINE, AUTOMATIC_COMPUTE_BASELINE, AUTOMATIC_QUALIFICATION_BASELINE}):
            raise InvalidRecord("packet template does not match the baseline revision at its checkpoint")
    return packet


def packet_new(root, ref, task_id, hybrid):
    commit = checkpoint(root, ref)
    packet = committed_template(root, commit)
    packet.update(task_id=task_id, hybrid=hybrid, source_checkpoint=commit,
                  sources=source_bindings(root, commit, packet["schema"]))
    packet["state_action"] = section(blob(root, commit, "STATE.md").decode("utf-8"), "One next action")
    if not hybrid:
        if packet["schema"] == 1:
            for name in ("repair-1", "repair-2", "repair-3"):
                packet["budget_allocations"].pop(name, None)
            packet["repair_reviews"] = {}
        else:
            packet["budget_allocations"] = {"science": {}}
            packet["invalidation_science_rerun_ceiling"] = 0
    return packet


def integer(value, label, minimum=0):
    if type(value) is not int or value < minimum:
        raise InvalidRecord(f"{label} must be an integer >= {minimum} (not boolean)")
    return value


def text_fields(record, fields):
    metadata.nonempty(record, fields)
    for field in fields:
        if re.search(r"\b(TODO|TBD|REPLACE_ME)\b", record[field], re.I):
            raise InvalidRecord(f"unfilled field: {field}")


def resource_plan(packet):
    standard = STANDARD_METRICS | (recovery.SCIENCE_METRICS if packet["schema"] == 2 else {})
    metrics = packet.get("metrics")
    if not isinstance(metrics, dict) or set(metrics) != set(standard):
        raise InvalidRecord("declare all standard metrics, with a reason for every N/A")
    active = {}
    for name, agg in standard.items():
        value = metrics[name]
        if not isinstance(value, dict) or set(value) != {"aggregation", "per_attempt", "aggregate", "not_applicable_reason"}:
            raise InvalidRecord(f"invalid metric definition: {name}")
        if value["aggregation"] != agg:
            raise InvalidRecord(f"incorrect aggregation for {name}; expected {agg}")
        if value["aggregate"] is None or value["per_attempt"] is None:
            if value["aggregate"] is not None or value["per_attempt"] is not None:
                raise InvalidRecord(f"partial N/A metric: {name}")
            text_fields(value, ("not_applicable_reason",))
        else:
            integer(value["aggregate"], name + " aggregate", 1)
            integer(value["per_attempt"], name + " per-attempt", 1)
            if value["per_attempt"] > value["aggregate"]:
                raise InvalidRecord(f"per-attempt limit exceeds aggregate: {name}")
            if value["not_applicable_reason"]:
                raise InvalidRecord(f"numeric cap also declares N/A: {name}")
            active[name] = value
    if packet["hybrid"] and not {"workers", "cpu_ms", "wall_ms", "memory_bytes", "output_bytes"}.issubset(active):
        raise InvalidRecord("hybrid packets require worker/CPU/wall/memory/output caps")
    if packet["schema"] == 2:
        if packet["hybrid"] and not recovery.SCIENCE_METRICS.keys() <= active.keys():
            raise InvalidRecord("revision 9 hybrid science requires read, write and scratch limits")
        recovery.plan(packet, active, text_fields)
        return active
    reserves = packet.get("budget_allocations")
    required = {"preparation", "science", "review_audit_publication", "invalidation_rerun"}
    if packet["hybrid"]:
        required |= {"repair-1", "repair-2", "repair-3"}
    if not isinstance(reserves, dict) or set(reserves) != required:
        raise InvalidRecord("missing or extra shared budget allocation (hybrid requires exactly three repair reserves)")
    for reserve, allocation in reserves.items():
        if not isinstance(allocation, dict) or set(allocation) != set(active):
            raise InvalidRecord(f"allocation must cover exactly applicable metrics: {reserve}")
        for name, amount in allocation.items():
            integer(amount, reserve + "." + name)
            if amount > active[name]["aggregate"]:
                raise InvalidRecord(f"allocation exceeds shared cap: {reserve}.{name}")
    for name, definition in active.items():
        if definition["aggregation"] == "sum" and sum(r[name] for r in reserves.values()) > definition["aggregate"]:
            raise InvalidRecord(f"allocations exceed shared aggregate: {name}")
    ceiling = integer(packet.get("invalidation_science_rerun_ceiling"), "invalidation rerun ceiling")
    if ceiling > 1:
        raise InvalidRecord("at most one invalidation scientific rerun across the entire campaign")
    if ceiling == 0 and any(reserves["invalidation_rerun"].values()):
        raise InvalidRecord("rerun allocation with zero rerun ceiling")
    if packet["hybrid"]:
        reviews = packet.get("repair_reviews")
        if not isinstance(reviews, dict) or set(reviews) != {"repair-1", "repair-2", "repair-3"}:
            raise InvalidRecord("three separate repair review plans required")
        for name, review in reviews.items():
            if not isinstance(review, dict) or review.get("defect_only") is not True or review.get("independent_review_required") is not True:
                raise InvalidRecord(f"defect-only independent review required: {name}")
            text_fields(review, ("review_plan",))
            if reserves[name].get("cpu_ms", 0) <= 0:
                raise InvalidRecord(f"repair reserve must have its own positive CPU allowance: {name}")
    return active


def packet_check(root, name, historical=False):
    packet = metadata.load(root, name, schemas=(1, 2))
    if packet.get("kind") != "lcl-workflow-packet" or packet.get("record_state") != "FILLED_FOR_REVIEW":
        raise InvalidRecord("packet is a DRAFT or wrong kind; fill it for review without claiming authorization")
    text_fields(packet, TEXT_FIELDS)
    if packet.get("mode") not in MODES or type(packet.get("hybrid")) is not bool:
        raise InvalidRecord("declare valid mode and explicit boolean hybrid")
    commit = checkpoint(root, packet.get("source_checkpoint", "INVALID"))
    schema = packet.get("schema")
    template = committed_template(root, commit)
    if type(schema) is not int or schema != template["schema"]:
        raise InvalidRecord("packet schema differs from its frozen checkpoint; no policy migration")
    if "closure_connection" in template:
        text_fields(packet, ("closure_connection",))
    expected = source_bindings(root, commit, schema)
    if packet.get("sources") != expected:
        raise InvalidRecord("frozen source bindings do not match their single checkpoint")
    if not historical:
        for path, identity in expected.items():
            if digest(metadata.safe_file(root, path).read_bytes()) != identity["sha256"]:
                raise InvalidRecord(f"stale current source: {path}; reconcile, never rewrite an issued contract")
    expected_action = section(blob(root, commit, "STATE.md").decode("utf-8"), "One next action")
    if packet["state_action"] != expected_action:
        raise InvalidRecord("packet state_action differs from the frozen STATE next action")
    resource_plan(packet)
    campaign = packet.get("campaign")
    if not isinstance(campaign, dict):
        raise InvalidRecord("campaign declaration required")
    stages = campaign.get("stages")
    if not isinstance(stages, list) or not stages:
        raise InvalidRecord("at least one finite stage required")
    maximum = integer(campaign.get("max_stages"), "max_stages", 1)
    integer(campaign.get("max_depth"), "max_depth", 1)
    integer(campaign.get("max_concurrency"), "max_concurrency", 1)
    if len(stages) > maximum:
        raise InvalidRecord("stage count exceeds fixed campaign maximum")
    identifiers, questions, question_hashes = set(), {}, {}
    for stage in stages:
        if not isinstance(stage, dict):
            raise InvalidRecord("invalid stage")
        text_fields(stage, ("id", "objective", "owner", "transition_predicate",
                            "review_and_director_dependencies", "bridge_gap_exit", "limits"))
        if stage["id"] in identifiers:
            raise InvalidRecord("duplicate stage identifier")
        identifiers.add(stage["id"])
        if schema == 2:
            bindings = stage.get("questions")
            if not isinstance(bindings, dict) or any(not key.strip() for key in bindings):
                raise InvalidRecord("declare exact scientific question bindings per stage")
            recovery.verify_refs(root, bindings, set(bindings))
            for key, reference in bindings.items():
                if key in questions and questions[key] != reference:
                    raise InvalidRecord("one question cannot change its frozen specification across stages")
                identity = reference["sha256"]
                if identity in question_hashes and question_hashes[identity] != key:
                    raise InvalidRecord("the same frozen question cannot have two identities")
                questions[key] = reference
                question_hashes[identity] = key
    text_fields(campaign, ("terminal_conditions", "reassessment_triggers"))
    return packet


def accounting(root, packet_name, ledger_name, historical=False):
    packet = packet_check(root, packet_name, historical)
    ledger = (metadata.load(root, ledger_name, schemas=(2,), max_bytes=None)
              if packet["schema"] == 2 else metadata.load(root, ledger_name))
    if ledger.get("task_id") != packet["task_id"] or ledger.get("packet_sha256") != digest(metadata.safe_file(root, packet_name).read_bytes()):
        raise InvalidRecord("accounting ledger must bind the exact packet and task")
    schema = ledger.get("schema", 1 if packet["schema"] == 1 else None)
    if type(schema) is not int or schema != packet["schema"]:
        raise InvalidRecord("ledger schema differs from its frozen packet; no policy migration")
    if packet["schema"] == 2:
        return recovery.accounting(root, packet, ledger, resource_plan(packet), text_fields) | {
            "notice": NOTICE,
            "limitations": "Reported records only. Commit the ledger prefix at each session transfer. "
                           "Capture actual runtime receipts separately; structurally valid records "
                           "cannot establish controls, evidence completeness, truth or authority.",
        }
    entries = ledger.get("events")
    if not isinstance(entries, list):
        raise InvalidRecord("ledger events must be an array")
    active = resource_plan(packet)
    stage_ids = {s["id"] for s in packet["campaign"]["stages"]}
    totals = {name: 0 for name in active}
    used = {r: {name: 0 for name in active} for r in packet["budget_allocations"]}
    ids = set()
    releases = set()
    attempts = {}
    reruns = 0
    unknown = set()
    previous_elapsed = 0
    for index, event in enumerate(entries, 1):
        if not isinstance(event, dict) or set(event) != {"sequence", "id", "stage", "allocation", "attempt_id", "attempt_started_ms", "event", "charges", "elapsed_ms", "source"}:
            raise InvalidRecord("invalid event shape; resets are not supported")
        if integer(event["sequence"], "event sequence", 1) != index:
            raise InvalidRecord("event sequence must be contiguous across all stages; no reset")
        text_fields(event, ("id", "stage", "allocation", "attempt_id", "event", "source"))
        if event["id"] in ids or event["stage"] not in stage_ids:
            raise InvalidRecord("duplicate event or unregistered stage")
        ids.add(event["id"])
        allocation = event["allocation"]
        if allocation not in used:
            raise InvalidRecord("unregistered allocation")
        if event["event"] not in {"charge", "initial_science_release", "invalidation_rerun_release", "uncertain_invalidation_rerun_release"}:
            raise InvalidRecord("unsupported event; no reset or INCOMPLETE-as-defect event")
        if event["event"] != "charge":
            if event["attempt_id"] in releases:
                raise InvalidRecord("attempt released twice")
            releases.add(event["attempt_id"])
            is_rerun = "invalidation_rerun" in event["event"]
            if allocation != ("invalidation_rerun" if is_rerun else "science"):
                raise InvalidRecord("science release charged to wrong allocation")
            reruns += is_rerun
        if reruns > packet["invalidation_science_rerun_ceiling"]:
            raise InvalidRecord("shared invalidation scientific rerun ceiling exceeded")
        elapsed = integer(event["elapsed_ms"], "elapsed_ms")
        if elapsed < previous_elapsed:
            raise InvalidRecord("campaign wall clock reset")
        previous_elapsed = elapsed
        started = integer(event["attempt_started_ms"], "attempt_started_ms")
        if started > elapsed:
            raise InvalidRecord("attempt starts after its observation")
        attempt = attempts.setdefault(event["attempt_id"], {"start": started,
                                      "allocation": allocation, "stage": event["stage"],
                                      "totals": {n: 0 for n in active}})
        if started != attempt["start"]:
            raise InvalidRecord("attempt wall clock reset")
        if allocation != attempt["allocation"] or event["stage"] != attempt["stage"]:
            raise InvalidRecord("attempt identity cannot change allocation or stage; use a fresh identity")
        charges = event["charges"]
        if not isinstance(charges, dict) or set(charges) != set(active) - {"wall_ms"}:
            raise InvalidRecord("charges must cover every applicable metric except elapsed wall_ms; use null for unknown")
        for name, definition in active.items():
            amount = elapsed if name == "wall_ms" else charges[name]
            if amount is None:
                unknown.add(name)
                continue
            integer(amount, f"event {index}.{name}")
            aggregate = definition["aggregation"]
            if aggregate == "sum":
                totals[name] += amount
                used[allocation][name] += amount
                attempt["totals"][name] += amount
            else:
                totals[name] = max(totals[name], amount)
                used[allocation][name] = max(used[allocation][name], amount)
                attempt["totals"][name] = elapsed - started if name == "wall_ms" else max(attempt["totals"][name], amount)
            if attempt["totals"][name] > definition["per_attempt"]:
                raise InvalidRecord(f"per-attempt cap exceeded: {name}")
            if totals[name] > definition["aggregate"]:
                raise InvalidRecord(f"shared aggregate exceeded: {name}")
            # Allocation wall values are deadlines on the ONE campaign clock,
            # not durations or replenishable per-stage windows.
            if used[allocation][name] > packet["budget_allocations"][allocation][name]:
                raise InvalidRecord(f"allocation exceeded: {allocation}.{name}")
    return {"notice": NOTICE, "task_id": packet["task_id"], "event_count": len(entries),
            "recorded_invalidation_reruns": reruns, "unknown_metrics": sorted(unknown),
            "known_lower_bounds": totals,
            "remaining_consumable": {n: None if n in unknown else v["aggregate"] - totals[n]
                                     for n, v in active.items() if v["aggregation"] != "max"},
            "headroom_for_recorded_peaks": {n: None if n in unknown else v["aggregate"] - totals[n]
                                            for n, v in active.items() if v["aggregation"] == "max"},
            "status": "INCOMPLETE_ACCOUNTING" if unknown else "RECORDED_ARITHMETIC_CONSISTENT",
            "limitations": "Reported events only. Does not establish complete custody, disjoint CPU samples, enforcement, independence or authorization. Allocation wall caps are deadlines on one campaign clock. Peak samples must cover simultaneous combined workers/memory/device use; separate overlapping samples do not establish campaign peaks. Peaks are not replenishable allowances."}


def manifest(root, paths):
    if len(paths) != len(set(paths)) or not paths:
        raise InvalidRecord("manifest needs nonempty unique explicit paths")
    entries = []
    for name in sorted(paths):
        path = metadata.safe_file(root, name)
        with path.open("rb") as stream:
            sha = hashlib.file_digest(stream, "sha256").hexdigest()
        entries.append({"path": name, "bytes": path.stat().st_size, "sha256": sha})
    return {"schema": 1, "notice": NOTICE, "entries": entries}


GROWTH_DOCUMENTS = {
    "STATE.md": 8_192,
    "research/MASTER_THEOREM_ROADMAP.md": 49_152,
    "docs/RESEARCH_SELECTION.md": 16_384,
    "AGENTS.md": 6_144,
    "docs/LCL_DIRECTOR_POLICY_BASELINE.md": None,
    "docs/RESEARCH_EXECUTION.md": None,
    "docs/CONTEXT_PROTOCOL.md": None,
    "handoffs/RESEARCH_PACKET_TEMPLATE.md": None,
    "docs/OPERATIONS.md": None,
    "docs/QUALIFICATION_REGISTER.md": None,
}


def document_growth(root, baseline, ref="HEAD", *, worktree=False):
    """Measure exact source bytes. Advisory targets have no effect on execution."""
    before = checkpoint(root, baseline)
    after = "working tree" if worktree else checkpoint(root, ref)
    rows = {}
    for path, advisory in GROWTH_DOCUMENTS.items():
        previous = blob(root, before, path)
        data = metadata.safe_file(root, path).read_bytes() if worktree else blob(root, after, path)
        rows[path] = {
            "before_bytes": len(previous),
            "before_characters": len(previous.decode("utf-8")),
            "before_sha256": digest(previous),
            "after_bytes": len(data),
            "after_characters": len(data.decode("utf-8")),
            "after_sha256": digest(data),
            "byte_change": len(data) - len(previous),
            "advisory_bytes": advisory,
            "above_advisory": None if advisory is None else len(data) > advisory,
        }
    return {"notice": NOTICE, "baseline": before, "measured": after, "documents": rows}


def checkpoint_receipt(root, ref, compare):
    resolved = checkpoint(root, ref)
    parent = checkpoint(root, compare)
    state = blob(root, resolved, "STATE.md").decode("utf-8")
    annotation = "refs/tags/lcl-v0.1.0-baseline"
    changes = git(root, "diff", "--no-renames", "--name-status", "-z", parent, resolved)
    fields = changes.decode("utf-8").split("\0")[:-1]
    return {
        "notice": NOTICE,
        "checkpoint": resolved,
        "comparison": parent,
        "checkpoint_parents": git(root, "show", "-s", "--format=%P", resolved).decode().split(),
        "changes_from_comparison": [dict(status=status, path=path)
                                    for status, path in zip(fields[::2], fields[1::2], strict=True)],
        "protected_ref": annotation,
        "local_tag_object": git(root, "rev-parse", "--verify", annotation).decode().strip(),
        "local_tag_peel": checkpoint(root, annotation),
        "working_tree_status": git(root, "status", "--short").decode("utf-8"),
        "state_next_action_verbatim": section(state, "One next action"),
    }


def overhead_comparison(root, samples, basis):
    """Summarize already recorded work at the ordinary reassessment."""
    if not 1 <= len(samples) <= 3 or not basis.strip():
        raise InvalidRecord("supply one to three existing packet/account pairs and a comparison basis")
    records = []
    identities = set()
    for packet_name, ledger_name in samples:
        # The existing validator owns interpretation and failure conditions.
        summary = accounting(root, packet_name, ledger_name, historical=True)
        packet = metadata.load(root, packet_name, schemas=(1, 2))
        key = (summary["task_id"], packet["source_checkpoint"])
        if key in identities:
            raise InvalidRecord("an investigation was counted twice")
        identities.add(key)
        phases = {}
        if packet["schema"] == 2:
            ledger = metadata.load(root, ledger_name, schemas=(2,), max_bytes=None)
            for operation in sorted(recovery.SUPPORT_OPERATIONS):
                rows = [event for event in ledger["events"] if event["kind"] == "support"
                        and event["operation"] == operation]
                if rows:
                    phases[operation] = {
                        "recorded_jobs": len(rows),
                        "union_wall_ms": recovery.wall_union((row["start_ms"], row["end_ms"]) for row in rows),
                    }
        governing = source_bindings(root, packet["source_checkpoint"], packet["schema"])
        records.append({
            "task_id": key[0], "source_checkpoint": key[1],
            "packet": manifest(root, [packet_name])["entries"][0],
            "account": manifest(root, [ledger_name])["entries"][0],
            "governing_text_bytes": sum(governing[path]["bytes"] for path in GROWTH_DOCUMENTS if path in governing),
            "support_actuals": summary.get("support_actuals"),
            "recorded_support_phases": phases,
            "recorded_repairs": summary.get("recorded_repairs"),
            "owner_interventions": None, "version_drift_or_duplicate_incidents": None,
        })
    return {"notice": NOTICE, "comparison_basis_reported_by_caller": basis, "samples": records,
            "limitations": "Unrecorded observations are unknown. Scope and comparability require review; these totals do not establish a performance improvement."}


def prior_archives(entries):
    paths = {}
    for entry in entries:
        ident, sep, path = entry.partition("=")
        if not sep or not ident or not path or ident in paths:
            raise InvalidRecord("use a unique --prior ID=archive-path for each accessible archive")
        paths[ident] = Path(path)
    return paths


def capture_identity(root, spec_name):
    spec = metadata.load(root, spec_name, max_bytes=None)
    if set(spec) != {"schema", "files", "import_roots", "environment"}:
        raise InvalidRecord("identity capture needs explicit files, import roots and environment")

    def resolve_paths(paths):
        if not isinstance(paths, dict):
            raise InvalidRecord("identity paths must be a mapping of stable names to paths")
        return {name: root / Path(path) for name, path in paths.items()}

    captured = applicability.capture_execution_identity(
        files=resolve_paths(spec["files"]), import_roots=resolve_paths(spec["import_roots"]),
        environment=spec["environment"])
    return {"schema": 1, "capture": captured}


def emit(value, out=None):
    data = (value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if out:
        with Path(out).open("xb") as stream:
            stream.write(data)
    elif hasattr(sys.stdout, "buffer"):
        sys.stdout.buffer.write(data)
    else:
        sys.stdout.write(data.decode("utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--out", help="New output file only; an existing path is never overwritten")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="Committed version headings, exact STATE action and working-tree differences")
    ctx = commands.add_parser("context", help="Complete source text at one committed checkpoint")
    ctx.add_argument("--ref", default="HEAD")
    new = commands.add_parser("packet-new", help="DRAFT skeleton; fill every task-specific field")
    new.add_argument("--ref", default="HEAD")
    new.add_argument("--task-id", required=True)
    new.add_argument("--hybrid", action="store_true")
    check = commands.add_parser("packet-check", help="Structural/identity lint; never authority")
    check.add_argument("--record", required=True)
    check.add_argument("--historical", action="store_true", help="Check frozen contract only; do not assert current applicability")
    account = commands.add_parser("accounting", help="Validate shared accounting; no automatic continuation")
    account.add_argument("--packet", required=True)
    account.add_argument("--ledger", required=True)
    account.add_argument("--historical", action="store_true")
    manifest_cmd = commands.add_parser("manifest", help="Hash explicitly requested repository files")
    manifest_cmd.add_argument("paths", nargs="+")
    handoff = commands.add_parser("handoff", help="Render an explicit existing closeout record without changing dispositions")
    handoff.add_argument("--record", required=True)
    qualification = commands.add_parser("qualification", help="Existing qualification metadata renderer; never qualification itself")
    qualification.add_argument("--record", required=True)
    growth = commands.add_parser("document-growth", help="Exact bytes and character counts with advisory maintenance targets")
    growth.add_argument("--baseline", required=True)
    growth.add_argument("--ref", default="HEAD")
    growth.add_argument("--worktree", action="store_true")
    receipt = commands.add_parser("checkpoint-receipt", help="Render current local Git and committed STATE facts")
    receipt.add_argument("--compare", required=True)
    receipt.add_argument("--ref", default="HEAD")
    compare = commands.add_parser("overhead-compare", help="Summarize up to three already recorded investigations")
    compare.add_argument("--basis", required=True)
    compare.add_argument("--sample", nargs=2, action="append", metavar=("PACKET", "ACCOUNT"), required=True)
    reuse = commands.add_parser("qualification-applicability", help="Compare exact prior and current exercised scope identities")
    reuse.add_argument("--prior-record", required=True)
    reuse.add_argument("--current-record", required=True)
    reuse.add_argument("--scope", action="append", required=True)
    identity = commands.add_parser("execution-identity", help="Measure an explicit runtime and dependency manifest without launching workers")
    identity.add_argument("--spec", required=True)
    build_package = commands.add_parser("director-package", help="Create an exact private local Director transfer from a reviewed plan")
    build_package.add_argument("--plan", required=True)
    build_package.add_argument("--archive", required=True)
    build_package.add_argument("--prior", action="append", default=[], metavar="ID=PATH")
    verify_package = commands.add_parser("verify-director-package", help="Read back a private Director transfer without extracting")
    verify_package.add_argument("--archive", required=True)
    verify_package.add_argument("--prior", action="append", default=[], metavar="ID=PATH")
    verify_package.add_argument("--expected", help="Previously recorded archive length and SHA-256 receipt")
    args = parser.parse_args(argv)
    try:
        root = Path(args.root).resolve(strict=True)
        if args.command == "status":
            result = status(root)
        elif args.command == "context":
            result = context(root, args.ref)
        elif args.command == "packet-new":
            result = packet_new(root, args.ref, args.task_id, args.hybrid)
        elif args.command == "packet-check":
            packet_check(root, args.record, args.historical)
            result = {"notice": NOTICE, "result": "STRUCTURE_AND_IDENTITIES_CONSISTENT",
                      "historical_only": args.historical, "authorization": "NOT DETERMINED"}
        elif args.command == "accounting":
            result = accounting(root, args.packet, args.ledger, args.historical)
        elif args.command == "manifest":
            result = manifest(root, args.paths)
        elif args.command == "handoff":
            result = metadata.render("closeout", root, args.record)
        elif args.command == "qualification":
            result = metadata.render("qualification", root, args.record)
        elif args.command == "document-growth":
            result = document_growth(root, args.baseline, args.ref, worktree=args.worktree)
        elif args.command == "checkpoint-receipt":
            result = checkpoint_receipt(root, args.ref, args.compare)
        elif args.command == "overhead-compare":
            result = overhead_comparison(root, args.sample, args.basis)
        elif args.command == "qualification-applicability":
            current_record = metadata.load(root, args.current_record, max_bytes=None)
            if set(current_record) != {"schema", "capture"}:
                raise InvalidRecord("current identity must be an execution-identity record")
            result = applicability.compare_applicability(
                metadata.load(root, args.prior_record, max_bytes=None), current_record["capture"], args.scope)
        elif args.command == "execution-identity":
            result = capture_identity(root, args.spec)
        elif args.command == "director-package":
            result = transfer.build(root, transfer.read_plan(metadata.safe_file(root, args.plan)),
                                    args.archive, accessible=prior_archives(args.prior))
        else:
            expected = transfer.read_plan(args.expected) if args.expected else None
            result = transfer.verify(args.archive, accessible=prior_archives(args.prior), expected=expected)
        emit(result, args.out)
        return 0
    except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as error:
        print(f"BLOCKED: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
