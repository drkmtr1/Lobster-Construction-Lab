"""D427 Windows Job worker. Every registered geometry is bound before comparison."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("Both Windows Jobs must contain the D427 worker before import")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from d427_engine import Meter, execute
from d427_inputs import FIXTURE, PURPOSE, encode, require, sha, write


def run(row, out, fixture):
    meter = Meter(450_000_000, 7_000_000, pause=out / "pause")
    with (out / "FRAMES.jsonl").open("xb") as stream:
        frame_bytes = 0
        source_sha = None

        def source_seal(source):
            nonlocal source_sha
            source_sha = write(out / "SOURCES.json", source)
            require(sha(out / "SOURCES.json") == source_sha, "Independent bank seal drift")

        def frame_seal(digest, frame):
            nonlocal frame_bytes
            data = encode(dict(source=digest, source_bank_sha=source_sha, frame=frame))
            frame_bytes += len(data)
            require(frame_bytes <= 3 * 2**20, "Frame-side retention bound")
            stream.write(data)
            stream.flush()

        result = execute(row, meter, source_seal, frame_seal, fixture)
    require(sha(out / "SOURCES.json") == source_sha, "Bank transcript changed after source seal")
    payload = encode(result)
    require(len(payload) <= 3 * 2**20, "Role payload exceeds evidence reservation")
    with (out / "RESULT.json").open("xb") as stream:
        stream.write(payload)
    return dict(ops=meter.ops, states=meter.states, maps=len(result["S"]["bank"]),
                fixed_frames=sum(len(x["records"]) for x in result["FJ"]),
                adaptive_geometries=len(result["A"].get("geometries", [])),
                adaptive_configs=result["A"].get("counts", {}).get("configurations", 0),
                files={name: sha(out / name) for name in ("SOURCES.json","FRAMES.jsonl","RESULT.json")})


def main():
    path, digest, destination, mode = sys.argv[1:]
    raw = Path(path).read_bytes()
    require(sha256(raw).hexdigest() == digest, "Altered D427 role identity")
    scope = json.loads(raw)
    require(scope["purpose"] == (PURPOSE if mode == "science" else FIXTURE), "Fixture/science context mismatch")
    if mode == "science":
        require(scope.get("fixture_cap") is None, "Science cannot read a disposable override")
        require(scope["row"]["history_sha"] == scope["history_sha"], "Wrong inherited history binding")
    row, out = scope["row"], Path(destination)
    rec = dict(key=row["key"], row_sha=digest)
    if mode in {"memory", "guard", "force", "io"}:
        (out / "ready").touch(exist_ok=False)
        if mode == "memory":
            try:
                bytearray(530 * 2**20)
            except MemoryError:
                write(out / "FINAL.json", rec | dict(status="MEMORY_DENIED"))
                return
            raise ValueError("Hard native private commitment was not enforced")
        if mode == "io":
            with (out / "io.bin").open("xb") as stream:
                stream.write(bytes(2**20))
        while not (out / "pause").exists():
            time.sleep(.020)
        write(out / "FINAL.json", rec | dict(status="PAUSED_FIXTURE"))
        return
    write(out / "FINAL.json", rec | dict(status="SEALED") | run(row, out, scope.get("fixture_cap")))
    if mode == "corrupt":
        with (out / "RESULT.json").open("ab") as stream:
            stream.write(b"disposable altered D427 result\n")


if __name__ == "__main__":
    main()

