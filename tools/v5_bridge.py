"""Narrow subprocess bridge to installed V5 APIs and CLI. Called inside a Job."""

import json
import multiprocessing
from pathlib import Path
import runpy
import sys


def emit(value):
    print(json.dumps(value, ensure_ascii=True, allow_nan=False))


def named_preview(options, graphs):
    import campaign
    import common
    from verify import Tree

    d = campaign.design(options)
    if (not isinstance(graphs, list) or not 1 <= len(graphs) <= d["max_originals"]
            or d.get("structural_pairs") or d.get("frozen_bank") or d.get("required_interfaces")):
        raise ValueError("Named rosters require a finite graph list without generator pairs or a source bank")
    jobs, roster, seen = [], [], set()
    paired = d["mode"] == common.MODES[3]
    if paired:
        d["workers"] = 1
    for i, graph in enumerate(graphs):
        tree = Tree(graph)
        o = common.original(graph)
        n = len(graph["names"])
        if o["id"] != tree.id or o["id"] in seen or n not in d["orders"]:
            raise ValueError("Invalid, duplicate, or out-of-scope named original")
        seen.add(o["id"])
        cohort = "holdout" if int(o["shape_id"][-8:], 16) % 100 < d["holdout_percent"] else "development"
        row = {"ordinal": i, "stratum": f"LCL-named/{n}", "cohort": cohort}
        roster.append(dict(row, id=o["id"], shape_id=o["shape_id"], order=n))
        placements = d.get("placements", {}).get(o["id"], [])
        if not isinstance(placements, list):
            raise ValueError("Core placements must be a list")
        for marks in placements:
            if (not isinstance(marks, dict) or not marks or not set(marks) <= set(tree.adj)
                    or any(type(x) is not int or not 0 <= x < n for x in marks.values())
                    or len(set(marks.values())) != len(marks)
                    or any(len(near) != 1 or next(iter(near)) not in marks
                           for u, near in tree.adj.items() if u not in marks)):
                raise ValueError("Invalid supplied core placement")
        for arm in (("A", "B") if i % 2 == 0 else ("B", "A")) if paired else ("single",):
            payload = dict(row, original=o, arm=arm, core_placements=placements)
            jobs.append({"id": f"{i:05d}-{arm}", "payload": payload, "limit": sum(d["budget"].values())})
    if set(d.get("placements", {})) - seen:
        raise ValueError("Core placement names an unregistered original")
    from collections import Counter
    sizes = dict(Counter(row["stratum"] for row in roster))
    d.update(roster=roster, registered_pairs=[], software=common.software(),
             comparison_variable="D384 physical spine orientation" if paired else "one fixed-source cut",
             snapshot_policy="Frozen V5 inputs only. No inter-arm or holdout learning. Work limits are per arm and original.",
             generation={"attempted": sizes, "filled": sizes, "duplicates": {},
                         "unfilled": 0, "vacant_strata": [], "source": "caller-retained named originals"})
    d["prediction_registration"] = common.digest([d["seed"], d["prediction"], roster, d["comparison_variable"]])
    full = sum(j["limit"] for j in jobs)
    d["max_units"] = campaign.integer(d.get("max_units", full), 1, full, "max_units")
    return d, jobs


def main():
    if sys.stdin.buffer.readline(32) != b"contained\n":
        raise SystemExit("V5 worker requires the native containment handshake")
    app, action, *args = sys.argv[1:]
    if action == "fixture":
        import subprocess
        import time
        if args == ["parent-and-child"]:
            p = subprocess.Popen([sys.executable, "-I", "-B", "-c", "import time; time.sleep(60)"])
            print(p.pid, flush=True)
            time.sleep(60)
        elif args == ["memory"]:
            try:
                bytearray(256 << 20)
            except MemoryError:
                emit({"memory_denied": True})
            else:
                raise ValueError("hard memory cap failed")
        elif args == ["cpu"]:
            while True:
                pass
        else:
            raise ValueError("Unknown native fixture")
        return
    if action == "d396-run":
        sys.path.append(str(Path(__file__).resolve().parent))
        from v5_d396 import run
        root, cid, ns, control, retained = args
        result = run(Path(app), Path(root), cid, ns, Path(control), int(retained))
        emit(result)
        raise SystemExit(int(result["status"] == "paused"))
    if action == "d399-run":
        sys.path.append(str(Path(__file__).resolve().parent))
        from v5_d399 import run
        root, cid, ns, control, retained, baseline, kind = args
        result = run(Path(app), Path(root), cid, ns, Path(control), int(retained), int(baseline), kind)
        emit(result)
        raise SystemExit(int(result["status"] == "paused"))
    if action not in ("verify", "predecessor"):
        # The embedded interpreter's _pth does not include this script's directory.
        sys.path.append(str(Path(__file__).resolve().parent))
        from v5_release import activate
        activate(Path(app))
    if action == "predecessor":
        action = "cli"
    if action == "paired-diagnostic":
        import comparison
        from tests.test_comparison import paired

        report = comparison.report

        def capture(data, snap):
            outcome = report(data, snap)
            path = Path(args[1])
            if not path.exists():
                with path.open("xb") as result:
                    result.write(json.dumps({"pairs": outcome.get("pairs"), "charges": snap["charges"]},
                                            indent=2, default=str).encode())
            return outcome

        comparison.report = capture
        emit(paired(Path(args[0])))
        return
    if action in ("cli", "official", "verify"):
        file = {"cli": "collector.py", "official": "qualify.py", "verify": "verify.py"}[action]
        script = Path(app) / file
        sys.argv = [str(script), *args]
        runpy.run_path(str(script), run_name="__main__")
        return
    import coordinator
    import operator_api
    if action == "prepare":
        options = json.loads(Path(args[0]).read_bytes())
        graphs = json.loads(Path(args[1]).read_bytes()) if len(args) == 2 else None
        prepared = (operator_api.prepare(options, namespace=options["data_namespace"])
                    if graphs is None else named_preview(options, graphs))
        emit({"manifest": prepared[0], "jobs": prepared[1]})
    elif action == "register":
        root, prepared, ns, cid = args
        data = json.loads(Path(prepared).read_bytes())
        if coordinator._scope(data, ns) is not None:
            raise ValueError("V5 namespace check changed")
        data["manifest"]["id"] = cid
        emit({"campaign": operator_api.freeze(Path(root), (data["manifest"], data["jobs"]), ns)})
    elif action == "board":
        emit(coordinator.summary(Path(args[0]), args[1]))
    else:
        raise ValueError("Unknown contained V5 action")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
