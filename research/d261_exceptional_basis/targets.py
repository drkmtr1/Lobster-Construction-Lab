"""Freeze named controls without importing allocation code."""

from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

from research.d259_small_return.targets import target


EVIDENCE = Path("evidence/validation/D261_EXCEPTIONAL_BASIS/repair-001")


def profile(key, demands, mode, *, seed=None, steps=0, **opts):
    entry = target(key, "unit", changes=demands, **opts)
    return entry | {"method": mode, "seed": seed, "joint_steps": steps}


def controls():
    return [
        profile("H4-base", {"H2": 3, "H3": 3, "H4": 3}, "bank", seed=[0, 0], p=3, t=5),
        profile("H4-F101-mixed-packet", {"L1": 21, "L2": 9, "L3": 13, "L5": 9, "L6": 5,
                                         "H2": 7, "H3": 11, "H4": 17},
                "bank", seed=[2, 4], t=9, p=5, core_mask=3, first="mixed"),
        profile("H4-unequal-lower-mixed", {"L1": 3, "L3": 5, "H2": 5, "H3": 9, "H4": 15},
                "bank", seed=[1, 3], t=3, p=7, first="mixed", first_mask=1),
        profile("small-right-H4-threshold", {"L2": 13, "L3": 11, "H2": 13, "H3": 13, "H4": 23,
                                             "L5": 7, "L6": 9},
                "bank", seed=[5, 5], t=7, p=5, core_mask=3, first_mask=15, cap_mask=7, first=3),
        profile("joint-three-P1", {"L1": 7}, "unit", steps=3, t=13, p=7, other=1, other_mask=2),
        profile("joint-existing-exterior-P3", {"H2": 3, "H3": 3, "H4": 3, "L1": 5},
                "bank", seed=[0, 0], steps=2, t=11, p=5, other=3, other_mask=1, cap_h3=5),
        profile("L1-dominant-boundary", {"L1": 139, "H4": 5}, "L1", t=1, p=3, first_mask=3),
        profile("L4-dominant-boundary", {"H4": 9}, "L4", t=87, p=3, core_mask=3, cap_mask=7),
        profile("small-left-bounded-free", {"H2": 3, "H3": 3, "H4": 13, "L1": 11, "L5": 5, "L6": 3},
                "bank", seed=[0, 0], t=3, p=5, first="mixed", cap_h3=7),
    ]


def main():
    cpu, wall = process_time(), perf_counter()
    roster = controls()
    record = {"schema": "lcl.d261.fixed-originals.v1", "controls": roster,
              "numeric_only": [{"host": "L1", "source_F": 17, "N": [99, 567]},
                               {"host": "L4", "source_F": 17, "N": [51, 351]}]}
    raw = (json.dumps(record, separators=(",", ":"), allow_nan=False)+"\n").encode()
    with (EVIDENCE/"ORIGINALS.json").open("xb") as stream:
        stream.write(raw)
    print(json.dumps({"profiles": len(roster), "bytes": len(raw), "sha256": sha256(raw).hexdigest(),
                      "cpu_s": process_time()-cpu, "wall_s": perf_counter()-wall}))


if __name__=="__main__":
    main()
