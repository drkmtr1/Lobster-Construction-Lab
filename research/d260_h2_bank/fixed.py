"""Run the exact D260 allocations on a frozen named roster."""

from hashlib import sha256
import json

from research.d253_size_six_cap import named
from research.d254_archived_donor.crosswalk import Meter, unique
from research.d259_small_return import fixed as physical
from research.d259_small_return import packets
from . import bank, targets


EVIDENCE = targets.EVIDENCE
require = bank.require


def certify(entry, meter):
    profile = entry["profile"]
    blocks = [entry["core"], entry["first"]] + ([entry["other"]] if entry["other"] else []) + [entry["cap"]]
    core_names, first_names, *later = physical.bind_names(blocks)
    names = core_names | {"L4": "b:3:0"}
    g5, bank_log = bank.fit(entry["normalized"], profile[3][0], entry["method"], meter.charge)
    require(bank.demands(g5) == entry["core"]["quotas"], "exact frozen g5 physical demands")
    if entry["id"] == "all-active-thresholds-F77":
        require(len(g5) == 77 and bank_log["cut"] == (38, 37), "exact Director larger operand")
    after_first, first = physical.add_packet(g5, entry["first_kind"], meter.charge)
    names = physical.add_names(names, first_names)
    require(sorted(e for h, _, _, e in after_first if h == "L8") == list(range(profile[3][0])),
            "all actual right exterior indices after first return")
    pre_cap, restored = after_first, None
    if entry["other"]:
        pre_cap, restored = physical.add_packet(after_first, entry["other_kind"], meter.charge)
        names = physical.add_names(names, later[0])
    joined, cap = physical.add_packet(pre_cap, entry["cap"]["quotas"]["H3"], meter.charge, cap=True)
    names = physical.add_names(names, later[-1] | {"L3": "b:0:0"})
    g = (profile[0][0]-1)//2
    f = len(joined)
    final = [(h, x+g, y+g, e) for h, x, y, e in joined]
    final.extend(("L3", x, x, e) for e, x in enumerate((*range(g), *range(f+g, f+2*g)), 1))
    named.exact_rows(final, meter.charge)
    exterior_host = f"L{(len(profile[1])+len(profile[2])+1)//2}"
    require(names[exterior_host] == "b:3:0"
            and sorted(e for h, _, _, e in final if h == exterior_host) == list(range(profile[3][0])),
            "literal final right exterior parent and all indices")
    projected = {(h, x-g, y-g, e) for h, x, y, e in final if (h, e) in {("L7", 0), ("L8", 0)}}
    require(projected == set(cap["designations"]), "exact cap replacement projection by host and terminal index")
    checked = physical.verify_named(profile, names, final, entry["identities"], meter)
    return {"id": entry["id"], "bank": bank_log, "g5": g5, "first": first, "after_first": after_first,
            "restoration": restored, "pre_cap": pre_cap, "cap": cap, "final": final,
            "names": names, "named": checked}


def regressions(meter):
    check = meter.charge
    seed, cut = bank.assemble(4, 0, 0, 0, "block", check)
    require(len(seed) == 15 and cut == (7, 6), "exact Director unit-width seed")
    bank.assemble(5, 0, 0, 0, "block", check)
    bank.assemble(4, 0, 0, 0, "holes", check)
    physical.rejects(lambda: bank.assemble(4, 3, 0, 1, "block", check), "exact L3 padding guard")
    physical.rejects(lambda: bank.midpoint(5, 2, 1), "exact midpoint bounds")
    physical.rejects(lambda: bank.reservoir(seed, cut, bank.demands(seed) | {"L1": 3, "L6": 3, "H2": 13}, check),
                     "exact H2 reserve guard")
    physical.rejects(lambda: bank.shared(seed, 6, 6, check), "exact g5 skew cut")
    row = ("L7", 0, 0, 0)
    physical.rejects(lambda: packets.check_log([], True), "exact width-four designated replacements")
    physical.rejects(lambda: packets.check_log([row, row], True), "exact width-four designated replacements")
    physical.rejects(lambda: packets.check_log([row, ("L8", 0, 0, 1)], True), "exact width-four designated replacements")
    return {"source": seed, "cut": cut, "n5_positive": True, "zero-hole-positive": True,
            "adverse": ["padding", "hole-range", "reserve", "false-skew", "missing", "duplicate", "unexpected-index"]}


def run(registration, original_digest):
    limits = registration["phase_reservations"]["fixed_preflight_and_verification"]
    meter = Meter(dict(cpu_seconds=limits["cpu_s"], wall_seconds=limits["executable_wall_s"],
                       events=limits["events"], input_mib=limits["input_mib"],
                       output_mib=limits["output_mib"], named_evaluations=limits["checker_calls"]))
    frozen, digest, _ = meter.read(EVIDENCE/"ORIGINALS.json", original_digest)
    require(frozen["schema"] == "lcl.d260.fixed-originals.v1" and frozen["controls"] == targets.controls()
            and 0 < len(frozen["controls"]) <= registration["profile_cap"], "frozen named original roster")
    require(all(4+sum(map(len, row["profile"]))+sum(map(sum, row["profile"])) <= registration["order_cap"]
                for row in frozen["controls"]), "registered fixed order")
    regression = regressions(meter)
    cases = [certify(entry, meter) for entry in frozen["controls"]]
    meter.write(EVIDENCE/"FIXED_CERTIFICATES.json", {"frozen_originals_sha256": digest, "regressions": regression,
                                                  "controls": cases})
    meter.write(EVIDENCE/"FIXED_MEASUREMENTS.json", meter.measurements())
    return meter.measurements()


def read_registration(expected):
    raw = (EVIDENCE/"REGISTRATION.json").read_bytes()
    require(sha256(raw).hexdigest() == expected, "exact fixed registration binding")
    data = json.loads(raw, object_pairs_hook=unique)
    require(data["schema"] == "lcl.d260.fixed-registration.v1" and data["worker"] == 1
            and data["scientific_search_nodes"] == data["scientific_releases"] == 0, "exact fixed-only authority")
    return data
