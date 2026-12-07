"""Fixed D400 source-only controls; consumes no research roster or database."""

from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from d400_gpu import Scorer, MIB, MIN_HOST_AVAILABLE, HOST_DRAIN_MARGIN, host_memory
from d400_sources import (
    APP, ARCHIVE_EXCLUSION_LIMIT, CPU_OPTIONS, SOURCE_SLOTS, collect_rank_scores, cpu_prefix, cpu_rank_scores, graph_info,
    pack_ranks, sha, stock_source,
)
from v5_native import execute


COUNT = 4096
LOAD_ID = "d400-source-only-fixed-controls"


def fixture(order, family):
    spine_count = order if family == "path" else 1 if family == "star" else order-5
    names = [f"{LOAD_ID}:{order}:{family}:spine:{i}" for i in range(spine_count)]
    spine = names.copy()
    edges = [[a, b] for a, b in zip(spine[:-1], spine[1:], strict=True)]
    if family == "star":
        for i in range(order - 1):
            v = f"{LOAD_ID}:{order}:direct:{i}"
            names.append(v)
            edges.append([spine[0], v])
    elif family == "branch":
        for i, parent in enumerate((spine[0], spine[2])):
            center = f"{LOAD_ID}:{order}:center:{i}"
            names.append(center)
            edges.append([parent, center])
            for j in range(1 + i):
                leaf = f"{LOAD_ID}:{order}:arm:{i}:leaf:{j}"
                names.append(leaf)
                edges.append([center, leaf])
    assert len(names) == order
    return {"names": names, "spine": spine, "edges": edges}


def rejects(expected, call):
    try:
        call()
    except expected as exc:
        return str(exc)
    raise AssertionError("Adverse engineering control was accepted")


def literal_score(batch):
    pairs = tuple(zip(batch.edges[::2], batch.edges[1::2], strict=True))
    return bytes(batch.order - 1 - len({abs(batch.rows[begin + a] - batch.rows[begin + b]) for a, b in pairs})
                 for begin in range(0, batch.order * batch.count, batch.order))


def rank_slice(graph, order, start, count, rows, stock):
    """Compare each packed row to the actual unaltered V5 single unrank."""
    for i in range(count):
        named = stock._permutation(graph, start + i)
        expected = bytes(named[name] for name in graph["names"])
        if rows[i*order:(i+1)*order] != expected:
            raise AssertionError("Consecutive packed rank does not equal actual V5 ordinal")


def no_foreign_q(q):
    # Change the retained name identity without changing order or edge index structure.
    alias = {name: f"{name}:foreign" for name in q["names"]}
    return {"names": list(alias.values()), "spine": [alias[n] for n in q["spine"]],
            "edges": [[alias[a], alias[b]] for a, b in q["edges"]]}


def candidate_ids(records):
    return [(item["source_id"], item["labels"], item["q_identity"]) for item in records]


def read_score_fixture(order, family, stock, *, published):
    q = fixture(order, family)
    published("cpu-reserved", {"order": order, "family": family, "reserved": 512})
    prefix = cpu_prefix(q, [], units=512)
    old = [item["labels"] for item in prefix["fresh"]]
    # On the fixed small star, let the exact early occupied-source window
    # exercise duplicate, selected and checked-but-unselected rank slots.
    if family == "star":
        published("fixture-operand-reserved", {"order": order, "rank": 1024, "reserved": ARCHIVE_EXCLUSION_LIMIT})
        old.extend(stock._permutation(q, i) for i in range(1024, 1024 + ARCHIVE_EXCLUSION_LIMIT))
        if len(old) != ARCHIVE_EXCLUSION_LIMIT + SOURCE_SLOTS:
            raise AssertionError("Missing full observed archived-exclusion boundary")
    else:
        assert prefix["next_rank"] < 512
    start = 1024 if family == "star" else prefix["next_rank"]
    published("cpu-issued", {"order": order, "family": family,
                             "scope": {"reserved": 512}, "receipt": prefix})

    rank_lease = {"start": start, "end": start + COUNT, "reserved": COUNT, "order": order, "family": family}
    published("rank-issued", rank_lease)
    begin = time.perf_counter_ns()
    batch = pack_ranks(q, start, COUNT)
    pack_ns = time.perf_counter_ns() - begin
    rank_slice(q, order, start, COUNT, batch.rows, stock)
    independent = literal_score(batch)
    begin = time.perf_counter_ns()
    cpu_scores = cpu_rank_scores(batch)
    cpu_ns = time.perf_counter_ns() - begin
    if cpu_scores != independent:
        raise AssertionError("Exact CPU bitset scoring and literal fixture oracle disagree")
    init = time.perf_counter_ns()
    with Scorer(APP, order, batch.edges, COUNT, buffer_ceiling=MIB) as gpu:
        init_ns = time.perf_counter_ns() - init
        start_gpu = time.perf_counter_ns()
        gpu.submit(batch.rows, batch.count)
        device_scores, timing = gpu.receive()
        gpu_ns = time.perf_counter_ns() - start_gpu
        device = gpu.info
        explicit = sum(gpu.sizes)
    if device_scores != independent:
        raise ArithmeticError("Actual Radeon lexical rank fixture and independent scores disagree")
    nslots = 2 if family == "star" else 16
    mark = time.perf_counter_ns()
    device_receipt = collect_rank_scores(q, batch, device_scores, old, take=nslots, backend="OpenCL")
    collect_ns = time.perf_counter_ns() - mark
    cpu_receipt = collect_rank_scores(q, batch, cpu_scores, old, take=nslots, backend="CPU",
                                     cpu_reason="fixed independent CPU comparison for Stage E")
    if candidate_ids(device_receipt["fresh"]) != candidate_ids(cpu_receipt["fresh"]):
        raise AssertionError("CPU versus GPU changed exact deterministic source slots")
    if device_receipt["exact_positive_ranks"] != cpu_receipt["exact_positive_ranks"]:
        raise AssertionError("CPU and GPU differed on exact fresh/duplicate selection")
    if family == "star":
        dispositions = {v for _, v in device_receipt["exact_positive_ranks"]}
        if dispositions != {"duplicate", "selected", "above_fresh_selection"}:
            raise AssertionError("Star fixture did not exercise every source selection boundary")
    if batch.start != start or batch.count != COUNT:
        raise AssertionError("Departed from the precharged rank interval")
    if family != "star":
        first_negative = next(i for i,s in enumerate(device_scores) if s)
        forged = cpu_scores[:first_negative] + b"\0" + cpu_scores[first_negative+1:]
        bad_zero = rejects(ArithmeticError, lambda: collect_rank_scores(q, batch, forged, old, backend="OpenCL"))
    else:
        bad_zero = None
    mismatch = rejects(ValueError, lambda: collect_rank_scores(no_foreign_q(q), batch, device_scores, old,
                                                               backend="OpenCL"))
    blocks = {
        "silent_cpu_no_reason": rejects(ValueError, lambda: collect_rank_scores(q, batch, cpu_scores, old,
                                                                                backend="CPU")),
        "forged_positive_independent_rejection": bad_zero,
        "wrong_named_graph": mismatch,
        "too_many_source_slots": rejects(ValueError, lambda: collect_rank_scores(q, batch, device_scores, old,
                                                                                 backend="OpenCL", take=17)),
        "crossing_source_budget": rejects(ValueError, lambda: pack_ranks(q, 16383, 2)),
        "same_graph_wrong_edge_bank": rejects(ValueError, lambda: collect_rank_scores(q, replace(batch, edges=b""),
                                                                                     device_scores, old,
                                                                                     backend="OpenCL")),
    }
    if family == "star":
        blocks["beyond_archived_exclusion_bound"] = rejects(
            ValueError, lambda: collect_rank_scores(q, batch, device_scores, old + [old[0]], backend="OpenCL"))
    return {"order": order, "family": family, "lease": rank_lease, "prefix_next_rank": prefix["next_rank"],
            "prefix_units": prefix["units"], "stock_unrank_controls": COUNT,
            "independent_literal_oracle_sha256": sha(independent), "candidate_assembly_ns": pack_ns,
            "cpu_score_ns": cpu_ns, "device_init_ns": init_ns, "gpu_scoring_wall_ns": gpu_ns,
            "independent_gpu_positive_selection_ns": collect_ns, "device_timing": timing,
            "gpu": device_receipt, "cpu_score_sha256": cpu_receipt["score_sha256"],
            "device": device, "explicit_buffer_bytes": explicit, "checked_exclusion_count": len(old),
            "adverse": blocks}


def frontier_parity(stock, published):
    q = fixture(31, "branch")
    published("cpu-issued", {"order": 31, "family": "branch", "scope": {"reserved": 257}})
    probe = cpu_prefix(q, [], units=257, take=16)
    published("cpu-reference-reserved", {"order": 31, "family": "branch", "reserved": 257})
    state = None
    accepted = []
    count = 0
    for _ in range(257):
        state, raw, sources = stock.propose(q, state, CPU_OPTIONS)
        count += 1
        for labels, _ in sources:
            if labels not in accepted and len(accepted) < 16:
                accepted.append(labels)
        if len(accepted) == 16 or state["done"]:
            break
    if probe["units"] != count or probe["next_rank"] != state["permutation_rank"]:
        raise AssertionError("CPU prefix failed exact continuation at the first unvisited permutation rank")
    if [item["labels"] for item in probe["fresh"]] != accepted:
        raise AssertionError("Actual V5 CPU prefix did not retain ordered novel exact map identities")
    published("rank-boundary-reserved", {"order": 31, "start": state["permutation_rank"], "reserved": 4})
    first = pack_ranks(q, state["permutation_rank"], 4)
    published("cpu-frontier", {"receipt": probe, "first_independent_future_rank": first.start,
                               "stock_boundary_verification": "PASS", "actual_fresh_count": len(accepted)})


def worker(out):
    if sys.stdin.buffer.readline(32) != b"contained\n":
        raise ValueError("No native Job containment for source-only fixture")
    from v5_release import inventory
    release = inventory(APP)
    stock = stock_source(APP)

    def emit(kind, values):
        print(json.dumps({"kind": kind, **values}, sort_keys=True), flush=True)

    emit("bound", {"installed_release": release["manifest_sha256"], "runtime": sys.version,
                   "cwd": str(Path.cwd()), "no_production_db": True, "source": sha(Path(__file__).read_bytes()),
                   "source_component": sha((ROOT / "tools" / "d400_sources.py").read_bytes()),
                   "original_checker": sha((ROOT / "lcl" / "verify.py").read_bytes())})
    frontier_parity(stock, emit)
    for order, family in ((12, "star"), (48, "branch"), (95, "branch")):
        emit("receipt", read_score_fixture(order, family, stock, published=emit))


def supervisor(out):
    out = out.resolve()
    if (out.parent != (ROOT / "runs").resolve() or not out.name.startswith("d400-source-control-")):
        raise ValueError("Choose an exclusive disposable source fixture directory")
    out.mkdir(exist_ok=False)
    cwd = out / "nested-worker"
    cwd.mkdir()
    limits = {"memory_bytes": 768 * MIB, "processes": 1, "cpu_ms": 90_000, "wall_ms": 120_000,
              "read_stop_bytes": 256 * MIB, "write_stop_bytes": 256 * MIB, "log_stop_bytes": 8 * MIB}
    command = [str(APP / "windows-runtime" / "python.exe"), "-I", "-B", "-X", f"pycache_prefix={out/'vacant-cache'}",
               str(Path(__file__).resolve()), str(out), "--worker"]

    def stop():
        if host_memory()["available_physical_bytes"] < MIN_HOST_AVAILABLE + HOST_DRAIN_MARGIN:
            return "combined available physical memory reserve"
        return None

    native = execute(command, limits, out/"raw.jsonl", out/"stderr.txt", cwd=cwd,
                     env=os.environ.copy(), stop=stop)
    info = {"native": native, "limits": limits, "command": command,
            "scope": "independent fixed source-only engineering controls",
            "disposition": "PASS" if native["exit_code"] == 0 and not native["stop"] else "HOLD"}
    with (out/"native.json").open("x", encoding="utf-8") as f:
        json.dump(info, f, sort_keys=True, indent=2)
        f.write("\n")
    print(json.dumps(info))
    return int(info["disposition"] != "PASS")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[2] == "--worker":
        worker(Path(sys.argv[1]).resolve(strict=True))
    elif len(sys.argv) == 2:
        raise SystemExit(supervisor(Path(sys.argv[1])))
    else:
        raise SystemExit("Choose a new disposable source-control directory")
