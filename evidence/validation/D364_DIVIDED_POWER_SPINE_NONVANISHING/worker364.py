"""D364 worker with frozen dispatch and exact per-allocation counters."""

import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard364 as gate
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity, sharing_control
import controls364
import kernel364

SCIENCE_FILES = ("trace.jsonl", "fibers.jsonl", "witnesses.jsonl")


class Limit(RuntimeError):
    pass


class Meter:
    def __init__(self, cfg, out):
        self.limits = cfg["limits"]
        self.out = out
        self.science = cfg["mode"] == "science"
        self.names = SCIENCE_FILES if self.science else ("trace.jsonl",)
        self.counts = {"attempts": 0, "events": 0}
        self.peak = 0
        self.start_cpu = time.process_time()
        self.start_wall = time.monotonic()
        self.poll = self.start_wall
        self.calls = 0
        self.event_reserve = 8_000_000_000 if self.science else 4_000_000

    def sizes(self):
        return {name: (self.out / name).stat().st_size for name in self.names
                if (self.out / name).is_file()}

    def charge(self, attempts, events, live=0):
        require(all(type(x) is int and x >= 0 for x in (attempts, events, live)),
                "INVALID_WORK_COUNTER")
        for key, extra in (("attempts", attempts), ("events", events)):
            headroom = self.event_reserve if key == "events" else 0
            if self.counts[key] + extra > self.limits[key] - headroom:
                raise Limit(key)
        if live > self.limits["states"]:
            raise Limit("states")
        self.counts["attempts"] += attempts
        self.counts["events"] += events
        self.peak = max(self.peak, live)
        self.calls += 1
        if self.calls % 32:
            return
        now = time.monotonic()
        if now < self.poll:
            return
        self.poll = now + .015
        if (self.out / "stop.request").is_file():
            raise Limit("native_stop")
        if self.science and (now - self.start_wall >= self.limits["wall"] - 60
                             or time.process_time() - self.start_cpu >= self.limits["cpu"] - 36):
            raise Limit("local_time")
        if sum(self.sizes().values()) > self.limits["raw"] - gate.MIB:
            raise Limit("raw_prefix")

    def tick(self, key, n=1):
        require(key in self.counts, "UNKNOWN_FIXTURE_COUNTER")
        self.charge(n if key == "attempts" else 0, n if key == "events" else 0)

    def emit(self, obj):
        raw = record(obj)
        self.charge(0, 200 + 20 * len(raw))
        with (self.out / "trace.jsonl").open("ab", buffering=0) as stream:
            require(stream.write(raw) == len(raw), "FIXTURE_TRACE_WRITE")


def rejected(call, expected):
    try:
        call()
    except ValueError as error:
        require(str(error).startswith(expected), "UNEXPECTED_FIXTURE_REJECTION " + str(error))
    else:
        raise ValueError("EXPECTED_FIXTURE_REJECTION " + expected)


def fixture(ctx, key, spec, out, meter):
    operation = spec["operation"]
    gate.admit(ctx, operation, spec)
    if operation == "math":
        result = controls364.run(spec, meter.charge)
        require(type(result) is dict, "FIXTURE_MATH_RESULT_TYPE")
        meter.emit({"operation": "math", "observed": result})
        return result | {"status": "PASS"}
    if key == "ipc":
        return sharing_control(out, meter)
    if key == "accounting":
        size = spec.get("bytes", 262144)
        require(type(size) is int and 65536 <= size <= gate.MIB, "ACCOUNTING_CONTROL_SIZE")
        meter.charge(0, 5 * size)
        data = b"D364 prescribed binary I/O\n" * size
        data = data[:size]
        dest = out / "fixture-payload.bin"
        with dest.open("xb") as stream:
            require(stream.write(data) == len(data), "FIXTURE_WRITE")
        require(dest.read_bytes() == data, "FIXTURE_READ")
        return {"status": "PASS", "payload_bytes": len(data)}
    if key == "scope":
        row = gate.registry()[0]
        rejected(lambda: gate.admit(ctx, "spine-projection", row), "FIXTURE_OPERAND_OR_TOPOLOGY")
        rejected(lambda: gate.admit(ctx, operation, spec | {"unregistered_alias": True}),
                 "FIXTURE_OPERAND_OR_TOPOLOGY")
        unadmitted = {"mode": "science", "id": "science-case-01", "operand": "case-01",
                      "freeze": ctx["configuration"]["freeze"], "release": None,
                      "limits": gate.science_limits()}
        rejected(lambda: gate.admit(ctx | {"configuration": unadmitted}, "spine-projection", row),
                 "NO_CURRENT_D364_ADMISSION")
    elif key == "identity":
        rejected(lambda: gate.admit(ctx | {"plan_sha256": "0"*64}, operation, spec), "WORKER_PLAN_CUSTODY")
        graph = {"vertices": ["a", "b", "c"], "edges": [["a", "b"], ["b", "c"]]}
        check = verifier()
        digest = check.verify_graph(graph)["graph_digest"]
        require(check.verify_certificate(graph, {"a": 1, "b": 0, "c": 2}, digest)["valid"],
                "CONTROL_LITERAL_REJECTED")
        require(not check.verify_certificate(graph, {"a": 1, "b": 0, "c": 1}, digest)["valid"]
                and not check.verify_certificate(graph, {"a": True, "b": 0, "c": 2}, digest)["valid"],
                "INVALID_LITERAL_ACCEPTED")
    elif key == "memory":
        try:
            block = bytearray(256 * gate.MIB)
        except MemoryError:
            return {"status": "PASS", "inner_process_commit_refused": True}
        del block
        raise ValueError("NATIVE_MEMORY_CONTROL_NOT_OBSERVED")
    elif key == "state-cap":
        meter.charge(1, 100, live=2)
        raise ValueError("STATE_CAP_NOT_OBSERVED")
    elif key in {"node-cap", "interrupt", "wall"}:
        (out / "exercising.json").open("xb").close()
        while True:
            meter.charge(int(key == "node-cap"), 20)
            if key != "node-cap":
                time.sleep(.01)
    else:
        raise ValueError("UNKNOWN_WORKER_OPERATION")
    meter.charge(0, 50_000)
    meter.emit({"operation": key, "observed": "PASS"})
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
    meter = Meter(cfg, out)
    if mode == "fixture":
        (out / "trace.jsonl").open("xb").close()
    try:
        if mode == "science":
            case = next(row for row in gate.registry() if row["id"] == cfg["operand"])
            gate.admit(ctx, "spine-projection", case)
            result = {"status": "PROVISIONAL", "summary": kernel364.traverse(case, out, meter.charge)}
        else:
            result = fixture(ctx, cfg["operand"], gate.fixture_specs()[cfg["operand"]], out, meter)
        if (out / "stop.request").is_file():
            result.update(status="INCOMPLETE", native_stop=True)
    except Limit as error:
        result = {"status": "INCOMPLETE", "reason": str(error)}
    gate.runtime_gate()
    sizes = meter.sizes()
    require(sum(sizes.values()) <= cfg["limits"]["raw"] - 128 * 1024, "RAW_OUTPUT_RESERVE")
    result.update(id=cfg["id"], config_sha256=digest, counts=meter.counts,
                  peak_live_states=meter.peak,
                  streams={name: {"bytes": size, "sha256": sha(out / name)}
                           for name, size in sizes.items()})
    overhead = 10000 + 4 * sum(sizes.values()) + 30 * len(record(result))
    require(overhead < meter.event_reserve and meter.counts["events"] + overhead <= cfg["limits"]["events"],
            "OUTPUT_EVENT_RESERVE")
    require(len(record(result)) <= 256 * 1024, "RESULT_BYTE_LIMIT")
    meter.counts["events"] += overhead
    save(out / "result.json", result)


if __name__ == "__main__":
    main()
