"""Exact worker for one admitted D433 shell or donor scope."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("D433 science requires both Windows Jobs")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from d427_engine import Cap, Meter
from d430_engine import encode, require, same_graph
from d433_run import BUDGETS, FIXTURE, PURPOSE, sha, write
from d433_verify import alpha_certificate, graft_certificate
import d433_shell


def check_a(row, graph, result, charge):
    unpinned = result["unpinned"]
    if unpinned["status"] == "POSITIVE":
        charge(50_000,1)
        unpinned["check"] = alpha_certificate(graph, unpinned["witness"])
    for donor, receipt in result["donors"].items():
        if receipt["status"] != "POSITIVE":
            continue
        charge(50_000,1)
        witness = receipt["witness"]
        receipt["check"] = alpha_certificate(graph, witness, donor)
        grafts = {}
        for n, original in row.get("clean_originals", {}).get(donor, {}).items():
            charge(50_000,1)
            mapping = original["outer_transport"]
            actual_shell = dict(vertices=sorted(mapping.values()),
                                edges=sorted(sorted((mapping[u],mapping[v])) for u,v in graph["edges"]))
            require(set(mapping) == set(graph["vertices"]) and len(set(mapping.values())) == len(mapping),
                    "A exact-name transport is not bijective")
            if "outer_graph" in original:
                require(same_graph(actual_shell,original["outer_graph"]),"A exact-name transport changed the independent shell")
            transported = {mapping[v]: label for v,label in witness["labels"].items()}
            grafts[n] = graft_certificate(actual_shell,mapping[donor],int(n),original,transported,strict=False)
        receipt["clean_grafts"] = grafts


def check_c(row, graph, result, charge):
    for n, receipt in result["sizes"].items():
        if receipt["status"] != "POSITIVE":
            continue
        charge(70_000,1)
        original = row["originals"][n]
        witness = receipt["witness"]
        verification = graft_certificate(graph,row["donor"],int(n),original,witness["labels"],strict=True)
        require(verification["cut"] == witness["cut"] and verification["n"] == witness["n"],
                "Retained selector cut or size differs from exact source")
        receipt["checked"] = verification


def run_cell(row, total, overrides):
    branch = row["branch"]
    graph = row["shell"]["graph"]
    reserve = 5_000_000 if branch == "A" else 10_000_000
    selector = total.child(overrides.get("ops",total.op_limit-reserve),
                           overrides.get("states",total.state_limit-150))
    final = total.child(reserve-200_000,100)
    sizes = row.get("requested_sizes",sorted(int(n) for n in row.get("originals", {})))
    try:
        outer = d433_shell.prepare(graph, selector.charge)
    except Cap as exc:
        unresolved = dict(status="INCOMPLETE")
        result = dict(status="INCOMPLETE",reason=str(exc),cursor=dict(action="prepare"),counts={})
        if branch == "A":
            result.update(unpinned=unresolved,donors={h:unresolved for h in row["requested"]})
        else:
            result.update(sizes={str(n):unresolved for n in sizes})
    else:
        if branch == "A":
            result = d433_shell.alpha(outer,row["requested"],selector.charge,cap_type=Cap)
        else:
            result = d433_shell.compensated(outer,row["donor"],sizes,selector.charge,cap_type=Cap)
    # Preserve checks on fully returned positives after cooperative interruption.
    total.pause = None
    if branch == "A":
        check_a(row,graph,result,final.charge)
    else:
        check_c(row,graph,result,final.charge)
    total.charge(200_000,1)
    return result | dict(key=row["key"],branch=branch,selector=selector.report(),final=final.report(),**total.report())


def main():
    path, expected, destination, mode = sys.argv[1:]
    raw = Path(path).read_bytes()
    require(sha256(raw).hexdigest() == expected, "Altered D433 cell identity")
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
            stream.write(b"disposable altered D433 output\n")


if __name__ == "__main__":
    main()

