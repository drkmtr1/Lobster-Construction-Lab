"""Exact D363 parity kernel. Production release and all limits belong to worker363."""

import json
from math import isqrt
from pathlib import Path

from count363 import count_grades
from fiber import verifier


def normalized(n, k, charge):
    """Lexicographic ordered injections with zero, with exact prefix charging."""
    prefix = []

    def visit(used):
        if len(prefix) == k:
            yield tuple(prefix)
            return
        for value in range(n):
            charge(0, 8)
            if used & (1 << value) or (not used & 1 and len(prefix) == k - 1 and value):
                continue
            charge(1, 16)
            prefix.append(value)
            yield from visit(used | (1 << value))
            prefix.pop()
    yield from visit(0)


def parity(h, quota, rows, columns, bound, charge):
    """Cancel closed pure cycles on the separate parity traversal only."""
    n = len(rows)
    by_coordinate = {a: v for v, a in h.items() if quota.get(v, 0)}
    left = {v: q for v, q in quota.items() if q}
    table = []
    charge(0, 32 + 20 * (len(h) + n))
    for x in rows:
        choices = []
        for j, delta in enumerate(columns):
            charge(1, 38)
            for coordinate, subtract in (
                (x + delta, False), (0 if x == delta else -1, False),
                (x - delta if x > delta else -1, True),
            ):
                v = by_coordinate.get(coordinate)
                if v is not None:
                    choices.append((v, delta, 1 << j, subtract))
        table.append(choices)

    pure = {}
    mask = cancelled = 0

    def visit(i, used, grade):
        nonlocal mask, cancelled
        charge(0, 14)
        if i == n:
            mask ^= 1 << grade
            return
        x = rows[i]
        for v, delta, bit, subtract in table[i]:
            charge(1, 28)
            if used & bit or not left[v]:
                continue
            if subtract:
                if grade >= bound:
                    continue
            else:
                cursor = delta
                count = 1
                while cursor != x and cursor in pure:
                    charge(0, 8)
                    cursor = pure[cursor]
                    count += 1
                    if count > n:
                        raise ArithmeticError("D363 injection invariant failed")
                if cursor == x and count >= 3:
                    cancelled += 1
                    continue
                pure[x] = delta
            charge(0, 22)
            left[v] -= 1
            visit(i + 1, used | bit, grade + int(subtract))
            left[v] += 1
            if not subtract:
                del pure[x]

    visit(0, 0, 0)
    return mask, cancelled


def grade_frame(h, quota, R, D, charge):
    """Evaluate a frozen arithmetic frame, or return an exact necessary screen."""
    charge(1, 48 + 24 * (len(h) + len(R) + len(D)))
    if len(R) != len(D) or sum(quota.values()) != len(R):
        raise ValueError("D363 residual inventory sizes")
    zero = next((v for v, a in h.items() if a == 0), None)
    q0 = quota.get(zero, 0)
    common = sorted(set(R).intersection(D))
    if len(common) < q0:
        return {"screen": "C"}
    numerator = sum(R) + sum(D) - sum(h[v] * q for v, q in quota.items())
    s0 = sum(common[:q0])
    if numerator % 2 or numerator < 2 * s0:
        return {"screen": "B"}
    budget = numerator // 2
    slack = budget - s0
    bound = (isqrt(1 + 8 * slack) - 1) // 2
    mask, cancelled = parity(h, quota, R, D, bound, charge)
    counts, first = count_grades(h, quota, R, D, charge)
    check = sum((n % 2) << i for i, n in enumerate(counts))
    if mask != check or any(counts[bound + 1:]):
        raise ArithmeticError(("D363 parity or budget discrepancy", mask, counts, bound))
    total = sum(counts)
    category = "O" if total % 2 else "G" if mask else "P" if total else "Z"
    return {"budget": budget, "s0": s0, "slack": slack, "bound": bound, "mask": mask,
            "counts": counts, "first": first, "category": category, "cancelled": cancelled}


def receipts_and_certificate(case, h, R, word, debit, grade, check):
    hosts = tuple(case["hosts"])
    graph, rev = case["original"], case["reversal"]
    core = set(h)
    pools = {v: [] for v in hosts}
    for u, v in graph["edges"]:
        if u in pools and v not in core:
            pools[u].append(v)
        if v in pools and u not in core:
            pools[v].append(u)
    labels = dict(h)
    by_host = {v: [] for v in hosts}
    allocations = []
    for x, v in zip(R, word, strict=True):
        by_host[v].append(x)
        allocations.append((x, abs(x - h[v]), v, bool(h[v] and x > h[v])))
    zero = next(v for v, a in h.items() if a == 0)
    if debit:
        by_host[zero].extend(debit)
    for v, leaves in pools.items():
        labels.update(zip(sorted(leaves), sorted(by_host[v]), strict=True))
    reverse_labels = {case["reversal_map"][v]: x for v, x in labels.items()}
    if not check.verify_certificate(graph, labels, case["original_sha256"])["valid"]:
        raise ArithmeticError("D363 named original witness rejected")
    if not check.verify_certificate(rev, reverse_labels, case["reversal_sha256"])["valid"]:
        raise ArithmeticError("D363 named reversal witness rejected")
    if sum(a[3] for a in allocations) != grade:
        raise ArithmeticError("D363 grade witness mismatch")
    pairs = sorted((x, h[v]) for v, values in by_host.items() for x in values)
    host_labels = [a for _, a in pairs]
    return {"receipts": allocations, "labels": labels, "reverse_labels": reverse_labels,
            "monotone": host_labels == sorted(host_labels),
            "antitone": host_labels == sorted(host_labels, reverse=True)}


def encode(value):
    return (json.dumps(value, separators=(",", ":"), sort_keys=True, ensure_ascii=True) + "\n").encode("ascii")


def traverse(case, out, charge):
    """Traverse one exact normalized menu and stream complete frame and witness rows."""
    where = Path(out)
    original = case["original"]
    n = len(original["vertices"])
    core = tuple(case["core"])
    quotas = dict(zip(case["hosts"], case["quotas"], strict=True))
    edges = {tuple(sorted(pair)) for pair in case["core_edges"]}
    verify = verifier()
    screens = {k: 0 for k in "REACB"}
    categories = {k: 0 for k in "OGPZ"}
    seen_grades = set()
    witness_count = closed_cycle_prefixes = compared = 0
    with (where / "trace.jsonl").open("xb", buffering=0) as trace, \
            (where / "witnesses.jsonl").open("xb", buffering=0) as witnesses:
        for ordinal, values in enumerate(normalized(n, len(core), charge), 1):
            charge(1, 160 + 32 * (n + len(core) + len(edges)))
            h = dict(zip(core, values, strict=True))
            w = {abs(h[u] - h[v]) for u, v in edges}
            lo, hi = min(h, key=h.get), max(h, key=h.get)
            tail = n - 1 - h[hi]
            result = None
            if len(w) != len(edges):
                screen = "R"
            elif tail > quotas.get(lo, 0):
                screen = "E"
            elif tuple(sorted((lo, hi))) not in edges:
                screen = "A"
            else:
                rem = dict(quotas)
                if tail:
                    rem[lo] -= tail
                R = tuple(x for x in range(1, h[hi]+1) if x not in values)
                D = tuple(x for x in range(1, h[hi]+1) if x not in w)
                try:
                    result = grade_frame(h, rem, R, D, charge)
                except ArithmeticError as exc:
                    (where/"discrepancy.json").write_bytes(encode(
                        {"ordinal": ordinal, "core": h, "R": R, "D": D, "quota": rem, "error": repr(exc)}
                    ))
                    raise
                screen = result.get("screen")

            new_records = []
            if screen is None:
                b, s, slack, bound, mask, counts, cat = (
                    result[key] for key in ("budget", "s0", "slack", "bound", "mask", "counts", "category")
                )
                frame = [ordinal, "F", b, s, slack, bound, mask, sum(counts), counts]
                wanted = {r for r in result["first"] if mask & (1 << r) and r not in seen_grades}
                if not categories[cat] and result["first"]:
                    if not wanted:
                        wanted.add(min(r for r in result["first"] if not mask or mask & (1 << r)))
                for r in sorted(wanted):
                    charge(1, 6000 + 240*n*n)
                    debit = list(range(h[hi]+1, n))
                    named = receipts_and_certificate(case, h, R, result["first"][r], debit, r, verify)
                    new_records.append(encode({"ordinal": ordinal, "core": h, "debit": debit,
                                               "grade": r, "category": cat, "counts": counts,
                                               "mask": mask, **named}))
                seen_grades.update(r for r in wanted if mask & (1 << r))
                categories[cat] += 1
                compared += 1
                closed_cycle_prefixes += result["cancelled"]
            else:
                frame = [ordinal, screen]
                screens[screen] += 1
            charge(0, 288 + 24 * (n + len(new_records)))
            row = encode(frame)
            if len(row) > 256 or any(len(data) > 8192 for data in new_records):
                raise ArithmeticError("D363 frame or witness encoding exceeds prospective ceiling")
            charge(0, 12 * (len(row) + sum(map(len, new_records))))
            trace.write(row)
            for data in new_records:
                witnesses.write(data)
            witness_count += len(new_records)
    if ordinal != case["placements"]:
        raise ArithmeticError("D363 complete normalized menu mismatch")
    return {"placements": ordinal, "compared": compared, "peak_dp_keys": 0, "screens": screens,
            "categories": categories, "witnesses": witness_count,
            "odd_grades": sorted(seen_grades), "closed_cycle_prefixes": closed_cycle_prefixes}
