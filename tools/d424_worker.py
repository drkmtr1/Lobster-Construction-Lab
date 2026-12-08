"""D424 bounded and sealed native group worker."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("Two native Jobs must contain the worker before import")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from d424_engine import Meter, run_group
from d424_inputs import FIXTURE, GROUP_OPS, PURPOSE, encode, require, sha, write


def run_row(row, out, mode):
    require(not Path(sys.pycache_prefix).exists(), "Isolation prefix occupied")
    counts = Counter()
    ops = 0
    groups = row["groups"]
    with ((out/"BANKS.jsonl").open("xb") as banks,
          (out/"RESULTS.jsonl").open("xb") as results,
          (out/"SEALS.jsonl").open("xb") as seals):
        for item in groups:
            if (out/"pause").exists():
                break
            meter = Meter(out/"pause", 120 if mode == "counter" else (24_061 if mode == "midcell" else GROUP_OPS))
            bank_bytes = 0

            def freeze(bank):
                nonlocal bank_bytes
                payload = encode(dict(group=item["digest"], bank=bank))
                bank_bytes = len(payload)
                require(bank_bytes < 40*1024, "Source bank exceeds per-group drainage reservation")
                banks.write(payload)
                banks.flush()
                return sha256(payload).hexdigest()

            result = run_group(row, item, meter, freeze)
            payload = encode(result)
            require(bank_bytes + len(payload) + 512 <= 64*1024, "Group exceeded evidence reservation")
            results.write(payload)
            results.flush()
            seals.write(encode(dict(group=item["digest"], bank=result["bank_sha"],
                                    result=sha256(payload).hexdigest(), ops=result["ops"])))
            seals.flush()
            counts.update(result["counts"])
            counts["entered"] += 1
            counts["group_caps"] += "cap" in result
            ops += result["ops"]
    return dict(registered=len(groups), entered=counts["entered"], counts=dict(counts), ops=ops,
                banks_sha=sha(out/"BANKS.jsonl"), results_sha=sha(out/"RESULTS.jsonl"), seals_sha=sha(out/"SEALS.jsonl"),
                unentered=[item["digest"] for item in groups[counts["entered"] :]])


def main():
    infile, digest, dest, mode = sys.argv[1:]
    raw = Path(infile).read_bytes()
    require(sha256(raw).hexdigest() == digest, "Altered D424 row identity")
    scope = json.loads(raw)
    require(scope["purpose"] == (PURPOSE if mode == "science" else FIXTURE), "D424 purpose mismatch")
    row, out = scope["row"], Path(dest)
    receipt = dict(key=row["key"], row_sha=digest)
    if mode in {"memory", "guard", "force", "io"}:
        (out/"ready").touch(exist_ok=False)
        if mode == "memory":
            try:
                bytearray(530 * 2**20)
            except MemoryError:
                write(out/"FINAL.json", receipt | dict(status="MEMORY_DENIED"))
                return
            raise RuntimeError("Private commitment not enforced")
        if mode == "io":
            with (out/"io.bin").open("xb") as f:
                f.write(bytes(2**20))
        while not (out/"pause").exists():
            time.sleep(.020)
        write(out/"FINAL.json", receipt | dict(status="PAUSED_FIXTURE"))
        return
    write(out/"FINAL.json", receipt | dict(status="SEALED") | run_row(row, out, mode))
    if mode == "corrupt":
        with (out/"RESULTS.jsonl").open("ab") as damaged:
            damaged.write(b"disposable altered outgoing receipt\n")


if __name__ == "__main__":
    main()
