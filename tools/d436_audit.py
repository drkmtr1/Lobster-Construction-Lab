"""Independently verify sealed D436 evidence without generating candidates."""

import argparse
from collections import Counter
from hashlib import file_digest, sha256
import json
import math
from pathlib import Path, PurePosixPath
from urllib.parse import quote
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS"
OLD = ROOT / "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT"
MIB = 2**20
COUNTERS = {"primitives": 6_000_000_000, "states": 120_000_000, "frames": 3600}
FRAME = {"primitives": 200_000_000, "states": 5_000_000}
PHYSICAL = {
    "worker": dict(processes=1, memory_bytes=512*MIB, cpu_ms=1_200_000, wall_ms=2_400_000,
                   read_bytes=512*MIB, write_bytes=256*MIB, output_bytes=64*MIB),
    "shared": dict(processes=14, memory_bytes=20*1024*MIB, cpu_ms=18_000_000, wall_ms=5_400_000,
                   read_bytes=8*1024*MIB, write_bytes=4*1024*MIB, output_bytes=1024*MIB),
}


def expect(test, text):
    if not test:
        raise ValueError(text)


def parse(raw):
    def unique(items):
        value = dict(items)
        expect(len(value) == len(items), "Duplicate JSON keys")
        return value

    def bad(value):
        raise ValueError(f"Invalid JSON constant {value}")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=bad)


def canonical(obj, newline=True):
    text = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return (text + ("\n" if newline else "")).encode()


def identity(raw):
    return {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def file_identity(path):
    with path.open("rb") as stream:
        return {"bytes": path.stat().st_size, "sha256": file_digest(stream, "sha256").hexdigest()}


def digest(obj, newline=True):
    return identity(canonical(obj, newline))["sha256"]


def edge(u, v):
    return tuple(sorted((u, v)))


def checked_tree(g):
    expect(set(g) == {"vertices", "edges"}, "Audit expects the frozen exact named tree schema")
    v = g["vertices"]
    expect(v and len(v) == len(set(v)) and all(type(x) is str and x for x in v), "Invalid actual names")
    edges = [edge(u, w) for u, w in g["edges"]]
    expect(len(edges) == len(set(edges)) == len(v)-1, "Invalid literal edge multiplicity")
    links = {x: set() for x in v}
    for u, w in edges:
        expect(u in links and w in links and u != w, "Bad named edge incidence")
        links[u].add(w)
        links[w].add(u)
    reached, queue = {v[0]}, [v[0]]
    while queue:
        new = links[queue.pop()] - reached
        reached.update(new)
        queue.extend(new)
    expect(reached == set(v), "Disconnected frozen graph")
    return set(v), set(edges)


def label_inventory(names, labels):
    expect(set(labels) == names and all(type(x) is int for x in labels.values()) and
           sorted(labels.values()) == list(range(len(names))), "Incorrect full named label inventory")


def checked_weights(edges, labels):
    result = sorted(abs(labels[u]-labels[v]) for u, v in edges)
    expect(result == list(range(1, len(edges)+1)), "Incorrect complete actual edge spectrum")
    return result


def checked_graft(original, f, outer_labels, inner_labels, labels):
    root_names, root_edges = checked_tree(original)
    outer_names, outer_edges = checked_tree(f["outer_graph"])
    inner_names, inner_edges = checked_tree(f["inner_graph"])
    donor, port = f["donor"], f["port"]
    b = edge(donor, port)
    expect(donor in outer_names and port in inner_names and b == edge(*f["bridge"]) and
           not outer_names & inner_names and outer_names | inner_names == root_names and
           outer_edges | inner_edges | {b} == root_edges, "Bridge split is not the frozen named original")
    n, m, p = len(inner_names), len(outer_edges), f["gap"]
    expect(type(p) is int and 0 <= p <= m+1 and
           (n == 1 or max(Counter(v for e in inner_edges for v in e).values()) == n-1),
           "Wrong band or attached star shape")
    label_inventory(outer_names, outer_labels)
    label_inventory(inner_names, inner_labels)
    label_inventory(root_names, labels)
    checked_weights(inner_edges, inner_labels)
    checked_weights(root_edges, labels)
    target = {u: x if x < p else x+n for u, x in outer_labels.items()}
    target.update({u: p+x for u, x in inner_labels.items()})
    expect(target == labels and abs(labels[donor]-labels[port]) == n and
           inner_labels[port] == f["port_rank"], "Wrong actual reconstruction/port payment")
    raw = {e: abs(outer_labels[e[0]]-outer_labels[e[1]]) for e in outer_edges}
    crossing = {e: min(outer_labels[u], outer_labels[v]) < p <= max(outer_labels[u], outer_labels[v])
                for e in outer_edges for u, v in [e]}
    corrected = {e: abs(labels[e[0]]-labels[e[1]])-n for e in outer_edges}
    expect(sorted(corrected.values()) == list(range(1, m+1)) and
           all(corrected[e] == raw[e]-(0 if crossing[e] else n) for e in outer_edges),
           "Corrected spectrum or crossing arithmetic mismatch")
    raw_count = Counter(raw.values())
    noncross = Counter(raw[e] for e in outer_edges if not crossing[e])
    expect(all(raw_count[w]-noncross[w]+noncross[w+n] == 1 for w in range(1, m+1)),
           "Corrected residue histogram recurrence mismatch")
    return raw, crossing, corrected


def checked_stock(f, outer_labels):
    vertices, original_edges = checked_tree(f["outer_graph"])
    aux_names, aux_edges = checked_tree(f["auxiliary_graph"])
    aux = f["aux_labels"]
    label_inventory(aux_names, aux)
    checked_weights(aux_edges, aux)
    spine, banks, vector = f["spine"], f["banks"], f["stock"]
    expect(len(spine) == len(set(spine)) == len(banks) == len(vector) and
           set(f["source_names"]) == set(spine), "Malformed literal stock dimensions")
    fixed = {edge(u, v) for u, v in zip(spine, spine[1:])}
    temporary, tail_edges = fixed.copy(), set()
    source, stock_slots, terminal_names = [], set(), []
    m, width = len(original_edges), 0
    expect(all(type(r) is int and r >= 0 for r in vector), "Noninteger or negative physical stock")
    for i, host in reversed(list(enumerate(spine))):
        bank, q = banks[i], vector[i]
        branch, directs, offered = bank["branches"], bank["directs"], f["source_names"][host]
        names = [*branch, *directs, *offered]
        expect(bank["host"] == host and offered == bank["source_names"] and
               len(offered) == q == bank["source_count"] and len(names) == bank["stock"] and
               len(set(names)) == len(names) and m >= width >= 0,
               "Incorrect auxiliary source count or duplicate stock name")
        domain = {aux[v] for v in names}
        low_rank = aux[host]
        polarity = bank["tau"]
        recomputed = {low_rank+polarity*(width+j) for j in range(1, len(names)+1)}
        expect(outer_labels[host] == low_rank == bank["h"] and width == bank["M"] and
               domain == recomputed == set(bank["ranks"].values()) and
               not domain & stock_slots and all(outer_labels[x] in domain for x in [*branch, *directs]),
               "Fixed actual bank geometry or completed placement changed")
        stock_slots.update(domain)
        width += len(names)+(i != 0)
        source.extend(offered)
        temporary.update(edge(host, x) for x in names)
        fixed.update(edge(host, x) for x in [*branch, *directs])
        for c, ts in branch.items():
            expect(ts, "Missing receiving branch quota")
            terminal_names.extend(ts)
            tail_edges.update(edge(c, t) for t in ts)
    expect(vertices == aux_names and temporary == aux_edges and fixed | tail_edges == original_edges and
           not fixed & tail_edges and len(tail_edges) == len(terminal_names) and
           len(set(source)) == len(source) == len(terminal_names) and set(source) == set(terminal_names) and
           all(outer_labels[t] in stock_slots for t in terminal_names) and width == m,
           "Auxiliary-to-actual lift changes a named receiving incidence or stock partition")
    return fixed


def audit_witness(row, frame, witness):
    outer, inner, labels = (witness[k] for k in ("outer_labels", "inner_labels", "labels"))
    expect(inner == frame["inner_labels"] and witness["geometry"] == frame["id"] and
           witness["stock"] == frame["stock"] and witness["spine"] == frame["spine"] and
           witness["cut"] == frame["gap"] and witness["port_rank"] == frame["port_rank"] and
           witness["bridge"] == [frame["donor"], frame["port"]] and
           witness["bridge_weight"] == len(frame["inner_graph"]["vertices"]) and
           witness["donor_rank"] == outer[frame["donor"]] and witness["donor_rank"] in frame["donor_ranks"],
           "Witness provenance changed a literal operand or attachment rank")
    raw, crossing, corrected = checked_graft(row["original_graph"], frame, outer, inner, labels)
    fixed = checked_stock(frame, outer)
    records = witness["payments"]
    expect(len(records) == len(raw) and {edge(*r["edge"]) for r in records} == set(raw), "Wrong payment owners")
    for r in records:
        e = edge(*r["edge"])
        expect(r["raw"] == raw[e] and r["crossing"] is crossing[e] and r["corrected"] == corrected[e] and
               r["fixed"] is (e in fixed), "Wrong actual payment record")
    strict = not all(crossing.values())
    expect(witness["strict"] is strict, "Wrong clean/strict classification")
    c = witness["original_check"]
    expect(c["valid"] is True and not c["errors"] and c["graph_digest"] == row["original_digest"] and
           c["m"] == len(row["original_graph"]["edges"]) and c["n"] == len(labels) and
           c["edge_differences"] == [abs(labels[u]-labels[v]) for u, v in row["original_graph"]["edges"]],
           "Retained unchanged-checker receipt differs from independent arithmetic")
    a, p, j = witness["donor_rank"], frame["gap"], frame["port_rank"]
    facing = (a == p-1 and j == witness["bridge_weight"]-1) or (a == p and j == 0)
    return dict(role=row["key"], frame=frame["id"], lane=frame["lane"], strict=strict,
                facing=facing, original_order=len(labels), donor=frame["donor"], port=frame["port"],
                cut=p, port_rank=j, source_stock=frame["stock"], identity=digest(witness))


def checked_counters(actual, maxima):
    expect(set(actual) == set(maxima) and all(type(v) is int and 0 <= v <= maxima[k] for k, v in actual.items()),
           "Counter keys or completed reservation exceeded")


def audit_role(raw, row, request, maximum):
    result = parse(raw)
    original, rkey = row["original_graph"], row["key"]
    expect(result["key"] == rkey and result["original_digest"] == row["original_digest"] == digest(original, False) and
           result["frozen_row_sha256"] == request["identity"]["sha256"] and
           set(result["lanes"]) == {"A", "B"}, "Result/role/request identity differs")
    checked_counters(result["spent"], maximum)
    admin = result["administrative_debit"]
    checked_counters(admin, FRAME)
    actual = Counter(dict.fromkeys(maximum, 0))
    actual.update(admin)
    witnesses, lanes = [], {}
    for lane in ("A", "B"):
        outcome = result["lanes"][lane]
        receipts, frames = outcome["frames"], row["lanes"][lane]
        expect(len(receipts) == len(frames), "Disposition record omitted a frozen frame")
        tallies = Counter()
        positive = None
        for r, f in zip(receipts, frames, strict=True):
            expect(r["id"] == f["id"] and f["lane"] == lane and r["id"] == digest({
                k: v for k, v in f.items() if k not in ("id", "prior")}), "Frame identity or order changed")
            status = r["status"]
            tallies[status] += 1
            if f["prior"] is not None:
                expect(status == "CARRIED" and r["prior"] == f["prior"] and "spent" not in r and
                       "witness" not in r, "A prior scope was replayed or changed classification")
                continue
            expect(status in ("UNVISITED", "POSITIVE", "INCOMPLETE", "EXHAUSTED"), "Unknown frame status")
            if status == "UNVISITED":
                expect("spent" not in r and "witness" not in r and
                       ((positive is not None and r["reason"] == "FIRST_POSITIVE") or
                        (result["original_stop"] is not None and r["reason"] == result["original_stop"])),
                       "Frame marked unvisited without a first-positive exit or a preserved stop")
                continue
            expect(positive is None, "Traversal repeated in a lane after a checked first positive")
            spent = r["spent"]
            checked_counters(spent, FRAME)
            expect(all(type(r[k]) in (int, float) and math.isfinite(r[k]) and 0 <= r[k] <= ceiling
                       for k, ceiling in (("cpu_seconds", 120), ("wall_seconds", 240))) and
                   len(canonical(r)) <= 2*MIB, "Recorded per-frame process, wall or evidence limit exceeded")
            actual.update(spent)
            actual["frames"] += 1
            if status == "POSITIVE":
                positive = f["id"]
                witnesses.append(audit_witness(row, f, r["witness"]))
            else:
                expect("witness" not in r, "Unconfirmed frame presents a positive certificate")
        if positive is not None:
            state = "POSITIVE"
        elif tallies["UNVISITED"] or tallies["INCOMPLETE"]:
            state = "INCOMPLETE"
        elif tallies["EXHAUSTED"]:
            state = "EXHAUSTED_CHANGED_SCOPE"
        else:
            state = "NO_ENTERED_CHANGED_PREDICATE"
        expect(outcome["first_positive"] == positive and outcome["status"] == state,
               "Lane completeness or first-positive classification changed")
        lanes[lane] = dict(status=state, counts=dict(tallies), first_positive=positive)
    expect(dict(actual) == result["spent"], "Actual role charges disagree with selected receipt partition")
    return dict(lanes=lanes, witnesses=witnesses, spent=dict(actual))


def role_component(value):
    return "role-" + quote(value, safe="").replace(".", "%2E")


def audit_controls(rows):
    receipt = parse((OLD / "CUSTODY_I.json").read_bytes())["named_witnesses"]
    raw = (ROOT / receipt["path"]).read_bytes()
    expect(identity(raw) == {k: receipt[k] for k in ("bytes", "sha256")}, "D435 witness bank changed")
    controls = parse(raw)["witnesses"]
    checked = []
    for row in rows:
        if row["historical"]["roster"] != "CONTROL":
            continue
        w = controls[row["key"]]
        match = [f for f in row["lanes"]["A"] if f["gap"] == w["cut"] and f["stock"] == w["source_vector"] and
                 f["inner_labels"] == w["inner"]["labels"]]
        expect(len(match) == 1 and match[0]["prior"]["status"] == "POSITIVE", "No exact retained D435 positive geometry")
        f = match[0]
        raw_w, cross, corrected = checked_graft(row["original_graph"], f, w["shell_labels"], w["inner"]["labels"],
                                                w["original_labels"])
        checked_stock(f, w["shell_labels"])
        expect(sorted(raw_w.values()) == w["raw"] and sorted(corrected.values()) == w["compensated"] and
               sum(not z for z in cross.values()) == w["noncrossing"] and w["strict"] is (not all(cross.values())),
               "Retained D435 control arithmetic differs")
        checked.append(dict(role=row["key"], witness=digest(w), strict=w["strict"], historical=True))
    expect(len(checked) == 4, "Four authorized historical controls required")
    return checked


def audited_continuity(custody_raw, preparation_raw, admission_raw, allocation, reproduction):
    custody, prep = parse(custody_raw), parse(preparation_raw)
    if custody["source_continuity"] is True:
        expect(reproduction is None, "A separate continuity disposition was not needed")
        return dict(original_flag=True, retained_scope="UNQUALIFIED_FOR_SCIENTIFIC_PROMOTION")
    expect(allocation == "R1" and reproduction is not None and custody["source_continuity"] is False,
           "Original continuity flag remains failed")
    evidence_raw = reproduction.read_bytes()
    expect(identity(evidence_raw) == {"bytes": 1899,
           "sha256": "6214434f7a48f9122b48d871501d27e6cf0b113643ed4b46129052dea08424b7"},
           "Only the exact independently reproduced R1 import effect may be scoped to retained review")
    r = parse(evidence_raw)
    captured = prep["sources"]
    original_order = captured["environment"]["ordered_runtime_sys_path"]
    after_order = r["reproduced_order"]
    expect(r["allocation"] == allocation and r["candidate_traversal"] is False and
           r["original_source_continuity"] is False and r["custody"] == identity(custody_raw) and
           r["prepared"] == identity(preparation_raw) and r["admission"] == identity(admission_raw) and
           r["archive"] == custody["archive"] and r["admitted_pre_exact"] is True and
           r["runner"] == captured["identity"][str(ROOT / "tools/d436_run.py")] and
           r["source_file_count"] == len(captured["identity"]) and not r["file_changes"] and
           not r["admission_file_changes"] and r["environment_changes"] == ["ordered_runtime_sys_path"] and
           r["original_order"] == original_order and after_order == original_order[:1]+original_order and
           after_order[0] == str(ROOT / "tools") and
           list(dict.fromkeys(original_order)) == list(dict.fromkeys(after_order)) and
           r["effective_search_order_unchanged"] is True,
           "Forensic continuity input is not the exact reproduced parent import effect")
    return dict(original_flag=False, reproduction=identity(evidence_raw),
                retained_scope="Localized duplicate-first-path reconciliation. Exact retained checks only.")


def audit_run(freeze_path, run, allocation, reproduction):
    freeze = freeze_path.read_bytes()
    public = parse((DOC / "FROZEN.json").read_bytes())
    expect(identity(freeze) == {k: public["private"][k] for k in ("bytes", "sha256")}, "Private freeze changed")
    rows = parse(freeze)["rows"]
    expect(len(rows) == 13 and len({r["key"] for r in rows}) == 13 and
           [r["row_identity"] for r in public["rows"]] == [digest(r) for r in rows], "Frozen roster binding changed")
    per_role = {r["key"]: r for r in rows}
    prepared_raw = (run / "PREPARED.json").read_bytes()
    prepared = parse(prepared_raw)
    expect(prepared["frozen"] == identity(freeze) and set(prepared["rows"]) == set(per_role), "Prepared freeze/role changed")
    custody_raw = (run / "CUSTODY.json").read_bytes()
    admission_raw = (run / "RELEASE_GATE.json").read_bytes()
    custody = parse(custody_raw)
    expect(custody["allocation"] == prepared["allocation"] == allocation and custody["prepared"] == identity(prepared_raw) and
           custody["admission"] == identity(admission_raw) and prepared["run"] == str(run.resolve()) and
           custody["controller_reservation_charged"] == {"primitives": 500_000_000, "states": 5_000_000},
           "Prepared evidence or independent controller reservation changed")
    continuity = audited_continuity(custody_raw, prepared_raw, admission_raw, allocation, reproduction)
    inventory = parse((run / f"{allocation}-inventory.json").read_bytes())
    archive_path = run / f"{allocation}-retained.zip"
    expect(file_identity(archive_path) == inventory["archive"] == custody["archive"], "Retained archive identity differs")
    recorded = inventory["members"]
    with ZipFile(archive_path) as archive:
        members = archive.namelist()
        expect(set(members) == set(recorded) and len({m.casefold() for m in members}) == len(members) and
               all(PurePosixPath(m).as_posix() == m and not PurePosixPath(m).is_absolute() and
                   ".." not in PurePosixPath(m).parts and "\\" not in m for m in members), "Bad archive namespace")
        expect(archive.testzip() is None, "Archive CRC verification failed")
        actual = {}
        for m in members:
            with archive.open(m) as stream:
                actual[m] = {"bytes": archive.getinfo(m).file_size, "sha256": file_digest(stream, "sha256").hexdigest()}
        expect(recorded == actual, "Archive member identities differ")

        def load(member):
            return parse(archive.read(member))

        plan, dispatch, native = (load(k) for k in ("ATTEMPT.json", "DISPATCHED.json", "NATIVE_FINAL.json"))
        attempt = actual["ATTEMPT.json"]["sha256"]
        expect(inventory["attempt_identity"] == dispatch["identity"] == native["attempt_identity"] == attempt and
               plan["attempt"] == allocation and plan["binding"] == custody["admission"]["sha256"] and
               Path(plan["path"]) == run.resolve() / f"attempt-{allocation}" and
               native["status"] == custody["status"] and native["active_processes"] == 0 and native["custody_error"] is None,
               "Release, admission, archive or zero-process receipt changed")
        limit = dispatch["window"]
        for k, v in PHYSICAL.items():
            checked_counters(limit[k], v)
        expect(limit == prepared["window"] and 1 <= native["workers"] <= 13 and 0 <= native["peak"] <= native["workers"],
               "Physical envelope or actual concurrency disagrees")
        if native["status"] != "CAP_EXCEEDED":
            checked_counters(native["actual"], limit["shared"])
        foot = actual["NATIVE_FINAL.json"]["bytes"]
        expect(native["terminal_bytes"] == foot and
               native["actual"]["output_bytes"]+foot == sum(v["bytes"] for v in actual.values()) and
               native["final_charged"] == {k: native["actual"][k]+foot for k in ("write_bytes", "output_bytes")},
               "Native terminal finalization charge or sealed physical evidence bytes disagree")
        if native["status"] != "CAP_EXCEEDED":
            expect(all(n <= limit["shared"][k] for k, n in native["final_charged"].items()),
                   "Actual footprint and terminal output cross the configured ceiling")
        outcomes, unentered = native["outcomes"], native["unentered"]
        expect(set(outcomes).isdisjoint(unentered) and len(set(unentered)) == len(unentered) and
               set(outcomes) | set(unentered) == set(per_role), "Native entered and unentered role partition differs")
        jobs = {job["role"]: job for job in plan["jobs"]}
        expect(len(jobs) == len(rows) == len(plan["jobs"]) and set(jobs) == set(per_role), "Native job census changed")
        roll = Counter(frames=0)
        roll.update(custody["controller_reservation_charged"])
        role_status, witnesses = {}, []
        for role, row in per_role.items():
            request = prepared["rows"][role]
            expected = {**COUNTERS, "frames": sum(len(f) for f in row["lanes"].values())}
            expect(jobs[role]["counters"] == expected and request["frames"] == expected["frames"] and
                   jobs[role]["command"][-2:] == [request["path"], request["identity"]["sha256"]] and
                   request["identity"] == identity(canonical(row)), "Released request differs from bound role")
            if role in unentered:
                role_status[role] = dict(native="UNENTERED")
                continue
            item = outcomes[role]
            checked_counters(item["charged"], expected)
            roll.update(item["charged"])
            folder = role_component(role) + "/"
            expect(item["artifacts"] == {k[len(folder):]: v for k, v in actual.items() if k.startswith(folder)},
                   "Retained worker artifact manifest differs")
            disposition = item["status"]
            if disposition in ("UNSEALED", "CAP_EXCEEDED"):
                expect(item["charged"] == expected, "Unsealed role is missing conservative reservation charges")
                role_status[role] = dict(native=disposition, reason=item.get("reason"))
                continue
            expect(disposition in ("SEALED", "INCOMPLETE"), "Pronounced terminal status is not usable")
            receipt = load(folder+"FINAL.json")
            worker = load(folder+"NATIVE.json")
            ingress = load(folder+"INPUT.json")
            expect(item["receipt"] == identity(archive.read(folder+"FINAL.json")) and
                   receipt["status"] == disposition and receipt["role"] == role and receipt["attempt_identity"] == attempt and
                   ingress == dict(attempt_identity=attempt, role=role, allocation=expected) and
                   receipt["charges"] == item["charged"] and
                   receipt["files"] == {"RESULT.json": actual[folder+"RESULT.json"]} and
                   worker["exit_code"] == 0 and not worker["reason"] and worker["drained"] is True,
                   "Worker result, exact original request, or native custody changed")
            checked_counters(worker["actual"], limit["worker"])
            parsed = audit_role(archive.read(folder+"RESULT.json"), row, request, expected)
            expect(parsed["spent"] == item["charged"], "Final recorded charges differ from the raw role receipts")
            expect((disposition == "INCOMPLETE") == any(l["status"] == "INCOMPLETE" for l in parsed["lanes"].values()),
                   "Native and mathematical incomplete indications disagree")
            witnesses.extend(parsed.pop("witnesses"))
            role_status[role] = dict(native=disposition, **parsed)
        checked_counters(dict(roll), dict(primitives=78_500_000_000, states=1_565_000_000, frames=44172))
        return dict(status="PASS", allocation=allocation, scope="Retained-only identity, resource, scope and witness checks. No traversal replay.",
                    candidate_traversal=False, custody=custody["archive"], freeze=identity(freeze), continuity=continuity,
                    archive_members=len(members), native=native["status"], peak=native["peak"],
                    active_processes_at_seal=native["active_processes"], observed=native["actual"],
                    charged=dict(roll), roles=role_status, witnesses=witnesses, historical_controls=audit_controls(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--controls-only", action="store_true")
    parser.add_argument("--run", type=Path)
    parser.add_argument("--allocation", choices=("I", "R1", "R2", "R3"))
    parser.add_argument("--continuity-reproduction", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.controls_only:
        freeze = args.freeze.read_bytes()
        public = parse((DOC / "FROZEN.json").read_bytes())["private"]
        expect(identity(freeze) == {k: public[k] for k in ("bytes", "sha256")}, "Private freeze changed")
        result = dict(status="PASS", scope="Four exact retained D435 controls. No candidate traversal.",
                      candidate_traversal=False, checks=audit_controls(parse(freeze)["rows"]))
    else:
        expect(args.run is not None and args.allocation is not None, "Exact sealed attempt locator and allocation required")
        result = audit_run(args.freeze, args.run, args.allocation, args.continuity_reproduction)
    with args.out.open("xb") as out:
        out.write(canonical(result))
    print(result["status"], result["scope"])


if __name__ == "__main__":
    main()
