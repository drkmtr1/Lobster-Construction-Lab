"""Synthetic Job controls with direct argument vectors and deterministic handshakes."""
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from binding import unique_file


def probe(variant, out):
    if variant in {"interrupt", "exception"}:
        args = [sys.executable, "-I", "-S", "-B", str(Path(__file__)), "child", str(out)]
        subprocess.run(args, timeout=30, check=True)
    elif variant == "job-slots":
        subprocess.run([sys.executable, "-I", "-S", "-B", "-c", "print('uncontained slot')"],
                       timeout=10, check=True)
        raise RuntimeError("JOB_SLOT_CAP_NOT_ENFORCED")
    elif variant == "memory":
        try:
            _ = bytearray(384 << 20)
        except MemoryError as exc:
            raise RuntimeError("MEMORY_ALLOCATION_DENIED") from exc
        raise RuntimeError("JOB_MEMORY_CAP_NOT_ENFORCED")
    elif variant in {"scratch", "read", "write"}:
        data = b"Q" * 65536
        resource = out/"bounded.bin"
        with resource.open("xb", buffering=0) as f:
            for _ in range(64 if variant == "read" else 512):
                f.write(data)
                time.sleep(.01)
        if variant == "read":
            with resource.open("rb", buffering=0) as stream:
                while stream.read(len(data)):
                    time.sleep(.01)
        raise RuntimeError("SAMPLED_LIMIT_NOT_ENFORCED")


if __name__ == "__main__":
    unique_file(Path(sys.argv[2])/"ready", b"child active\n")
    print("CONTROL_CHILD_READY", flush=True)
    time.sleep(15)

