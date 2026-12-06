"""D369 custody and arithmetic on expressly selected D368 retained records only."""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.with_name("D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS")
sys.path.insert(0, str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")))
from support366 import Native

SELECTION = {"S1": [("two","C")], "S3": [("two","A")], "S6": [("two","A")],
             "U3": [("one","A"),("one","B")]}


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def actual(graph, names, labels):
    assert sorted(labels) == list(range(len(names)))
    f = dict(zip(names,labels,strict=True))
    weights = [abs(f[u]-f[v]) for u,v in graph["edges"]]
    m = len(weights)
    hist = Counter(weights)
    lam = [sum((k-w)* (hist[w]-1) for w in range(1,k)) for k in range(m+1)]
    return {"labels":f,"weights":weights,"hist":sorted(hist.items()),
            "S":sum(weights),"P":sum(map(abs,lam)),"lambda":lam}


def match(calc, saved):
    assert (calc["S"],calc["P"],calc["lambda"]) == (saved["S"],saved["P"],saved["lambda"])


def frame(entries, scope, trace, one, two):
    names = scope["names"]
    core = entries["core"]
    positions = {name:i for i,name in enumerate(names)}
    quota = {name:len(entries["pendants"][name]) for name in core}
    graph = entries["graph"]
    sources = scope["distinct_scaffolds"]
    result = {}
    for kind, event in (("one",one),("two",two)):
        if kind == "one":
            g = event
            lifts = [(event["primary"],entries["N"])]
        else:
            g = next(e for e in trace if e["event"]=="two_begin" and e["frame"]==event["frame"])
            lifts = [(g["primary"],entries["N"]-g["moved"]),(g["secondary"],g["moved"])]
        label_map = event["witness"]
        calc = actual(graph,names,label_map)
        assert calc["S"] == len(graph["edges"])*len(names)//2
        ranks = {u:label_map[positions[u]] for u in core}
        ordered = sorted(core,key=ranks.get)
        g_ranks = {u:i for i,u in enumerate(ordered)}
        method = sources[g["scaffold"]]
        frozen_ranks = next(r for key,r in scope["planned_scaffolds"] if key==method)
        assert frozen_ranks == [g_ranks[u] for u in core]
        for u in core:
            assert ranks[u] == g_ranks[u]+sum(n for r,n in lifts if r<=g_ranks[u])
        pool = {u:[calc["labels"][leaf] for leaf in entries["pendants"][u]] for u in core}
        free = sorted(x for values in pool.values() for x in values)
        assert sorted(set(free)|set(ranks.values())) == list(range(len(names)))
        result[kind]={"selection":event,"cuts":[list(x) for x in lifts],"core_ranks":g_ranks,
                      "core_labels":ranks,"free":free,"quota":quota,"pools":pool,
                      "core_weights":[abs(ranks[u]-ranks[v]) for u,v in entries["core_edges"]],
                      "state":calc,"scaffold_record":sources[g["scaffold"]]}
    return result


def packet(graph, scope, tag, cls, trace):
    names=scope["names"]
    seeds=next(e for e in trace if e["event"]=="correction_seed_complete" and e["seed"]==tag)
    first=seeds["first_menu"]
    source=next(e for e in trace if e["event"]=="correction_state" and e["id"]==first["id"])
    con=next(e for e in trace if e["event"]=="correction_constituents" and e["id"]==first["id"])["swaps"]
    row=first["best"][cls]
    calc=actual(graph,names,source["labels"]); match(calc,source)
    new=list(source["labels"])
    constituents=[]
    for u,v in row["moves"]:
        isolated=list(source["labels"])
        isolated[u],isolated[v]=isolated[v],isolated[u]
        new[u],new[v]=new[v],new[u]
        move=actual(graph,names,isolated)
        affected=[i for i,(a,b) in enumerate(graph["edges"]) if names[u] in (a,b) or names[v] in (a,b)]
        bind=con[row["swaps"][len(constituents)]]
        assert [list(x) for x in zip(affected,(calc["weights"][i] for i in affected),
                                      (move["weights"][i] for i in affected),strict=True)]==bind["affected"]
        assert move["S"]-calc["S"]==bind["delta_s"] and move["P"]==bind["P"]
        assert [a-b for a,b in zip(move["lambda"],calc["lambda"],strict=True)]==bind["delta_lambda"]
        constituents.append({"names":[names[u],names[v]],"labels":[isolated[v],isolated[u]],
                              "affected":affected,"S":move["S"],"P":move["P"],"delta_s":bind["delta_s"],
                              "delta_lambda":bind["delta_lambda"]})
    assert new==row["labels"]
    joint=actual(graph,names,new); match(joint,row)
    core_changed=[u for u in scope["core"] if joint["labels"][u]!=calc["labels"][u]]
    affected=set(i for c in constituents for i in c["affected"])
    union=[[i,calc["weights"][i],joint["weights"][i]] for i in sorted(affected)]
    assert sorted(row["union"])==union
    assert [a-b for a,b in zip(joint["lambda"],calc["lambda"],strict=True)]==row["delta_lambda"]
    assert joint["S"]-calc["S"] == row["delta_s"]
    return {"source":calc,"constituents":constituents,"joint":joint,"union":union,
            "affected_actual_edges":[graph["edges"][i] for i in sorted(affected)],
            "core_changed":core_changed,"retained":row,"readback_followup":seeds["successors"][cls]}


def read_pick(blob):
    markers=(b'"event":"entry_scope"',b'"event":"two_begin"',b'"event":"correction_state"',
             b'"event":"correction_constituents"',b'"event":"correction_seed_complete"')
    return [json.loads(line) for line in blob.splitlines()
            if any(marker in line for marker in markers) or b'"selected":true' in line]


def main():
    native=Native()
    start=native.sample()
    idx_path=PRIOR/"ARCHIVE_INDEX.json"
    idx_bytes=idx_path.read_bytes()
    roster_raw=(PRIOR/"FROZEN_ROSTER.json").read_bytes()
    total=len(idx_bytes)+len(roster_raw)
    idx=json.loads(idx_bytes)
    roster={e["case"]:e for e in json.loads(roster_raw)["entries"]}
    selected={}
    for archive in idx["archives"]:
        key=archive["case"]
        target=PRIOR/archive["path"]
        raw=target.read_bytes()
        total+=len(raw)
        assert (len(raw),sha(raw))==(archive["bytes"],archive["sha256"])
        with ZipFile(target) as z:
            member=next(e for e in archive["members"] if e["path"]=="TRACE.jsonl")
            blob=z.read(member["path"])
            total+=len(blob)
            assert (len(blob),sha(blob),f"{z.getinfo(member['path']).CRC:08x}") == (
                member["bytes"],member["sha256"],member["crc32"])
        assert total<=64*(1<<20)
        trace=read_pick(blob)
        scope=next(e for e in trace if e["event"]=="entry_scope")
        assert scope["names"]==sorted(roster[key]["graph"]["vertices"])
        assert scope["core"]==roster[key]["core"]
        one,two=(next(e for e in trace if e["event"]==stage and e.get("selected")) for stage in ("single","two_done"))
        result={"case":key,"graph_digest":roster[key]["graph_digest"],"member":member,
                "archive":archive["path"],"archive_sha256":archive["sha256"],
                "frames":frame(roster[key],scope,trace,one,two)}
        if key in SELECTION:
            result["packets"]={tag+"-"+cls:packet(roster[key]["graph"],scope,tag,cls,trace)
                               for tag,cls in SELECTION[key]}
        if key=="U3":
            item=next(e for e in trace if e["event"]=="correction_seed_complete" and e["seed"]=="D366-C-57")
            first=item["first_menu"]
            state=next(e for e in trace if e["event"]=="correction_state" and e["id"]==first["id"])
            calc=actual(roster[key]["graph"],scope["names"],state["labels"])
            match(calc,state)
            capsule_path=HERE.with_name("D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT")/"RETAINED_SELECTION.json"
            capsule=capsule_path.read_bytes()
            total+=len(capsule)
            old=json.loads(capsule)["cases"]["U3"]
            assert old["graph"]==roster[key]["graph"] and old["graph_digest"]==roster[key]["graph_digest"]
            assert old["retained"]["C"]["row"]["labels"]==state["labels"]
            A,B= (result["packets"]["one-"+k]["joint"] for k in ("A","B"))
            assert A["weights"]!=B["weights"] and A["hist"]==B["hist"] and A["labels"]!=B["labels"]
            result["diagnostic"]={"actual":calc,"D367_capsule_sha256":sha(capsule),
                                  "old_row_id":old["retained"]["C"]["row"]["id"],
                                  "menu_record":first}
        selected[key]=result
    assert total <= 64*(1<<20)
    end=native.sample()
    output={"scope":"D369 specified selected records only; compact move blocks never decoded",
            "archive_index_sha256":sha(idx_bytes),"roster_sha256":sha(roster_raw),
            "logical_input_bytes":total,"native_start":start,"native_prewrite":end,"cases":selected}
    raw=(json.dumps(output,sort_keys=True,indent=2)+"\n").encode()
    assert len(raw)<16*(1<<20)
    with Path(sys.argv[1]).open("xb") as f:
        f.write(raw)
    print(len(raw),sha(raw),total,end["peak_commit"])


if __name__=="__main__":
    main()
