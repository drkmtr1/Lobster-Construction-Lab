"""One contained D431 cell, bound before any exact numerical work."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("Both reviewed Windows Jobs must contain the D431 worker")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from d431_engine import Meter, encode, require, run_cell
from d431_run import FIXTURE, PURPOSE, sha, write


def main():
    path, expected, destination, mode = sys.argv[1:]
    payload = Path(path).read_bytes()
    require(sha256(payload).hexdigest() == expected, "Altered D431 cell identity")
    scope = json.loads(payload)
    require(scope["purpose"] == (PURPOSE if mode == "science" else FIXTURE), "Science/fixture identity differs")
    fixture = scope.get("fixture_cap")
    if mode == "science":
        require(fixture is None, "Science cannot use qualification overrides")
    row, out = scope["row"], Path(destination)
    rec = dict(key=row["key"], row_sha=expected)
    if mode in {"memory", "guard", "force", "io"}:
        (out / "ready").touch(exist_ok=False)
        if mode == "memory":
            try:
                bytearray(530 * 2**20)
            except MemoryError:
                write(out / "FINAL.json", rec | dict(status="MEMORY_DENIED"))
                return
            raise ValueError("Hard 512 MiB private commitment did not enforce")
        if mode == "io":
            with (out / "io.bin").open("xb") as stream:
                stream.write(bytes(2**20))
        while not (out / "pause").exists():
            time.sleep(.020)
        write(out / "FINAL.json", rec | dict(status="PAUSED_FIXTURE"))
        return
    meter = Meter(3_100_000_000, 51_000_000, pause=out / "pause")
    result = run_cell(row, meter, fixture)
    raw = encode(result)
    require(len(raw) < 6 * 2**20, "Bounded retained observation exceeded per-cell reservation")
    with (out / "RESULT.json").open("xb") as stream:
        stream.write(raw)
    write(out / "FINAL.json", rec | dict(status="SEALED",cells=1,ops=meter.ops,states=meter.states,
          files={"RESULT.json": sha(out / "RESULT.json")}))
    if mode == "corrupt":
        with (out / "RESULT.json").open("ab") as stream:
            stream.write(b"disposable altered D431 result\n")


if __name__ == "__main__":
    main()
