"""D368 exact admission-bound single-original scientific worker."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREV = HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
RETAINED = HERE.with_name("D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT") / "RETAINED_SELECTION.json"
if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
    raise SystemExit("Use the frozen runtime with -I -S -B")
sys.path[:0] = [str(HERE), str(ROOT), str(PREV)]
import encodings.cp437  # Standard ZIP name decoder also exercised in fixed controls.
import hashlib
import json
import shutil
import traceback

from support366 import Native, LimitReached
from lcl.verify import verify_graph, verify_certificate
from roster368 import PROFILES
import entry368
import packets368

GIB = 1 << 30
MIB = 1 << 20
RUNROOT = ROOT / "runs" / "d368-initial-v1"
SUPPORT = ROOT / "runs" / "d368-controls-v3"
ROSTER = HERE / "FROZEN_ROSTER.json"
FREEZE = HERE / "SOURCE_FREEZE.json"
RELEASE = HERE / "RELEASE.json"
COUNTS = {"single": 120, "twogap": 12, "dp_states": 60_000, "dp_steps": 1_000_000,
          "expansions": 15, "moves": 500_000, "edges": 16_000_000, "raw": 64*MIB}
LIMITS = {"read": GIB, "write": GIB, "cpu": 300, "wall": 450}
PINNED = ("worker368.py", "entry368.py", "packets368.py", "roster368.py", "controls368.py",
          "FROZEN_ROSTER.json", "ISSUED_PACKET.md", "ISSUED_INPUT.txt", "SERIAL_LAUNCH.ps1", "prior/entry368.degree-order-pre-review.py")
REVIEWED_FILES = ("ADMISSION.md", "MATH_REVIEW.md", "IMPLEMENTATION_REVIEW.md",
                  "SOURCE_FREEZE.json", "CONTROL_RECEIPT.json")


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def read(path):
    assert path.stat().st_size <= 2*MIB, path
    return json.loads(path.read_bytes())


def save(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(data, stream, sort_keys=True, indent=2)
        stream.write("\n")


def sources():
    paths = [HERE / n for n in PINNED]
    paths.extend((RETAINED, PREV/"support366.py", ROOT/"lcl"/"verify.py", ROOT/"lcl"/"model.py"))
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}


def imports():
    exe = Path(sys.executable).resolve()
    paths = {exe, exe.with_name(f"python{sys.version_info.major}{sys.version_info.minor}.dll")}
    for module in tuple(sys.modules.values()):
        for key in ("__file__", "__cached__"):
            value = getattr(module, key, None)
            if value and Path(value).is_file():
                paths.add(Path(value).resolve())
    return {str(p): sha(p) for p in sorted(paths) if p.is_file()}


class Meter:
    """One campaign-case meter shared by entry, moves, audit charges and output."""
    def __init__(self, native, counts=None):
        self.native = native
        self.start = native.sample()
        self.caps = COUNTS if counts is None else counts
        self.used = dict.fromkeys(self.caps, 0)
        self.until_check = 0

    def check(self):
        end = self.native.sample()
        if shutil.disk_usage(ROOT).free < 32*GIB:
            raise LimitReached("disk floor")
        for key, reserve in (("read", 4*MIB), ("write", 4*MIB), ("cpu", 2), ("wall", 2)):
            value = end[key] if key != "wall" else end[key] - self.start["wall"]
            if value >= LIMITS[key] - reserve:
                raise LimitReached("original:"+key)
        self.until_check = 1024

    def charge(self, key, n=1):
        assert type(n) is int and n >= 0 and key in self.used, (key, n)
        value = self.used[key] + n
        if value > self.caps[key] - (2*MIB if key == "raw" else 0):
            raise LimitReached("original:"+key)
        self.until_check -= min(n, 1024) if key != "raw" else min(n//256 + 1, 1024)
        if self.until_check <= 0 or key in ("single", "twogap", "expansions"):
            self.check()
        self.used[key] = value


def checked_zero(graph, digest, labels, meter):
    meter.charge("edges", 2*len(graph["edges"]))
    named = dict(zip(sorted(graph["vertices"]), labels, strict=True))
    check = verify_certificate(graph, named, digest)
    assert check["valid"], check
    return check


def u3_seed(graph, digest):
    selected = read(RETAINED)["cases"]["U3"]
    row = selected["retained"]["C"]["row"]
    assert selected["graph"] == graph and selected["graph_digest"] == digest
    assert row["id"] == 57 and row["parent"] == 49 and row["depth"] == 8
    assert not selected["retained"]["C"]["expanded"]
    assert row["S"] == 210 and row["P"] == 3
    return tuple(row["labels"])


def gate(freeze_sha, release_sha):
    assert sha(FREEZE) == freeze_sha and sha(RELEASE) == release_sha, "incorrect release hashes"
    release = read(RELEASE)
    expected = {n: sha(HERE/n) for n in REVIEWED_FILES}
    assert release == {"status": "D1_EXECUTED_INDEPENDENTLY_REVIEWED", "cases": list(PROFILES),
                       "envelope": "INITIAL", "files": expected}, "unissued scope/review"
    f = read(FREEZE)
    assert f["sources"] == sources() and f["imports"] == imports(), "frozen source or runtime drift"
    assert f["counts"] == COUNTS and f["limits"] == LIMITS and f["python"] == sys.version


def run(native, case, freeze_sha, release_sha):
    gate(freeze_sha, release_sha)
    meter = Meter(native)
    meter.check()
    record, = (r for r in read(ROSTER)["entries"] if r["case"] == case)
    graph = record["graph"]
    assert graph["profile"] == PROFILES[case]
    check = verify_graph(graph)
    assert check["valid"] and check["graph_digest"] == record["graph_digest"]
    assert record["order"] <= 24 and record["N"] <= 12
    root = RUNROOT / case
    root.mkdir()
    save(root/"START.json", {"case": case, "graph_digest": record["graph_digest"],
                            "scope": "INITIAL", "source_freeze": freeze_sha,
                            "release": release_sha, "native": meter.start})
    result = {}
    status = "PROVISIONAL"
    error = None
    trace_digest = hashlib.sha256()
    try:
        with (root/"TRACE.jsonl").open("xb") as trace:
            def emit(event):
                raw = (json.dumps(event, separators=(",", ":"), sort_keys=True)+"\n").encode()
                meter.charge("raw", len(raw))
                trace.write(raw)
                trace_digest.update(raw)
            def emit_terminal(event):
                raw = (json.dumps(event, separators=(",", ":"), sort_keys=True)+"\n").encode()
                assert len(raw) <= MIB and meter.used["raw"] + len(raw) <= COUNTS["raw"] - MIB
                trace.write(raw)
                trace_digest.update(raw)
                meter.used["raw"] += len(raw)
            meter.charge("edges", len(graph["edges"]))
            entry = entry368.entry(graph, meter, emit)
            result["entry"] = entry
            seeds = []
            for name in ("one", "two"):
                seed = entry[name]
                if seed is not None and all(seed != other for _, other in seeds):
                    seeds.append((name, seed))
            if case == "U3":
                seed = u3_seed(graph, record["graph_digest"])
                same = [tag for tag, other in seeds if seed == other]
                if same:
                    emit({"event": "seed_alias", "tag": "D366-C-57", "alias_of": same[0]})
                else:
                    seeds.append(("D366-C-57", seed))
            result["seed_tags"] = [name for name, _ in seeds]
            result["correction"] = packets368.correction(
                graph, seeds, meter, emit,
                lambda labels: checked_zero(graph, record["graph_digest"], labels, meter),
                emit_terminal=emit_terminal)
    except (LimitReached, KeyboardInterrupt) as exc:
        status, error = "INCOMPLETE", str(exc) or type(exc).__name__
    except Exception:
        status, error = "INVALIDATED", traceback.format_exc()[-8192:]
    end = native.sample()
    summary = {"case": case, "status": status, "error": error, "counters": meter.used,
               "preseal": end, "results": result, "graph_digest": record["graph_digest"]}
    save(root/"SUMMARY.json", summary)
    summary_sha = sha(root/"SUMMARY.json")
    observed = native.sample()
    raw = sum(p.stat().st_size for p in root.iterdir() if p.is_file())
    excess = (any(observed[k] > LIMITS[k] for k in ("cpu", "read", "write"))
              or observed["wall"]-meter.start["wall"] > LIMITS["wall"]
              or raw > COUNTS["raw"]-32768)
    save(root/"SEAL.json", {"case": case, "preseal_sample": observed,
                           "observed_excess": excess, "raw_before_seal": raw,
                           "summary_sha256": summary_sha,
                           "trace_sha256": trace_digest.hexdigest(),
                           "wall_s": observed["wall"]-meter.start["wall"]})
    print(case, status, meter.used, flush=True)
    return int(excess or status == "INVALIDATED" or error == "KeyboardInterrupt")


def main():
    import controls368
    operation, *args = sys.argv[1:]
    native = Native()
    if operation == "controls" and not args:
        SUPPORT.mkdir()
        try:
            def closed_gate():
                assert not FREEZE.exists() and not RELEASE.exists() and not RUNROOT.exists()
                try:
                    gate("0"*64, "0"*64)
                except FileNotFoundError:
                    assert not RUNROOT.exists()
                    return True
                raise AssertionError("missing release did not block work")
            checks = controls368.run(native, Meter, save, checked_zero, read(RETAINED), closed_gate, SUPPORT)
            save(SUPPORT/"CONTROL_RECEIPT.json", {"status": "PASS", "checks": checks,
                 "sources": sources(), "imports": imports(), "python": sys.version, "native": native.sample()})
        except Exception:
            save(SUPPORT/"FAILED.json", {"status": "FAIL", "error": traceback.format_exc()})
            raise
        return 0
    if operation == "freeze" and not args:
        receipt = read(HERE/"CONTROL_RECEIPT.json")
        assert receipt["status"] == "PASS" and receipt["sources"] == sources() and receipt["imports"] == imports()
        save(FREEZE, {"sources": receipt["sources"], "imports": receipt["imports"],
                      "python": sys.version, "counts": COUNTS, "limits": LIMITS,
                      "control_sha": sha(HERE/"CONTROL_RECEIPT.json")})
        return 0
    if operation == "run" and len(args) == 3 and args[0] in PROFILES:
        return run(native, *args)
    raise SystemExit("Unknown or unauthorized operation")


if __name__ == "__main__":
    sys.exit(main())
