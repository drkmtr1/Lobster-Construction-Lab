"""Contained D403 worker. Input is a bound retained operand roster."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d403_signed import (CANCEL, CHUNK, LIMITS, RECORD, SPLIT, U0, V0, Z0,
                         check_context, classify, columns, digest, graceful, groups,
                         lift, menu, require, wire)


class Stop(Exception):
    pass


class Worker:
    def __init__(self, out, contexts):
        self.out = out
        self.contexts = contexts
        self.totals = Counter()
        self.started = (time.process_time(), time.monotonic())
        self.cursor = self.started
        self.journal = (out / "progress.jsonl").open("xb")

    def event(self, **row):
        self.journal.write(wire(row))
        self.journal.flush()

    def check(self):
        cpu, wall = time.process_time(), time.monotonic()
        if (cpu - self.cursor[0] >= LIMITS["context_cpu"] - 4 or
                wall - self.cursor[1] >= LIMITS["context_wall"] - 8 or
                cpu - self.started[0] >= LIMITS["cpu"] - 24 or
                wall - self.started[1] >= LIMITS["wall"] - 48):
            raise Stop("worker time headroom")
        if (self.out / "pause").exists():
            raise Stop("orderly pause requested")

    def charge(self, metric, amount, cid, offset=0):
        self.check()
        if self.totals[metric] + amount > LIMITS[metric]:
            raise Stop(metric + " aggregate ceiling")
        self.totals[metric] += amount
        self.event(event="charge", context=cid, kind=metric, offset=offset, amount=amount)

    def run_one(self, c):
        cid = c["id"]
        self.cursor = (time.process_time(), time.monotonic())
        self.event(event="begin", context=cid, cpu0=self.cursor[0], wall0=self.cursor[1])
        check_context(c)
        q = c["source"]
        names = q["vertices"]
        pools = groups(q)
        total = c["triples"]
        require(total <= LIMITS["context_triples"], "Context triple ceiling")
        self.charge("columns", len(q["edges"]) * sum(map(len, pools.values())), cid)
        col = columns(q, c["labels"], pools)
        results = Counter()
        selected = {}
        by_leaf = {n: i for i, n in enumerate(names)}
        seen = checked = 0
        with (self.out / f"{cid}.masks.json").open("xb") as out:
            out.write(wire(col))
        it = iter(menu(pools, c["host"]))
        with (self.out / f"{cid}.bin").open("xb") as out:
            while seen < total:
                count = min(CHUNK, total - seen)
                self.charge("triples", count, cid, seen)
                chunk = bytearray()
                for _ in range(count):
                    z, u, v = next(it)
                    flags = classify(col, z, u, v)
                    results[flags] += 1
                    if flags:
                        selected.setdefault(flags, (z, u, v))
                    chunk.extend(RECORD.pack(by_leaf[z], by_leaf[u], by_leaf[v], flags))
                out.write(chunk)
                out.flush()
                seen += count
                self.event(event="chunk", context=cid, committed=seen)
        require(next(it, None) is None, "Menu exceeded bound")
        # Prioritize a noncanonical result, opposite cancellation, then partition.
        first = sorted(selected, key=lambda f: (bool(f & (U0 | V0 | Z0)),
                                                 not bool(f & CANCEL), not bool(f & SPLIT), f))
        for flags in first[:4]:
            self.charge("witnesses", 1, cid, checked)
            z, u, v = selected[flags]
            labels = lift(c, z, u, v)
            weights = graceful(c["target"], labels, c["target_id"])
            self.event(event="witness", context=cid, triple=[z, u, v], flags=flags,
                       labels=labels, weights=weights)
            checked += 1
        self.event(event="end", context=cid, status="COMPLETE" if total else "STRUCTURAL_INELIGIBLE",
                   evaluated=seen, outcomes=dict(results), checked=checked,
                   cpu=time.process_time()-self.cursor[0], wall=time.monotonic()-self.cursor[1])

    def run(self):
        ids = [c["id"] for c in self.contexts]
        require(len(ids) <= LIMITS["contexts"] and len(set(ids)) == len(ids) and
                all(i and i.isascii() and i.replace("-", "").isalnum() for i in ids), "Invalid context roster")
        require(len({(c["source_id"], digest(c["labels"])) for c in self.contexts}) <= LIMITS["sources"],
                "Too many source maps")
        completed = []
        try:
            for c in self.contexts:
                try:
                    self.run_one(c)
                except Stop as exc:
                    self.event(event="incomplete", context=c["id"], reason=str(exc))
                    break
                completed.append(c["id"])
            self.event(event="allocation", complete=completed, outstanding=ids[len(completed):],
                       charges=dict(self.totals))
        finally:
            self.journal.close()


def main():
    mode, roster, out, sha = sys.argv[1:]
    require(sys.stdin.buffer.readline() == b"contained\n", "Native Job handshake unavailable")
    out = Path(out)
    if mode == "stop-control":
        with (out / "stop-prefix").open("xb") as stream:
            stream.write(b"Actual interruption control; no science\n")
            stream.flush()
            time.sleep(30)
        return
    require(mode in ("fixture", "initial"), "Unrecognized worker mode")
    raw = Path(roster).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == sha, "Frozen roster digest mismatch")
    roster = json.loads(raw)["contexts"]
    require(all(c.get("arm") == "control" for c in roster) if mode == "fixture" else
            all(c.get("arm") in ("A", "B", "C") for c in roster), "Invalid fixture/science role")
    Worker(out, roster).run()


if __name__ == "__main__":
    main()

