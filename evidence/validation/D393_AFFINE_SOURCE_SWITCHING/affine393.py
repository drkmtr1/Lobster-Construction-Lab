"""Exact affine GF(2) consumer for the registered D393 source frames."""
from hashlib import sha256

from cyclic392 import identity, pack, rooted_transport, validate_roster
from lcl.verify import verify_certificate

CASES = tuple("ABCDEF")
LANES = ("C",)
PREDICATES = {"E0", "L", "E1", "R", "C"}


def parity(mask):
    return mask.bit_count() & 1


def axes(b):
    yield 0
    yield from range(1, 2 * b)


def grow(basis, coefficients, rhs, combination):
    """Keep a triangular basis and the exact original-row XOR for every pivot."""
    while coefficients:
        pivot = coefficients.bit_length() - 1
        if pivot not in basis:
            basis[pivot] = (coefficients, rhs, combination)
            return 0
        row, value, used = basis[pivot]
        coefficients ^= row
        rhs ^= value
        combination ^= used
    return combination if rhs else 0


def solve(rows):
    basis = {}
    for index, (coefficients, rhs) in enumerate(rows):
        conflict = grow(basis, coefficients, rhs, 1 << index)
        if conflict:
            return basis, conflict
    return basis, 0


def particular(basis):
    value = 0
    for pivot, (row, rhs, _) in sorted(basis.items()):
        if parity(row & value) != rhs:
            value |= 1 << pivot
    return value


def make_space(graph, labels, axis):
    owner = {x: v for v, x in labels.items()}
    pairs = [(owner[x], owner[axis - x]) for x in sorted(owner)
             if x < axis - x and axis - x in owner]
    bits = dict.fromkeys(labels, 0)
    for index, pair in enumerate(pairs):
        for name in pair:
            bits[name] = 1 << index
    rows = {}
    for u, v in graph["edges"]:
        x, y = labels[u], labels[v]
        d0 = abs(x - y)
        rows[d0] = (u, v, abs(axis - x - y), bits[u] ^ bits[v])
    b = len(rows)
    if sorted(rows) != list(range(1, len(graph["edges"]) + 1)):
        raise ValueError("physical source spectrum")
    cycles = set()
    for start in rows:
        chain = []
        pos = {}
        d = start
        while d in rows and d not in pos:
            pos[d] = len(chain)
            chain.append(d)
            d = rows[d][2]
        if d in pos:
            cycle = chain[pos[d]:]
            first = cycle.index(min(cycle))
            cycles.add(tuple(cycle[first:] + cycle[:first]))
    cycles = sorted(cycles)
    cyclic = {d for cycle in cycles for d in cycle}
    equations = [(rows[d][3], 0) for d in sorted(rows) if d not in cyclic]
    for cycle in cycles:
        equations.extend((rows[d][3] ^ rows[cycle[0]][3], 0) for d in cycle[1:])
    source_basis, conflict = solve(equations)
    if conflict or len(pairs) > 5:
        raise ValueError("source equation invariant or registered order")
    return {"axis": axis, "pairs": pairs, "bits": bits, "options": rows, "cycles": cycles,
            "source": equations, "dimension": len(pairs) - len(source_basis)}


def switched(labels, space, mask):
    return {v: space["axis"] - x if mask & space["bits"][v] else x for v, x in labels.items()}


def readiness_rows(labels, space, cut, required):
    axis, bits = space["axis"], space["bits"]
    sides = {v: int(x >= cut) for v, x in labels.items()}
    changed = {v: sides[v] ^ int(axis - x >= cut) if bits[v] else 0 for v, x in labels.items()}
    equations = []
    for d0, (u, v, d1, t) in sorted(space["options"].items()):
        r0, r1 = required(d0), required(d1)
        lhs = (bits[u] if changed[u] else 0) ^ (bits[v] if changed[v] else 0)
        if r0 ^ r1:
            lhs ^= t
        rhs = sides[u] ^ sides[v] ^ r0
        equations.append((lhs, rhs))
    return equations


def pin(labels, space, host, predicate, basis, row_index):
    x, bit = labels[host], space["bits"][host]
    valid0 = predicate(x)
    valid1 = predicate(space["axis"] - x) if bit else valid0
    if not valid0 and not valid1:
        return None, "literal-pin", 0
    chosen = basis.copy()
    if valid0 != valid1:
        conflict = grow(chosen, bit, int(valid1), 1 << row_index)
        if conflict:
            return None, "projected-pin", conflict
    return chosen, None, 0


def g2_required(odd, even):
    return lambda d: int(d > (2 * odd - 1 if d & 1 else 2 * even))


def two_name_fixed_control(graph, labels, axis, cut, odd, even, parents):
    """Shared affine path for fixed qualification; never a scientific comparator.

    parents gives (actual host, gap label, exact missing difference) for the
    already chosen order. A terminal arm supplies only the exterior receipt.
    """
    if len(parents) not in (1, 2) or not 0 <= odd <= len(graph["vertices"]) // 2 or not 0 <= even <= len(graph["edges"]) // 2:
        raise ValueError("invalid fixed coincident-gap scope")
    if len(parents) == 1 and odd != 0:
        return None
    required = [2 * even + 2] if len(parents) == 1 else [2 * odd + 1, 2 * even + 2]
    if sorted(item[2] for item in parents) != sorted(required):
        return None
    space = make_space(graph, labels, axis)
    rows = space["source"] + readiness_rows(labels, space, cut, g2_required(odd, even))
    basis, conflict = solve(rows)
    if conflict:
        return None
    for index, (host, label, weight) in enumerate(parents):
        basis, _, _ = pin(labels, space, host,
                          lambda x: abs(x + 2 * (x >= cut) - label) == weight,
                          basis, len(rows) + index)
        if basis is None:
            return None
    return switched(labels, space, particular(basis))


def validate_frame(rec, frame, logs):
    classes = {c["representative"]: c for c in rec["classes"]}
    cls = classes[frame["representative"]]
    graph = logs[cls["representative"]]["graph"]
    labels = frame["labels"]
    if not verify_certificate(graph, labels)["valid"] or len(graph["vertices"]) > 11:
        raise ValueError("ungraceful or out-of-scope actual source")
    hosts = cls["hosts"]
    known = frame["baseline"]
    if (hosts != frame["eligible_hosts"] or set(known) - set(hosts)
        or sorted(set(hosts) - set(known)) != sorted(frame["unknown_baseline_hosts"])
        or any(set(x) != PREDICATES or any(type(v) is not bool for v in x.values()) for x in known.values())):
        raise ValueError("invalid host/baseline scope")
    if frame["kind"] == "class_no_C" and (set(known) != set(hosts) or any(x["C"] for x in known.values())):
        raise ValueError("misbound all-host adverse operand")
    if frame["kind"] not in {"class_no_C", "host_switch_R"}:
        raise ValueError("unregistered source frame")
    maps = {host: next(m for m in cls["mappings"] if m["host"] == host) for host in hosts}
    if any(not rooted_transport(graph, logs[m["removed"]], host, m["map"]) for host, m in maps.items()):
        raise ValueError("bad physical rooted map")
    return graph, cls, maps


def checked_witness(rec, logs, graph, original, labels, space, basis, c, low, host, mapping):
    mask = particular(basis)
    named = switched(labels, space, mask)
    z = mapping["removed"]
    named_source = {mapping["map"][v]: x for v, x in named.items()}
    target = {v: x + int(x >= c) for v, x in named_source.items()}
    target[z] = c
    if (not verify_certificate(graph, named)["valid"]
        or not verify_certificate(logs[z]["graph"], named_source)["valid"]
        or not verify_certificate(rec["target"], target)["valid"]):
        raise ValueError("affine result rejected by unchanged actual checker")
    b = len(graph["edges"])
    maximum = next((tuple(e) for e in graph["edges"] if abs(named[e[0]] - named[e[1]]) == b), None)
    original_max = next((tuple(e) for e in graph["edges"] if abs(original[e[0]] - original[e[1]]) == b), None)
    flight_max = next((tuple(e) for e in graph["edges"] if abs(labels[e[0]] - labels[e[1]]) == b), None)
    return {"axis": space["axis"], "cut": c, "low": low, "host": host, "mask": mask,
            "pairs": [pair for i, pair in enumerate(space["pairs"]) if mask & (1 << i)],
            "representative_source": named, "source": named_source, "target": target,
            "removed": z, "parent": logs[z]["host"], "maximum_edge": maximum,
            "base_maximum_edge": original_max, "input_maximum_edge": flight_max,
            "pin_dimension": len(space["pairs"]) - len(basis)}


def emit_charged(meter, emit, row):
    # Rows have bounded shape, at most 11 source vertices and 12 target vertices.
    meter.event("serialize-receipt", 32_768, row["event"])
    emit(row)


def comparison(rec, logs, graph, cls, maps, labels, original, meter, emit, stage, first=None):
    b = len(graph["edges"])
    total = dict.fromkeys(("cells", "global_conflict", "consistent", "literal_pin",
                          "projected_pin", "positive"), 0)
    host_counts = dict.fromkeys(cls["hosts"], 0)
    useful = {}
    for axis in axes(b):
        meter.frontier.pending.update(
            phase=stage, axis=axis if first is None else None,
            first_axis=first["axis"] if first else None, first_mask=first["mask"] if first else None,
            second_axis=axis if first else None, cut=None, low=None, host=None)
        meter.state("axis-space", (stage, axis))
        meter.event("build-source-space", 4096, axis)
        space = make_space(graph, labels, axis)
        eqs = space["source"]
        digest = sha256()
        tally = dict.fromkeys(total, 0)
        examples = {}
        emit_charged(meter, emit, {"event": "axis_start", "stage": stage, "axis": axis,
                                   "first": first, "pairs": space["pairs"], "cycles": space["cycles"],
                                   "options": sorted(space["options"].items()),
                                   "source_rows": eqs, "source_dimension": space["dimension"]})
        for c in range(b + 2):
            for low in range(b + 1):
                meter.frontier.pending.update(cut=c, low=low, host=None)
                meter.state("readiness-cell", (stage, axis, c, low))
                meter.event("rows-eliminate-and-hash", 4096, (axis, c, low))
                rows = eqs + readiness_rows(labels, space, c, lambda d: int(d > low))
                basis, conflict = solve(rows)
                tally["cells"] += 1
                digest.update(pack((c, low, rows, len(basis), conflict)))
                if conflict:
                    tally["global_conflict"] += 1
                    examples.setdefault("global_conflict", {"cut": c, "low": low, "rows": rows,
                                                            "combination": conflict})
                    continue
                tally["consistent"] += 1
                for host in cls["hosts"]:
                    meter.frontier.pending.update(host=host)
                    meter.event("named-host-pin", 1024, (axis, c, low, host))
                    pinned, kind, proof = pin(labels, space, host, lambda x: x in (c - low - 1, c + low),
                                              basis, len(rows))
                    digest.update(pack((host, kind, proof, len(pinned) if pinned is not None else None)))
                    if pinned is None:
                        k = kind.replace("-", "_")
                        tally[k] += 1
                        x = labels[host]
                        bit = space["bits"][host]
                        ranks = [x, axis - x] if bit else [x]
                        examples.setdefault(k, {"cut": c, "low": low, "host": host, "ranks": ranks,
                                                "rows": rows, "combination": proof})
                        continue
                    meter.event("literal-source-target-reconstruction", 32_768, (axis, c, low, host))
                    witness = checked_witness(rec, logs, graph, original, labels, space, pinned,
                                              c, low, host, maps[host])
                    witness["source_dimension"] = space["dimension"]
                    witness["readiness_dimension"] = len(space["pairs"]) - len(basis)
                    emit_charged(meter, emit, {"event": "positive", "stage": stage, "first": first,
                                              "witness": witness})
                    tally["positive"] += 1
                    host_counts[host] += 1
                    key = (host, len(witness["pairs"]), witness["maximum_edge"] != witness["base_maximum_edge"])
                    if key not in useful:
                        useful[key] = (axis, c, low)
                    if stage == "P2":
                        emit_charged(meter, emit, {"event": "axis_finish", "stage": stage, "axis": axis,
                                                   "complete": False, "tally": tally,
                                                   "equations": digest.hexdigest(), "diagnostics": examples})
                        return {"status": "POSITIVE_STOP", "first": first, "witness": witness}
        for key in total:
            total[key] += tally[key]
        emit_charged(meter, emit, {"event": "axis_finish", "stage": stage, "axis": axis, "complete": True,
                                   "tally": tally, "equations": digest.hexdigest(), "diagnostics": examples})
    return {"status": "COMPLETE", "tally": total, "hosts": host_counts,
            "useful": [(host, count, moved, a, c, low) for (host, count, moved), (a, c, low)
                       in sorted(useful.items())]}


def p2_allowed(frame_kind, p1):
    return (frame_kind == "class_no_C" and p1["status"] == "COMPLETE"
            and p1["tally"]["positive"] == 0)


def record_literal_state(labels, names, seen):
    word = tuple(labels[v] for v in names)
    if word in seen:
        return False
    seen.add(word)
    return True


def p2(rec, logs, graph, cls, maps, labels, meter, emit):
    seen = set()
    visited = novel = legal = 0
    b = len(graph["edges"])
    words = tuple(graph["vertices"])
    for axis in axes(b):
        meter.frontier.pending.update(phase="P2-first-axis", axis=None, first_axis=axis,
                                      first_mask=None, second_axis=None, cut=None, low=None, host=None)
        meter.state("first-axis", axis)
        meter.event("first-source-space", 4096, axis)
        space = make_space(graph, labels, axis)
        for mask in range(1 << len(space["pairs"])):
            meter.frontier.pending.update(phase="P2-first-mask", axis=None, first_axis=axis,
                                          first_mask=mask, second_axis=None, cut=None, low=None, host=None)
            meter.state("first-mask", (axis, mask))
            meter.event("first-mask-equations-and-identity", 4096, (axis, mask))
            visited += 1
            if any(parity(row & mask) != rhs for row, rhs in space["source"]):
                emit_charged(meter, emit, {"event": "first_mask", "axis": axis, "mask": mask,
                                           "status": "ILLEGAL", "source_rows": space["source"]})
                continue
            legal += 1
            named = switched(labels, space, mask)
            seen_before = not record_literal_state(named, words, seen)
            emit_charged(meter, emit, {"event": "first_mask", "axis": axis, "mask": mask,
                                       "status": "DUPLICATE" if seen_before else "NEW", "labels": named,
                                       "source_rows": space["source"], "pairs": space["pairs"]})
            if seen_before:
                continue
            novel += 1
            meter.event("first-source-independent-check", 16384, (axis, mask))
            if not verify_certificate(graph, named)["valid"]:
                raise ValueError("first switched representative rejected")
            first = {"axis": axis, "mask": mask, "labels": named, "identity": identity(named)}
            tested = comparison(rec, logs, graph, cls, maps, named, labels, meter, emit, "P2", first)
            emit_charged(meter, emit, {"event": "second_menu", "first": first, "result": tested})
            if tested["status"] == "POSITIVE_STOP":
                return {"status": "POSITIVE_STOP", "mask_visits": visited, "legal_occurrences": legal,
                        "distinct_states": novel, "first": first, "witness": tested["witness"]}
    return {"status": "COMPLETE_NONFINDING", "mask_visits": visited, "legal_occurrences": legal,
            "distinct_states": novel}


def run(rec, meter, emit):
    meter.event("literal-frozen-original-validation", 1_000_000)
    logs = validate_roster(rec)
    frames = rec["frames"]
    if [f["kind"] for f in frames] not in (["class_no_C", "host_switch_R"], ["host_switch_R"]):
        raise ValueError("unregistered frame order")
    tally = []
    for idx, frame in enumerate(frames):
        meter.frontier.pending = {"frame": idx, "kind": frame["kind"], "phase": "bind"}
        meter.event("frame-and-rooted-operand-validation", 100_000, idx)
        graph, cls, maps = validate_frame(rec, frame, logs)
        labels = frame["labels"]
        emit_charged(meter, emit, {"event": "frame_start", "index": idx, "frame": frame})
        p1 = comparison(rec, logs, graph, cls, maps, labels, labels, meter, emit, "P1")
        admit = p2_allowed(frame["kind"], p1)
        emit_charged(meter, emit, {"event": "P2_gate", "frame": idx, "P1": p1, "released": admit})
        result = p2(rec, logs, graph, cls, maps, labels, meter, emit) if admit else {"status": "UNVISITED"}
        row = {"index": idx, "kind": frame["kind"], "P1": p1, "P2": result}
        tally.append(row)
        emit_charged(meter, emit, {"event": "frame_finish", **row})
    return tally
