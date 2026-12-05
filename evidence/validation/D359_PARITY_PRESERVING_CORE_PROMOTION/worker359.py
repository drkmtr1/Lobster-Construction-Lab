"""D359 exact coefficient search under frozen native admission."""
import os
from pathlib import Path
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard359 as gate
from coef357 import build_terms, parity_coefficient
from pool357 import count_pools
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity, sharing_control
from promotion359 import inventory, values_for, coefficient, reconstruct, promote, check_class


class Limit(RuntimeError):
    pass


class Meter:
    def __init__(self, cfg, out, stream):
        self.out, self.stream, self.limits = out, stream, cfg["limits"]
        self.counts = {"attempts": 0, "events": 0}
        self.start = (time.process_time(), time.monotonic())
        self.ticks = self.written = self.peak = 0
        self.poll = 0.0
        self.science = cfg["mode"] == "science"
        self.reserve = (8 << 20) if self.science else 0
        self.checker = verifier()
        self.cursor = ["s", 0, 1] if self.science else None
        self.first_sources = []
        self.first_classes = []
        self.joint = self.comparator = None

    def tick(self, key, n=1):
        reserve = self.reserve + 1_000_000 if key == "events" else 0
        if self.counts[key] + n > self.limits[key] - reserve:
            raise Limit(key)
        self.counts[key] += n
        self.ticks += 1
        if self.ticks % 32:
            return
        now = time.monotonic()
        if now < self.poll:
            return
        self.poll = now + .015
        if (self.out / "stop.request").is_file():
            raise Limit("native_stop")
        if self.science and (now - self.start[1] >= self.limits["wall"] - 60
                             or time.process_time() - self.start[0] >= self.limits["cpu"] - 36):
            raise Limit("local_science_time")

    def work(self, events):
        self.tick("attempts")
        self.tick("events", events)

    def emit(self, row):
        raw = record(row)
        require(not self.science or len(raw) <= 32, "D359_ROW_LIMIT")
        if self.written + len(raw) > self.limits["raw"] - (1 << 20):
            raise Limit("raw_prefix")
        if self.science:
            self.reserve += 20_000 + 48 * len(raw)
        self.tick("events", 450 + 30 * len(raw))
        require(self.stream.write(raw) == len(raw), "SHORT_TRACE")
        self.written += len(raw)

    def retain(self, status, outcome):
        return {"status": status, "outcome": outcome, "cursor": self.cursor,
                "first_sources": self.first_sources, "first_classes": self.first_classes,
                "joint": self.joint, "comparator": self.comparator,
                "peak_dp_keys": self.peak}

    def check(self, row, labels):
        pairs = ((row["original"], labels),
                 (row["reversal"], {row["reversal_map"][v]: x for v, x in labels.items()}))
        for graph, assignment in pairs:
            self.tick("events", 1800 + 1700 * (len(graph["vertices"]) + len(graph["edges"])))
            digest = self.checker.verify_graph(graph)["graph_digest"]
            require(self.checker.verify_certificate(graph, assignment, digest)["valid"],
                    "ORIGINAL_OR_REVERSAL_REJECTED")


def assignments(n, k, meter):
    """Literal lexicographic injections with all prefixes and proposals charged."""
    current = []

    def visit(unused):
        if len(current) == k:
            meter.work(30 + 8 * k)
            yield tuple(current)
            return
        choices = unused
        while choices:
            meter.work(45)
            bit = choices & -choices
            choices ^= bit
            current.append(bit.bit_length() - 1)
            yield from visit(unused ^ bit)
            current.pop()

    yield from visit((1 << n) - 1)


def first_word(row, h, xs, ds, meter):
    number, word = count_pools(xs, ds, values_for(row, h), row["quotas"], meter.tick)
    if not number % 2 or word is None:
        defect = {"h": h, "rows": xs, "weights": ds, "count": number, "word": word, "parity": 1}
        meter.tick("events", 1000 + 30 * len(record(defect)))
        save(meter.out / "COUNTS_MISMATCH.json", defect)
        raise ValueError("ODD_SOURCE_OR_COMPARATOR_COUNT")
    return number, reconstruct(row, h, xs, word, meter)


def search(ctx, target, meter):
    gate.admit(ctx, "promotion-traversal", target)
    found_classes = set()
    n = target["order"]
    for log_index, log in enumerate(target["reductions"]):
        source = log["source"]
        for ordinal, vector in enumerate(assignments(n, source["core_order"], meter), 1):
            h, xs, ds = inventory(source, vector, meter)
            first = None
            pivots = []
            status = "R"
            if xs is not None:
                parity = coefficient(xs, ds, values_for(source, h), source["quotas"], meter)
                status = "O" if parity else "X"
                if parity:
                    if not meter.first_sources or meter.first_sources[-1]["log"] != log_index:
                        count, labels = first_word(source, h, xs, ds, meter)
                        first = {"log": log_index, "ordinal": ordinal, "core": list(vector),
                                 "integer_count": count, "labels": labels}
                    for b in xs:
                        meter.work(60)
                        if abs(b - h[log["u"]]) in ds:
                            pivots.append(b)
            meter.emit(["s", log_index, ordinal, status])
            if first:
                meter.first_sources.append(first)
            meter.cursor = ["s", log_index, ordinal + 1]
            for b in pivots:
                meter.cursor = ["p", log_index, ordinal, b]
                full, rows, weights, local, nonlocal_ = promote(target, log, h, xs, ds, b, meter)
                tag = (local, nonlocal_)
                info = None
                if tag not in found_classes:
                    counts, labels = check_class(target, log, full, rows, weights, *tag, meter)
                    info = {"log": log_index, "ordinal": ordinal, "b": b, "local": local,
                            "nonlocal": nonlocal_, "local_count": counts[0], "nonlocal_count": counts[1],
                            "core": [full[v] for v in target["core"]],
                            "local_labels": labels[0], "nonlocal_labels": labels[1]}
                meter.emit(["p", b, local, nonlocal_])
                if info is not None:
                    found_classes.add(tag)
                    meter.first_classes.append(info)
                if local ^ nonlocal_:
                    require(info is not None, "EARLIER_JOINT_POSITIVE")
                    meter.joint = {"log": log_index, "ordinal": ordinal, "b": b, "core": info["core"],
                                   "target_labels": info["local_labels"] if local else info["nonlocal_labels"]}
                    meter.cursor = None
                    return meter.retain("PROVISIONAL", "JOINT_POSITIVE")
            meter.cursor = ["s", log_index, ordinal + 1]
        meter.cursor = ["s", log_index + 1, 1]
    # Only a fully completed primary menu can reach the registered comparator.
    meter.cursor = ["c", 1]
    for ordinal, vector in enumerate(assignments(n, target["core_order"], meter), 1):
        h, rows, weights = inventory(target, vector, meter)
        status = "R"
        item = None
        if rows is not None:
            status = "X"
            if coefficient(rows, weights, values_for(target, h), target["quotas"], meter):
                count, labels = first_word(target, h, rows, weights, meter)
                item = {"ordinal": ordinal, "core": list(vector), "integer_count": count, "labels": labels}
                status = "O"
        meter.emit(["c", ordinal, status])
        meter.cursor = ["c", ordinal + 1]
        if item:
            meter.comparator = item
            meter.cursor = None
            return meter.retain("PROVISIONAL", "COMPARATOR_ODD")
    meter.cursor = None
    return meter.retain("PROVISIONAL", "COMPARATOR_NO_ODD")



def reject(call, marker):
    try:
        call()
    except (ValueError, PermissionError) as error:
        require(marker in str(error), "WRONG_ADVERSE " + str(error))
    else:
        raise ValueError("ADVERSE_ACCEPTED " + marker)


def fixture(ctx, key, s, out, meter):
    op = s["operation"]
    gate.admit(ctx, op, s)
    if op == "literal":
        meter.check(s["graph"], s["labels"])
    elif op == "fixed":
        source = s["log"]["source"]
        h, rows, ds = inventory(source, s["source_core"], meter)
        require(rows is not None, "FIXTURE_BAD_CORE")
        p = coefficient(rows, ds, values_for(source, h), source["quotas"], meter)
        number, _ = count_pools(rows, ds, values_for(source, h), source["quotas"], meter.tick)
        require(number == s["source_count"] and p == number % 2, "FIXTURE_SOURCE_COUNT")
        if s.get("reject"):
            reject(lambda: promote(s["target"], s["log"], h, rows, ds, s["b"], meter), "INADMISSIBLE_PIVOT")
        else:
            full, xs, ws, local, nonlocal_ = promote(s["target"], s["log"], h, rows, ds, s["b"], meter)
            counts, labels = check_class(s["target"], s["log"], full, xs, ws, local, nonlocal_, meter)
            require(counts == s["counts"], "FIXTURE_PROMOTION_COUNT")
            meter.emit({"kind": "fixed-promotion", "counts": counts, "p": p, "class": [local, nonlocal_]})
            if s.get("wrong_host"):
                positive = next(x for x in labels if x is not None)
                u, v = s["wrong_host"]
                altered = positive | {u: positive[v], v: positive[u]}
                graph = s["target"]["original"]
                digest = meter.checker.verify_graph(graph)["graph_digest"]
                require(not meter.checker.verify_certificate(graph, altered, digest)["valid"], "WRONG_HOST_ACCEPTED")
                rev = s["target"]["reversal"]
                digest = meter.checker.verify_graph(rev)["graph_digest"]
                bad = {s["target"]["reversal_map"][v]: x for v, x in altered.items()}
                require(not meter.checker.verify_certificate(rev, bad, digest)["valid"], "WRONG_REVERSE_ACCEPTED")
    elif op == "matrix":
        result, peak = parity_coefficient(s["terms"], s["quotas"], meter.tick)
        require(result == s["result"] and peak <= 4096, "FIXED_MATRIX_DISAGREEMENT")
    elif op == "malformed":
        reject(lambda: parity_coefficient(s["terms"], s["quotas"], meter.tick), "D357_MALFORMED_COEFFICIENT")
    elif op == "duplicate":
        _, xs, ds = inventory(s["target"], s["core"], meter)
        require(xs is None and ds is None, "DUPLICATE_CONTROL_FAILED")
    elif op == "prefix-order":
        require(list(assignments(3, 2, meter)) == [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)],
                "D359_FIXED_INJECTION_ORDER")
    elif key == "scope":
        row = gate.registry()[0]
        mapping = {v: "alias:" + v for v in row["original"]["vertices"]}
        alias = {"vertices": list(mapping.values()),
                 "edges": [[mapping[u], mapping[v]] for u, v in row["original"]["edges"]]}
        reject(lambda: gate.admit(ctx, "promotion-traversal", alias), "FIXTURE_OPERAND_OR_TOPOLOGY")
        cfg = {"id": "science-case-01", "mode": "science", "operand": "case-01", "release": None,
               "freeze": ctx["configuration"]["freeze"], "limits": gate.science_limits()}
        reject(lambda: gate.admit(ctx | {"configuration": cfg}, "promotion-traversal", row),
               "NO_CURRENT_D359_ADMISSION")
    elif key == "identity":
        reject(lambda: gate.admit(ctx | {"plan_sha256": "0" * 64}, op, s), "WORKER_PLAN_CUSTODY")
        graph = gate.fixture_specs()["edge"]["graph"]["original"]
        digest = meter.checker.verify_graph(graph)["graph_digest"]
        for bad in ({"a": 0, "b": 0}, {"a": True, "b": 0}):
            require(not meter.checker.verify_certificate(graph, bad, digest)["valid"], "WRONG_LITERAL_ACCEPTED")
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
    path = out / "trace.jsonl"
    with path.open("xb", buffering=0) as stream:
        meter = Meter(cfg, out, stream)
        try:
            if mode == "science":
                row = next(r for r in gate.registry() if r["id"] == cfg["operand"])
                result = search(ctx, row, meter)
            else:
                result = fixture(ctx, cfg["operand"], gate.fixture_specs()[cfg["operand"]], out, meter)
            if (out / "stop.request").is_file():
                result |= {"status": "INCOMPLETE", "native_stop": True}
                if mode == "science":
                    result.update(outcome="INCOMPLETE")
        except Limit as error:
            result = (meter.retain("INCOMPLETE", "INCOMPLETE") if mode == "science"
                      else {"status": "INCOMPLETE"})
            result["reason"] = str(error)
    gate.runtime_gate()
    result |= {"id": cfg["id"], "config_sha256": digest, "counts": meter.counts,
               "trace_sha256": sha(path), "trace_bytes": path.stat().st_size}
    reserve = 30 * len(record(result)) + 3000
    require(len(record(result)) + meter.written < cfg["limits"]["raw"] and reserve <= 1_000_000, "OUTPUT_RESERVE")
    meter.counts["events"] += reserve
    save(out / "result.json", result)


if __name__ == "__main__":
    main()
