"""D361 bounded rank-gap discovery under actual native admission."""
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard361 as gate
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity, sharing_control
from pool357 import count_pools
from literal361 import literal_extremes
from selector361 import endpoint_partition, extremal_endpoints, parity361, residual, screen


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
        self.reserve = (12 << 20) if self.science else 0
        self.checker = verifier()
        self.cursor = ["a", 1] if self.science else None
        self.records = dict.fromkeys(("first_g3", "first_odd"))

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
        require(not self.science or len(raw) <= 32, "D361_COMPACT_ROW_LIMIT")
        if self.written + len(raw) > self.limits["raw"] - (1 << 20):
            raise Limit("raw_prefix")
        if self.science:
            self.reserve += (20_000 + 48 * len(raw)) * (2 if row[0] == "a" else 1)
        self.tick("events", 450 + 30 * len(raw))
        require(self.stream.write(raw) == len(raw), "SHORT_TRACE")
        self.written += len(raw)

    def retain(self, status, outcome):
        return {"status": status, "outcome": outcome, "cursor": self.cursor,
                "peak_dp_keys": self.peak, **self.records}

    def check(self, row, labels):
        pairs = ((row["original"], labels),
                 (row["reversal"], {row["reversal_map"][v]: x for v, x in labels.items()}))
        for graph, assignment in pairs:
            self.tick("events", 1800 + 1700 * (len(graph["vertices"]) + len(graph["edges"])))
            digest = self.checker.verify_graph(graph)["graph_digest"]
            require(self.checker.verify_certificate(graph, assignment, digest)["valid"],
                    "ORIGINAL_OR_REVERSAL_REJECTED")


def assignments(n, k, normalize, meter):
    """Lexicographic actual-name injections, with a separate sibling cursor."""
    ranks = []

    def visit(unused):
        if len(ranks) == k:
            meter.work(30 + 8 * k)
            yield tuple(ranks)
            return
        # An unused zero must be assigned now if this is the last slot.
        choices = 1 if normalize and unused & 1 and len(ranks) == k - 1 else unused
        while choices:
            meter.work(48)
            bit = choices & -choices
            choices ^= bit
            ranks.append(bit.bit_length() - 1)
            yield from visit(unused ^ bit)
            ranks.pop()

    yield from visit((1 << n) - 1)


def actual_word(row, h, descending):
    indexes = sorted(range(len(row["hosts"])), key=lambda i: h[row["hosts"][i]], reverse=descending)
    return tuple(i for i in indexes for _ in range(row["quotas"][i]))


def build_labels(row, h, rows, word):
    assigned = h.copy()
    used = [0] * len(row["hosts"])
    for x, i in zip(rows, word, strict=True):
        assigned[row["pools"][i][used[i]]] = x
        used[i] += 1
    require(used == row["quotas"], "D361_PHYSICAL_POOL_MISMATCH")
    return assigned


def checked_witness(row, h, rows, weights, ordinal, orientation, meter):
    hosts = [h[v] for v in row["hosts"]]
    number, word = count_pools(rows, weights, hosts, row["quotas"], meter.tick)
    if orientation is None:
        valid = number % 2 == 1 and word is not None
    else:
        valid = number == 1 and word == actual_word(row, h, orientation)
    if not valid:
        discrepancy = {"h": h, "rows": rows, "weights": weights, "integer_count": number,
                       "word": word, "orientation": orientation, "ordinal": ordinal}
        meter.tick("events", 1000 + 30 * len(record(discrepancy)))
        save(meter.out / "COUNTS_MISMATCH.json", discrepancy)
        raise ValueError("D361_INDEPENDENT_POOL_COUNT_FAILED")
    meter.tick("events", 150 + 56 * len(rows))
    labels = build_labels(row, h, rows, word)
    meter.check(row, labels)
    return {"ordinal": ordinal, "core": [h[v] for v in row["core"]],
            "integer_count": number, "labels": labels}


def phase_checkpoint(ctx, row_count, literal_checks, meter):
    """Pause at committed A EOF until the attributed controller reviews it."""
    path = meter.out / "trace.jsonl"
    ready = meter.out / "phase-a-ready.json"
    go = meter.out / "phase-b-go.json"
    meter.stream.flush()
    meter.tick("events", 2500 + 14 * meter.written)
    data = {"id": ctx["configuration"]["id"], "config_sha256": ctx["plan_sha256"],
            "rows": row_count, "trace_bytes": path.stat().st_size, "trace_sha256": sha(path),
            "counts": meter.counts.copy(), "literal_checks": literal_checks}
    require(data["trace_bytes"] == meter.written, "D361_READY_TRACE_LENGTH")
    signal(ready, data)
    expected = {"id": data["id"], "config_sha256": data["config_sha256"], "ready_sha256": sha(ready)}
    deadline = meter.start[1] + meter.limits["wall"] - 8

    def stopped():
        meter.tick("events", 100)
        if (meter.out / "stop.request").is_file():
            raise Limit("native_stop")
        return False

    try:
        await_identity(go, expected, deadline, ended=stopped)
    except ValueError as error:
        if str(error) == "IPC_SIGNAL_UNAVAILABLE " + go.name and time.monotonic() >= deadline:
            raise Limit("phase_gate_budget") from error
        raise
    stopped()


def search(ctx, row, meter):
    gate.admit(ctx, "affine-boundary-traversal", row)
    n, k = row["order"], row["core_order"]
    literal_checks = 0
    for ordinal, vector in enumerate(assignments(n, k, True, meter), 1):
        h = dict(zip(row["core"], vector, strict=True))
        reason, weights, tail = screen(row, h, meter)
        if reason is None:
            mono = (tail == 0 or len(row["hosts"]) < 2) and extremal_endpoints(row, h, weights, False, meter)
            anti = extremal_endpoints(row, h, weights, True, meter)
            literal = literal_extremes(row, h, meter)
            if literal != (mono, anti):
                defect = {"ordinal": ordinal, "core": list(vector), "compressed": [mono, anti], "literal": literal}
                meter.tick("events", 1000 + 30 * len(record(defect)))
                save(meter.out / "INTERVAL_MISMATCH.json", defect)
                raise ValueError("D361_LITERAL_ENDPOINT_MISMATCH")
            literal_checks += 1
            if mono or anti:
                reason = ("B" if anti else "M") if mono else "T"
                xs, ds = residual(row, h, weights, meter)
                witness = checked_witness(row, h, xs, ds, ordinal, not mono, meter)
                meter.emit(["a", ordinal, reason])
                meter.records["first_g3"] = witness
                meter.cursor = None
                return meter.retain("PROVISIONAL", "G3_POSITIVE")
            reason = "X"
        meter.emit(["a", ordinal, reason])
        meter.cursor = ["a", ordinal + 1]
    require(meter.cursor == ["a", row["placements"] + 1], "D361_A_MENU_INCOMPLETE")
    meter.cursor = ["b", 1]
    phase_checkpoint(ctx, row["placements"], literal_checks, meter)
    for ordinal, vector in enumerate(assignments(n, k, True, meter), 1):
        h = dict(zip(row["core"], vector, strict=True))
        reason, weights, _ = screen(row, h, meter)
        if reason is None:
            rows, ds = residual(row, h, weights, meter)
            hosts = [h[v] for v in row["hosts"]]
            odd = parity361(rows, ds, hosts, row["quotas"], meter)
            if odd:
                witness = checked_witness(row, h, rows, ds, ordinal, None, meter)
                meter.emit(["b", ordinal, "O"])
                meter.records["first_odd"] = witness
                meter.cursor = None
                return meter.retain("PROVISIONAL", "ODD_WITHOUT_G3")
            reason = "X"
        meter.emit(["b", ordinal, reason])
        meter.cursor = ["b", ordinal + 1]
    require(meter.cursor == ["b", row["placements"] + 1], "D361_B_MENU_INCOMPLETE")
    meter.cursor = None
    return meter.retain("PROVISIONAL", "NO_G3_OR_ODD")



def reject(call, marker):
    try:
        call()
    except (ValueError, PermissionError) as error:
        require(marker in str(error), "WRONG_ADVERSE " + str(error))
    else:
        raise ValueError("ADVERSE_ACCEPTED " + marker)


def fixed_selection(s, meter):
    row = s["target"]
    h = dict(zip(row["core"], s["core"], strict=True))
    reason, weights, tail = screen(row, h, meter)
    require(reason == s["prune"], "D361_FIXED_PRUNE_MISMATCH")
    literal = literal_extremes(row, h, meter)
    require(list(literal) == s["extremes"], "D361_FIXED_LITERAL_FRAME")
    if reason is not None:
        require(literal == (False, False), "D361_FIXED_UNSOUND_PRUNE")
        return
    mono = (tail == 0 or len(row["hosts"]) < 2) and extremal_endpoints(row, h, weights, False, meter)
    anti = extremal_endpoints(row, h, weights, True, meter)
    require((mono, anti) == literal, "D361_FIXED_COMPRESSED_LITERAL_MISMATCH")
    xs, ds = residual(row, h, weights, meter)
    hosts = [h[v] for v in row["hosts"]]
    if "signed" in s:
        word = actual_word(row, h, True)
        require([x - hosts[i] for x, i in zip(xs, word, strict=True)] == s["signed"],
                "D361_SIGNED_CONTROL")
    number, word = count_pools(xs, ds, hosts, row["quotas"], meter.tick)
    odd = parity361(xs, ds, hosts, row["quotas"], meter)
    require(number == s["integer"] and odd == number % 2, "D361_FIXED_INTEGER_PARITY")
    if word is not None:
        labels = build_labels(row, h, xs, word)
        meter.check(row, labels)
        if s.get("wrong_map"):
            a, b = s["wrong_map"]
            bad = labels | {a: labels[b], b: labels[a]}
            for graph, assign in ((row["original"], bad),
                                  (row["reversal"], {row["reversal_map"][v]: x for v, x in bad.items()})):
                digest = meter.checker.verify_graph(graph)["graph_digest"]
                require(not meter.checker.verify_certificate(graph, assign, digest)["valid"],
                        "D361_BAD_NAMED_MAPPING_ACCEPTED")
    meter.emit({"kind": "fixed-selection", "integer": number, "odd": odd, "extremes": [mono, anti]})


def affine_control(records, meter):
    for case in records:
        a, q, d, e = (case[k] for k in ("a", "q", "d", "e"))
        dot = lambda u, v: sum(x * y for x, y in zip(u, v, strict=True))
        bound = list(zip(case["E"], case["F"], case["c"], strict=True))
        guards = list(zip(case["G"], case["H"], case["b"], strict=True))
        meter.tick("events", 520)
        require(all(dot(u, a) + dot(v, q) == c for u, v, c in bound)
                and all(dot(u, a) + dot(v, q) >= b for u, v, b in guards), "D361_FIXED_AFFINE_BASE")
        accepted = (all(x >= 0 for x in d)
                    and all(dot(u, d) + dot(v, e) == 0 for u, v, _ in bound)
                    and all(dot(u, d) + dot(v, e) >= 0 for u, v, _ in guards))
        require(accepted == case["valid"], "D361_FIXED_AFFINE_DIRECTION")


def fixture(ctx, key, s, out, meter):
    op = s["operation"]
    gate.admit(ctx, op, s)
    if op == "literal":
        meter.check(s["graph"], s["labels"])
    elif op == "fixed-selection":
        fixed_selection(s, meter)
    elif op == "endpoint":
        for case in s["checks"]:
            intervals, m = case["intervals"], case["m"]
            meter.tick("events", 150 + 45 * len(intervals))
            literal = sorted(x for low, high in intervals for x in range(low, high + 1)) == list(range(1, m + 1))
            require(literal == case["valid"] == endpoint_partition(intervals, m, meter),
                    "D361_FIXED_ENDPOINT_PARTITION")
    elif op == "affine":
        affine_control(s["checks"], meter)
    elif op == "prefix-order":
        require(list(assignments(3, 2, False, meter)) == [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)],
                "D361_FIXED_INJECTION_ORDER")
        require(list(assignments(3, 2, True, meter)) == [(0, 1), (0, 2), (1, 0), (2, 0)],
                "D361_FIXED_NORMALIZED_ORDER")
    elif op == "phase-gate":
        # Exact synthetic fixed P4 parser history, not a candidate evaluation.
        for item in s["trace_rows"]:
            meter.work(120)
            meter.emit(item)
        phase_checkpoint(ctx, len(s["trace_rows"]), 4, meter)
        return {"status": "PASS", "phase_gate_fixture": True}
    elif key == "scope":
        row = gate.registry()[0]
        mapping = {v: "alias:" + v for v in row["original"]["vertices"]}
        alias = {"vertices": list(mapping.values()),
                 "edges": [[mapping[u], mapping[v]] for u, v in row["original"]["edges"]]}
        reject(lambda: gate.admit(ctx, op, alias), "FIXTURE_OPERAND_OR_TOPOLOGY")
        reject(lambda: gate.admit(ctx, "affine-boundary-traversal", s), "FIXTURE_OPERAND_OR_TOPOLOGY")
        cfg = {"id": "science-case-01", "mode": "science", "operand": "case-01", "release": None,
               "freeze": ctx["configuration"]["freeze"], "limits": gate.science_limits()}
        reject(lambda: gate.admit(ctx | {"configuration": cfg}, "affine-boundary-traversal", row),
               "NO_CURRENT_D361_ADMISSION")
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
