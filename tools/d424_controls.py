"""Disposable qualification and prescribed retained Case 11 control for D424."""
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d424_engine import Cap, Meter, allocate, independent_plan, prepare, source_receipt
from d424_inputs import FIXTURE, FROZEN, base_graph, load, require, sha, write
from d424_run import launch
from d423_engine import tests


def disposable(kind):
    pair = [("L", "U"), ("L", "a"), ("L", "b"), ("L", "m")]
    if kind == "opposite":
        pair[2] = ("U", "b")
    graph = base_graph(["L", "U", "a", "b", "m"], pair)
    restored = [("m", "j"), ("j" if kind == "arm" else "m", "k")]
    group = dict(digest="disposable", h={"L":0, "U":4}, a=1, s=3, d=0, component=None, g={},
                 pool=[1, 2, 3], singletons=[("a","L"),("b","U" if kind=="opposite" else "L"),("m","L")],
                 prior=None)
    row = dict(key="test:role:00", route="IJ", kind=kind, Q=graph, deleted=["j","k"], restored=restored,
               original=base_graph([*graph["vertices"],"j","k"],pair+restored), groups=[group])
    return row, group


def literal(graph, labels):
    n = len(graph["vertices"])
    return (set(labels) == set(graph["vertices"]) and sorted(labels.values()) == list(range(n))
            and sorted(abs(labels[u]-labels[v]) for u,v in graph["edges"]) == list(range(1,n)))


def literal_target(labels,cuts,order):
    n = len(labels)+len(order)
    holes = [p+i for i,p in enumerate(cuts)]
    slots = [i for i in range(n) if i not in holes]
    return {v:slots[r] for v,r in labels.items()} | dict(zip(order,holes))


def check_oracles():
    meter = Meter()
    cells = 0
    for kind in ("siblings","arm","opposite"):
        row, group = disposable(kind)
        pre = prepare(row, group, meter)
        frame = pre[2][0]
        maps = []
        for word in permutations(group["pool"]):
            labels = frame[1] | {v:(w if u=="L" else 4-w) for (v,u),w in zip(group["singletons"],word)}
            if literal(row["Q"],labels):
                maps.append(labels)
        require(bool(allocate(group,pre,frame,meter))==bool(maps),"Source mismatch versus tiny permutation oracle")
        for cuts, order in tests(5,row["deleted"]):
            answer = allocate(group,pre,frame,meter,cuts,order)
            oracle = [m for m in maps if literal(row["original"],literal_target(m,cuts,order))]
            require(bool(answer)==bool(oracle) and (not oracle or answer["labels"] in oracle),
                    "Exact physical joint permutation oracle disagrees")
            cells += 1
        if kind != "opposite":
            order = ["j","k"]
            answer = allocate(group,pre,frame,meter,(1,1),order)
            require(answer is not None and answer["labels"]["m"]==1,"Wrong coincident restored owner")
    row, group = disposable("siblings")
    try:
        prepare(row, group | {"singletons":[("a","U"),("b","L"),("m","L")]}, meter)
    except ValueError:
        pass
    else:
        raise ValueError("Altered physical host accepted")

    longer = dict(d=0, s=6, a=3, singletons=[("l","L"),("k","K"),("a","H"),("b","H"),("v","U"),("w","U")])
    plan = independent_plan(longer,(0,{"L":0,"K":2,"H":10,"U":9},{}))
    require(plan["mechanism"]=="TWO_LOWER_INTERVAL" and plan["names_by_weight"][2]=="l"
            and plan["names_by_weight"][3]=="k","Long d=0 interval-cycle control failed")
    one_low = dict(d=0,s=6,a=3,singletons=[("k","L"),("a","H"),("b","H"),("v","U"),("w","U"),("z","U")])
    plan = independent_plan(one_low,(0,{"L":1,"H":10,"U":9},{}))
    require(plan["mechanism"]=="ONE_LOWER" and plan["names_by_weight"][2]=="k","One-lower selector failed")

    row = next(r for r in load(FROZEN)["rows"] if r["key"]=="case:11:log:02")
    group = next(g for g in row["groups"] if any(x["frame"]=="06/0/1" for x in g["aliases"]))
    pre = prepare(row,group,meter)
    from d424_engine import describe_prior
    prior = source_receipt(row,group,pre,describe_prior(group,pre),meter)
    require([c["indices"] for c in prior["cycles"] if len(c["indices"])>1]==[[1,3,2]]
            and prior["exact_plan"],"Retained shifted Case 11 arithmetic triplet changed")
    limited = Meter(limit=12)
    try:
        limited.tick(13)
    except Cap:
        require(limited.count==0,"Denied precharge created a charge")
    else:
        raise ValueError("Primitive cap failed")
    return dict(tiny_joint_cells=cells,coincident=True,arm=True,invalid_host_rejected=True,long_cycle=True,
                one_lower=True,retained_triplet=True,denied_precharge=True,charged_support_ops=meter.count)


def native(root):
    row, _ = disposable("arm")
    scope = dict(purpose=FIXTURE, rows=[row])
    records = {}
    for mode in ("fixture","counter","midcell","guard","force","io","memory","tamper","corrupt"):
        out = root/mode
        native = launch(scope,out,mode)
        result = native["results"][row["key"]]
        require(native["final_native"]["active_processes"]==0 and native["peak"]==1,"Failed native drainage")
        expected = dict(force="UNSEALED_FULL_RESERVATION",tamper="UNSEALED_FULL_RESERVATION",
                        guard="PAUSED_FIXTURE",io="PAUSED_FIXTURE",memory="MEMORY_DENIED",
                        fixture="SEALED",counter="SEALED",midcell="SEALED",corrupt="ALTERED_SEAL_FULL_RESERVATION")[mode]
        require(result["classifier"]==expected,"Wrong native fixture disposition")
        if mode in ("force","tamper","corrupt"):
            require(native["charges"]["groups"]==1 and native["charges"]["ops"]==60_000_000,"Missing reservation charge")
        if mode in ("fixture","counter"):
            record = load_lines(out/result["path"]/"RESULTS.jsonl")[0]
            require((record["I"],record["J"])==("POSITIVE","POSITIVE") if mode=="fixture"
                    else record["source"]=="INCOMPLETE","Wrong contained fixture result")
        if mode == "midcell":
            record = load_lines(out/result["path"]/"RESULTS.jsonl")[0]
            require(record["cap"]["stage"] in ("I","J") and record["cap"]["cursor"]["entered"]
                    and record["cap"]["unsealed_cell_ops"]>0,"Missing entered interrupted cell")
        records[mode] = dict(classifier=expected, sha256=sha(out/"NATIVE_FINAL.json"),
                             charges=native["charges"],actual=native["actual"])
    try:
        launch(scope,root/"fixture","fixture")
    except ValueError as exc:
        require("Fresh local path" in str(exc),"Wrong exclusive output failure")
    else:
        raise ValueError("Occupied output accepted")
    files = {p.relative_to(root).as_posix():sha(p) for p in root.rglob("*") if p.is_file()}
    pack = root/"QUALIFICATION.zip"
    with ZipFile(pack,"x",ZIP_DEFLATED) as z:
        for name in sorted(files):
            z.write(root/name,name)
    with ZipFile(pack) as z:
        require(z.testzip() is None and {n:sha256(z.read(n)).hexdigest() for n in z.namelist()}==files,
                "Qualification archive did not read back")
    return dict(records=records,pack_sha=sha(pack),members=len(files),local=root.as_posix(),exclusive=True)


def load_lines(path):
    import json
    return [json.loads(b) for b in path.read_bytes().splitlines()]


if __name__=="__main__":
    dest = Path(sys.argv[1]).resolve()
    dest.mkdir()
    mathematical = check_oracles()
    write(dest/"MATH.json", mathematical)
    write(dest/"CONTROLS.json",dict(math=mathematical,native=native(dest),status="PASS"))
