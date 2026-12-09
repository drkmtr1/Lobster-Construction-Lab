"""One D432 cell, with native containment and immutable input binding."""

from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("D432 requires both reviewed Windows Jobs")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import d428_kernel
import d432_plateau
from d427_engine import Cap, Meter
from d430_engine import encode, materialize, require, same_graph
from d432_growth import run_growth
from d432_run import BUDGETS, FIXTURE, PURPOSE, sha, write


def structural(row, total, overrides):
    branch = row["branch"]
    n_ops = 4_000_000 if branch == "F" else 40_000_000
    search = total.child(overrides.get("ops", total.op_limit - n_ops),
                         overrides.get("states", total.state_limit - 20))
    checking = total.child(n_ops - 200_000, 15)
    source, pair = row["source"]["certificate"], row["pair"]
    target, edit = pair["target"], pair["edit"]
    progress = {}
    try:
        plateau = d432_plateau.prepare(source, target, search.charge, inserted=edit["inserted"],
                                       deleted_edges=edit["deleted_edges"], added_edges=edit["added_edges"])
        result = d432_plateau.select(plateau, branch, search.charge, cap_type=Cap, progress=progress)
        found = result.get("witness")
        if found is not None:
            cert = found["certificate"]
            require(same_graph(cert["graph"], target["graph"]) and cert["host_of"] == target["host_of"],
                    "Structural witness changed its frozen actual original")
            require(cert["widths"] == source["widths"] |
                    {x: [1] + [0] * len(target["directions"]) for x in edit["inserted"]},
                    "Structural witness changed an inherited width")
            cert["width_domain"] = target["width_domain"]
            checked = d428_kernel.check_affine(target["graph"], target["core"], target["host_of"],
                                               cert["object_order"], cert["edge_order"], cert["widths"],
                                               target["baseline"], target["directions"], checking.charge)
            require(checked["valid"], "Independent inherited affine checker rejected a structural witness")
            samples = materialize({"target": target}, cert, checking.charge)
            require(all(len(sample["graph"]["vertices"]) <= 98 for sample in samples),
                    "Materialized order exceeds frozen bound")
            found.update(rows=checked, materializations=samples)
    except Cap as exc:
        result = dict(status="INCOMPLETE", reason=str(exc), witness=None, scope=progress)
    # Keep a bounded charge available after a cooperative stop.
    total.pause = None
    total.charge(200_000, 1)
    return result | dict(key=row["key"], branch=branch, **total.report())


def main():
    path, expected, destination, mode = sys.argv[1:]
    raw = Path(path).read_bytes()
    require(sha256(raw).hexdigest() == expected, "Altered D432 cell identity")
    wrapper = json.loads(raw)
    row, out = wrapper["row"], Path(destination)
    require(wrapper["purpose"] == (PURPOSE if mode == "science" else FIXTURE),
            "Science/fixture identity differs")
    overrides = wrapper.get("fixture_cap")
    require(mode != "science" or overrides is None, "Science cannot alter its reviewed limits")
    receipt = dict(key=row["key"], row_sha=expected)
    if mode in {"memory", "guard", "force", "io"}:
        (out / "ready").touch(exist_ok=False)
        if mode == "memory":
            try:
                bytearray(530 * 2**20)
            except MemoryError:
                write(out / "FINAL.json", receipt | dict(status="MEMORY_DENIED"))
                return
            raise ValueError("Hard worker commitment did not enforce")
        if mode == "io":
            with (out / "io.bin").open("xb") as stream:
                stream.write(bytes(2**20))
        while not (out / "pause").exists():
            time.sleep(.020)
        write(out / "FINAL.json", receipt | dict(status="PAUSED_FIXTURE"))
        return
    budget = BUDGETS[row["branch"]]
    meter = Meter(budget["ops"], budget["states"], pause=out / "pause")
    result = run_growth(row, meter, overrides) if row["branch"] == "G" else structural(row, meter, overrides or {})
    data = encode(result)
    require(len(data) < 7 * 2**20, "Bounded retained observation exceeded per-cell reservation")
    with (out / "RESULT.json").open("xb") as stream:
        stream.write(data)
    write(out / "FINAL.json", receipt | dict(status="SEALED", cells=1, ops=meter.ops, states=meter.states,
                                             files={"RESULT.json": sha(out / "RESULT.json")}))
    if mode == "corrupt":
        with (out / "RESULT.json").open("ab") as stream:
            stream.write(b"disposable altered D432 result\n")


if __name__ == "__main__":
    main()
