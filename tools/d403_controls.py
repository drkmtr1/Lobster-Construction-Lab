"""Unrelated fixed qualification controls for the D403 path."""
from collections import Counter
from itertools import permutations
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d403_freeze import make
from d403_run import BASE, check_release, launch
from d403_signed import (CANCEL, RECORD, SPLIT, U0, V0, Z0, check_context, classify,
                         columns, groups, lift, menu, require, wire)


def fixture():
    f = {"s": 0, "z": 2, "u": 5, "r": 4, "v": 1, "w": 3}
    q = dict(vertices=sorted(f), edges=sorted(sorted(e) for e in
             (("s","z"),("s","u"),("s","r"),("r","v"),("r","w"))))
    t = dict(vertices=sorted([*f,"y"]), edges=sorted([*q["edges"],["r","y"]]))
    return make("fixture", "control", q, t, f, "y", "r", dict(origin="fixed-control"), {})


def literal(c, triple):
    z, u, v = triple
    f, graph = c["labels"], c["source"]
    parents = {t: h for h, pool in groups(graph).items() for t in pool}
    p = {t: abs(f[t] - f[parents[t]]) for t in triple}
    rows = dict()
    for a, b in graph["edges"]:
        lo, hi = sorted((f[a],f[b]))
        d = hi-lo
        if d == p[z]:
            continue
        rows[d] = tuple(int(lo<f[t]<hi)-int(p[t]<d) for t in triple)
    if not all(a == b+e for a,b,e in rows.values()):
        return 0
    separate_u = any(b != 0 and e == 0 for a,b,e in rows.values())
    separate_v = any(e != 0 and b == 0 for a,b,e in rows.values())
    return (1 | (U0 if all(b==0 for a,b,e in rows.values()) else 0) |
            (V0 if all(e==0 for a,b,e in rows.values()) else 0) |
            (Z0 if all(a==0 for a,b,e in rows.values()) else 0) |
            (SPLIT if separate_u and separate_v else 0) |
            (CANCEL if any(b*e==-1 for a,b,e in rows.values()) else 0))


def rejects(thunk, field):
    try:
        thunk()
    except (ValueError, KeyError) as e:
        require(field in str(e), "Wrong adverse-control rejection")
        return str(e)
    raise ValueError("Adverse control admitted: " + field)


def main():
    out = Path(sys.argv[1]).resolve()
    out.mkdir()
    c = fixture()
    q, labels = c["source"], c["labels"]
    pools = groups(q)
    col = columns(q, labels, pools)
    require(col["v"] == (2, 0, 3) and col["w"] == (0, 2, 1), "Fixed omitted row control")
    require(classify(col,"z","u","v") == 15 and classify(col,"u","z","v") == 0, "Guard control")
    target = {"s":0,"v":1,"y":2,"w":3,"r":4,"u":5,"z":6}
    require(lift(c,"z","u","v") == target, "Literal sibling names in signed reconstruction")
    roster = out/"fixture.json"
    roster.write_bytes(wire({"contexts":[c]}))
    normal = launch("fixture", roster, out/"normal")
    require(normal["within_packet"] and normal["exit_code"] == 0 and normal["stop"] is None, "Fixture Job normal")
    times = launch("fixture", roster, out/"pause", pause=True)
    require(times["within_packet"] and times["exit_code"] == 0 and
            '"event":"incomplete"' in (out/"pause"/"progress.jsonl").read_text(), "Orderly stop")
    stop = launch("stop-control", roster, out/"kill",
                  limits=BASE | dict(wall_ms=1500, cpu_ms=1000), force_stop=True)
    require(stop["within_packet"] and stop["stop"] == "disposable forced stop" and
            (out/"kill"/"stop-prefix").is_file(), "Actual native interruption and preserved prefix")
    io = launch("stop-control", roster, out/"io",
                limits=BASE | dict(wall_ms=1500, cpu_ms=1000, read_stop_bytes=1))
    require(io["within_packet"] and io["stop"] in ("sampled native I/O stop threshold",
                                                    "combined native I/O guard"), "Native I/O adverse guard")
    memory = launch("stop-control", roster, out/"memory",
                    limits=BASE | dict(wall_ms=1500, cpu_ms=1000, controller_commit_stop_bytes=1))
    require(memory["within_packet"] and memory["stop"] == "controller commit guard", "Controller memory guard")
    native = (out/"normal"/"fixture.bin").read_bytes()
    named_rows = [(q["vertices"][z], q["vertices"][u],q["vertices"][v], f)
                  for z,u,v,f in RECORD.iter_unpack(native)]
    exact = [(*t,literal(c,t)) for t in permutations(sorted(n for p in pools.values() for n in p),3)
             if any(t[0] in pool and t[1] in pool for pool in pools.values()) and t[2] in pools["r"]]
    require(sorted(named_rows) == sorted(exact), "Independent literal guard oracle mismatch")
    require([r[:3] for r in named_rows] == list(menu(pools,"r")), "Physical menu ordering mismatch")
    records = [json.loads(row) for row in (out/"normal"/"progress.jsonl").read_bytes().splitlines()]
    charge = next(i for i,e in enumerate(records) if e["event"] == "charge" and e["kind"] == "triples")
    first = next(i for i,e in enumerate(records) if e["event"] == "chunk")
    require(charge < first and records[charge]["amount"] == len(exact), "Qualification precharge")
    require(any(e["event"]=="witness" and e["labels"]==target for e in records), "Exact named positive missing")
    adverse = dict(
        host=rejects(lambda: check_context(c|{"host":"s"}), "Target differs"),
        origin=rejects(lambda: check_context(c|{"arm":"A","provenance":{"origin":"D401-source-only"}}),
                       "Unbound D401 source ancestry"),
        labels=rejects(lambda: check_context(c|{"labels":labels|{"z":0}}), "unchanged checker"),
        stale=rejects(lambda: check_release(dict(main="stale"), "stale", roster, out/"stale"),
                      "Stale or unauthorized release"))
    try:
        launch("fixture", roster, out/"normal")
    except FileExistsError:
        adverse["exclusive"]="Actual exclusive output rejection"
    else:
        raise ValueError("Repeated fixture output admitted")
    report = dict(status="PASS", fixture_counts=dict(Counter(x[3] for x in named_rows)),
                  precharge=records[charge], canonical_omitted_row=2, adverse=adverse,
                  normal=normal, pause=times, hard_stop=stop, io_guard=io, memory_guard=memory,
                  approved_role="fixed-control")
    with (out/"CONTROL_RECEIPT.json").open("xb") as f:
        f.write(wire(report))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

