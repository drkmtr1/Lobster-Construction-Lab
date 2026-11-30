"""Freeze the eight original graphs and seven arithmetic systems independently."""

from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

from research.d242_binary_interior_kernel.originals import identity, original
from research.d259_small_return.targets import target


EVIDENCE = Path("evidence/validation/D262_COMMON_SEVEN")
SEVEN = ("L2", "L3", "L5", "L6", "H2", "H3", "H4")
SYSTEMS = ((3, 1), (5, 1), (7, 1), (3, 3), (5, 3), (9, 3), (11, 3))


def normal(key, q, t, u, **kwargs):
    entry = target(key, "unit", changes={"L1": q, **dict.fromkeys(SEVEN, u)}, t=t, **kwargs)
    return entry | {"core_spec": [q, t, u], "literal_family": False}


def width49():
    q, u, p, t = 13, 5, 1, 1
    profile = [[p], [q]*4, [u]*9+[u+2]*10, [t]]
    core = {"L1": "b:1:0", "L4": "b:3:0"}
    core.update({h: f"b:2:{i}" for i, h in enumerate(SEVEN)})
    packet = {h: f"b:2:{i}" for i, h in enumerate(
        [f"{side}{k}" for k in range(1, 5) for side in "LH"], 9)}
    cap = {"H3": "b:1:1", "L4": "b:1:2", "H4": "b:1:3", "L1": "b:2:7",
           "L2": "b:2:8", "H1": "b:2:17", "H2": "b:2:18", "L3": "b:0:0"}
    return {"id": "literal-T-width49-core", "core_spec": [q, t, u], "profile": profile,
            "identities": [identity(original(pf)) for pf in (profile, profile[::-1])],
            "literal_family": True, "core_names": core, "packet_names": packet, "cap_names": cap}


def controls():
    return [
        normal("unit-exterior", 1, 9, 1, p=3),
        normal("finite-q3-t1", 3, 1, 1, first=3),
        normal("finite-q5-t3", 5, 3, 1, p=3, other=1, other_mask=2),
        normal("exceptional-t3-width17", 7, 3, 1, p=5, other=3, other_mask=1),
        normal("exceptional-t3-threshold", 13, 3, 1, p=3, first_mask=1),
        normal("joint-before-common", 23, 13, 7, p=5, first="mixed"),
        normal("balanced-common-restoration", 3, 9, 7, p=7, cap_h3=5, core_mask=3),
        width49(),
    ]


def main():
    cpu, wall = process_time(), perf_counter()
    roster = {"schema": "lcl.d262.fixed-originals.v1", "systems": SYSTEMS, "profiles": controls()}
    data = (json.dumps(roster, separators=(",", ":"), allow_nan=False)+"\n").encode()
    with (EVIDENCE/"ORIGINALS.json").open("xb") as handle:
        handle.write(data)
    print(json.dumps({"profiles": len(roster["profiles"]), "bytes": len(data), "sha256": sha256(data).hexdigest(),
                      "cpu_s": process_time()-cpu, "wall_s": perf_counter()-wall}))


if __name__ == "__main__":
    main()
