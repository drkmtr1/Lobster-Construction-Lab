"""D393 independent fixed arithmetic and executed controller qualification."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import json

import affine393
from affine393 import (axes, grow, make_space, p2, p2_allowed, parity, pin, readiness_rows,
                       record_literal_state, solve, switched, two_name_fixed_control, validate_frame)
from controls392 import path, path_roster
from cyclic392 import graph_of, validate_roster
from lcl.verify import verify_certificate, verify_graph
from support366 import LimitReached


def check(condition, name, done):
    if not condition:
        raise ValueError(name)
    done.append(name)


class FixtureMeter:
    def __init__(self, deny=None):
        self.frontier = SimpleNamespace(pending={})
        self.deny = deny
        self.events = []

    def event(self, name, units, detail=()):
        self.events.append((name, units, detail))
        if name == self.deny:
            raise LimitReached(name)

    def state(self, kind, key):
        self.event(kind, 24, key)


def fixture_roster():
    rec = path_roster()
    rec["frames"] = [{"kind": "host_switch_R", "representative": "a", "eligible_hosts": ["b", "e"],
                      "labels": dict(zip("bcde", (0, 3, 1, 2))), "baseline": {},
                      "unknown_baseline_hosts": ["b", "e"], "source_provenance": "FIXED_UNRELATED"}]
    return rec


def literal_graph_oracle(graph, labels):
    b = len(graph["edges"])
    owner = {x: v for v, x in labels.items()}
    for axis in axes(b):
        pairs = [(owner[x], owner[axis - x]) for x in sorted(owner)
                 if x < axis - x and axis - x in owner]
        space = make_space(graph, labels, axis)
        for mask in range(1 << len(pairs)):
            direct = labels.copy()
            for i, (u, v) in enumerate(pairs):
                if mask & (1 << i):
                    direct[u], direct[v] = direct[v], direct[u]
            if direct != switched(labels, space, mask):
                return False
            exact = verify_certificate(graph, direct)["valid"]
            inferred = all(parity(row & mask) == rhs for row, rhs in space["source"])
            if exact != inferred:
                return False
            if not exact:
                continue
            for cut in range(b + 2):
                for low in range(b + 1):
                    flags = [((direct[u] < cut) != (direct[v] < cut)) ==
                             (abs(direct[u] - direct[v]) > low) for u, v in graph["edges"]]
                    rows = readiness_rows(labels, space, cut, lambda d: int(d > low))
                    if all(flags) != all(parity(row & mask) == rhs for row, rhs in rows):
                        return False
                for odd in range((b + 1) // 2 + 1):
                    for even in range(b // 2 + 1):
                        def crossing(d):
                            return int(d > (2 * odd - 1 if d % 2 else 2 * even))
                        direct_weights = sorted(abs(direct[u] - direct[v]) +
                                                2 * ((direct[u] < cut) != (direct[v] < cut))
                                                for u, v in graph["edges"])
                        target = sorted(set(range(1, b + 3)) - {2 * odd + 1, 2 * even + 2})
                        rows = readiness_rows(labels, space, cut, crossing)
                        if (direct_weights == target) != all(parity(row & mask) == rhs for row, rhs in rows):
                            return False
    return True


def fixed_math(done):
    p = path(list("abcdefg"))
    h = dict(zip("abcdefg", (1, 5, 0, 6, 3, 2, 4)))
    space = make_space(p, h, 6)
    pairs = space["pairs"]
    b0, b1 = [1 << next(i for i, (u, v) in enumerate(pairs)
                        if {h[u], h[v]} == labels) for labels in ({0, 6}, {1, 5})]
    check(space["dimension"] == 2
          and not verify_certificate(p, switched(h, space, b0))["valid"]
          and not verify_certificate(p, switched(h, space, b1))["valid"]
          and verify_certificate(p, switched(h, space, b0 ^ b1))["valid"],
          "coordinated legal and two isolated illegal D340 switches", done)
    new = switched(h, space, b0 ^ b1)
    lift = {v: x + int(x >= 2) for v, x in new.items()} | {"z": 2}
    original = path(list("abcdefgz"))
    check(tuple(lift[v] for v in "abcdefgz") == (6, 1, 7, 0, 4, 3, 5, 2)
          and verify_certificate(original, lift)["valid"], "exact strict P8 named rescue", done)
    rows = space["source"] + readiness_rows(h, space, 2, lambda d: int(d > 2))
    ready, conflict = solve(rows)
    allowed, why, _ = pin(h, space, "g", lambda x: x in {2 + 2, 2 - 2 - 1}, ready, len(rows))
    check(not conflict and len(ready) == 2 and len(allowed) == 3 and why is None,
          "underdetermined readiness and actual endpoint bit", done)
    bits, conflict = solve([(1, 0), (2, 0), (3, 1)])
    check(len(bits) == 2 and conflict == 7, "explicit inconsistent XOR provenance", done)
    _, conflict = solve(space["source"] + readiness_rows(h, space, 0, lambda d: int(d > 0)))
    check(bool(conflict), "inconsistent actual endpoint cut", done)
    fixed = [(path(list("abcd")), dict(zip("abcd", (0, 3, 1, 2)))),
             (graph_of(["r","a","b","c","d"], [["r",v] for v in "abcd"]),
              {"r": 0, "a": 1, "b": 2, "c": 3, "d": 4}),
             (graph_of(["r"], []), {"r": 0})]
    check(all(literal_graph_oracle(g, lab) for g, lab in fixed),
          "independent literal fixed small-mask source/orbit/cut/residue oracle, including singleton and identity", done)
    odd_axis = make_space(p, h, 5)
    check(not any(len(cycle) % 2 for cycle in odd_axis["cycles"])
          and make_space(p, h, 6)["bits"]["e"] == 0
          and make_space(p, h, 0)["pairs"] == [],
          "odd axis, actual midpoint and fixed owner's identity", done)
    edge = path(["a", "b"])
    labels = {"a": 0, "b": 1}
    twins = two_name_fixed_control(edge, labels, 0, 1, 0, 0, [("a", 1, 1), ("a", 2, 2)])
    twin_target = graph_of(["a", "b", "u", "v"], [["a", "b"], ["a", "u"], ["a", "v"]])
    check(twins == labels and verify_certificate(twin_target, {"a":0, "b":3, "u":1, "v":2})["valid"],
          "two-name odd/even exact same-host siblings", done)
    check(two_name_fixed_control(edge, labels, 0, 1, 0, 0, [("a", 1, 2), ("a", 2, 1)]) is None,
          "same-host adverse receipt assignment", done)
    arm = two_name_fixed_control(edge, labels, 0, 1, 0, 0, [("a", 2, 2)])
    blocked = two_name_fixed_control(edge, labels, 0, 0, 1, 0, [("a", 0, 2)])
    arm_target = path(["b", "a", "u", "v"])
    check(arm == labels and abs(2 - 1) == 1 and blocked is None
          and verify_certificate(arm_target, {"a":0, "b":3, "u":2, "v":1})["valid"],
          "terminal arm exact inner receipt, positive odd prefix excludes", done)
    negative = {"status": "COMPLETE", "tally": {"positive": 0}}
    positive = {"status": "COMPLETE", "tally": {"positive": 1}}
    partial = {"status": "INCOMPLETE", "tally": {"positive": 0}}
    check(p2_allowed("class_no_C", negative) and not p2_allowed("class_no_C", positive)
          and not p2_allowed("class_no_C", partial)
          and not p2_allowed("host_switch_R", negative), "exact conditional P2 receipt gate", done)
    rec = fixture_roster()
    logs = validate_roster(rec)
    frame = rec["frames"][0]
    graph, cls, maps = validate_frame(rec, frame, logs)
    emitted = []
    result = p2(rec, logs, graph, cls, maps, frame["labels"], FixtureMeter(), emitted.append)
    check(result["status"] == "POSITIVE_STOP" and result["distinct_states"] == 1
          and emitted[0]["status"] == "NEW" and emitted[-1]["event"] == "second_menu"
          and verify_certificate(rec["target"], result["witness"]["target"])["valid"],
          "fixed authorized-path P2 mechanism and early state prefix", done)
    # Literal equality groups many legal axis/mask identities into one graceful word.
    origin_states = set()
    duplicates = 0
    for axis in axes(3):
        temp = make_space(graph, frame["labels"], axis)
        for mask in range(1 << len(temp["pairs"])):
            if not all(parity(row & mask) == rhs for row, rhs in temp["source"]):
                continue
            named = switched(frame["labels"], temp, mask)
            duplicates += not record_literal_state(named, graph["vertices"], origin_states)
    prior = dict(reversed(tuple(frame["labels"].items())))
    check(not record_literal_state(prior, graph["vertices"], origin_states),
          "actual P2 literal dedup ignores irrelevant dictionary insertion order", done)
    check(duplicates > 0 and len(origin_states) > 1, "literal first-stage equality, not digest equality", done)
    wrong = deepcopy(rec)
    m = wrong["classes"][0]["mappings"][0]["map"]
    m["b"], m["c"] = m["c"], m["b"]
    for operation in (lambda: validate_roster(wrong),
                      lambda: validate_frame(rec, frame | {"eligible_hosts": ["x"]}, logs),
                      lambda: validate_frame(rec, frame | {"labels": dict.fromkeys(frame["labels"], 0)}, logs)):
        try:
            operation()
        except (KeyError, ValueError):
            pass
        else:
            raise ValueError("malformed physical input admitted")
    check(True, "wrong named original, root and malformed actual source rejected", done)
    check(not verify_certificate(original, lift, verify_graph(p)["graph_digest"])["valid"],
          "unchanged checker rejects wrong retained original digest", done)


def run(root, native, run_case, seal, gate, preflight, clock, planned, pulse_book, caps):
    done = []
    (root / "runs").mkdir(exist_ok=True)
    fixed_math(done)
    rec = fixture_roster()
    with TemporaryDirectory(dir=root / "runs") as tmp:
        d = Path(tmp)
        complete = run_case("fixed", rec, d / "full", native)
        seal(d / "full", "fixed")
        events = [json.loads(x) for x in (d / "full" / "EVENTS.jsonl").read_bytes().splitlines()]
        p2_gates = [r for r in events if r["event"] == "P2_gate"]
        check(complete["lanes"]["C"]["status"] == "COMPLETE" and len(p2_gates) == 1
              and not p2_gates[0]["released"] and p2_gates[0]["P1"]["tally"]["positive"] > 0,
              "actual sealed fixture completes P1 and denies P2 on positive", done)
        limited = deepcopy(caps)
        limited["C"]["states"] = 3
        partial = run_case("fixed-cap", rec, d / "cap", native, limited)
        seal(d / "cap", "fixed-cap")
        row = partial["lanes"]["C"]
        kept = [json.loads(x) for x in (d / "cap" / "EVENTS.jsonl").read_bytes().splitlines()]
        check(row["status"] == "INCOMPLETE" and row["measurement"]["pending"]["phase"] == "P1"
              and row["measurement"]["states"] == 3 and not any(r["event"] == "P2_gate" for r in kept),
              "precharged actual affine state cap preserves partial equation scope and denies P2", done)
        adverse = deepcopy(rec)
        fixed = deepcopy(adverse["frames"][0])
        adverse["frames"].insert(0, fixed)
        fixed["kind"] = "class_no_C"
        fixed["baseline"] = {h: dict.fromkeys(("E0", "L", "E1", "R", "C"), False)
                             for h in fixed["eligible_hosts"]}
        fixed["unknown_baseline_hosts"] = []
        fixed["source_provenance"] = "FIXED_INJECTED_P1_TERMINAL_TEST"
        actual = affine393.comparison

        def fixture_comparison(rec, logs, graph, cls, maps, labels, original, meter, emit, stage, first=None):
            if stage == "P1" and meter.frontier.pending["kind"] == "class_no_C":
                return {"status": "COMPLETE", "tally": {"positive": 0}, "test_injection": True}
            return actual(rec, logs, graph, cls, maps, labels, original, meter, emit, stage, first)

        # This test double is confined to qualification. Neither the worker nor
        # its science argument path exposes an injected comparison.
        affine393.comparison = fixture_comparison
        try:
            two = run_case("fixed-p2-gate", adverse, d / "p2-gate", native)
            seal(d / "p2-gate", "fixed-p2-gate")
            gated = [json.loads(x) for x in (d / "p2-gate" / "EVENTS.jsonl").read_bytes().splitlines()]
            check(two["lanes"]["C"]["status"] == "COMPLETE"
                  and any(r["event"] == "P2_gate" and r["released"] and r["P1"]["test_injection"] for r in gated)
                  and any(r["event"] == "positive" and r["stage"] == "P2" for r in gated),
                  "fixed injected P1 nonfinding exercises actual gate, P2 positive and sealed custody", done)
            two_partial = run_case("fixed-p2-cap", adverse, d / "p2-cap", native, limited)
            seal(d / "p2-cap", "fixed-p2-cap")
            lane = two_partial["lanes"]["C"]
            pending = lane["measurement"]["pending"]
            prefix = [json.loads(x) for x in (d / "p2-cap" / "EVENTS.jsonl").read_bytes().splitlines()]
            check(lane["status"] == "INCOMPLETE" and pending["first_axis"] == 0
                  and pending["first_mask"] == 0 and pending["second_axis"] == 0
                  and pending["phase"] == "P2" and pending["cut"] == 0 and pending["low"] == 0
                  and any(r["event"] == "first_mask" and r["status"] == "NEW" for r in prefix)
                  and not any(r["event"] == "second_menu" for r in prefix),
                  "fixed P2 cap separates first source state, second-axis equation and unfinished scope", done)
        finally:
            affine393.comparison = actual
    try:
        gate("stale", "stale")
    except ValueError:
        check(True, "stale release denied before worker", done)
    else:
        raise ValueError("stale release accepted")
    check(planned(caps["job"]["wall"]) == 38_709_248 and planned(caps["job"]["wall"]) < pulse_book,
          "full-ceiling controller watchdog booked native I/O", done)
    preflight({"booked":{"read":0,"write":0}}, 0, {"read":0,"write":0}, {"read":0,"write":0})
    try:
        preflight({"booked":{"read":caps["job"]["read"],"write":0}}, 1,
                  {"read":0,"write":0}, {"read":0,"write":0})
    except ValueError:
        check(True, "combined native pre-digest headroom rejects adverse book", done)
    else:
        raise ValueError("adverse book accepted")
    check(clock((1.,2.),(0.,0.),{"cpu":1,"wall":2})[1]
          and not clock((1.01,2.),(0.,0.),{"cpu":1,"wall":2})[1],
          "inclusive enforced native clock boundary", done)
    return done
