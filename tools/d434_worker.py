"""One D434 cell sharing one cumulative allocation across all lanes and sizes."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("D434 science requires both Windows Jobs")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from d427_engine import Cap, Meter
from d430_engine import encode, require
from d434_run import BUDGETS, FIXTURE, PURPOSE, sha, write
from d434_verify import check_bank_witness
import d434_quota


def run_cell(row, total, overrides):
    sizes = sorted(map(int,row["originals"]))
    carried = row.get("carried", {})
    selector = total.child(overrides.get("ops",total.op_limit-8_000_000),
                           overrides.get("states",total.state_limit-500))
    checking = total.child(7_500_000,400)
    progress = {}
    try:
        base = d434_quota.prepare(row,selector.charge)
    except Cap as exc:
        qs = {}
        for n in map(str,sizes):
            entries = dict(L=dict(status="INCOMPLETE"),M=dict(status="UNENTERED"),
                           G=dict(status="UNENTERED" if len(row["shell"]["spine"])>1 else "INAPPLICABLE"))
            qs[n] = dict(lanes=entries | carried.get(n,{}))
        result = dict(status="INCOMPLETE",reason=str(exc),cursor=dict(action="prepare"),sizes=qs)
    else:
        result = d434_quota.select(base,sizes,selector.charge,carried=carried,cap_type=Cap,progress=progress)

    # Immutable checked positives and dispositions can be sealed after a cooperative stop.
    total.pause = None
    for n,value in result["sizes"].items():
        lanes = value["lanes"]
        for lane,entry in lanes.items():
            if entry["status"] != "POSITIVE":
                continue
            checking.charge(190_000,1)
            origin = entry.get("inherited_from")
            if origin is not None:
                source = lanes[origin]
                require(source["status"] == "POSITIVE","Inherited lane has no exact positive source")
                witness = entry.get("witness") or source["witness"]
            else:
                witness = entry["witness"]
            entry["checked"] = check_bank_witness(row,int(n),lane,witness["labels"])
    total.charge(200_000,1)
    return result | dict(key=row["key"],branch="Q",selector=selector.report(),final=checking.report(),**total.report())


def main():
    path, expected, destination, mode = sys.argv[1:]
    raw = Path(path).read_bytes()
    require(sha256(raw).hexdigest() == expected, "Altered D434 cell identity")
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
    result = run_cell(row,total,overrides or {})
    data = encode(result)
    require(len(data) < 3*2**20,"Bounded retained observation exceeded exact output reservation")
    with (out/"RESULT.json").open("xb") as stream:
        stream.write(data)
    write(out/"FINAL.json",receipt | dict(status="SEALED",cells=1,ops=total.ops,states=total.states,
                                         files={"RESULT.json":sha(out/"RESULT.json")}))
    if mode == "corrupt":
        with (out/"RESULT.json").open("ab") as stream:
            stream.write(b"disposable altered D434 output\n")


if __name__ == "__main__":
    main()

