"""Integer priced quota allocation and separately traced literal comparators."""
from itertools import accumulate
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent / "D337_CORE_FIBER_REPAIR"))
from fiber import completion, lower, neighbors, record, require, save, setup, verify_witness

CAPS = {"cores": 1250, "prices": 6250, "dp_states": 400000, "dp_arcs": 2400000,
        "oracles": 100, "oracle_nodes": 200000, "oracle_complete": 72000}
FIXTURE = dict(zip(CAPS, (20, 100, 6400, 38400, 20, 40000, 14400), strict=True))
PHASE = {name: 8 * cap for name, cap in CAPS.items()}
MIB = 1 << 20


class Limit(Exception):
    pass


class Meter:
    def __init__(self, limits, out, fixture=False):
        self.count = dict.fromkeys(CAPS, 0)
        self.limits = limits
        self.out = out
        self.cpu_until = time.process_time() + (82 if fixture else 1150)
        self.wall_until = time.monotonic() + (108 if fixture else 1730)
        self.cursor = {}
        self.raw = 0
        self.output_limit = (4 if fixture else 55) * MIB

    def use(self, name, prefix=()):
        if (self.out / "stop.request").exists():
            raise Limit("interruption", name, prefix)
        if time.process_time() >= self.cpu_until:
            raise Limit("worker_cpu", name, prefix)
        if time.monotonic() >= self.wall_until:
            raise Limit("worker_wall", name, prefix)
        if self.count[name] >= self.limits[name]:
            raise Limit(name, name, prefix)
        self.count[name] += 1

    def emit(self, stream, item):
        line = record(item)
        if self.raw + len(line) > self.output_limit:
            raise Limit("raw_pressure", "trace", ())
        stream.write(line)
        stream.flush()
        self.raw += len(line)


def discrepancy(hist):
    return tuple(accumulate(count - 1 for count in hist[1:]))


def sign(values):
    return tuple((v > 0) - (v < 0) for v in values)


def priced(case, h, free, weights, prices, meter):
    m = case["m"]
    require(len(prices) == m and all(type(x) is int and -1 <= x <= 1 for x in prices),
            "INVALID_SIGNED_PRICE")
    require((m, free, weights) == setup(case, h), "WRONG_FIXED_FIBER")
    meter.use("prices")
    suffix = (0, *reversed(tuple(accumulate(reversed(prices)))))
    cost = tuple(tuple(suffix[abs(x - a)] for a in h) for x in free)
    memo = {}

    def best(left, i):
        if left in memo:
            return memo[left]
        meter.use("dp_states", left)
        if i == len(free):
            require(not any(left), "UNFILLED_PENDING_QUOTA")
            ans = (0, ())
        else:
            ans = None
            for u, cap in enumerate(left):
                if cap:
                    meter.use("dp_arcs", (left, u))
                    next_left = left[:u] + (cap - 1,) + left[u + 1:]
                    value, owners = best(next_left, i + 1)
                    option = (value + cost[i][u], (u, *owners))
                    if ans is None or option < ans:
                        ans = option
            require(ans is not None, "UNFILLED_PENDING_LABEL")
        memo[left] = ans
        return ans

    value, chosen = best(case["quota"], 0)
    bound = value + sum(suffix[w] for w in weights) - sum(k*v for k, v in enumerate(prices, 1))
    return bound, chosen


def witness(case, h, owners):
    _, _, hist = completion(case, h, owners)
    cuts = discrepancy(hist)
    return {"owners": owners, "D": cuts, "phi": sum(map(abs, cuts))}


def slots(case, h, reverse=False):
    order = sorted(range(len(h)), key=h.__getitem__, reverse=reverse)
    return tuple(i for i in order for _ in range(case["quota"][i]))


def candidates(case, h, old_d, meter):
    meter.use("cores", h)
    m, free, weights = setup(case, h)
    ascending = witness(case, h, slots(case, h))
    descending = witness(case, h, slots(case, h, True))
    menu = ((1,) * m, (-1,) * m, sign(old_d), sign(ascending["D"]), sign(descending["D"]))
    lb, parts = lower(case, h, free, weights)
    entries = [ascending | {"method": "sorted"}, descending | {"method": "opposite"}]
    for i, p in enumerate(menu):
        meter.cursor["price"] = i
        bound, owners = priced(case, h, free, weights, p, meter)
        item = witness(case, h, owners)
        require(bound == sum(a*b for a, b in zip(p, item["D"], strict=True)), "FALSE_LINEAR_CERTIFICATE")
        entries.append(item | {"method": i, "lambda": p, "bound": bound})
        lb = max(lb, bound)
    rounded = lb + (parts["parity"] - lb) % 2
    require(all(x["phi"] >= rounded for x in entries), "INVALID_ROUNDED_BOUND")
    meter.cursor.pop("price", None)
    return {"core": h, "candidates": entries, "lower": rounded, "parts": parts}


def oracle(case, h, meter):
    """Independent literal quota recursion, separate from signed-price DP."""
    meter.use("oracles", h)
    m, free, weights = setup(case, h)
    histogram = [0] * (m + 1)
    for w in weights:
        histogram[w] += 1
    left = list(case["quota"])
    prefix = []
    best = None

    def visit(i):
        nonlocal best
        meter.use("oracle_nodes", tuple(prefix))
        if i == len(free):
            meter.use("oracle_complete", tuple(prefix))
            cuts = discrepancy(histogram)
            item = (sum(map(abs, cuts)), tuple(prefix), cuts)
            if best is None or item < best:
                best = item
            return
        for u in range(len(h)):
            if left[u]:
                w = abs(free[i] - h[u])
                left[u] -= 1
                histogram[w] += 1
                prefix.append(u)
                visit(i + 1)
                prefix.pop()
                histogram[w] -= 1
                left[u] += 1

    visit(0)
    return {"phi": best[0], "owners": best[1], "D": best[2]}


def promotion(case, h):
    base = witness(case, h, slots(case, h))
    v = h.index(max(h))
    c = case["quota"][v]
    d = case["degrees"][v] - c
    new_h, drop = h, 0
    if c:
        drop = c*d
        new_h = h[:v] + (h[v] + c,) + h[v+1:]
    else:
        beta = max(a for a, q in zip(h, case["quota"], strict=True) if q)
        around = [y if x == v else x for x, y in case["core_edges"] if v in (x, y)]
        drop = d - 1 - 2 * sum(h[u] > beta for u in around)
        if drop > 0:
            new_h = h[:v] + (h[v] + 1,) + h[v+1:]
    new = base if new_h == h else witness(case, new_h, slots(case, new_h, True))
    require(new["phi"] == base["phi"] - max(0, drop), "ANALYTIC_PROMOTION_MISMATCH")
    return base, new_h, new


def named(case, h, item):
    _, _, hist = completion(case, h, item["owners"])
    result = verify_witness(case, h, item["owners"], hist)
    require(discrepancy(hist) == tuple(item["D"]) and result["phi"] == item["phi"], "RETAINED_WITNESS_MISMATCH")
    return result


def run(case, direction, seed, out, meter, rounds=16):
    base, core, item = promotion(case, tuple(seed["core"]))
    require(base["phi"] == seed["psi"], "CANONICAL_ENERGY_CHANGED")
    history = []
    status = "INCOMPLETE"
    reason = None
    diagnostic = {}
    with (out / "trace.jsonl").open("xb") as trace:
        try:
            meter.emit(trace, {"kind": "start", "canonical": seed, "witness":
                      named(case, tuple(seed["core"]), base), "promoted": {"core": core, **item}})
            for step in range(rounds + 1):
                meter.cursor = {"stage": "checkpoint", "round": step, "core": core}
                checkpoint = {"core": core, **item, "actual": named(case, core, item)}
                history.append(checkpoint)
                exact = oracle(case, core, meter)
                require(exact["phi"] <= item["phi"], "ORACLE_EXCEEDS_LITERAL")
                checkpoint["oracle"] = exact
                meter.emit(trace, {"kind": "checkpoint", "round": step, **checkpoint})
                if item["phi"] == 0:
                    status = "PROVISIONAL_ZERO"
                    break
                if step == rounds:
                    reason = {"limit": "rounds", **meter.cursor}
                    break
                best = None
                neighborhood = [core]
                neighborhood.extend(neighbors(core, case["m"]))
                require(len(neighborhood) == len(set(neighborhood)), "DUPLICATE_MACRO_NEIGHBOR")
                for index, target in enumerate(neighborhood):
                    meter.cursor = {"stage": "candidate", "round": step, "index": index, "core": target}
                    row = candidates(case, target, item["D"], meter)
                    meter.emit(trace, {"kind": "candidate", "round": step, "index": index, **row})
                    for candidate in row["candidates"]:
                        if candidate["phi"] < item["phi"]:
                            key = (candidate["phi"], target, candidate["owners"])
                            if best is None or key < best[0]:
                                best = (key, target, candidate)
                if best is not None:
                    _, core, item = best
                    continue
                best_phi = exact["phi"]
                for index, target in enumerate(neighborhood):
                    meter.cursor = {"stage": "stall", "round": step, "index": index, "core": target}
                    audit = exact if index == 0 else oracle(case, target, meter)
                    best_phi = min(best_phi, audit["phi"])
                    meter.emit(trace, {"kind": "stall_oracle", "round": step, "index": index,
                                      "core": target, "oracle": audit})
                diagnostic = {"source_fiber_optimal": exact["phi"] == item["phi"],
                              "best_exact": best_phi, "compared_fibers": len(neighborhood)}
                status = "PROVISIONAL_MENU_MISS" if best_phi < item["phi"] else "PROVISIONAL_NEIGHBORHOOD_STALL"
                break
        except Limit as error:
            limit, operation, prefix = error.args
            reason = {"limit": limit, "operation": operation, "prefix": prefix, **meter.cursor}
    result = {"case": case["original"]["id"], "direction": direction, "status": status,
              "history": history, "diagnostic": diagnostic, "cursor": reason, "counts": meter.count,
              "trace_bytes": meter.raw}
    save(out / "result.json", result)
    return result
