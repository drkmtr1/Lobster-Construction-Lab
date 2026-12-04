"""Exact controller stdin entry for the read-only regression and release."""

from pathlib import Path
import sys

source = Path.cwd() / "evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES"
sys.path.insert(0, str(source))
import driver345

mode = sys.argv[1:]
if mode == ["adverse"]:
    del sys.modules["native"]
    driver345.supervisor_guard()
elif mode == ["check"]:
    driver345.supervisor_guard()
    print("stdin_controller_guard_PASS")
elif mode == ["issue"]:
    driver345.issue_release()
else:
    raise ValueError("UNREGISTERED_RELEASE_COMMAND")
