"""Fixed D251 profiles and physical placements, with no allocation or label code."""

from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

from research.d242_binary_interior_kernel.originals import canonical, identity, original


HERE = Path(__file__).resolve().parent
FREE = (("L1", "H1"), ("L3", "H3"), ("L4", "H4"))


def name(side, index):
    return f"b:{side}:{index}"


def case(identifier, left, right, pairs, route, *, p=5, t=7, log=None, singles=None):
    profile = [[p], left, right, [t]]
    used = {1: set(), 2: set()}
    roles = {"L5": "b:3:0"}
    for (s, i, j), pair in zip(pairs, FREE, strict=True):
        if i == j or {i, j} & used[s]:
            raise ValueError("repeated fixed core pair name")
        used[s].update((i, j))
        roles.update(zip(pair, (name(s, i), name(s, j)), strict=True))
    for s, count in ((1, 1), (2, 3)):
        spare = sorted(set(range(len(profile[s]))) - used[s], key=lambda i: (profile[s][i], i))
        chosen = spare[:count] if singles is None else singles[s-1]
        if not set(chosen) <= set(spare) or len(set(chosen)) != count:
            raise ValueError("fixed compulsory names outside remaining side")
        ordered = sorted(chosen, key=lambda i: (-profile[s][i], i))
        roles.update(zip(("L2",) if s == 1 else ("H5", "L6", "L7"),
                         (name(s, i) for i in ordered), strict=True))
        used[s].update(chosen)
    cap = [[name(s, i) for i in range(len(profile[s])) if i not in used[s]] for s in (1, 2)]
    if sum(map(len, cap)) != 7 or len(cap[0]) % 2 != 1 or len(cap[1]) % 2 != 0:
        raise ValueError("wrong fixed cap side cardinalities")
    restore = []
    if log is not None:
        side, quota = log
        start = len(profile[side])
        profile[side] = profile[side] + [quota] * 8
        restore = [[name(side, i), name(side, i+1)] for i in range(start, start+8, 2)]
    forward = original(profile)
    reversal = original(profile[::-1])
    if len(forward["vertices"]) > 512:
        raise ValueError("fixed order ceiling")
    return {"id": identifier, "route": route, "original": forward, "reversal": reversal,
            "identities": [identity(forward), identity(reversal)],
            "core_roles": roles, "free_pairs": pairs, "cap_names": cap, "restore": restore}


def roster():
    for cl in range(7):
        s_left = min(cl, 3)
        profiles = {1: [3, 1], 2: [9, 3, 3]}
        pairs = []
        demands = [(1, 9), (9, 1), (9, 1)] if cl == 0 else [(3, 9), (9, 3), (9, 5)]
        for k, pair in enumerate(demands):
            side = 1 if k < s_left else 2
            start = len(profiles[side])
            profiles[side].extend(pair)
            pairs.append((side, start, start+1))
        profiles[1].extend([1] * (2*(cl-s_left)))
        profiles[2].extend([1] * (2*(6-cl-(3-s_left))))
        yield case(f"bank-CL{cl}", profiles[1], profiles[2], pairs, "bank",
                   singles=[[0], [0, 1, 2]])

    yield case("unsaturated-left-equality", [9,9,1,3,1,5,7,5], [1,3,1,3,1,5,7,5,7],
               [(1,2,3),(2,1,0),(2,3,2)], "adjacent")

    for saturated in (1, 2):
        other = 3-saturated
        for capacity in (0, 1, 2):
            base = [9]*(capacity+1) + [1]*(capacity+saturated)
            names = {saturated: base}
            for mode in (("B", "A") if capacity == 2 else ("base",)):
                if capacity == 2 and mode == "B":
                    names[other] = [5] + [1]*(8+other)
                    pairs = [(saturated,3,0),(saturated,1,4),(other,0,1)]
                    route = "bank"
                else:
                    reserve = 2-capacity if capacity < 2 else 0
                    size = 2*(6-capacity) + other+1
                    small = (5,7) if other == 2 and capacity < 2 else (1,3)
                    names[other] = [9]*reserve + [small[i % 2] for i in range(size-reserve)]
                    # The retained mask raises H1, L3 and L4, one at each pair.
                    pairs = [(other,reserve,reserve+1),(other,reserve+3,reserve+2),
                             (other,reserve+5,reserve+4)]
                    route = "adjacent"
                yield case(f"sat-{saturated}-C{capacity}-{mode}", names[1], names[2], pairs, route)

    yield case("restore-P1", [1,1], [1]*15, [(2,0,1),(2,2,3),(2,4,5)], "adjacent", log=(2,1))
    yield case("restore-P3", [1]*12 + [3,3], [1,1,1], [(1,0,1),(1,2,3),(1,4,5)],
               "adjacent", log=(1,3))


def main():
    wall, cpu = perf_counter(), process_time()
    cases = list(roster())
    if len(cases) != 18 or len({x["id"] for x in cases}) != 18:
        raise ValueError("frozen roster cardinality")
    raw = canonical({"schema": "lcl.d251.fixed-originals.v1", "cases": cases}) + b"\n"
    if len(raw) > 1_000_000:
        raise ValueError("fixed target output ceiling")
    with (HERE / "ORIGINALS.json").open("xb") as stream:
        stream.write(raw)
    print(json.dumps({"bytes": len(raw), "sha256": sha256(raw).hexdigest(), "originals": 18, "reversals": 18,
                      "max_order": max(len(x["original"]["vertices"]) for x in cases),
                      "cpu_seconds": process_time()-cpu, "wall_seconds": perf_counter()-wall}))


if __name__ == "__main__":
    main()
