"""Fixed native controls for the D436 adapter. Never read a scientific roster."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from tools import research_execution as native
from tools.d436_run import MIB, worker_spec
from test_d436_selector import fixture
from lcl.verify import verify_graph


def exercise(parent):
    original, frame = fixture(((), (), (), ()), (0, 0, 0, 0), (0, 0, 0, 0),
                              3, "s1", "port", {"hub": 0, "port": 1, "w": 2}, 2)
    row = {"key": "fixed:leaf-return", "original_graph": original,
           "original_digest": verify_graph(original)["graph_digest"], "lanes": {"A": [frame], "B": []}}
    request = parent / "request.json"
    native.write_new(request, row)
    exact = native.file_identity(request)["sha256"]
    allocation = {"primitives": 400_000, "states": 10_000, "frames": 1}
    job = worker_spec(row["key"], request, exact, allocation)
    win = native.SafetyWindow(
        native.NativeLimit(1, 128*MIB, 3000, 7000, 32*MIB, 8*MIB, 8*MIB),
        native.NativeLimit(2, 256*MIB, 6000, 12000, 64*MIB, 16*MIB, 16*MIB),
        1, 300, MIB, MIB, MIB, 64*MIB, 128*MIB)
    plan = native.prepare_attempt(parent, attempt="POSITIVE", jobs=(job,), binding=exact)
    result = native.run_attempt(plan, win, expected_binding=exact)
    assert result["status"] == "SEALED" and result["active_processes"] == 0
    role_folder = plan.directory / native.role_component(row["key"])
    result_path = role_folder / "RESULT.json"
    output = native.strict_json(result_path.read_bytes())
    assert output["lanes"]["A"]["status"] == "POSITIVE"
    assert output["lanes"]["A"]["frames"][0]["witness"]["labels"]["hub"] == 2
    native.seal_archive(plan, parent / "positive.zip", parent / "positive.json",
                        staging_bytes=4*MIB, minimum_free_bytes=64*MIB)
    try:
        native.prepare_attempt(parent, attempt="POSITIVE", jobs=(job,), binding=exact)
    except (ValueError, FileExistsError):
        pass
    else:
        raise AssertionError("Duplicate attempt was accepted")

    stale = worker_spec(row["key"], request, "0"*64, allocation)
    plan = native.prepare_attempt(parent, attempt="STALE", jobs=(stale,), binding=exact)
    stale_result = native.run_attempt(plan, win, expected_binding=exact)
    assert stale_result["outcomes"][row["key"]]["status"] == "UNSEALED"
    assert stale_result["outcomes"][row["key"]]["charged"] == allocation

    plan = native.prepare_attempt(parent, attempt="INTERRUPT", jobs=(job,), binding=exact)
    ingress = plan.directory / native.role_component(row["key"]) / "INPUT.json"
    interrupted = native.run_attempt(plan, win, expected_binding=exact, observe_stop=ingress.is_file)
    assert interrupted["active_processes"] == 0 and interrupted["stop"] == "operator interruption"
    assert interrupted["outcomes"][row["key"]]["status"] == "UNSEALED"
    native.seal_archive(plan, parent / "interruption.zip", parent / "interruption.json",
                        staging_bytes=4*MIB, minimum_free_bytes=64*MIB)
    native.write_new(parent / "CONTROLS.json", {"status": "PASS", "executed_windows": asdict(win),
                     "positive": result, "replacement": stale_result, "interruption": interrupted,
                     "fresh_rejection": True, "request": native.file_identity(request),
                     "positive_archive": native.file_identity(parent / "positive.zip"),
                     "interruption_archive": native.file_identity(parent / "interruption.zip")})


if __name__ == "__main__":
    from dataclasses import asdict
    parent = Path(sys.argv[1]).resolve(strict=True)
    exercise(parent)
