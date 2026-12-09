"""Disposable regression for the exact D436 recovery window."""
from dataclasses import asdict, replace
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from tools import research_execution as native
from tools.d436_run import GIB, MIB, safety_window, worker_spec
from test_d436_selector import fixture
from lcl.verify import verify_graph


def main(parent):
    window = safety_window(13)
    inherited = replace(window, reserve_write=128*MIB, reserve_output=128*MIB,
                        shared=replace(window.shared, wall_ms=10_800_000,
                                       write_bytes=4*GIB, output_bytes=GIB))
    try:
        native.validate_window(inherited)
    except ValueError as error:
        assert str(error) == "Insufficient stop-to-hard-limit headroom"
    else:
        raise AssertionError("The failed I window was accepted")
    native.validate_window(window)
    assert window.shared.wall_ms == 5_400_000 and window.shared.cpu_ms == 18_000_000
    assert window.shared.output_bytes-window.reserve_output == GIB-64*MIB
    assert window.shared.write_bytes-window.reserve_write == 4*GIB-64*MIB
    original, frame = fixture(((), (), (), ()), (0, 0, 0, 0), (0, 0, 0, 0),
                              3, "s1", "port", {"hub": 0, "port": 1, "w": 2}, 2)
    row = {"key": "recovery:fixed-leaf", "original_graph": original,
           "original_digest": verify_graph(original)["graph_digest"], "lanes": {"A": [frame], "B": []}}
    request = parent / "request.json"
    native.write_new(request, row)
    digest = native.file_identity(request)["sha256"]
    job = worker_spec(row["key"], request, digest, {"primitives": 400_000, "states": 10_000, "frames": 1})
    plan = native.prepare_attempt(parent, attempt="RECOVERYFIXTURE", jobs=(job,), binding=digest)
    receipt = native.run_attempt(plan, window, expected_binding=digest)
    assert receipt["status"] == "SEALED" and receipt["active_processes"] == 0 and receipt["workers"] == 1
    archive = parent / "control.zip"
    native.seal_archive(plan, archive, parent / "control-inventory.json",
                        staging_bytes=4*MIB, minimum_free_bytes=64*MIB)
    native.write_new(parent / "CONTROLS.json", {"status": "PASS", "inherited_window_rejected": True,
                     "actual_window": asdict(window), "native": receipt, "archive": native.file_identity(archive)})


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(strict=True))
