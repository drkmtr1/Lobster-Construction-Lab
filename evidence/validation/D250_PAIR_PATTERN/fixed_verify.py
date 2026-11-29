"""Freeze named D250 controls and verify exact, predetermined operands."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time


ROOT = Path(__file__).resolve().parents[3]
D249 = "evidence/validation/D249_ANCHOR_RELOCATION/fixed_check.py"
D246 = "evidence/validation/D246_FREE_PAIR_AND_COMPULSORY_SINGLE/fixed_check.py"
CAP = "evidence/runs/d242-binary-interior-kernel-001/candidate-000.json"
CHECKER = "lcl/verify.py"
SOURCE_DIGESTS = {
    D249: "209f6a07fcfc35898dbf80d49aedfcf55e20d72dc3182563449373508be20f12",
    D246: "e6119fdd55a09c8d11f4939827f9970748a39520581d8ae655cd64bf7d3423b9",
    CAP: "661a5e8c5a29c2b0de8c47c50d65cbd2738bff4f714a6d48117c579dd0a6a74b",
    CHECKER: "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909",
}
FREE = ("L1", "H1", "L3", "H3", "L4", "H4")
COMPULSORY = ("L2", "H5", "L6", "L7", "L5")
HOSTS = frozenset(FREE + COMPULSORY)
MAX_CASES = 72
MAX_ORDER = 72
MAX_EVENTS = 1_000_000
MAX_EVIDENCE_BYTES = 8 * 1024 * 1024
EVENTS = 0


def charge(amount=1):
    global EVENTS
    EVENTS += amount
    if EVENTS > MAX_EVENTS:
        raise ValueError("fixed verification event limit")


def digest(raw):
    return sha256(raw).hexdigest()


def read(path):
    with path.open("rb") as file:
        raw = file.read(MAX_EVIDENCE_BYTES + 1)
    if len(raw) > MAX_EVIDENCE_BYTES:
        raise ValueError("fixed input byte limit")
    charge(1 + len(raw) // 32)
    return raw


def json_bytes(value):
    return (json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n").encode()


def write(path, value):
    raw = json_bytes(value)
    if len(raw) > MAX_EVIDENCE_BYTES:
        raise ValueError("fixed evidence byte limit")
    charge(1 + len(raw) // 32)
    with path.open("xb") as file:
        file.write(raw)
    return {"bytes": len(raw), "sha256": digest(raw)}


def object_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key")
        out[key] = value
    return out


def json_read(raw):
    return json.loads(raw, object_pairs_hook=object_pairs)


def source_namespace(name, raw):
    path = str(ROOT / name)
    symbols = {"__name__": "d250_frozen_helper", "__file__": path}
    exec(compile(raw, path, "exec"), symbols)
    symbols["charge"] = charge
    return symbols


def helpers():
    raw = {name: read(ROOT / name) for name in SOURCE_DIGESTS}
    if {name: digest(data) for name, data in raw.items()} != SOURCE_DIGESTS:
        raise ValueError("accepted source identity")
    api = source_namespace(D246, raw[D246])
    named = source_namespace(D249, raw[D249])
    cap_rows = json_read(raw[CAP])["rows"]

    def retained_unit_cap(candidate):
        if candidate != 0:
            raise ValueError("fixed unit cap source")
        return cap_rows

    api["retained"] = retained_unit_cap
    return raw, api, named


def exact_fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() <= set(required) | set(optional):
        raise ValueError("fixed schema fields")


def target_cases(doc):
    exact_fields(doc, ("cases",), ("schema",))
    cases = doc["cases"]
    if not isinstance(cases, dict) or not 1 <= len(cases) <= MAX_CASES:
        raise ValueError("fixed case count")
    if any(not key or len(key) > 80 for key in cases):
        raise ValueError("fixed case identity")
    return cases


def case_spec(case):
    exact_fields(case, ("comp", "side", "raised"), ("shift",))
    comp, side, raised = case["comp"], case["side"], case["raised"]
    shift = case.get("shift", 0)
    if (not isinstance(comp, list) or len(comp) != 5
            or any(type(x) is not int or x < 1 or x % 2 != 1 for x in comp)
            or not comp[1] >= comp[2] >= comp[3]):
        raise ValueError("canonical integer compulsory demands")
    if not isinstance(side, list) or len(side) != 3 or any(type(x) is not int or x not in (0, 1) for x in side):
        raise ValueError("exact physical side assignment")
    if (not isinstance(raised, list) or any(h not in FREE for h in raised)
            or len(set(raised)) != len(raised)):
        raise ValueError("exact raised free hosts")
    if type(shift) is not int or shift < 0:
        raise ValueError("common free shift")
    counts = Counter(dict(zip(COMPULSORY, comp, strict=True)))
    counts.update({h: 1 + 2 * (h in raised) for h in FREE})
    if sum(counts.values()) + 12 * shift + 31 > MAX_ORDER:
        raise ValueError("frozen named order limit")
    return comp, side, counts, shift


def physical_profile(named, comp, side, counts):
    left, right = named["places"](counts, side)
    return named["profile"](comp, [counts[h] for h in left], [counts[h] for h in right])


def freeze(targets_path, output_path):
    raw = read(targets_path)
    _, api, named = helpers()
    cases = {}
    for key, case in target_cases(json_read(raw)).items():
        comp, side, counts, shift = case_spec(case)
        counts.update({h: 2 * shift for h in FREE})
        profile = physical_profile(named, comp, side, counts)
        profiles = [profile, profile[::-1]]
        graphs = [api["graph"](candidate) for candidate in profiles]
        charge(sum(len(graph["vertices"]) for graph in graphs))
        cases[key] = {"spec": case, "profiles": profiles, "ids": [api["graph_id"](g) for g in graphs]}
    output = {"schema": "d250.frozen.named.v1", "spec_sha256": digest(raw),
              "sources": SOURCE_DIGESTS, "cases": cases}
    return write(output_path, output) | {"cases": len(cases)}


def rows(value, bound, tagged=False):
    if not isinstance(value, list) or len(value) > bound:
        raise ValueError("fixed operand row bound")
    checked = []
    for row in value:
        if not isinstance(row, list) or len(row) != 3 + tagged:
            raise ValueError("fixed operand row schema")
        if tagged and row[0] not in ("LL", "LU", "UL", "UU"):
            raise ValueError("fixed tagged row")
        host, x, y = row[-3:]
        if not isinstance(host, str) or host not in HOSTS or type(x) is not int or type(y) is not int:
            raise ValueError("fixed row host or coordinate")
        checked.append(tuple(row))
    charge(len(checked))
    return checked


def expected_core(api, candidate, demands):
    width = len(candidate)
    if api["normalized"](candidate, width) != demands or width != sum(demands.values()):
        raise ValueError("exact fixed core quota")
    if not {("L4", 2, 1), ("L3", width - 1, width - 1)} <= set(candidate):
        raise ValueError("exact fixed core anchor")


def reflected(rows, maximum):
    return [(h, maximum - x if tag[0] == "U" else x, maximum - y if tag[1] == "U" else y)
            for tag, h, x, y in rows]


def complete_indices(carry, replacement):
    quota = Counter(h for h, _, _, _ in carry)
    quota.update(h for h, _, _ in replacement)
    used = defaultdict(set)
    for h, _, _, terminal in carry:
        if not 0 <= terminal < quota[h] or terminal in used[h]:
            raise ValueError("carried terminal identity")
        used[h].add(terminal)
    available = {h: iter(sorted(set(range(n)) - used[h])) for h, n in quota.items()}
    width = sum(quota.values())
    anchors = {("L4", 2, 1), ("L3", width - 1, width - 1)}
    additions = sorted(replacement, key=lambda row: (row not in anchors, row))
    indexed = carry + [(h, x, y, next(available[h])) for h, x, y in additions]
    if not {(h, x, y, 0) for h, x, y in anchors} <= set(indexed):
        raise ValueError("exact S2 anchor terminal indices")
    return indexed


def tagged_cover(candidate, inputs, weights):
    if (Counter((tag[0], x) for tag, _, x, _ in candidate)
            != Counter((side, x) for side in inputs for x in inputs[side])
            or Counter((tag[1], y) for tag, _, _, y in candidate)
            != Counter((side, y) for side in weights for y in weights[side])):
        raise ValueError("exact tagged row inventories")
    for tag, host, x, y in candidate:
        k = int(host[1:])
        observed, demanded = {
            "LL": (y - x, 3 - k),
            "UU": (x - y, 3 - k),
            "LU": (y - x, k),
            "UL": (x - y, k),
        }[tag]
        if (tag[0] == tag[1]) != (host[0] == "L") or observed != demanded:
            raise ValueError("fixed tagged equation")


def checked_base(api, obj, demands, t=None):
    base = rows(obj, MAX_ORDER)
    counts = demands.copy()
    counts.update({h: 1 - counts[h] for h in FREE})
    if t is not None:
        counts["L5"] = t
    expected_core(api, base, counts)
    return base


def corner_transport(base, replacement, growth):
    maximum = len(base) - 1
    removed = {
        ("H3", 0, maximum - 3), ("H1", 1, maximum - 2), ("H4", maximum - 4, 0),
        ("L4", 2, 1), ("L1", maximum - 6, maximum - 4),
        ("L6", maximum - 3, maximum - 6), ("L2", maximum - 2, maximum - 1),
        ("L7", maximum - 1, maximum - 5), ("L3", maximum, maximum),
    }
    if not removed <= {(h, x, y) for h, x, y, _ in base}:
        raise ValueError("required nine-corner source")
    tagged_cover(replacement, {"L": range(growth + 3), "U": set(range(growth + 5)) | {growth + 6}},
                 {"L": range(growth + 2), "U": range(growth + 7)})
    carry = [(h, x + growth, y + growth, terminal)
             for h, x, y, terminal in base if (h, x, y) not in removed]
    return complete_indices(carry, reflected(replacement, maximum + 2 * growth))


def prefix_transport(api, base, replacement, growth):
    maximum = len(base) - 1
    old_tags = [("LU"[a] + "LU"[b], h, x, y) for h, a, x, b, y in api["PREFIX"]]
    old_tags.extend((("LL", "L4", 2, 1), ("UU", "L3", 0, 0)))
    removed = set(reflected(old_tags, maximum))
    if not removed <= {(h, x, y) for h, x, y, _ in base}:
        raise ValueError("required closed-prefix source")
    both = {"L": range(5 + growth), "U": range(5 + growth)}
    tagged_cover(replacement, both, both)
    carry = [(h, x + growth, y + growth, terminal)
             for h, x, y, terminal in base if (h, x, y) not in removed]
    return complete_indices(carry, reflected(replacement, maximum + 2 * growth))


def cut_shift(allocation, cut, width, delta):
    if (not isinstance(cut, list) or len(cut) != 2 or any(type(x) is not int for x in cut)
            or not 0 < cut[1] < cut[0] < width):
        raise ValueError("fixed cut bounds")
    i, w = cut
    if any(((x >= i) == (y >= w)) != (h[0] == "L") for h, x, y in allocation):
        raise ValueError("fixed cut crossing")
    return [(h, x + delta * (x >= i), y + delta * (y >= w)) for h, x, y in allocation]


def central_equations(candidate):
    width = len(candidate)
    if (Counter(x for _, x, _ in candidate) != Counter(range(width))
            or Counter(y for _, _, y in candidate) != Counter(range(width))):
        raise ValueError("fixed central palettes")
    for host, x, y in candidate:
        k = int(host[1:])
        actual, wanted = (y - x, 2 - k) if host[0] == "L" else (x + y, width + 4 - k)
        if actual != wanted:
            raise ValueError("fixed central equation")


def band_transport(base, central, u, cut, grow_right):
    if type(u) is not int or u < 1 or u + 3 >= len(base):
        raise ValueError("fixed band origin")
    middle = {(h, x - u, y - u - 1) for h, x, y, _ in base if u <= x < u + 3}
    if middle != {("H5", 0, 2), ("H5", 1, 1), ("H5", 2, 0)}:
        raise ValueError("required raw H5 middle band")
    central_equations(central)
    if cut is not None:
        shifted = cut_shift(central, cut, len(central), grow_right)
        i, w = cut
        if w - i != -3:
            raise ValueError("fixed raw-band cut difference")
        central = shifted + [("L5", i + j, w + j) for j in range(grow_right)]
    central_equations(central)
    gap = len(central) - 3
    carry = [(h, x + gap * (x >= u + 3), y + gap * (y >= u + 4), terminal)
             for h, x, y, terminal in base if not u <= x < u + 3]
    return complete_indices(carry, [(h, u + x, u + 1 + y) for h, x, y in central])


def calibrated(api, named, core, cut, comp, demands):
    _, v, _, _, t = comp
    seed = demands.copy()
    seed["H5"] = seed["L5"] = 1
    expected_core(api, core, seed)
    if (not isinstance(cut, list) or len(cut) != 2 or any(type(x) is not int for x in cut)
            or cut[1] - cut[0] != -2 or sum(cut) != len(core) - 5
            or cut[0] < 3 or cut[1] < 2):
        raise ValueError("fixed shared-cut calibration")
    i, w = cut
    gap = v + t - 2
    shift = cut_shift(core, cut, len(core), gap)
    old_indices = {(h, x, y): terminal for h, x, y, terminal in named["index_rows"](core)}
    carry = [(*new, old_indices[old]) for old, new in zip(core, shift, strict=True)]
    exterior = set(range((t - 1) // 2))
    exterior.update(gap - 1 - j for j in tuple(exterior))
    inserted = [("L5", i + j, w + j) if j in exterior else ("H5", i + j, w + gap - 1 - j)
                for j in range(gap)]
    return complete_indices(carry, inserted)


def materialize(api, named, operand, comp, demands):
    if not isinstance(operand, dict) or "route" not in operand:
        raise ValueError("fixed route fields")
    route = operand["route"]
    if route == "literal":
        exact_fields(operand, ("route", "rows"), ("cut", "growth"))
        core = rows(operand["rows"], MAX_ORDER)
        if "cut" in operand:
            if "growth" in operand and (operand["growth"] != [comp[1], comp[-1]]
                                         or any(type(x) is not int for x in operand["growth"])):
                raise ValueError("fixed literal growth binding")
            indexed = calibrated(api, named, core, operand["cut"], comp, demands)
        else:
            if "growth" in operand:
                raise ValueError("fixed literal growth requires a cut")
            indexed = named["index_rows"](core)
    elif route in ("A", "B"):
        exact_fields(operand, ("route", "base", "rows"))
        base = named["index_rows"](checked_base(api, operand["base"], demands))
        replacement = rows(operand["rows"], MAX_ORDER, tagged=True)
        growth = sum(demands[h] == 3 for h in FREE)
        if growth not in (2, 4):
            raise ValueError("fixed corner/prefix growth strip")
        indexed = (corner_transport(base, replacement, growth) if route == "A"
                   else prefix_transport(api, base, replacement, growth))
    elif route == "C":
        exact_fields(operand, ("route", "base", "u", "rows"), ("cut",))
        base = named["index_rows"](checked_base(api, operand["base"], demands, t=1))
        indexed = band_transport(base, rows(operand["rows"], MAX_ORDER),
                                 operand["u"], operand.get("cut"), comp[-1] - 1)
    else:
        raise ValueError("unknown fixed route")
    expected_core(api, [(h, x, y) for h, x, y, _ in indexed], demands)
    return indexed


def rejected(action, wanted):
    try:
        action()
    except ValueError as exc:
        if wanted in str(exc):
            return
        raise
    raise ValueError("expected adverse rejection did not occur")


def bound_profile(named, comp, side, demands, frozen):
    profile = physical_profile(named, comp, side, demands)
    if frozen != [profile, profile[::-1]]:
        raise ValueError("frozen physical profile mismatch")


def adverse(api, named, core, comp, side, demands):
    bad = list(core)
    bad[0] = bad[1]
    rejected(lambda: expected_core(api, bad, demands), "palettes")
    rejected(lambda: cut_shift(core, [len(core), 1], len(core), 2), "cut bounds")
    rejected(lambda: central_equations([("L3", 0, 0)]), "central equation")
    anchor = ("L4", 2, 1)
    anchorless = [x for x in core if x != anchor] + [("L3", 2, 1)]
    # Distinguish the exact anchor check from the normalized equation check.
    # For an anchorless but valid allocation, change only the indexed identity.
    indexed = named["index_rows"](core)
    wrong_index = [(h, x, y, (j + 1 if (h, x, y) == anchor else j)) for h, x, y, j in indexed]
    left, right = named["places"](demands, side)
    rejected(lambda: named["join"](api, wrong_index, left, right), "anchor indices")
    rejected(lambda: expected_core(api, anchorless, demands), "affine row")
    joined, roles, _ = named["join"](api, indexed, left, right)
    profile = physical_profile(named, comp, side, demands)
    wrong_side = [1 - side[0], side[1], side[2]]
    rejected(lambda: bound_profile(named, comp, wrong_side, demands, [profile, profile[::-1]]),
             "frozen physical profile mismatch")
    altered = [list(group) for group in profile]
    altered[1][0] += 2
    rejected(lambda: named["labels"](joined, roles, api["graph"](altered)), "physical host quota")
    return ["duplicate-resource", "cut-outside-palette", "wrong-equation",
            "wrong-anchor-index", "wrong-anchor-equation", "wrong-side", "wrong-physical-quota"]


def verify(originals_path, originals_digest, operands_path, operands_digest, output_path):
    original_raw, operand_raw = read(originals_path), read(operands_path)
    if digest(original_raw) != originals_digest or digest(operand_raw) != operands_digest:
        raise ValueError("frozen input digest")
    fixed, supplied = json_read(original_raw), json_read(operand_raw)
    exact_fields(fixed, ("schema", "spec_sha256", "sources", "cases"))
    if fixed["schema"] != "d250.frozen.named.v1" or fixed["sources"] != SOURCE_DIGESTS:
        raise ValueError("frozen named schema or source closure")
    operands = target_cases(supplied)
    if set(fixed["cases"]) != set(operands):
        raise ValueError("frozen named/operand scope")
    source, api, named = helpers()
    checker = source_namespace(CHECKER, source[CHECKER])["verify_certificate"]
    result = {}
    calls = differences = 0
    regressions = None
    for name, entry in fixed["cases"].items():
        exact_fields(entry, ("spec", "profiles", "ids"))
        comp, side, demands, shift = case_spec(entry["spec"])
        indexed = materialize(api, named, operands[name], comp, demands)
        if regressions is None:
            regressions = adverse(api, named, [(h, x, y) for h, x, y, _ in indexed], comp, side, demands)
        for _ in range(shift):
            indexed = named["relocate"](api, indexed, "111111")
        demands.update({h: 2 * shift for h in FREE})
        expected_core(api, [(h, x, y) for h, x, y, _ in indexed], demands)
        left, right = named["places"](demands, side)
        bound_profile(named, comp, side, demands, entry["profiles"])
        graphs = [api["graph"](x) for x in entry["profiles"]]
        joined, roles, inherited = named["join"](api, indexed, left, right)
        label = named["labels"](joined, roles, graphs[0])
        reversal = {api["reverse"](k): v for k, v in label.items()}
        spectra = []
        for graph, lab, expected in zip(graphs, (label, reversal), entry["ids"], strict=True):
            if api["graph_id"](graph) != expected:
                raise ValueError("frozen named graph mismatch")
            charge(6 * len(graph["edges"]))
            original = api["spectra"](graph, lab, "original")
            fold = api["spectra"](graph, lab, "fold")
            control = checker(graph, lab, expected_graph_digest=expected)
            if not control["valid"] or control["edge_differences"] != original["edge_differences"]:
                raise ValueError("protected original endpoint disagreement")
            calls += 1
            differences += 2 * len(graph["edges"])
            spectra.append({"labels": lab, "original": original, "fold": fold, "protected": control})
        result[name] = {"route": operands[name]["route"], "side": side, "core": indexed,
                        "joined": joined, "roles": roles, "anchors_in_cap": inherited, "spectra": spectra}
    evidence = {"schema": "d250.fixed.audit.v1", "originals_sha256": originals_digest,
                "operands_sha256": operands_digest, "source_sha256": digest(read(Path(__file__))),
                "sources": SOURCE_DIGESTS, "adverse": regressions, "protected_calls": calls, "cases": result}
    return write(output_path, evidence) | {"cases": len(result), "protected_calls": calls,
                                          "named_spectra": 4 * len(result), "differences": differences}


def main():
    parser = argparse.ArgumentParser()
    actions = parser.add_subparsers(dest="action", required=True)
    freeze_cmd = actions.add_parser("freeze")
    freeze_cmd.add_argument("targets", type=Path)
    freeze_cmd.add_argument("output", type=Path)
    verify_cmd = actions.add_parser("verify")
    verify_cmd.add_argument("originals", type=Path)
    verify_cmd.add_argument("originals_digest")
    verify_cmd.add_argument("operands", type=Path)
    verify_cmd.add_argument("operands_digest")
    verify_cmd.add_argument("output", type=Path)
    args = parser.parse_args()
    start_cpu, start_wall = process_time(), perf_counter()
    if args.action == "freeze":
        result = freeze(args.targets, args.output)
    else:
        result = verify(args.originals, args.originals_digest, args.operands, args.operands_digest, args.output)
    print(json_bytes(result | {"events": EVENTS, "worker_cpu": process_time() - start_cpu,
                               "worker_wall": perf_counter() - start_wall}).decode(), end="")


if __name__ == "__main__":
    main()
