"""Native D363 worker for frozen mathematics fixtures and a named original."""

import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard363 as gate
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity, sharing_control
from kernel363 import grade_frame, traverse

# Includes a separately charged terminal stream scan and independently checked
# witness custody in the attributed controller. Small headroom stays unused.
TERMINAL_EVENTS = 4_000_000_000


class Limit(RuntimeError):
    pass


class Meter:
    def __init__(self, cfg, out):
        self.out = out
        self.limits = cfg["limits"]
        self.counts = {"attempts": 0, "events": 0}
        self.cpu_start, self.start = time.process_time(), time.monotonic()
        self.ticks = 0
        self.poll = 0.0
        self.science = cfg["mode"] == "science"

    def charge(self, attempts, events):
        require(type(attempts) is int and attempts >= 0 and type(events) is int and events >= 0,
                "NONINTEGER_D363_CHARGE")
        reserve = TERMINAL_EVENTS if self.science else 100_000
        if self.counts["attempts"] + attempts > self.limits["attempts"]:
            raise Limit("attempts")
        if self.counts["events"] + events > self.limits["events"] - reserve:
            raise Limit("events")
        self.counts["attempts"] += attempts
        self.counts["events"] += events
        self.ticks += 1
        if self.ticks % 32:
            return
        now = time.monotonic()
        if now < self.poll:
            return
        self.poll = now + .015
        if (self.out / "stop.request").is_file():
            raise Limit("native_stop")
        if self.science and (now - self.start >= self.limits["wall"] - 60
                             or time.process_time() - self.cpu_start >= self.limits["cpu"] - 36):
            raise Limit("local_science_time")

    def tick(self, key, n=1):
        require(key in self.counts, "UNKNOWN_D363_COUNTER")
        self.charge(n if key == "attempts" else 0, n if key == "events" else 0)

    def emit(self, row):
        require(not self.science, "FIXTURE_TRACE_IN_SCIENCE")
        raw = record(row)
        require(len(raw) <= 4096, "D363_FIXTURE_ROW_BYTE_LIMIT")
        self.charge(0, 450 + 30 * len(raw))
        with (self.out / "trace.jsonl").open("ab", buffering=0) as stream:
            require(stream.write(raw) == len(raw), "SHORT_TRACE")

    def literal(self, row, labels):
        checker = verifier()
        pairs = ((row["original"], labels),
                 (row["reversal"], {row["reversal_map"][v]: x for v, x in labels.items()}))
        for graph, assignment in pairs:
            self.charge(0, 1800 + 1700 * (len(graph["vertices"]) + len(graph["edges"])))
            digest = checker.verify_graph(graph)["graph_digest"]
            require(checker.verify_certificate(graph, assignment, digest)["valid"],
                    "ORIGINAL_OR_REVERSAL_REJECTED")


def reject(call, marker):
    try:
        call()
    except ValueError as error:
        require(marker in str(error), "WRONG_ADVERSE_RESPONSE " + repr(error))
    else:
        raise ValueError("ACCEPTED_ADVERSE_FIXTURE " + marker)


def check_physical_frame(spec):
    graph = spec["graph"]["original"]
    core = set(spec["h"])
    vertices = set(graph["vertices"])
    count = len(vertices)
    degrees = {v: sum(v in edge for edge in graph["edges"]) for v in vertices}
    require(core == {v for v, d in degrees.items() if d >= 2}
            and set(spec["quota"]) == core, "D363_FIXTURE_CORE_IDENTITY")
    coords = spec["h"]
    core_diff = {abs(coords[u] - coords[v]) for u, v in graph["edges"] if {u, v} <= core}
    size = max(coords.values()) + 1
    zeros = [u for u, label in coords.items() if label == 0]
    require(len(zeros) == 1 and size + spec["debit"] == count and len(core_diff) == len(core)-1,
            "D363_FIXTURE_DEBIT_IDENTITY")
    zero = zeros[0]
    expected = {u: sum(u in edge and not set(edge) <= core for edge in graph["edges"])
                - (spec["debit"] if u == zero else 0) for u in core}
    require(expected == spec["quota"]
            and tuple(sorted(set(range(size)) - set(coords.values()))) == tuple(spec["rows"])
            and tuple(sorted(set(range(1, size)) - core_diff)) == tuple(spec["differences"]),
            "D363_FIXTURE_INVENTORY_MISMATCH")


def frame_fixture(spec, meter):
    if spec["operation"] == "physical-frame":
        check_physical_frame(spec)
        if "labels" in spec:
            meter.literal(spec["graph"], spec["labels"])
    actual = grade_frame(spec["h"], spec["quota"], tuple(spec["rows"]),
                         tuple(spec["differences"]), meter.charge)
    keys = ("screen",) if "screen" in spec else ("mask", "counts", "budget", "s0", "bound")
    for key in keys:
        observed = actual[key]
        if key == "counts":
            observed = list(observed)
        require(observed == spec[key], "D363_FIXED_FRAME_MISMATCH " + key + " " + repr(observed))
    meter.emit({"kind": "fixed-frame", "observed": {key: actual[key] for key in keys}})


def fixture(ctx, key, spec, out, meter):
    op = spec["operation"]
    gate.admit(ctx, op, spec)
    if op == "literal":
        meter.literal(spec["graph"], spec["labels"])
    elif op in {"arithmetic-frame", "physical-frame"}:
        frame_fixture(spec, meter)
    elif key == "ordinal":
        # The independently decoded order is tested at an actual native fixture
        # boundary. The kernel's own producer must be compared separately.
        from driver363 import unrank_normalized
        require([unrank_normalized(3, 2, i) for i in range(1, 5)]
                == [(0, 1), (0, 2), (1, 0), (2, 0)], "D363_FIXED_NORMALIZED_ORDER")
        reject(lambda: unrank_normalized(3, 2, 5), "D363_ORDINAL_RANGE")
        meter.charge(0, 3000)
    elif key == "scope":
        candidate = gate.registry()[0]
        names = {v: "alias:" + v for v in candidate["original"]["vertices"]}
        alias = {"vertices": list(names.values()),
                 "edges": [[names[u], names[v]] for u, v in candidate["original"]["edges"]]}
        reject(lambda: gate.admit(ctx, op, alias), "FIXTURE_OPERAND_OR_TOPOLOGY")
        reject(lambda: gate.admit(ctx, gate.SCIENCE_OP, spec), "FIXTURE_OPERAND_OR_TOPOLOGY")
        cfg = {"id": "science-case-01", "mode": "science", "operand": "case-01", "release": None,
               "freeze": ctx["configuration"]["freeze"], "limits": gate.science_limits()}
        reject(lambda: gate.admit(ctx | {"configuration": cfg}, gate.SCIENCE_OP, candidate),
               "NO_CURRENT_D363_ADMISSION")
    elif key == "identity":
        reject(lambda: gate.admit(ctx | {"plan_sha256": "0" * 64}, op, spec), "WORKER_PLAN_CUSTODY")
        graph = gate.fixture_specs()["pair"]["graph"]["original"]
        checker = verifier()
        digest = checker.verify_graph(graph)["graph_digest"]
        for bad in ({"a": 0, "b": 0}, {"a": True, "b": 0}):
            require(not checker.verify_certificate(graph, bad, digest)["valid"], "WRONG_LITERAL_ACCEPTED")
        reverse = gate.fixture_specs()["pair"]["graph"]["reversal"]
        reverse_digest = checker.verify_graph(reverse)["graph_digest"]
        require(not checker.verify_certificate(reverse, {"rev:a": 0, "rev:b": 0},
                                               reverse_digest)["valid"], "WRONG_REVERSAL_ACCEPTED")
    elif key == "accounting":
        p = read(gate.HERE / "FIXTURES.json")["accounting"]
        data = (p["seed"].encode() * 65536)[:p["bytes"]]
        dest = out / "fixture-payload.bin"
        with dest.open("xb") as f:
            require(f.write(data) == len(data), "FIXTURE_WRITE")
        require(dest.read_bytes() == data, "FIXTURE_READ")
        return {"status": "PASS", "payload_bytes": len(data)}
    elif key == "ipc":
        return sharing_control(out, meter)
    elif key == "memory":
        try:
            block = bytearray(256 * 1024 * 1024)
        except MemoryError:
            return {"status": "PASS", "inner_process_commit_refused": True}
        del block
        raise ValueError("NATIVE_MEMORY_CONTROL_NOT_OBSERVED")
    elif key in {"node-cap", "interrupt", "wall"}:
        (out / "exercising.json").open("xb").close()
        while True:
            meter.tick("attempts" if key == "node-cap" else "events")
            if key != "node-cap":
                time.sleep(.01)
    else:
        raise ValueError("UNDECLARED_FIXTURE")
    return {"status": "PASS"}


def main():
    require(len(sys.argv) == 4, "WORKER_ARGV")
    plan, digest, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    gate.runtime_gate()
    require(out.parent == plan.parent == gate.SCRATCH and out.resolve() == out and plan.resolve() == plan
            and sha(plan) == digest and {p.name for p in out.iterdir()} == {"worker.log"}, "WORKER_NAMED_PATHS")
    cfg = read(plan)
    mode = gate.validate_config(cfg)
    require(out.name == cfg["id"] == plan.stem, "WORKER_ID")
    identity = {"pid": os.getpid(), "config_sha256": digest, "python": sys.executable}
    signal(out / "ready.json", identity)
    await_identity(out / "go.json", identity, time.monotonic() + 15)
    ctx = {"configuration": cfg, "out": str(out), "plan": str(plan), "plan_sha256": digest}
    trace = out / "trace.jsonl"
    witnesses = out / "witnesses.jsonl"
    meter = Meter(cfg, out)
    if mode == "fixture":
        trace.open("xb").close()
    try:
        if mode == "science":
            row = next(r for r in gate.registry() if r["id"] == cfg["operand"])
            gate.admit(ctx, gate.SCIENCE_OP, row)
            result = traverse(row, out, meter.charge)
            require(result["placements"] == row["placements"] and result["peak_dp_keys"] == 0,
                    "D363_NONEXHAUSTED_OR_WRONG_STATE")
            result |= {"status": "PROVISIONAL"}
        else:
            result = fixture(ctx, cfg["operand"], gate.fixture_specs()[cfg["operand"]], out, meter)
        if (out / "stop.request").is_file():
            result |= {"status": "INCOMPLETE", "reason": "native_stop", "native_stop": True}
    except Limit as error:
        result = {"status": "INCOMPLETE", "reason": str(error)}
        if mode == "science":
            result["peak_dp_keys"] = 0
    gate.runtime_gate()
    if not trace.exists() and result["status"] == "INCOMPLETE":
        trace.open("xb").close()
    traces = [trace] + ([witnesses] if witnesses.is_file() else [])
    require(not witnesses.exists() or mode == "science", "D363_FIXTURE_SCIENCE_WITNESS")
    identities = {path.name: {"sha256": sha(path), "bytes": path.stat().st_size} for path in traces}
    result |= {"id": cfg["id"], "config_sha256": digest, "counts": meter.counts, "outputs": identities}
    reserve = 12 * sum(info["bytes"] for info in identities.values()) + 30 * len(record(result)) + 3000
    require(sum(info["bytes"] for info in identities.values()) + len(record(result)) < cfg["limits"]["raw"],
            "D363_OUTPUT_RESERVE")
    require(meter.counts["events"] + reserve <= cfg["limits"]["events"], "D363_TERMINAL_EVENT_RESERVE")
    meter.counts["events"] += reserve
    save(out / "result.json", result)


if __name__ == "__main__":
    main()
