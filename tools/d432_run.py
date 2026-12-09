"""D432 structural and conditional growth phases under one allocation."""
import argparse
from collections import Counter, deque
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sys
import time
from urllib.parse import quote, unquote

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path[:0] = [str(TOOLS), str(ROOT)]
from d403_run import Controller
from d405_run import host_memory
from d409_run import Lease, total_cpu
from d430_engine import encode, require
from d431_run import bindings as prior_bindings, git
from d432_growth import growth_row
from v5_native import Job

ALLOC = ROOT / "runs/d432-plateau-a932"
DOC = ROOT / "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT"
FROZEN = ALLOC / "FROZEN.json"
AUTHORITY = "48da05adeb7ddfcb2000862b9e4e5151b62ae095"
LIVE = "b06615f97ccc68e27c51bf8fe4c2d99d93f14776"
TAG = "fddfc1dd9541324b2ed2de2505bc750b3e3f0b9d"
PEEL = "36ea1603602491bf3c1c5b81ed4c23aaa2210e70"
PURPOSE = "D432 exact affine plateau surgery and conditional activation"
FIXTURE = "D432 disposable isolated plateau and renewal controls"
MIB, GIB = 2**20, 2**30
CAPS = dict(ops=424_750_000_000, states=6_925_000_000, cells=870,
            wall=14_400, cpu=100_000, read=64*GIB, write=24*GIB, evidence=8*GIB, commit=20*GIB)
BRANCH_CAPS = dict(F=225, P=225, G=420)
BUDGETS = dict(F=dict(ops=20_000_000, states=200_000, cells=1),
               P=dict(ops=650_000_000, states=10_000_000, cells=1),
               G=dict(ops=650_000_000, states=11_000_000, cells=1))
BASE = dict(workers=32, worker_commit=512*MIB, combined_job=18*GIB,
            cpu=97_000, wall=14_300, read=60*GIB, write=22*GIB, storage=33*GIB,
            job_cpu=1750, job_wall=3550, job_read=112*MIB, job_write=28*MIB, drain=4,
            controller_ops=1_000_000_000, controller_states=10_000_000, final_reserve=128*MIB)
RECORDS = ("ADMISSION.md", "MATH_REVIEW.md", "FREEZE_REVIEW.md", "READINESS.md", "NATIVE_CONTROLS.json",
           "ISSUED_PACKET.txt", "DECISION.md", "PROOFS.md", "FROZEN.json", "FIXED_CONTROLS.json", "OVERLAP.md",
           "D431_ACCEPTANCE.md")


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def bound_load(path, identity):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == identity, "The actual frozen input bytes differ from admission")
    return json.loads(raw)


def write(path, value):
    data = encode(value)
    with path.open("xb") as stream:
        stream.write(data)
    return sha256(data).hexdigest()


def bindings():
    return prior_bindings() | {(DOC / name).relative_to(ROOT).as_posix(): sha(DOC / name) for name in RECORDS}


def science_gate(out):
    require(out == ALLOC / "I" and not out.exists(), "Initial allocation requires fresh local path")
    require(not git("status", "--porcelain") and git("worktree", "list", "--porcelain").count("worktree ") == 1,
            "Dirty or competing checkout")
    head = git("rev-parse", "HEAD")
    remote = git("ls-remote", "origin", "refs/heads/main", "refs/tags/lcl-v0.1.0-baseline",
                 "refs/tags/lcl-v0.1.0-baseline^{}").splitlines()
    require(git("merge-base", head, AUTHORITY) == AUTHORITY and remote == [
        f"{LIVE}\trefs/heads/main", f"{TAG}\trefs/tags/lcl-v0.1.0-baseline",
        f"{PEEL}\trefs/tags/lcl-v0.1.0-baseline^{{}}"], "Published authority or protected reference drift")
    require(git("rev-parse", "lcl-v0.1.0-baseline") == TAG and
            git("rev-parse", "lcl-v0.1.0-baseline^{}") == PEEL, "Local protected identity drift")
    gate_file = DOC / "RELEASE_GATE.json"
    gate = load(gate_file)
    require(gate["attempt"] == "I" and gate["freeze_sha"] == sha(FROZEN) and
            gate["purpose"] == PURPOSE and gate["caps"] == CAPS and gate["guards"] == BASE,
            "Release identity, freeze or cap mismatch")
    require(git("show", "HEAD:" + gate_file.relative_to(ROOT).as_posix()) ==
            gate_file.read_text(encoding="utf-8").strip(), "Executed admission is not committed")
    require(Path(sys.pycache_prefix).resolve() == ALLOC / "NO_CACHE" and not (ALLOC / "NO_CACHE").exists(),
            "Wrong or occupied Python isolation path")
    actual = bindings()
    require(actual == gate["exact_hashes"], "Reviewed runtime or source changed")
    require(sha(ROOT / "runs/d431-scaffold-a931/I-retained.zip") ==
            "048aefb0dba8b79017351ea85f37609adc7cab2684b4305c38883fdd5ac860a3", "Prior custody drift")
    return dict(main=head, live_main=LIVE, protected_tag=TAG, protected_peel=PEEL,
                freeze_sha=gate["freeze_sha"], attempt="I", caps=CAPS, guards=BASE,
                python=sys.version, interpreter=sys.executable, bindings=actual)


def sealed(path, key, digest, lease, budget, science):
    native = lease.seal(0)
    measured = native["measured"]
    require(measured["peak_tree_commit"] <= BASE["worker_commit"] and not measured["active_processes"],
            "Native worker commitment or drain failure")
    require(total_cpu(measured) <= 1800 and native["elapsed"] <= 3600 and
            measured["read_bytes"] <= 128*MIB and measured["write_bytes"] <= 32*MIB,
            "Worker resource ceiling exceeded")
    terminal = path / "FINAL.json"
    if not terminal.is_file() or native["exit_code"] != 0:
        return dict(native=native, authenticated=False, classifier="UNSEALED_FULL_RESERVATION")
    try:
        receipt = load(terminal)
        require((key, digest) == (receipt["key"], receipt["row_sha"]), "Wrong cell seal")
        if receipt["status"] == "SEALED":
            require(set(receipt["files"]) == {"RESULT.json"} and
                    receipt["files"]["RESULT.json"] == sha(path / "RESULT.json"), "Altered cell output")
            require(all(type(receipt[k]) is int and 0 <= receipt[k] <= budget[k] for k in budget),
                    "Cell reservation exceeded")
            require(native["evidence_before_seal"] <= 8*MIB-64*1024, "Cell evidence reservation exceeded")
        else:
            require(not science and receipt["status"] in {"MEMORY_DENIED", "PAUSED_FIXTURE"},
                    "Unrecognized worker seal")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return dict(native=native, authenticated=False, classifier="ALTERED_SEAL_FULL_RESERVATION",
                    reason=str(exc))
    return dict(native=native, authenticated=True, classifier=receipt["status"],
                receipt=receipt, receipt_sha=sha(terminal))


def structural_rows(scope):
    for row in scope["cells"]:
        yield row | dict(source=scope["sources"][row["source"]], pair=scope["pairs"][row["pair"]])


def launch(scope, out, mode, release=None, fixture_cap=None):
    science = mode == "science"
    require(out.is_relative_to(ROOT/"runs") and out.parent.is_dir() and not out.exists(),
            "Fresh local output required")
    require(scope["purpose"] == (PURPOSE if science else FIXTURE), "Allocation/fixture mismatch")
    rows = list(structural_rows(scope)) if science else scope["cells"]
    if science:
        require(scope["authority"] == AUTHORITY and release is not None and fixture_cap is None and
                Counter(row["branch"] for row in rows) == {"F":225, "P":225}, "Wrong science roster")
    require(rows and len({row["key"] for row in rows}) == len(rows), "Missing or duplicated cell identity")
    ctl = Controller()
    initial = ctl.read()
    started = time.monotonic()
    memory = host_memory()
    width = min(32, os.process_cpu_count() or 1, len(rows),
                max(0, (min(memory["available"], memory["page_available"]) - 3*GIB)//BASE["worker_commit"]))
    if not science:
        width = 1
    require(width > 0 and shutil.disk_usage(out.parent).free >= BASE["storage"] + GIB,
            "Insufficient native admission headroom")
    out.mkdir()
    if release is not None:
        write(out/"RELEASE.json", release | dict(branch_caps=BRANCH_CAPS, budgets=BUDGETS))
    results = {}
    entered = Counter()
    phase_receipts = []
    growth_templates = []
    stop = None
    peak = 0
    seen = set()

    def combined(native):
        now = ctl.read()
        return dict(cpu=total_cpu(native)+(now["cpu_100ns"]-initial["cpu_100ns"])/1e7,
                    read=native["read_bytes"]+now["read"]-initial["read"],
                    write=native["write_bytes"]+now["write"]-initial["write"],
                    wall=time.monotonic()-started, commit=native["peak_tree_commit"]+now["peak_commit"])

    def guard(native):
        stats = combined(native)
        if (out/"pause").exists():
            return "native stop request"
        if any(stats[k] >= BASE[k] for k in ("cpu", "wall", "read", "write")):
            return "shared native time or I/O guard"
        if stats["commit"] >= 19*GIB or shutil.disk_usage(out).free < BASE["storage"]:
            return "shared commitment or storage guard"
        host = host_memory()
        if min(host["available"], host["page_available"]) < 2*GIB:
            return "host drain headroom"
        return None

    def run_phase(shared, label, batch):
        nonlocal stop, peak
        inbound = out / f"rows-{label}"
        inbound.mkdir()
        pending = deque()
        for index, row in enumerate(batch):
            key = row["key"]
            slug = quote(key, safe="")
            require(unquote(slug) == key and slug.casefold() not in seen, "Path/role identity collision")
            seen.add(slug.casefold())
            path = inbound / f"{index:03d}.json"
            identity = write(path, dict(purpose=scope["purpose"], row=row, fixture_cap=fixture_cap))
            pending.append((key, out/slug, path, identity, row["branch"]))
        active = {}
        completed = {}
        while active or (pending and stop is None):
            stop = stop or guard(shared.sample())
            while pending and len(active) < width and stop is None:
                key, path, row, identity, branch = pending.popleft()
                entered[branch] += 1
                require(entered[branch] <= BRANCH_CAPS[branch], "Branch entry ceiling exceeded")
                args = [sys.executable, "-I", "-B", "-X", "pycache_prefix="+str(Path(sys.pycache_prefix).resolve()),
                        str(TOOLS/"d432_worker.py"), str(row), "0"*64 if mode=="tamper" else identity, str(path), mode]
                lease = Lease(shared, path, args, dict(memory=BASE["worker_commit"], processes=1,
                                                      user_cpu_ms=1_775_000 if science else 90_000))
                active[key] = (path, identity, branch, lease)
                peak = max(peak, shared.sample()["active_processes"])
                stop = guard(shared.sample())
            for key, (path, identity, branch, lease) in list(active.items()):
                if lease.proc.poll() is not None:
                    result = sealed(path, key, identity, lease, BUDGETS[branch], science)
                    if not result["authenticated"] and not lease.killed and mode not in {"tamper", "corrupt"}:
                        stop = stop or "unexpected worker failure"
                    completed[key] = result | dict(path=path.relative_to(out).as_posix(), branch=branch)
                    del active[key]
                    continue
                if (path/"ready").exists():
                    if mode == "force" and not lease.killed:
                        lease.terminate("disposable hard interrupt")
                    if mode == "guard":
                        lease.pause("disposable cooperative drain")
                    if mode == "io" and lease.job.sample()["write_bytes"] >= 256*1024:
                        lease.pause("disposable native I/O guard")
                measures = lease.job.sample()
                if (total_cpu(measures) >= BASE["job_cpu"] or time.monotonic()-lease.clock >= BASE["job_wall"] or
                        measures["read_bytes"] >= BASE["job_read"] or measures["write_bytes"] >= BASE["job_write"]):
                    lease.pause("cell native time or I/O guard")
                if stop:
                    lease.pause(stop)
                if lease.paused is not None and time.monotonic()-lease.paused >= BASE["drain"] and not lease.killed:
                    lease.terminate(lease.reason or "native drain expired")
            if active:
                time.sleep(.045)
        require(not shared.sample()["active_processes"], "Phase has undrained Windows Jobs")
        results.update(completed)
        phase = dict(label=label, sealed=sorted(completed), unentered=[item[0] for item in pending],
                     native=combined(shared.sample()), stop=stop)
        write(out/f"PHASE-{label}.json", phase)
        phase_receipts.append(phase)

    def positive(key):
        result = results.get(key)
        if result is None or not result["authenticated"] or result["classifier"] != "SEALED":
            return None
        path = out / result["path"] / "RESULT.json"
        require(sha(path) == result["receipt"]["files"]["RESULT.json"], "Phase operand changed after sealing")
        cell = load(path)
        return cell["witness"] if cell["status"] == "POSITIVE" else None

    with Job(memory=BASE["combined_job"] if science else GIB, processes=width,
             user_cpu_ms=98_000_000 if science else 120_000) as shared:
        run_phase(shared, "structural" if science else "fixture", rows)
        if science and stop is None:
            for row in rows:
                if row["pair"]["activation"] is None:
                    continue
                parent = positive(row["key"])
                if parent is None:
                    continue
                for kind in ("pure", "mixed"):
                    item = growth_row(row["pair"], parent["certificate"], row["key"]+":G:"+kind, kind)
                    growth_templates.append(item | dict(branch="G", mode=kind, parent_key=row["key"],
                                                        parent_result=results[row["key"]]["receipt"]["files"]["RESULT.json"]))
            require(len(growth_templates) <= BRANCH_CAPS["G"], "Conditional growth allocation exceeded")
            write(out/"G-FROZEN.json", dict(phase="from authenticated structural positives", cells=growth_templates))
            pure = [row for row in growth_templates if row["mode"] == "pure"]
            run_phase(shared, "pure", pure)
            if stop is None:
                mixed = []
                for row in growth_templates:
                    if row["mode"] != "mixed":
                        continue
                    pure_key = row["parent_key"] + ":G:pure"
                    witness = positive(pure_key)
                    if witness is not None:
                        row = row | dict(pure_witness=witness,
                                         pure_result=results[pure_key]["receipt"]["files"]["RESULT.json"])
                    mixed.append(row)
                run_phase(shared, "mixed", mixed)
        sample = shared.sample()
        actual = combined(sample)
    charges = Counter(ops=BASE["controller_ops"], states=BASE["controller_states"])
    for result in results.values():
        budget = BUDGETS[result["branch"]]
        if result["authenticated"]:
            charges.update({k: result["receipt"].get(k, 0) for k in budget})
        else:
            charges.update(budget)
    actual["evidence"] = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    reserve = BASE["final_reserve"]
    require(not sample["active_processes"] and all(value <= CAPS[key] for key, value in charges.items()) and
            all(value+(reserve if key in ("write", "evidence") else 0) <= CAPS[key] for key, value in actual.items()),
            "Final native or logical allocation exceeded")
    unopened = [row["key"] for row in [*rows, *growth_templates] if row["key"] not in results]
    receipt = dict(status="STOPPED" if stop else "SEALED", stop=stop, charges=dict(charges), actual=actual,
                   width=width, peak=peak, final_native=sample, results=results, phases=phase_receipts,
                   finalization_reserved_bytes=reserve, unentered=unopened, entries=dict(entered))
    require(len(encode(receipt)) <= reserve, "Final native receipt exceeds its reservation")
    write(out/"NATIVE_FINAL.json", receipt)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--bindings", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    if args.bindings:
        write(out, dict(attempt="I", purpose=PURPOSE, freeze_sha=sha(FROZEN), caps=CAPS, guards=BASE,
                        exact_hashes=bindings()))
    else:
        release = science_gate(out)
        final = launch(bound_load(FROZEN, release["freeze_sha"]), out, "science", release)
        print(final["status"], final["charges"], final["actual"], final["entries"], flush=True)


if __name__ == "__main__":
    main()

