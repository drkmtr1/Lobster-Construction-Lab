"""Freeze independently named D260 profiles before any allocation."""

from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

from research.d259_small_return.targets import target


EVIDENCE = Path("evidence/validation/D260_H2_BANK")


def control(key, demands, *, method="block", **kwargs):
    entry = target(key, "unit", changes=demands, **kwargs)
    entry["method"] = method
    return entry


def controls():
    return [
        control("literal-shared-seed", {"L3": 3, "H2": 5}),
        control("all-active-thresholds-F77",
                {"L1": 7, "L2": 5, "L3": 11, "L5": 3, "L6": 9, "H2": 15, "H3": 9, "H4": 13},
                t=5, p=7, core_mask=3, first="mixed", first_mask=0, cap_h3=5),
        control("two-right-nominees-forced-left-minimum", {"L1": 3, "L2": 5, "L3": 15, "H2": 15, "H3": 3},
                t=3, p=5, first=3, cap_h3=7),
        control("two-left-nominees-forced-right-minimum", {"L1": 3, "L3": 15, "H2": 17, "H3": 7},
                t=5, p=3, core_mask=3, first_mask=15, cap_mask=7, cap_h3=9),
        control("sharper-nominee-and-admitted-P1", {"L3": 11, "H2": 15, "H3": 3, "H4": 5},
                t=9, p=3, core_mask=1, first_mask=1, other=1, other_mask=4),
        control("only-H3-padding-boundary", {"L3": 9, "H2": 5, "H3": 13}, t=3, p=5, first=3),
        control("low-only-sharp-reserve", {"L3": 3, "H2": 11, "L1": 5}, t=7, p=3),
        control("hole-minimum-zero-conversions", {"L3": 3, "H2": 11, "H3": 9, "H4": 7},
                method="holes", t=5, p=3, core_mask=2),
        control("hole-H3-dominant-and-admitted-P3",
                {"L1": 3, "L3": 5, "L6": 3, "H2": 15, "H3": 17, "H4": 1},
                method="holes", t=7, p=5, first_mask=2, other=3, other_mask=3, cap_h3=5),
        control("hole-relative-below-large-bank", {"L3": 3, "H2": 7, "H3": 5, "H4": 3},
                method="holes", t=1, p=3, core_mask=3),
    ]


def main():
    cpu, wall = process_time(), perf_counter()
    roster = controls()
    record = {"schema": "lcl.d260.fixed-originals.v1", "controls": roster}
    raw = (json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n").encode()
    with (EVIDENCE / "ORIGINALS.json").open("xb") as stream:
        stream.write(raw)
    print(json.dumps({"profiles": len(roster), "bytes": len(raw), "sha256": sha256(raw).hexdigest(),
                      "cpu_s": process_time() - cpu, "wall_s": perf_counter() - wall}))


if __name__ == "__main__":
    main()
