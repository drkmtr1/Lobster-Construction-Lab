"""Disposable D399 orderly checkpoint with native and controller readback."""
from itertools import pairwise
import json
from pathlib import Path
import secrets

from d397_run import Controller
from d399_controls import extract, file_sha, new_fixture, require, validate_complete
from lcl_v5 import APP, QA, actual_charge, invoke, require_result, write_new
from v5_d399 import Lease


def main():
    base = Path("runs") / f"d399-resume-control-{secrets.token_hex(5)}"
    base, originals, root, cid, opts, baseline = new_fixture(base, "B")
    meter = Controller()
    pause_call = []
    shared_limits = dict(cpu_ms=QA["cpu_ms"], wall_ms=QA["wall_ms"],
                         read_bytes=QA["read_stop_bytes"], write_bytes=QA["write_stop_bytes"])

    def launch(name, spent=None):
        active = base / name
        gate = Lease(active)
        limits = QA.copy()
        for key, value in (spent or {}).items():
            guard = key.replace("_bytes", "_stop_bytes") if key.endswith("_bytes") else key
            limits[guard] = shared_limits[key] - value
        before = meter.sample()
        sampled = []

        def allow():
            if name == "first" and gate.sequence == 3 and (active / "ask-3").is_file() and not pause_call:
                args = ["--root", root, "--qa", "pause", cid]
                raw = invoke(APP.resolve(), "cli", args, base / "pause")
                pause_call.append(raw[0])
                require(require_result(raw)["requested"] == "pause", "Actual orderly pause did not bind")
            return gate.grant()

        args = [root, cid, "qa", active, 512 << 20, baseline, "B"]
        native, result = invoke(APP.resolve(), "d399-run", args, active, limits=limits, stop=allow,
                                observe=lambda raw: sampled.append(raw))
        data = extract(root, cid)
        write_new(base / f"{name}-receipt.json", {"campaign":data[0], "jobs":data[1],
                                                  "charges":data[2], "records":data[3]})
        controller = {k:v-before[k] for k,v in meter.sample().items()}
        require(sampled and all(new["write_bytes"] >= old["write_bytes"] for old,new in pairwise(sampled)),
                "Native sample path is absent or nonmonotone")
        total = actual_charge(native, controller)
        return native, result, total, controller, data, gate.sequence

    first, result, first_charge, first_ctrl, paused, grants = launch("first")
    require(first["exit_code"] == 1 and not first["stop"] and first["measured"]["active_processes"] == 0
            and result["status"] == "paused" and paused[0]["reason"] == "operator pause", "Orderly pause is not drained")
    additional = actual_charge(pause_call[0])
    first_with_pause = {k:first_charge[k]+additional[k] for k in first_charge}
    require(3 <= len(paused[2]) == grants <= 4 and all(x["state"] == "committed" for x in paused[2]),
            "Paused allocation retains the exact cursor with no outstanding lease")
    second, result, second_charge, second_ctrl, done, subsequent = launch("second",first_with_pause)
    require(second["exit_code"] == 0 and not second["stop"] and second["measured"]["active_processes"] == 0
            and result["status"] == "complete", "Resume did not reach scope closure")
    require(done[2][:grants] == paused[2] and done[3][:len(paused[3])] == paused[3]
            and len(done[2]) == grants + subsequent, "Resume replayed or altered retained charges or evidence")
    cumulative = {k:first_with_pause[k]+second_charge[k] for k in shared_limits}
    require(all(0 < cumulative[k] <= value for k,value in shared_limits.items()), "Combined control envelope exceeded")
    results = validate_complete("B", originals, opts["budget"], *done[1:])
    write_new(base / "RESUME.json", {"scope":"Disposable engineering only", "status":"PASS",
              "native":{"first":first,"second":second,"pause":pause_call[0]},
              "controller":{"first":first_ctrl,"second":second_ctrl},"cumulative":cumulative,
              "limits":shared_limits,"paused_leases":grants,"resumed_leases":subsequent,"stages":results["used"],
              "raw":{name:{"sha256":file_sha(base/name),"bytes":(base/name).stat().st_size} for name in
                     ("first-receipt.json","second-receipt.json","prepared.json","named.json","config.json")},
              "source":{"script_sha256":file_sha(Path(__file__)),"overlay_sha256":file_sha(Path(__file__).with_name("v5_d399.py"))}})
    print(json.dumps({"root":str(base),"cumulative":cumulative}))


if __name__ == "__main__":
    main()
