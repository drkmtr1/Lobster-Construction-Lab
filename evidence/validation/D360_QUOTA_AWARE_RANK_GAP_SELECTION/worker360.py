"""D360 bounded rank-gap discovery under actual native admission."""
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard360 as gate
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity, sharing_control
from pool357 import count_pools
from selector360 import build_labels, extremal_intervals, inventory, literal_word, parity360, reverse_gaps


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
        self.cursor = ["a", 1] if self.science else None
        self.records = dict.fromkeys(("first_g1", "first_g2", "first_g3", "first_odd"))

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
        require(not self.science or len(raw) <= 32, "D360_COMPACT_ROW_LIMIT")
        if self.written + len(raw) > self.limits["raw"] - (1 << 20):
            raise Limit("raw_prefix")
        if self.science:
            self.reserve += 20_000 + 48 * len(raw)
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


def checked_witness(row, h, rows, weights, ordinal, orientation, meter):
    hosts = [h[v] for v in row["hosts"]]
    number, word = count_pools(rows, weights, hosts, row["quotas"], meter.tick)
    if orientation is None:
        valid = number % 2 == 1 and word is not None
    else:
        valid = number == 1 and word == literal_word(row, h, rows, orientation)
    if not valid:
        discrepancy = {"h": h, "rows": rows, "weights": weights, "integer_count": number,
                       "word": word, "orientation": orientation, "ordinal": ordinal}
        meter.tick("events", 1000 + 30 * len(record(discrepancy)))
        save(meter.out / "COUNTS_MISMATCH.json", discrepancy)
        raise ValueError("D360_INDEPENDENT_POOL_COUNT_FAILED")
    meter.tick("events", 140 + 50 * len(rows))
    labels = build_labels(row, h, rows, word)
    meter.check(row, labels)
    return {"ordinal": ordinal, "core": [h[v] for v in row["core"]],
            "integer_count": number, "labels": labels}


def search(ctx, row, meter):
    gate.admit(ctx, "rank-gap-traversal", row)
    k = row["core_order"]
    for ordinal, ranks in enumerate(assignments(k, k, False, meter), 1):
        g1, g2, h = reverse_gaps(row, ranks, meter)
        first = [name for name, flag in (("first_g1", g1), ("first_g2", g2))
                 if flag and meter.records[name] is None]
        witness = None
        if first:
            _, xs, ds = inventory(row, h, meter)
            require(xs is not None, "D360_PHASE_A_WEIGHT_COLLISION")
            witness = checked_witness(row, h, xs, ds, ordinal, True, meter)
        meter.emit(["a", ordinal, g1, g2])
        for key in first:
            meter.records[key] = witness
        meter.cursor = ["a", ordinal + 1]
    require(meter.cursor == ["a", row["phase_a"] + 1], "D360_PHASE_A_MENU_INCOMPLETE")
    if meter.records["first_g2"] is not None:
        meter.cursor = None
        return meter.retain("PROVISIONAL", "G2_POSITIVE")

    meter.cursor = ["b", 1]
    for ordinal, vector in enumerate(assignments(row["order"], k, True, meter), 1):
        h = dict(zip(row["core"], vector, strict=True))
        weights, xs, ds = inventory(row, h, meter)
        mode, parity, witness, tag = "R", None, None, None
        if xs is not None:
            m = extremal_intervals(row, h, weights, False, meter)
            t = extremal_intervals(row, h, weights, True, meter)
            if m or t:
                mode = ("B" if t else "M") if m else "T"
                witness = checked_witness(row, h, xs, ds, ordinal, not m, meter)
                tag = "first_g3"
            else:
                mode = "X"
                if meter.records["first_odd"] is None:
                    hosts = [h[v] for v in row["hosts"]]
                    parity = parity360(xs, ds, hosts, row["quotas"], meter)
                    if parity:
                        witness = checked_witness(row, h, xs, ds, ordinal, None, meter)
                        tag = "first_odd"
        meter.emit(["b", ordinal, mode, parity])
        if tag:
            meter.records[tag] = witness
        if mode in {"M", "T", "B"}:
            meter.cursor = None
            return meter.retain("PROVISIONAL", "G3_POSITIVE")
        meter.cursor = ["b", ordinal + 1]
    require(meter.cursor == ["b", row["placements"] + 1], "D360_PHASE_B_MENU_INCOMPLETE")
    meter.cursor = None
    return meter.retain("PROVISIONAL", "ODD_WITHOUT_G3" if meter.records["first_odd"]
                        else "NO_G2_G3_OR_ODD")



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
    weights, xs, ds = inventory(row, h, meter)
    if s.get("duplicate"):
        require(xs is None and ds is None, "D360_DUPLICATE_WEIGHT_FIXTURE")
        return
    require(xs is not None, "D360_BAD_FIXED_FRAME")
    hosts = [h[v] for v in row["hosts"]]
    number, word = count_pools(xs, ds, hosts, row["quotas"], meter.tick)
    odd = parity360(xs, ds, hosts, row["quotas"], meter)
    require(number == s["integer"] and odd == number % 2, "D360_INTEGER_PARITY_CONTROL")
    answers = []
    for descending in (False, True):
        direct = literal_word(row, h, xs, descending)
        used = [abs(x - hosts[i]) for x, i in zip(xs, direct, strict=True)]
        literal = sorted(used) == ds
        compressed = extremal_intervals(row, h, weights, descending, meter)
        require(literal == compressed, "D360_INDEPENDENT_INTERVAL_DISAGREEMENT")
        answers.append(compressed)
    require(answers == s["extreme"], "D360_EXTREME_CONTROL")
    if "ranks" in s:
        g1, g2, built = reverse_gaps(row, s["ranks"], meter)
        require([g1, g2] == s["reverse_gap"] and built == h, "D360_REVERSE_CONTROL")
    if word is not None:
        labels = build_labels(row, h, xs, word)
        meter.check(row, labels)
        if s.get("wrong_map"):
            a, b = s["wrong_map"]
            bad = labels | {a: labels[b], b: labels[a]}
            original = row["original"]
            d = meter.checker.verify_graph(original)["graph_digest"]
            require(not meter.checker.verify_certificate(original, bad, d)["valid"], "D360_BAD_MAPPING_ACCEPTED")
            rev = row["reversal"]
            rev_bad = {row["reversal_map"][v]: x for v, x in bad.items()}
            d = meter.checker.verify_graph(rev)["graph_digest"]
            require(not meter.checker.verify_certificate(rev, rev_bad, d)["valid"], "D360_BAD_REVERSE_ACCEPTED")
    meter.emit({"kind": "fixed-selection", "integer": number, "odd": odd, "extremes": answers})


def fixture(ctx, key, s, out, meter):
    op = s["operation"]
    gate.admit(ctx, op, s)
    if op == "literal":
        meter.check(s["graph"], s["labels"])
    elif op == "fixed-selection":
        fixed_selection(s, meter)
    elif op == "prefix-order":
        require(list(assignments(3, 2, False, meter)) == [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)],
                "D360_FIXED_INJECTION_ORDER")
        require(list(assignments(3, 2, True, meter)) == [(0, 1), (0, 2), (1, 0), (2, 0)],
                "D360_FIXED_NORMALIZED_ORDER")
    elif key == "scope":
        row = gate.registry()[0]
        mapping = {v: "alias:" + v for v in row["original"]["vertices"]}
        alias = {"vertices": list(mapping.values()),
                 "edges": [[mapping[u], mapping[v]] for u, v in row["original"]["edges"]]}
        reject(lambda: gate.admit(ctx, "rank-gap-traversal", alias), "FIXTURE_OPERAND_OR_TOPOLOGY")
        cfg = {"id": "science-case-01", "mode": "science", "operand": "case-01", "release": None,
               "freeze": ctx["configuration"]["freeze"], "limits": gate.science_limits()}
        reject(lambda: gate.admit(ctx | {"configuration": cfg}, "rank-gap-traversal", row),
               "NO_CURRENT_D360_ADMISSION")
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
