"""D428 Windows Job worker. Every registered geometry is bound before comparison."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("Both Windows Jobs must contain the D428 worker before import")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from d428_engine import Meter, run_role
from d428_inputs import FIXTURE, PURPOSE, encode, require, sha, write


def run(row, out, fixture):
    meter = Meter(300_000_000, 9_000_000, pause=out / "pause")
    with (out / "CELLS.jsonl").open("xb") as stream:
        cell_bytes = 0
        source_sha = None

        def source_seal(source):
            nonlocal source_sha
            source_sha = write(out / "SOURCES.json", source)
            require(sha(out / "SOURCES.json") == source_sha, "Independent bank seal drift")

        def cell_seal(kind, cell):
            nonlocal cell_bytes
            data = encode(dict(kind=kind, source_bank_sha=source_sha, cell=cell))
            cell_bytes += len(data)
            require(cell_bytes <= 3 * 2**20, "Frame-side retention bound")
            stream.write(data)
            stream.flush()

        result = run_role(row, meter, source_seal, cell_seal, fixture)
    require(sha(out / "SOURCES.json") == source_sha, "Bank transcript changed after source seal")
    payload = encode(result)
    require(len(payload) <= 3 * 2**20, "Role payload exceeds evidence reservation")
    with (out / "RESULT.json").open("xb") as stream:
        stream.write(payload)
    return dict(ops=meter.ops, states=meter.states, maps=sum(len(bank["maps"]) for bank in result["banks"]),
                matched=sum(len(cells) for cells in result["comparisons"]),
                G=len(result["G"]), projections=len(result["projection"]),
                files={name: sha(out / name) for name in ("SOURCES.json","CELLS.jsonl","RESULT.json")})


def main():
    path, digest, destination, mode = sys.argv[1:]
    raw = Path(path).read_bytes()
    require(sha256(raw).hexdigest() == digest, "Altered D428 role identity")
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
            stream.write(b"disposable altered D428 result\n")


if __name__ == "__main__":
    main()

