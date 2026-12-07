"""D400 source freeze and indexed restoration workers. No release entry point."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import multiprocessing
from math import factorial
from pathlib import Path
import sys
import time

from tools.d400_cuts import CutIndex
from d400_cpu import APP, canonical, record

WORKERS = 8
PREFIX_UNITS = 512
LOG_UNITS = 16384
SOURCE_LIMIT = 16
GPU_MIN_ORDER = 90
GPU_BATCH = 4096
# Eighty percent of the actual 528,638-byte stable simultaneous allocation
# exercised at order 128. This bounds explicit cl_mem, not driver commitment.
DEVICE_CAP = 422_910
STATUSES = {
    "historical": "H", "retained_collision": "C", "inner_weight_reject": "I",
    "host_reject": "R", "positive": "P",
}
MAX_CUT_RECORD = 16 << 20


def path_inputs():
    repo = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(APP), str(repo), str(repo / "tools")]


def source_prefix(graph, excluded):
    path_inputs()
    from d400_sources import cpu_prefix

    return cpu_prefix(graph, excluded, units=PREFIX_UNITS, take=SOURCE_LIMIT)


def gpu_unit(batch, scorer):
    scorer.submit(batch.rows, batch.count)
    scores, profile = scorer.receive()
    if profile["kernel_ns"] is None or type(profile["kernel_ns"]) is not int or profile["kernel_ns"] < 0:
        raise ValueError("Radeon device time is unmeasured")
    if sum(scorer.sizes) > DEVICE_CAP:
        raise ValueError("Radeon explicit allocation exceeds qualified bound")
    return scores, {"backend": "OpenCL", "device_info": scorer.info,
                   "measured_device_ns": profile["kernel_ns"], "buffers": sum(scorer.sizes),
                   "profile": profile}


def complete_log(graph, preserved, prefix, path, ledger, should_stop):
    from contextlib import nullcontext
    from d400_gpu import Scorer
    import d400_sources as source

    names = tuple(sorted(graph["names"]))
    selected = list(prefix["fresh"])
    excludes = {tuple(r) for r in preserved["eligible_archive_ranks"]}
    used = prefix["units"]
    if not 0 <= used <= PREFIX_UNITS or len(selected) > SOURCE_LIMIT:
        raise ValueError("Source prefix crossed its finite bound")
    for x in selected:
        ranks = tuple(x["labels"][v] for v in names)
        if ranks in excludes:
            raise ValueError("Fresh CPU source matches an eligible archived map")
        excludes.add(ranks)
    rank = prefix["next_rank"]
    available = factorial(len(names))
    edges = bytes(x for u,v in graph["edges"] for x in (graph["names"].index(u), graph["names"].index(v)))
    eligible_gpu = len(names) >= GPU_MIN_ORDER and min(available-rank, LOG_UNITS-used) >= GPU_BATCH
    device = (Scorer(APP, len(names), edges, GPU_BATCH, buffer_ceiling=DEVICE_CAP)
              if eligible_gpu and len(selected) < SOURCE_LIMIT and not should_stop() else nullcontext(None))
    accounting = [dict(prefix=prefix, allocation=PREFIX_UNITS)]
    with device as scorer:
        while (used < LOG_UNITS and rank < available and len(selected) < SOURCE_LIMIT
               and not should_stop()):
            take = min(GPU_BATCH, LOG_UNITS-used, available-rank)
            mark = f"permutations-{rank:06d}-{rank+take:06d}"
            ledger.leasing(mark, {"scope": "new source-only rank interval", "first": rank,
                                  "stop": rank+take, "units_reserved": take})
            batch = source.pack_ranks(graph, rank, take)
            if scorer is None or take < 512:
                scores = source.cpu_rank_scores(batch)
                meter = {"backend": "CPU", "measured_device_ns":0,
                         "reason": "below qualified productive GPU order or batch threshold"}
            else:
                scores,meter = gpu_unit(batch,scorer)
            batch_out = source.collect_rank_scores(graph,batch,scores,[dict(zip(names,row,strict=True)) for row in sorted(excludes)],
                 take=SOURCE_LIMIT-len(selected),backend=meter["backend"],cpu_reason=meter.get("reason"))
            extra = batch_out["fresh"]
            for x in extra:
                ranks = tuple(x["labels"][v] for v in names)
                if ranks in excludes:
                    raise ValueError("Fresh source overlaps already supplied map")
                excludes.add(ranks)
            selected.extend(extra)
            receipt = {"outcome":batch_out, "rank_window":[rank,rank+take], "used":take, "measurement":meter}
            ledger.settled(mark, receipt)
            used += take
            rank += take
            accounting.append(receipt)
    report = dict(independent_additional_sources=selected, retained_sources=preserved["archived_sources"],
                  fresh_vacancies=SOURCE_LIMIT-len(selected), units=used,
                  continuation_rank=rank, archive_vacancies=preserved["archived_vacancies"],
                  slot_status="guarded-prefix" if should_stop() else
                  "positive-stop" if len(selected)==SOURCE_LIMIT else
                  "rank-menu-complete" if rank==available else "bounded-prefix",
                  assets=accounting)
    record(path / "source_inventory.json", report)
    return report


class LeaseLedger:
    """Only the containing coordinator writes leased and settled evidence."""

    def __init__(self, root):
        self.root = root
        root.mkdir(exist_ok=False)

    def leasing(self, key, detail):
        record(self.root / (key+".reserved.json"),detail)

    def settled(self, key, detail):
        record(self.root / (key+".committed.json"),detail)


def source_original(job, retained, out, should_stop=lambda:False):
    path_inputs()
    logs = job["deletion_logs"]
    if len(logs) != len(retained["logs"]) or not 1 <= len(logs) <= 8:
        raise ValueError("Workload differs from the actual frozen deletion menu")
    result = {}
    paths = []
    with ProcessPoolExecutor(max_workers=min(WORKERS,len(logs)),
                             mp_context=multiprocessing.get_context("spawn")) as pool:
        pending = {}
        for log, archived in zip(logs, retained["logs"], strict=True):
            if should_stop():
                break
            if log["ordinal"] != archived["ordinal"] or log["removed"] != archived["removed"]:
                raise ValueError("Archived context does not match frozen actual deletion")
            graph = log["source"]
            lane = out / f"log-{log['ordinal']:02d}"
            lane.mkdir(exist_ok=False)
            ledger = LeaseLedger(lane / "leases")
            ledger.leasing("prefix",{"scope":"stock independent V5 CPU proposal prefix","units_reserved":PREFIX_UNITS})
            names = tuple(sorted(graph["names"]))
            excluded = [dict(zip(names, ranks, strict=True)) for ranks in archived["eligible_archive_ranks"]]
            f = pool.submit(source_prefix, graph, excluded)
            pending[f] = (log,archived,lane,ledger)
        # Stable original/deletion order remains the source-selection order.
        # CPU prefixes of other logs continue while this queue scores one Q.
        for f,(log,archived,lane,ledger) in pending.items():
            prefix = f.result()
            ledger.settled("prefix",prefix)
            result[str(log["ordinal"])] = complete_log(log["source"],archived,prefix,lane,ledger,should_stop)
            paths.append(str((lane/"source_inventory.json").relative_to(out)))
    units = sum(row["units"] for row in result.values())
    if units > 8 * LOG_UNITS:
        raise ValueError("Original source ceiling exceeded")
    return dict(used=units, inventories=paths, guarded=should_stop(), logs={
        k:{"sources":len(r["independent_additional_sources"]), "vacancies":r["fresh_vacancies"],
           "retained":len(r["retained_sources"]),"units":r["units"],"status":r["slot_status"]}
        for k,r in result.items()})


def score_source(graph, original_digest, removed, labels, old, first_row, stop_row):
    index = CutIndex(graph, removed, labels, expected_graph_digest=original_digest)
    letters = bytearray()
    positive = []
    adverse = {}
    start = None
    for event in index.sweep(old,first_row=first_row,stop_row=stop_row):
        if start is None:
            start = event.ordinal
        if event.ordinal != start+len(letters):
            raise ValueError("Noncontiguous named cut lease")
        letters.extend(STATUSES[event.status].encode("ascii"))
        if event.status == "positive":
            positive.append(asdict(event))
        elif event.status not in adverse and event.status != "historical":
            sample = asdict(event)
            sample["old_edge_receipts"] = [
                {"edge": interval.edge, "old_weight": interval.upper-interval.lower,
                 "crossed_cuts": [c for c in event.placement.cuts if interval.lower < c <= interval.upper]}
                for interval in index.intervals
            ]
            adverse[event.status] = sample
    result = dict(first_ordinal=start, scope=[first_row,stop_row], codes=letters.decode("ascii"),
                  count=len(letters), positives=positive, adverse=adverse)
    if len(canonical(result)) > MAX_CUT_RECORD:
        raise ValueError("Cut receipt reached bounded worker wire ceiling")
    return result


def cut_original(job, history, inventories, out, should_stop=lambda:False):
    path_inputs()
    from tools.d400_retained import history_for_job

    old = history_for_job(job, history)
    graph, digest = job["checker_graph"], job["independent_original_graph_digest"]
    actual = []
    for log in job["deletion_logs"]:
        inventory = inventories[str(log["ordinal"])]
        labels = [s["labels"] for s in inventory["retained_sources"] + inventory["independent_additional_sources"]]
        if len(labels) > 32 or len({canonical(l) for l in labels}) != len(labels):
            raise ValueError("Duplicate or oversized frozen source pool")
        for i,source in enumerate(labels):
            index = CutIndex(graph,log["removed"],source,expected_graph_digest=digest)
            hist = {index.identity:old[index.identity]} if index.identity in old else {}
            actual.append((log,i,source,index,hist))
    if sum(item[3].legal_assignment_count for item in actual) > 2334720:
        raise ValueError("Original cut ceiling exceeded")
    if not actual:
        return dict(source_slots=0, counts={}, visited=0)
    ledger = LeaseLedger(out/"cut_leases")
    counts = Counter()
    works = ((log,i,labels,index,hist,lo,min(lo+8,index.row_count))
             for log,i,labels,index,hist in actual for lo in range(0,index.row_count,8))
    pending = {}
    before = time.perf_counter_ns()
    with ProcessPoolExecutor(max_workers=min(WORKERS,len(actual)),
                             mp_context=multiprocessing.get_context("spawn")) as pool:
        def fill():
            while len(pending) < WORKERS and not should_stop():
                item = next(works,None)
                if item is None:
                    break
                log,i,labels,index,hist,lo,hi = item
                key = f"log-{log['ordinal']:02d}-source-{i:02d}-rows-{lo:03d}-{hi:03d}"
                if len(log["removed"]) == 1:
                    start,stop=lo,hi
                else:
                    start=lo*(2*index.row_count-lo+1)
                    stop=hi*(2*index.row_count-hi+1)
                ledger.leasing(key,dict(actual_log=log["ordinal"],source_index=i,actual_source_labels=labels,
                                       cut_slots_reserved=stop-start, cut_rows=[lo,hi],
                                       ordinal_interval=[start,stop], removed=log["removed"]))
                pending[pool.submit(score_source,graph,digest,log["removed"],labels,hist,lo,hi)] = (
                    key,stop-start,start)
        fill()
        while pending:
            complete = next(iter(pending))
            key,expected,first = pending.pop(complete)
            result = complete.result()
            if result["count"] != expected or result["first_ordinal"] != first:
                raise ValueError("Incomplete stable cut-index lease")
            counts.update(result["codes"])
            ledger.settled(key,result)
            fill()
    return dict(source_slots=len(actual), counts=dict(counts), visited=sum(counts.values()), guarded=should_stop(),
                elapsed_ns=time.perf_counter_ns()-before)
