"""Retained named certificate readback and exact B/D independent comparison."""

from collections import Counter
from itertools import combinations, islice, permutations
from math import factorial

from comparator345 import (CAPS, HEADER, ComparatorStop, _classify, _nested_intervals,
                           _physical_core, _resource_alphabet, _word_ordinal, compare_case)
from fiber import read, require, save, sha, verifier


def audit(scratch, out, originals, limits):
    totals = dict.fromkeys(CAPS, 0)
    compared, unavailable = {}, {}
    certificates = 0
    stopped = None
    checker = verifier()
    summary = read(scratch / "DISCOVERY_RESULT.json")

    def charge(counters):
        if any(totals[key] + value > limits[key] for key, value in counters.items()):
            raise ComparatorStop("audit_review_limit", dict.fromkeys(CAPS, 0))
        for key, value in counters.items():
            totals[key] += value

    try:
        for row in originals:
            key = row["id"]
            outcome = next(z for z in summary["rows"] if z["id"] == key)
            if outcome["status"] in ("UNVISITED", "INCOMPLETE_UNSEALED"):
                unavailable[key] = outcome["status"]
                continue
            loc = scratch / ("science-" + key)
            r = read(loc / "receipt.json")
            z = read(loc / "result.json")
            require(sha(loc / "result.json") == r["result_sha256"] == outcome["result_sha256"] and
                    sha(loc / "primary.bin") == r["trace_sha256"] == z["trace_sha256"] and
                    sha(loc / "ranks.bin") == r["rank_sha256"] == z["rank_sha256"] and
                    r["returncode"] == 0 and r["worker_drain"]["job"]["active"] == 0 and
                    not r["worker_drain"]["pids"], "AUDIT_NATIVE_BINDING")
            trace = (loc / "primary.bin").read_bytes()
            ranks = (loc / "ranks.bin").read_bytes()
            require(len(ranks) == z["counts"]["ranks"] and len(trace) == z["trace_bytes"], "AUDIT_BYTE_COUNT")
            obs = len(ranks) + z["counts"]["frames"] + z["counts"]["maps"]
            charge({"observations": obs, "events": 100 * obs + 10000 * len(z["witnesses"])})
            physical, names, edges, leaves, quota = _physical_core(row)
            m = len(physical["edges"])
            used = {}
            tally, frame_counts = Counter(), Counter()
            i = 0
            while i < len(trace):
                if (out / "stop.request").exists():
                    raise ComparatorStop("native_stop", dict.fromkeys(CAPS, 0))
                ri, fi, num, ff = HEADER.unpack_from(trace, i)
                i += HEADER.size
                require((ri, fi) not in used and ri < len(ranks) and ranks[ri] == 1 and i + num <= len(trace),
                        "AUDIT_FRAME_HEADER")
                data = trace[i:i + num]
                used[ri, fi] = data
                i += num
                any_flag = 0
                for flag in data:
                    require(flag in (0, 1, 3, 5, 15), "AUDIT_MAP_BITS")
                    any_flag |= flag
                require(any_flag == (ff & 127), "AUDIT_FRAME_BITS")
                tally.update(data)
                if not ff & 128:
                    frame_counts[ff] += 1
            require(len(used) == z["counts"]["frames"] and sum(ranks) == z["nested_ranks"] and
                    sum(tally.values()) == z["counts"]["maps"] and sum(frame_counts.values()) == z["complete_frames"] and
                    all(tally[int(f)] == n for f, n in z["classification"].items()) and
                    all(frame_counts[int(f)] == n for f, n in z["frame_classes"].items()), "AUDIT_COUNTS")
            for code, w in z["witnesses"].items():
                h = w["labels"]
                require(checker.verify_certificate(row["original"], h)["valid"] and
                        checker.verify_certificate(row["reverse"], w["reverse"])["valid"] and
                        {row["reversal"][u]: x for u, x in h.items()} == w["reverse"] and
                        [abs(h[u] - h[v]) for u, v in physical["edges"]] == w["weights"],
                        "AUDIT_NAMED_WITNESS")
                coords = tuple(h[u] for u in names)
                owner = {h[x]: i for i, group in enumerate(leaves) for x in group}
                free, weights, bands, signs = _resource_alphabet(coords, _nested_intervals(coords, edges), m)
                word = tuple(owner[x] for x in free)
                at = {d: i for i, d in enumerate(weights)}
                perm = tuple(at[abs(x - coords[u])] for x, u in zip(free, word))
                ordinal = w["cursor"]
                rank = next(islice(permutations(range(len(names))), ordinal["rank"], None))
                valid_coords = (c for c in combinations(range(m + 1), len(names)) if c[0] == 0 or c[-1] == m)
                levels = next(islice(valid_coords, ordinal["frame"], None))
                host_rank = _word_ordinal(word, quota, tuple(map(factorial, range(len(word) + 1))))
                require(tuple(levels[j] for j in rank) == coords == tuple(w["coordinates"]) and
                        host_rank == ordinal["map"] and list(free) == w["free"] and
                        [names[u] for u in word] == w["hosts"] and
                        used[ordinal["rank"], ordinal["frame"]][host_rank]
                        == int(code) == _classify(free, weights, bands, signs, coords, perm, word),
                        "AUDIT_WITNESS_CLASS")
                span = _nested_intervals(coords, edges)
                want = {}
                for idx, x in enumerate(free):
                    target, color = perm[idx], word[idx]
                    j, l = bands[idx], bands[target]
                    if j < len(span) and l < len(span):
                        offset_j = span[j - 1][0] if j else 0
                        offset_l = span[l - 1][0] if l else 0
                        delta = weights[target] - offset_l - weights[idx] + offset_j
                    else:
                        require(j == l and idx == target, "AUDIT_EXTERIOR_CYCLE")
                        delta = 0
                    want[x] = [x, free[target], names[color], j, l, delta,
                               signs[idx] == (1 if x > coords[color] else -1)]
                got = {}
                for sequence in w["cycles"]:
                    require(sequence and all(a[1] == b[0] for a, b in zip(sequence, sequence[1:] + sequence[:1])),
                            "AUDIT_CYCLE_CLOSURE")
                    for arc in sequence:
                        require(arc[0] not in got, "AUDIT_CYCLE_DUPLICATE")
                        got[arc[0]] = arc
                require(want == got, "AUDIT_CYCLE_WORD")
                certificates += 1
            if key in ("B", "D") and z["status"] == "PROVISIONAL_COMPLETE":
                compared[key] = compare_case(row, trace, ranks,
                                             limits={k: limits[k] - totals[k] for k in CAPS},
                                             should_stop=(out / "stop.request").exists)
                charge(compared[key]["counts"])
                require(compared[key]["verified_trace_sha256"] == r["trace_sha256"], "AUDIT_RECONSTRUCTED_DIGEST")
            elif key in ("B", "D"):
                unavailable[key] = "partial primary trace"
    except ComparatorStop as error:
        charge(error.counts)
        stopped = str(error)
    result = {"id": "comparison", "status": "INCOMPLETE" if stopped else "REVIEW_COMPLETE", "counts": totals,
              "comparators": compared, "unavailable": unavailable, "witness_pairs": certificates, "reason": stopped}
    save(out / "result.json", result)
