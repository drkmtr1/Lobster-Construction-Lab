"""One contained D401 process pool, one resident Radeon queue and one integrator."""

from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor, as_completed
import ctypes as ct
from ctypes import wintypes as wt
import json
import multiprocessing as mp
import os
from pathlib import Path
import queue
import shutil
import subprocess
import sys
import threading
import time

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "child":
    if sys.stdin.buffer.readline() != b"contained\n":
        raise RuntimeError("Native launch handshake required")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d401_roster import APP, ROOT, SNAP, canonical
from d400_gpu import Scorer, _checked_tree, host_memory
from v5_native import IO, execute, windows_call
from v5_release import inventory, sha

RUNTIME = APP / "windows-runtime/python.exe"
CAPSULE = ROOT / "evidence/validation/D401_A7_EXPLORATORY_RECONNAISSANCE"
ROSTER = CAPSULE / "FROZEN_ROSTER.json"
GIB, MIB = 1 << 30, 1 << 20
CPU_MS, WALL_MS, IO_BYTES = 1_382_400_000, 43_200_000, 2 << 40
DEVICE_BYTES = 1 << 20
STORAGE_FLOOR = 24 * GIB
STORAGE_CEILING = 32 * GIB
IDENTITY_INPUTS = [*sorted((ROOT / "tools").glob("d401_*.py")), ROSTER,
                   ROOT / "lcl/verify.py", ROOT / "lcl/__init__.py",
                   ROOT / "tools/v5_native.py", ROOT / "tools/v5_release.py",
                   SNAP / "d400_cuts.py", SNAP / "d400_gpu.py"]
RPC = None


def save(path, item):
    with path.open("xb") as out:
        out.write(canonical(item) + b"\n")
        out.flush()
        os.fsync(out.fileno())


def load(path):
    return json.loads(path.read_bytes())


def affinity():
    api = ct.WinDLL("kernel32", use_last_error=True)
    current = windows_call(api, "GetCurrentProcess", wt.HANDLE)
    masks = windows_call(api, "GetProcessAffinityMask", wt.BOOL, wt.HANDLE,
                         ct.POINTER(ct.c_size_t), ct.POINTER(ct.c_size_t))
    allowed, system = ct.c_size_t(), ct.c_size_t()
    if not masks(current(), ct.byref(allowed), ct.byref(system)):
        raise ct.WinError(ct.get_last_error())
    return allowed.value.bit_count()


def identities():
    app = APP.resolve(strict=True)
    release = inventory(app)
    checked = {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in IDENTITY_INPUTS}
    return {"checkout_sources": checked, "v5_manifest": release["manifest_sha256"],
            "v5_files": release["files"], "runtime": sha(RUNTIME.read_bytes()),
            "opencl": sha((Path(os.environ["SystemRoot"]) / "System32/OpenCL.dll").read_bytes())}


def limits(folder, slots, fixture):
    cpu = min(affinity(), slots)
    host = host_memory()
    disk = shutil.disk_usage(folder).free
    if not cpu or disk < STORAGE_FLOOR + STORAGE_CEILING + GIB:
        raise ValueError("Current scoped CPU or storage envelope is unavailable")
    memory = host["available_physical_bytes"] - 8 * GIB - 256 * MIB
    if memory < 2 * GIB:
        raise ValueError("Insufficient physical memory headroom")
    return {"workers": cpu, "processes": cpu + 3, "memory_bytes": memory,
            "active_ram_floor": 8 * GIB + 128 * MIB, "disk_floor": STORAGE_FLOOR + 128 * MIB,
            "cpu_ms": 220_000 if fixture else CPU_MS - 180_000,
            "wall_ms": 120_000 if fixture else WALL_MS - 45_000,
            "read_stop_bytes": GIB if fixture else IO_BYTES - GIB,
            "write_stop_bytes": GIB if fixture else IO_BYTES - GIB,
            "log_stop_bytes": 8 * MIB, "retained_stop_bytes": STORAGE_CEILING - 128 * MIB,
            "device_bytes": DEVICE_BYTES, "startup": {"host": host, "free_storage_bytes": disk}}


class Resident(Scorer):
    """Allocate one maximum-order scoreboard. Rebind only the checked graph arguments."""

    def __init__(self, cap):
        edges = bytes(x for i in range(127) for x in (i, i + 1))
        super().__init__(APP, 128, edges, 256, buffer_ceiling=cap)
        self.upload_ns = 0

    def score(self, n, edges, values, count):
        if (n, edges) != (self.order, self.edges):
            _checked_tree(n, edges)
            data = edges or b"\0"
            before = time.perf_counter_ns()
            self.check(self.clEnqueueWriteBuffer(self.device.queue, self.edge_buffer, 1, 0, len(data),
                                                 data, 0, None, None))
            order = ct.c_uint(n)
            self.check(self.device.SetKernelArg(self.device.kernel, 2, ct.sizeof(order), ct.byref(order)))
            self.upload_ns = time.perf_counter_ns() - before
            self.order, self.edges = n, edges
        else:
            self.upload_ns = 0
        self.submit(values, count)
        scores, stats = self.receive()
        return list(scores), {**stats, "graph_upload_wall_ns": self.upload_ns, "backend": "Radeon OpenCL"}


def dispatch(requests, answers, folder, cap, ready, failed, halt):
    try:
        with Resident(cap) as device, (folder / "gpu.jsonl").open("xb", buffering=0) as ledger:
            save(folder / "device.json", {"identity": device.info, "bytes": sum(device.sizes), "limit": cap})
            ready.set()
            seq = 0
            charged = 0
            while not halt.is_set():
                try:
                    slot, n, edges, values, count = requests.get(timeout=0.1)
                except queue.Empty:
                    continue
                if count > device.batch:
                    raise ValueError("Unqualified resident batch")
                seq += 1
                ledger.write(canonical({"ticket": seq, "slot": slot, "proposals": count,
                                        "phase": "dispatch", "monotonic_ns": time.perf_counter_ns()}) + b"\n")
                before = time.perf_counter_ns()
                scores, stats = device.score(n, edges, values, count)
                # Charge the whole serial request duration, which bounds its
                # queued GPU writes, profiling, kernel and reads together.
                charged += time.perf_counter_ns() - before
                stats.update(ticket=seq, charged_device_ns=charged)
                ledger.write(canonical({"phase": "complete", **stats}) + b"\n")
                answers[slot].put((scores, stats))
    except BaseException as e:
        failed.append(repr(e))
        ready.set()
        raise


def init_rpc(requests, answers, counter, barrier):
    global RPC
    with counter.get_lock():
        slot = counter.value
        counter.value += 1
    RPC = requests, answers[slot], slot
    if barrier is not None:
        barrier.wait(timeout=30)


def rpc_score(graph, candidates, gpu=False, **options):
    if not gpu or RPC is None:
        raise RuntimeError("Explicit Radeon route is unavailable")
    requests, answer, slot = RPC
    names = graph["names"]
    n = len(names)
    positions = {v: i for i, v in enumerate(names)}
    edges = bytes(positions[v] for e in graph["edges"] for v in e)
    alphabet = set(range(n))
    rows = []
    for item in candidates:
        if item.keys() != positions.keys() or set(item.values()) != alphabet or any(type(x) is not int for x in item.values()):
            raise ValueError("Unexpected candidate alphabet at the score boundary")
        rows.append(bytes(item[v] for v in names))
    requests.put((slot, n, edges, b"".join(rows), len(rows)), timeout=30)
    return answer.get(timeout=60)


def child(spec, out):
    from d401_work import run_job
    from d401_controls import worker as fixture_worker
    if identities() != spec["identities"]:
        raise RuntimeError("Actual source/runtime identities differ from the release")
    if out != out.resolve() or not (out / "allocation.claim").is_file():
        raise RuntimeError("Fresh absolute native output was not reserved")
    claims = spec["lease_ids"]
    rows = load(ROSTER)["jobs"] if spec["mode"] == "science" else [dict(id=f"fixture-{i:02d}", slot=i) for i in range(len(claims))]
    if claims != [j["id"] for j in rows] or len(set(claims)) != len(rows):
        raise RuntimeError("Lease rows differ from the frozen roster")
    ctx = mp.get_context("spawn")
    workers = spec["limits"]["workers"]
    requests = ctx.Queue(maxsize=workers)
    answers = [ctx.Queue(maxsize=1) for _ in range(workers)]
    counter = ctx.Value("i", 0)
    barrier = ctx.Barrier(workers) if spec["mode"] == "fixture" and not spec["interrupt_control"] else None
    ready, halt = threading.Event(), threading.Event()
    failures = []
    device = threading.Thread(target=dispatch, args=(requests, answers, out, spec["limits"]["device_bytes"],
                               ready, failures, halt), daemon=True)
    device.start()
    if not ready.wait(40) or failures:
        raise RuntimeError(f"Radeon qualification/connect failed: {failures}")
    pause = out / "PAUSE"
    f = run_job if spec["mode"] == "science" else fixture_worker
    results = {}
    try:
        with ProcessPoolExecutor(workers, mp_context=ctx, initializer=init_rpc,
                                 initargs=(requests, answers, counter, barrier)) as pool:
            # This round-robin crosses A/B/C before assigning a second graph
            # from a branch. Long jobs cannot block the other perspectives
            # at the start. Each lease owns an exclusive named output.
            rows.sort(key=lambda r: (r["slot"], r.get("branch", "")))
            index = {}
            live = iter(rows)
            for row in live:
                index[pool.submit(f, row, out, pause)] = row["id"]
                if len(index) == workers:
                    break
            while index:
                future = next(as_completed(list(index)))
                identifier = index.pop(future)
                try:
                    result = future.result()
                except BaseException:
                    if not pause.exists():
                        with pause.open("ab") as flag:
                            flag.write(b"worker failure\n")
                    raise
                if result["id"] != identifier or identifier in results:
                    raise RuntimeError("Duplicated or misrouted lease")
                results[identifier] = result
                save(out / (identifier + ".seal.json"), result)
                if not pause.exists() and not failures:
                    row = next(live, None)
                    if row is not None:
                        index[pool.submit(f, row, out, pause)] = row["id"]
    finally:
        halt.set()
        device.join(timeout=15)
        if device.is_alive():
            raise RuntimeError("Unsettled device work requires explicit recovery disposition")
    if failures:
        raise RuntimeError(f"Radeon service did not complete: {failures}")
    save(out / "campaign.json", {"sealed": sorted(results), "unvisited": [k for k in claims if k not in results],
                                 "pause": pause.exists(), "worker_processes": counter.value})


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args]).decode().strip()


def reserve(out, mode, stamp):
    if mode == "science":
        # Canonical allocation claim is independent of a caller-chosen raw
        # output directory. No replacement or resume launch on a spent claim.
        stamp.mkdir(parents=True, exist_ok=True)
        save(stamp / "D401-I.claim", {"output": str(out), "created_ns": time.time_ns()})
    out.mkdir(parents=False)
    save(out / "allocation.claim", {"mode": mode, "created_ns": time.time_ns()})


def current_io():
    api = ct.WinDLL("kernel32", use_last_error=True)
    current = windows_call(api, "GetCurrentProcess", wt.HANDLE)
    get = windows_call(api, "GetProcessIoCounters", wt.BOOL, wt.HANDLE, ct.POINTER(IO))
    counters = IO()
    if not get(current(), ct.byref(counters)):
        raise ct.WinError(ct.get_last_error())
    return counters.read_bytes, counters.write_bytes


def launch(mode, out, release=None, interrupt=False):
    out = out.resolve()
    if not out.parent.is_dir() or not out.is_relative_to(ROOT / "runs"):
        raise ValueError("The declared fresh custody folder must be below ignored runs/")
    roster = load(ROSTER)
    lease_ids = [r["id"] for r in roster["jobs"]] if mode == "science" else [f"fixture-{i:02d}" for i in range(affinity())]
    conf = limits(out.parent, len(lease_ids), mode != "science")
    bind = identities()
    if mode == "science":
        artifact = load(release)
        if artifact["disposition"] != "RELEASED" or artifact["allocation"] != "I":
            raise ValueError("Discovery release is absent")
        if artifact["identities"] != bind or artifact["lease_ids"] != lease_ids:
            raise ValueError("Discovery release is stale")
        head = git("rev-parse", "HEAD")
        remote = git("ls-remote", "origin", "refs/heads/main").split()[0]
        if head != remote or head != artifact["checkpoint"] or git("status", "--porcelain"):
            raise ValueError("Live main differs from the clean release binding")
        for key in ("authority", "admission", "math", "topology", "readiness"):
            row = artifact["review"][key]
            proof = ROOT / row["path"]
            if not proof.resolve().is_relative_to(CAPSULE) or sha(proof.read_bytes()) != row["sha256"]:
                raise ValueError(f"Inconsistent live {key} receipt")
        if (conf["workers"] != artifact["workers"] or conf["memory_bytes"] < artifact["memory_bytes"]
                or conf["startup"]["free_storage_bytes"] < artifact["minimum_free_bytes"]):
            raise ValueError("Current native capacity is outside the admitted envelope")
        conf["memory_bytes"] = artifact["memory_bytes"]
    reserve(out, mode, ROOT / "runs/d401-authority")
    # The exact input identities are checked again inside the Job. The bundled
    # runtime is isolated from stale Python caches on the nested worker path.
    spec = {"mode": mode, "identities": bind, "lease_ids": lease_ids, "limits": conf,
            "interrupt_control": interrupt}
    spec_path = out / "lease.json"
    save(spec_path, spec)
    received = {"peak_active_processes": 0, "available_ram_min": conf["startup"]["host"]["available_physical_bytes"],
                "free_disk_min": conf["startup"]["free_storage_bytes"], "retained_max": 0}
    start_perf, start_cpu, start_io = time.perf_counter(), time.process_time(), current_io()
    request = out / "PAUSE"
    pause_at, sampled = None, 0.0
    def observe(job):
        nonlocal pause_at, sampled
        now = time.perf_counter()
        received["peak_active_processes"] = max(received["peak_active_processes"], job["active_processes"])
        if now - sampled < 0.2:
            return
        sampled = now
        mem, free = host_memory()["available_physical_bytes"], shutil.disk_usage(out).free
        r, w = current_io()
        taken = sum(p.stat().st_size for p in list(out.iterdir()) if p.is_file())
        received["retained_max"] = max(received["retained_max"], taken)
        received["available_ram_min"] = min(received["available_ram_min"], mem)
        received["free_disk_min"] = min(received["free_disk_min"], free)
        # Reserve a bounded drain window and stop issuing work while there
        # is still room to account for every active lease and native child.
        conditions = {
            "RAM": mem < conf["active_ram_floor"], "disk": free < conf["disk_floor"],
            "native process peak": job["active_processes"] > conf["processes"],
            "retained": taken >= conf["retained_stop_bytes"],
            "combined read": job["read_bytes"] + r - start_io[0] >= conf["read_stop_bytes"] - 128 * MIB,
            "combined write": job["write_bytes"] + w - start_io[1] >= conf["write_stop_bytes"] - 128 * MIB,
            "combined CPU": (job["user_100ns"] + job["kernel_100ns"]) / 10_000
                            + (time.process_time() - start_cpu) * 1000 >= conf["cpu_ms"] - 15_000,
            "wall": (now - start_perf) * 1000 >= conf["wall_ms"] - 20_000,
            "fixture interruption": interrupt and job["active_processes"] >= 3
                                    and (out / "gpu.jsonl").is_file() and (out / "gpu.jsonl").stat().st_size > 0,
        }
        reasons = [k for k, triggered in conditions.items() if triggered]
        if reasons and not request.exists():
            save(request, {"reasons": reasons})
        if request.exists() and pause_at is None:
            pause_at = now

    env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1"}
    cmd = [str(RUNTIME), "-I", "-B", "-X", f"pycache_prefix={out / 'unwritten-cache'}",
           str(Path(__file__).resolve()), "child", str(out)]
    result = execute(cmd, conf, out/"stdout.txt", out/"stderr.txt", cwd=out, env=env,
                     observe=observe, stop=lambda: "native drain grace expired"
                     if pause_at is not None and time.perf_counter() - pause_at >= 15 else None)
    finish_io = current_io()
    result.update(sampled=received, supervisor_cpu_seconds=time.process_time() - start_cpu,
                  supervisor_io=[finish_io[i] - start_io[i] for i in range(2)], limits=conf,
                  stopwatch_wall_seconds=time.perf_counter() - start_perf)
    cpu = (result["measured"]["user_100ns"] + result["measured"]["kernel_100ns"]) / 10_000
    io_totals = {key: result["measured"][key] + result["supervisor_io"][i]
                 for i, key in enumerate(("read_bytes", "write_bytes"))}
    charged = 0
    pending = None
    score_file = out / "gpu.jsonl"
    if score_file.is_file():
        for line in score_file.open("rb"):
            item = json.loads(line)
            if item["phase"] == "dispatch":
                if pending is not None:
                    raise RuntimeError("Overlapping native device tickets")
                pending = item["ticket"]
            elif item["ticket"] != pending or item["charged_device_ns"] < charged:
                raise RuntimeError("Mismatched native device receipt")
            else:
                pending = None
                charged = item["charged_device_ns"]
    result.update(combined_cpu_ms=cpu + result["supervisor_cpu_seconds"] * 1000,
                  combined_io=io_totals, device_charged_ns=charged, uncertain_device_ticket=pending)
    save(out / "native.json", result)
    if (result["combined_cpu_ms"] >= (240_000 if mode != "science" else CPU_MS)
            or result["stopwatch_wall_seconds"] * 1000 >= (140_000 if mode != "science" else WALL_MS)
            or max(io_totals.values()) >= (2 * GIB if mode != "science" else IO_BYTES)
            or charged >= WALL_MS * 1_000_000 or received["retained_max"] >= STORAGE_CEILING
            or pending is not None or received["peak_active_processes"] > conf["processes"]):
        raise RuntimeError("Final native charges require recovery disposition")
    print(json.dumps(result), flush=True)
    if result["exit_code"] or result["stop"] or result["measured"]["active_processes"]:
        raise RuntimeError("Unexpected native stop. Hold the allocation and retain its partial custody.")


def main():
    parser = ArgumentParser()
    parser.add_argument("mode", choices=("child", "fixture", "science"))
    parser.add_argument("output", type=lambda p: Path(p).resolve())
    parser.add_argument("--release", type=lambda p: Path(p).resolve())
    parser.add_argument("--interrupt", action="store_true")
    args = parser.parse_args()
    if args.mode == "child":
        child(load(args.output / "lease.json"), args.output)
    else:
        launch(args.mode, args.output, args.release, args.interrupt)


if __name__ == "__main__":
    import d401_native
    d401_native.main()
