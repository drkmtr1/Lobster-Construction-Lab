"""Prepare frozen targets and exact operands for the symbolic D250 proof."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT / "evidence/validation/D249_ANCHOR_RELOCATION/ORIGINALS.json"
MANIFEST_SHA = "5c11bb17c2167e7a25849f60aaf1fdbadf8777263be008f28564a3259578c442"
FREE = ("L1", "H1", "L3", "H3", "L4", "H4")
RAISED = {"d": ("L3", "L4"), "s": ("L3", "H3"), "f": ("L3", "H3", "L4", "H4")}
UNIT = (1, 1, 1, 1, 1)
EVENTS = 0

A = {
    "d": "LL L4 2 1; LL L4 4 3; LL L6 3 0; LU H3 0 3; LU H4 1 5; UL H1 3 2;"
         "UU L7 2 6; UU L3 0 0; UU L3 1 1; UU L3 8 8; UU L1 4 2; UU L2 5 4; UU L4 6 7",
    "s": "LL L4 2 1; LL L6 3 0; LU H3 0 3; LU H3 4 7; LU H4 1 5; UL H3 5 2; UL H1 4 3;"
         "UU L3 0 0; UU L3 1 1; UU L3 8 8; UU L7 2 6; UU L2 3 2; UU L1 6 4",
}
A["f"] = A["s"].replace("UU L3 8 8", "UU L3 10 10") + "; LU H4 5 9; UL H4 8 4; LL L4 6 5; UU L4 7 8"
B = {
    "d": "LL L4 2 1; LL L4 4 3; LL L3 0 0; LL L1 3 5; LL L2 5 6; LL L5 6 4; LU H4 1 5; UL H1 3 2;"
         "UU L3 0 0; UU L3 6 6; UU L4 1 2; UU L2 2 1; UU L2 4 3; UU L2 5 4",
    "s": "LL L4 2 1; LL L1 4 6; LL L2 1 2; LL L5 6 4; LL L3 5 5; LU H4 0 4; LU H3 3 6; UL H1 1 0;"
         "UL H3 6 3; UU L3 0 0; UU L3 5 5; UU L2 2 1; UU L2 3 2; UU L2 4 3",
    "f": "LL L4 2 1; LL L1 4 6; LL L1 5 7; LL L2 1 2; LL L5 7 5; LL L3 8 8; LU H4 0 4;"
         "LU H3 3 6; LU H1 6 7; UL H1 1 0; UL H1 5 4; UL H3 6 3; UU L3 0 0; UU L3 8 8;"
         "UU L1 7 5; UU L2 2 1; UU L2 3 2; UU L2 4 3",
}
C = {
    "s": ("L3 2 1; L3 3 2; H3 4 4; H3 5 3; H5 0 6; H5 1 5; H5 6 0", [6, 3]),
    "f": ("L1 1 2; L1 3 4; L3 2 1; L3 8 7; H1 5 9; H1 6 8; H3 7 5; H3 9 3;"
          "H5 0 10; H5 4 6; H5 10 0", [8, 5]),
}
OLD_TRIPLE = {
    3: ("L1 9 11; L3 0 0; L3 6 6; L3 14 14; L5 10 8; L6 8 5; L7 13 9;"
        "H1 3 10; H3 4 7; H4 7 3; H5 5 4", (1, 11, 12)),
    5: ("L1 12 14; L3 0 0; L3 7 7; L3 16 16; L5 15 13; L6 13 10; L7 10 6;"
        "H1 4 11; H3 5 8; H4 9 3; H5 6 5", (1, 3, 8, 11, 14)),
    7: ("L1 9 11; L3 0 0; L3 8 8; L3 18 18; L5 12 10; L6 10 7; L7 17 13;"
        "H1 5 12; H3 6 9; H4 11 3; H5 7 6", (1, 3, 4, 13, 14, 15, 16)),
}
SAME_TAILS = {
    3: "UL H4 8 4; UL H3 6 3; UU L1 4 2; UU L2 2 1; UU L2 5 4; UU L5 1 3; UU L6 7 10; UU L7 3 7",
    5: ("UL H4 7 3; UL H3 8 5; UU L1 5 3; UU L2 2 1; UU L2 3 2; UU L2 6 5;"
        "UU L5 9 11; UU L6 1 4; UU L7 4 8"),
    7: ("UL H4 7 3; UL H3 9 6; UU L1 8 6; UU L2 2 1; UU L2 3 2; UU L2 4 3; UU L2 5 4;"
        "UU L5 10 12; UU L6 6 9; UU L7 1 5"),
}
SAME_EXCEPTION = (
    "LL L4 2 1; LL L3 3 3; LL L6 5 2; LL L7 4 0; LU H1 0 1; LU H3 1 4; LU H3 6 9; LU H5 7 12;"
    "UL H3 7 4; UL H4 9 5; UU L3 0 0; UU L3 10 10; UU L1 4 2; UU L2 6 5; UU L5 1 3;"
    "UU L6 5 8; UU L6 8 11; UU L7 2 6; UU L7 3 7"
)


def charge(n=1):
    global EVENTS
    EVENTS += n
    if EVENTS > 200_000:
        raise ValueError("fixed preparation event bound")


def read(path):
    raw = path.read_bytes()
    charge(1 + len(raw) // 32)
    return raw


def digest(raw):
    return sha256(raw).hexdigest()


def parse(text):
    words = [item.split() for item in text.strip().split(";")]
    charge(len(words))
    return [(*w[:-2], int(w[-2]), int(w[-1])) for w in words]


def save(name, doc):
    raw = (json.dumps(doc, sort_keys=True, separators=(",", ":")) + "\n").encode()
    charge(1 + len(raw) // 32)
    with (HERE / name).open("xb") as file:
        file.write(raw)
    return {"bytes": len(raw), "sha256": digest(raw)}


def case_plan():
    pairs = tuple(zip(FREE[::2], FREE[1::2], strict=True))
    physical = {}
    for kind, high in RAISED.items():
        for side in product((0, 1), repeat=3):
            x = sum((h in high) for pair, bit in zip(pairs, side, strict=True) if bit for h in pair)
            key = (sum(side), x, len(high) - x)
            physical.setdefault(key, (kind, side))
    missing = {
        (0, 0, 2), (1, 0, 2), (1, 1, 1), (1, 2, 0), (2, 0, 2), (2, 1, 1),
        (2, 2, 0), (3, 2, 0), (1, 0, 4), (2, 4, 0),
    }
    for key in sorted(missing):
        kind, side = physical[key]
        yield "physical-" + "".join(map(str, key)), UNIT, side, kind, "A", 0
    for kind in RAISED:
        yield f"A-wide-{kind}", (3, 11, 3, 3, 3), (0, 1, 1), kind, "A", 0
        yield f"shift-{kind}", UNIT, (1, 0, 1), kind, "A", 1
        for tag, comp in (
            ("q9-v1", (9, 1, 1, 1, 3)), ("q9-v3-axis", (9, 3, 1, 1, 1)),
            ("q9-v3-ray", (9, 3, 1, 1, 5)), ("dominant", (17, 3, 3, 1, 1)),
        ):
            yield f"B-{tag}-{kind}", comp, (1, 1, 0), kind, "B", 0
        for family, (q, b) in enumerate(((9, 1), (13, 3)), start=1):
            for t in (1, 5):
                yield f"C-{family}-t{t}-{kind}", (q, 3, 3, b, t), (0, 1, 0), kind, "C", 0
        for q, a, b in ((3, 1, 1), (5, 1, 1), (7, 1, 1), (1, 3, 3)):
            for stage, (v, t) in enumerate(((a, 1), (5, 5))):
                yield f"calibrated-q{q}-{stage}-{kind}", (q, v, a, b, t), (1, 0, 0), kind, "literal", 0
    yield "shift-twice", UNIT, (1, 1, 1), "d", "A", 2


def raised(kind, route):
    if route in ("B", "C") and kind == "f":
        return ("L1", "H1", "L3", "H3")
    if route == "C" and kind == "d":
        return ("L1", "L3")
    return RAISED[kind]


def targets():
    return {name: {"comp": list(comp), "side": list(side), "raised": list(raised(kind, route)), "shift": shift}
            for name, comp, side, kind, route, shift in case_plan()}


def parents():
    raw = read(PREVIOUS)
    if digest(raw) != MANIFEST_SHA:
        raise ValueError("retained D249 source inventory identity")
    hashes = json.loads(raw)["sources"]
    names = (
        "evidence/validation/D246_FREE_PAIR_AND_COMPULSORY_SINGLE/fixed_check.py",
        "evidence/validation/D247_SHARED_HIGH_RESERVOIR/fixed_check.py",
        "evidence/validation/D248_BALANCED_RESERVOIR/fixed_check.py",
    )
    modules = []
    for name in names:
        raw = read(ROOT / name)
        if digest(raw) != hashes[name]:
            raise ValueError("retained fixed construction identity")
        ns = {"__name__": "d250_fixed_parent", "__file__": str(ROOT / name)}
        exec(compile(raw, str(ROOT / name), "exec"), ns)
        ns["charge"] = charge
        modules.append(ns)
    return modules, {name: hashes[name] for name in names}


def raw_to_tags(core, cut):
    maximum = len(core) - 1
    i, w = cut
    return [("LU"[int(x >= i)] + "LU"[int(y >= w)], h,
             maximum - x if x >= i else x, maximum - y if y >= w else y) for h, x, y in core]


def untag(core, i):
    maximum = 2 * i + 2
    return [(h, maximum - x if tag[0] == "U" else x, maximum - y if tag[1] == "U" else y)
            for tag, h, x, y in core]


def calibrated_seed(api, d247, q, kind):
    if q == 1 and kind == "d":
        # D248's odd reflection, with four fixed f→e conversions.
        i, w, gap = 4, 2, 8
        carry = [(h, x + gap * (x >= i), y + gap * (y >= w)) for h, x, y in api["UNIT_SHARED"]
                 if (h, x, y) != ("H5", 3, 2)]
        middle = d247["converted_reflection"](gap + 1,
                    [("L6", 2, 8), ("L7", 4, 7), ("L3", 1, 6), ("L4", 3, 5)], -1)
        return carry + [(h, 3 + x, 2 + y) for h, x, y in middle], [8, 6]
    if kind == "d":
        text, inputs = OLD_TRIPLE[q]
        base = parse(text) + [("L4", 2, 1)] + [("L2", x, x + 1) for x in inputs]
        i = (len(base) - 3) // 2
        tagged = raw_to_tags(base, (i, i - 2))
        tagged.remove(("LU", "H5", i - 1, i + 4))
        tagged.extend((("LU", "H5", i, i + 5), ("LL", "L4", i - 1, i - 2),
                       ("UU", "L4", i + 3, i + 4)))
        i += 1
    elif q == 1:
        i = 8
        tagged = parse(SAME_EXCEPTION)
    else:
        i = (q + 11) // 2
        tagged = parse(SAME_TAILS[q]) + [
            ("LL", "L4", 2, 1), ("LL", "L3", 0, 0), ("LL", "L2", 1, 2),
            ("LU", "H1", i - 3, i - 2), ("LU", "H3", i - 4, i - 1),
            ("LU", "H3", i - 2, i + 1), ("LU", "H5", i - 1, i + 4),
            ("UU", "L3", 0, 0), ("UU", "L3", i + 2, i + 2),
        ]
        tagged.extend(("LL", "L2", x, x + 1) for x in range(3, 3 + (q - 3) // 2))
    if kind == "f":
        tagged.remove(("LU", "H5", i - 1, i + 4))
        tagged.extend((("LU", "H5", i + 1, i + 6), ("LL", "L4", i - 1, i - 2),
                       ("LU", "H4", i, i + 4), ("UL", "H4", i + 3, i - 1),
                       ("UU", "L4", i + 4, i + 5)))
        i += 2
    return untag(tagged, i), [i, i - 2]


def closed_base(api, d247, comp):
    q, v, a, b, t = comp
    if q != 9:
        middle, blocks, _ = d247["midpoint"](api, q - 3 * (a - 1) - 4 * (b - 1), t, v)
        blocks = [d247["dominant_block"](6)] * ((a - 1) // 2) + blocks
    elif v == 3 and t == 1:
        middle = parse("L6 3 0; L7 10 6; H3 5 2; H5 1 4; H5 0 5; H5 4 1")
        middle += [("L2", x, x + 1) for x in (2, 6, 7, 8, 9)]
        blocks = []
    else:
        middle, cut = d247["nine_midpoint"](api), (4, 2)
        blocks = []
        if v == 1:
            middle = api["add_right"](middle, cut, t - 1)
        else:
            middle = api["add_right"](middle, cut, 2)
            middle, _ = d247["shared"](api, middle, cut, {"L5": t - 3}, v - 1)
    return d247["stitch"](api, middle, blocks)


def raw_center(kind, t):
    if kind in C:
        rows, cut = C[kind]
        return parse(rows), cut
    r = (t - 1) // 2
    width = 2 * r + 7
    hosts = ["H5"] * width
    weights = list(range(width - 1, -1, -1))
    exchanges = [("L1", 0, width - 2), ("L3", 1, width - 1)]
    exchanges += [("L5", j, width + 2 - j) for j in range(5, r + 5)]
    for host, i, j in exchanges:
        hosts[i] = hosts[j] = host
        weights[i], weights[j] = weights[j], weights[i]
    return [(h, i, w) for i, (h, w) in enumerate(zip(hosts, weights, strict=True))], None


def operands():
    if not (HERE / "ORIGINALS.json").is_file():
        raise ValueError("independent original freeze required first")
    (api, d247, d248), hashes = parents()
    cases = {}
    for name, comp, side, kind, route, shift in case_plan():
        q, v, a, b, t = comp
        if route == "A":
            base = api["UNIT_SHARED"]
            if comp != UNIT:
                pairs = d248["packed_map"]((q, v, a, b), "even")
                base, cut = d248["reservoir"](api, (q, v, a, b), "even", pairs)
                base = api["add_right"](base, cut, t - 1)
            data = {"base": base, "rows": parse(A[kind])}
        elif route == "B":
            data = {"base": closed_base(api, d247, comp), "rows": parse(B[kind])}
        elif route == "C":
            base, old_cut = d248["raw_bands"]((q, v, a, b))
            rows, cut = raw_center(kind, t)
            data = {"base": base, "u": old_cut[0] - 3, "rows": rows}
            if cut is not None:
                data["cut"] = cut
        else:
            rows, cut = calibrated_seed(api, d247, q, kind)
            data = {"rows": rows, "cut": cut, "growth": [v, t]}
        cases[name] = {"route": route} | data
        charge(1 + len(data["rows"]) + len(data.get("base", ())))
    print(json.dumps({"sources": hashes, "route_counts": dict(Counter(x["route"] for x in cases.values()))}))
    return cases


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("targets", "operands"))
    mode = parser.parse_args().mode
    start, cpu = perf_counter(), process_time()
    data = targets() if mode == "targets" else operands()
    result = save(mode.upper() + ".json", {"schema": f"d250.fixed.{mode}.v1", "cases": data})
    print(json.dumps(result | {"cases": len(data), "events": EVENTS, "cpu": process_time() - cpu,
                               "wall": perf_counter() - start}))


if __name__ == "__main__":
    main()
