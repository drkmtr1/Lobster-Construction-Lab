"""One D435 graft with shared limits across fixed and redistributed stocks."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("D435 science requires both Windows Jobs")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from d427_engine import Cap, Meter
from d430_engine import encode, require
from d435_run import BUDGETS, FIXTURE, PURPOSE, sha, write
from d435_verify import check_stock_witness
import d435_stock


def run_cell(row, total, overrides, pause=None):
    known = row.get("carried", {})
    n = row["n"]
    stock_results = {}
    fixed = known.get("fixed", row.get("prior", {}).get("fixed"))
    flexible = None
    selector = total.child(total.op_limit - 8_000_000, total.state_limit - 500)
    checking = total.child(7_500_000, 400)
    stocks = row["stocks"]
    require(len(stocks) <= 84 and len({stock["key"] for stock in stocks}) == len(stocks),
            "Invalid frozen stock menu")
    require(fixed is None or fixed["status"] in {"EXHAUSTED", "POSITIVE"},
            "Wrong fixed carry scope")
    stop = None
    for stock in stocks:
        key = stock["key"]
        is_fixed = stock["vector"] == row["fixed"]["vector"]
        if flexible is not None or stop is not None:
            stock_results[key] = dict(status="UNVISITED", stock_identity=stock["identity"])
            continue
        meter = selector.child(overrides.get("ops", 498_900_000),
                               overrides.get("states", 9_999_998))
        wall_start, cpu_start = time.monotonic(), time.process_time()
        progress = {}

        def charge(ops, states=0):
            if time.process_time() - cpu_start > 177 or time.monotonic() - wall_start > 590:
                raise Cap("stock vector time guard")
            meter.charge(ops + 4, states)

        try:
            charge(1000, 1)
            base = d435_stock.prepare(row, stock, charge)
            entry = d435_stock.allocate(base, n, charge, cap_type=Cap, progress=progress)
        except Cap as exc:
            entry = dict(status="INCOMPLETE", reason=str(exc), cursor=progress)
        final_ops, final_states = 0, 0
        if entry["status"] == "POSITIVE":
            # Only the retained certificate and its seal use the finalization reserve.
            total.pause = None
            final_ops, final_states = 1_000_000, 1
            checking.charge(final_ops, final_states)
            witness = entry["witness"]
            check = check_stock_witness(row, stock, n, witness["labels"])
            entry = entry | dict(checked=check)
            total.pause = pause
        cpu, wall = time.process_time()-cpu_start, time.monotonic()-wall_start
        require(cpu <= 180 and wall <= 600, "Per-stock native time ceiling exceeded")
        entry = entry | dict(stock_identity=stock["identity"], vector=stock["vector"],
                             cpu=cpu, wall=wall, ops=meter.ops+final_ops, states=meter.states+final_states)
        stock_results[key] = entry
        snapshot = {name: entry[name] for name in ("status", "vector", "stock_identity")}
        snapshot["stock_key"] = key
        if is_fixed:
            require(fixed is None, "Replayed fixed-stock predicate")
            fixed = snapshot | dict(evidence="DISCOVERY")
        if entry["status"] == "POSITIVE":
            flexible = snapshot | dict(evidence="INHERITED_FIXED" if is_fixed else "DISCOVERY")
        if (pause is not None and pause.exists()) or selector.ops >= selector.op_limit - 1000 or selector.states >= selector.state_limit:
            stop = "graft allocation or native stop"

    total.pause = None
    if fixed is None:
        fixed = dict(status="UNENTERED")
    if flexible is None:
        unresolved = any(v["status"] in {"INCOMPLETE", "UNVISITED"} for v in stock_results.values())
        flexible = dict(status="INCOMPLETE" if unresolved else "EXHAUSTED")
    total.charge(50_000 + 1500 * len(stocks), 1)
    status = "INCOMPLETE" if flexible["status"] == "INCOMPLETE" or fixed["status"] in {"INCOMPLETE","UNENTERED"} else "COMPLETE"
    return dict(key=row["key"], branch="Q", original_identity=row["identity"], n=n, status=status,
                fixed=fixed, flexible=flexible, stock_order=[x["key"] for x in stocks],
                stocks=stock_results, selector=selector.report(), final=checking.report(), **total.report())


def main():
    path, expected, destination, mode = sys.argv[1:]
    raw = Path(path).read_bytes()
    require(sha256(raw).hexdigest() == expected, "Altered D435 cell identity")
    wrapper = json.loads(raw)
    row, out = wrapper["row"], Path(destination)
    require(wrapper["purpose"] == (PURPOSE if mode == "science" else FIXTURE), "Science/fixture identity differs")
    overrides = wrapper.get("fixture_cap")
    require(mode != "science" or overrides is None, "Science limits are not fixture options")
    receipt = dict(key=row["key"],row_sha=expected)
    if mode in {"memory","guard","force","io"}:
        (out/"ready").touch(exist_ok=False)
        if mode == "memory":
            try:
                bytearray(530*2**20)
            except MemoryError:
                write(out/"FINAL.json",receipt | dict(status="MEMORY_DENIED"))
                return
            raise ValueError("512 MiB worker commitment did not enforce")
        if mode == "io":
            with (out/"io.bin").open("xb") as stream:
                stream.write(bytes(2**20))
        while not (out/"pause").exists():
            time.sleep(.020)
        write(out/"FINAL.json",receipt | dict(status="PAUSED_FIXTURE"))
        return
    budget = BUDGETS[row["branch"]]
    total = Meter(budget["ops"],budget["states"],pause=out/"pause")
    result = run_cell(row,total,overrides or {},out/"pause")
    data = encode(result)
    require(len(data) < 7*2**20,"Bounded retained observation exceeded exact output reservation")
    with (out/"RESULT.json").open("xb") as stream:
        stream.write(data)
    write(out/"FINAL.json",receipt | dict(status="SEALED",cells=1,ops=total.ops,states=total.states,
                                         files={"RESULT.json":sha(out/"RESULT.json")}))
    if mode == "corrupt":
        with (out/"RESULT.json").open("ab") as stream:
            stream.write(b"disposable altered D435 output\n")


if __name__ == "__main__":
    main()

