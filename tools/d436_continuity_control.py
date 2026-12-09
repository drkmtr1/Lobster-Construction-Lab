"""Check that the fixed capture precedes native path initialization."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.d436_run import source_identities
from tools.research_execution import write_new


def main(output):
    before = source_identities()
    # This import is lazy in the unchanged accepted native supervisor.
    from tools.d403_run import Controller
    from tools.d405_run import host_memory
    from tools.v5_native import Job
    after = source_identities()
    assert before == after and Controller and host_memory and Job
    sys.path.insert(0, str(output.parent / "new-resolution-root"))
    altered = source_identities()
    assert before["identity"] == altered["identity"]
    differing = [key for key in before["environment"]
                 if before["environment"][key] != altered["environment"][key]]
    assert differing == ["ordered_runtime_sys_path"]
    write_new(output, {"status": "PASS", "pre_post_native_identical": True,
                       "distinct_path_drift_detected": True, "keys": len(before["identity"]),
                       "scientific_candidate_traversal": False})


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
