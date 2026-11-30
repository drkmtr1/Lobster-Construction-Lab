"""Fixed certificates for the named and arithmetic-only D261 roster."""

from hashlib import sha256
import json

from research.d253_size_six_cap import named
from research.d254_archived_donor.crosswalk import Meter, unique
from research.d259_small_return import core, fixed as physical, packets
from . import basis, targets


require = basis.require


def unit_with_h4(quota, charge):
    unit, i, w = core.seed("unit", charge)
    rows, _, _ = core.reservoir(unit, i, w, basis.width_check(unit, charge) | {"H4": quota}, (), charge)
    return rows


def fixed_core(entry, charge):
    method = entry["method"]
    demand = entry["core"]["quotas"]
    tail = demand["L4"]
    steps = entry["joint_steps"]
    if method in basis.SHIFTS:
        source = unit_with_h4(5 if method == "L1" else 9, charge)
        pattern = basis.extract(source, method, charge)
        rows, stats = basis.place(pattern, (sum(demand.values())-1)//2, charge)
        log = {"source": source, "pattern": pattern, "components": stats}
    else:
        base, i, w = basis.bank_seed(*entry["seed"], charge) if method == "bank" else core.seed("unit", charge)
        before_joint = demand | {"L1": demand["L1"]-2*steps, "L4": 1}
        banked, i, w = core.reservoir(base, i, w, before_joint, (), charge)
        rows = core.exterior(banked, i, w, tail-4*steps, charge)
        log = {"source": base, "banked": banked, "pre_joint": rows, "joint": []}
        for _ in range(steps):
            rows = basis.joint(rows, charge)
            log["joint"].append(rows)
    require(basis.width_check(rows, charge) == demand, "exact frozen g5 demands")
    if entry["id"] == "H4-F101-mixed-packet":
        require(len(rows) == 101, "exact Director width-101 control")
    return rows, log


def certify(entry, meter):
    profile = entry["profile"]
    blocks = [entry["core"], entry["first"]] + ([entry["other"]] if entry["other"] else []) + [entry["cap"]]
    core_names, first_names, *later = physical.bind_names(blocks)
    names = core_names | {"L4": "b:3:0"}
    g5, witness = fixed_core(entry, meter.charge)
    after_first, first = physical.add_packet(g5, entry["first_kind"], meter.charge)
    names = physical.add_names(names, first_names)
    require(sorted(e for h, _, _, e in after_first if h == "L8") == list(range(profile[3][0])),
            "exact actual L8 exterior indices after first return")
    pre_cap, extra = after_first, None
    if entry["other"]:
        pre_cap, extra = physical.add_packet(after_first, entry["other_kind"], meter.charge)
        names = physical.add_names(names, later[0])
    joined, cap = physical.add_packet(pre_cap, entry["cap"]["quotas"]["H3"], meter.charge, cap=True)
    names = physical.add_names(names, later[-1] | {"L3": "b:0:0"})
    shift = (profile[0][0]-1)//2
    f = len(joined)
    final = [(h, x+shift, y+shift, e) for h, x, y, e in joined]
    final.extend(("L3", x, x, j) for j, x in enumerate((*range(shift), *range(f+shift, f+2*shift)), 1))
    named.exact_rows(final, meter.charge)
    designated = {(h, x-shift, y-shift, e) for h, x, y, e in final if (h, e) in {("L7", 0), ("L8", 0)}}
    require(designated == set(cap["designations"]), "exact cap endpoint and terminal-index projection")
    end_host = f"L{(len(profile[1])+len(profile[2])+1)//2}"
    require(names[end_host] == "b:3:0"
            and sorted(e for h, _, _, e in final if h == end_host) == list(range(profile[3][0])),
            "exact final right exterior parent and indices")
    checked = physical.verify_named(profile, names, final, entry["identities"], meter)
    return {"id": entry["id"], "g5": g5, "witness": witness, "first": first, "after_first": after_first,
            "restoration": extra, "pre_cap": pre_cap, "cap": cap, "final": final, "names": names, "named": checked}


def numeric_only(registry, charge):
    source = unit_with_h4(9, charge)
    certificates = []
    for item in registry:
        require(len(source) == item["source_F"], "arithmetic-only source width")
        p = basis.extract(source, item["host"], charge)
        plans = []
        for n in item["N"]:
            rows, stats = basis.place(p, n, charge)
            require(stats["paths"] and stats["free"] and (item["host"] != "L1" or stats["fixed"]),
                    "anchored and free/fixed cycle exercise")
            plans.append({"n": n, "rows": rows, "components": stats})
        compressed, stats = basis.place(basis.extract(plans[-1]["rows"], item["host"], charge), item["N"][0], charge)
        require(compressed == plans[0]["rows"], "exact large-to-boundary compression")
        certificates.append({"pattern": p, "source": source, "plans": plans, "compression": stats})
    return certificates


def regressions(charge):
    unit, _, _ = core.seed("unit", charge)
    pattern = basis.extract(unit, "L1", charge)
    physical.rejects(lambda: basis.place(pattern, 50, charge), "verified tail threshold")
    bad = pattern | {"out": [pattern["out"][0]]*len(pattern["out"])}
    physical.rejects(lambda: basis.place(bad, 51, charge), "exact pattern output bijection")
    physical.rejects(lambda: basis.place(pattern, 51, charge), "joined exact normalized equation")
    parity = basis.extract(unit_with_h4(9, charge), "L1", charge)
    vertices = parity["vertices"]
    fixed_h4 = next(j for j, (h, _) in enumerate(vertices) if h == "H4" and parity["out"][j] == ("v", j))
    h3 = next(j for j, (h, _) in enumerate(vertices) if h == "H3")
    vertices[fixed_h4], vertices[h3] = vertices[h3], vertices[fixed_h4]
    physical.rejects(lambda: basis.place(parity, 99, charge), "integral fixed cycle")
    wrong = list(unit)
    index = next(i for i, row in enumerate(wrong) if row[0] == "L4")
    wrong[index] = (*wrong[index][:3], 1)
    physical.rejects(lambda: basis.extract(wrong, "L4", charge), "actual returned identities")
    duplicate = list(unit)
    duplicate[0] = (duplicate[0][0], duplicate[1][1], *duplicate[0][2:])
    physical.rejects(lambda: basis.extract(duplicate, "L1", charge), "joined exact palettes")
    row = ("L7", 0, 0, 0)
    for fixture in ([], [row]*2, [row, ("L8", 0, 0, 1)]):
        physical.rejects(lambda: packets.check_log(fixture, True), "exact width-four designated replacements")
    return ["below-tail-threshold", "duplicate-pattern-target", "isolated-small-pattern-rejected-in-tail",
            "half-integral-fixed-cycle", "bad-exterior-index", "colliding-input",
            "missing-carry", "duplicate-carry", "unexpected-carry"]


def run(reg, original_digest):
    limit = reg["phase_reservations"]["reviewed_fixed_repair_reserve"]
    meter = Meter(dict(cpu_seconds=limit["cpu_s"], wall_seconds=limit["wall_s"], events=limit["events"],
                       input_mib=limit["input_mib"], output_mib=limit["output_mib"], named_evaluations=limit["checker_calls"]))
    frozen, digest, _ = meter.read(targets.EVIDENCE/"ORIGINALS.json", original_digest)
    require(frozen["schema"] == "lcl.d261.fixed-originals.v1" and frozen["controls"] == targets.controls()
            and 0 < len(frozen["controls"]) <= reg["profile_cap"], "independent frozen named originals")
    require(all(4+sum(map(len, row["profile"]))+sum(map(sum, row["profile"])) <= reg["order_cap"]
                for row in frozen["controls"]), "named fixed order cap")
    adverse = regressions(meter.charge)
    arithmetic = numeric_only(frozen["numeric_only"], meter.charge)
    cases = [certify(entry, meter) for entry in frozen["controls"]]
    meter.write(targets.EVIDENCE/"FIXED_CERTIFICATES.json", {"frozen_originals_sha256": digest,
                "adverse": adverse, "numeric_only": arithmetic, "controls": cases})
    meter.write(targets.EVIDENCE/"FIXED_MEASUREMENTS.json", meter.measurements())
    return meter.measurements()


def read_registration(expected):
    raw = (targets.EVIDENCE/"REGISTRATION.json").read_bytes()
    require(sha256(raw).hexdigest() == expected, "exact fixed registration identity")
    data = json.loads(raw, object_pairs_hook=unique)
    require(data["schema"] == "lcl.d261.fixed-registration.v1" and data["worker"] == 1
            and data["attempt"] == "reviewed-fixed-repair-001"
            and data["scientific_releases"] == data["scientific_search_nodes"] == 0, "fixed authority")
    return data
