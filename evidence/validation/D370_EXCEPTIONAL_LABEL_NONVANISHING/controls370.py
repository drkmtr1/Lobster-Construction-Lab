"""Isolated fixed controls. No diagnosis roster candidate is generated here."""
from itertools import product
import signal
from zipfile import ZipFile

from support366 import LimitReached
from lcl.verify import verify_graph,verify_certificate
from roster370 import named_record
from geometry370 import evaluate_frame,geometry,_screens
from spectral370 import count


def literal_totals(h,q,R,z,core_total):
    hosts = tuple(q)
    by_host = {u:set() for u in hosts if q[u]}
    at = R.index(z)
    for word in product(hosts,repeat=len(R)):
        if all(word.count(u)==q[u] for u in hosts):
            total=core_total+sum(abs(x-h[u]) for x,u in zip(R,word,strict=True))
            by_host[word[at]].add(total)
    return {u:sorted(values) for u,values in by_host.items()}


def holds(frame):
    p=frame["scalar"]["progressions"]
    return {e["host"]:list(range(e["low"],e["high"]+1,2)) for e in p}


def exact(record,h,z,lane,meter,check):
    f=evaluate_frame(record,h,z,meter)
    assert f["admissible"] and f["scalar"]["exact"]
    f["lane"]=lane
    return f,count(record,f,meter,lambda labels:check(record,labels,meter))


def run(native,make_meter,save,checker,closed_gate,root):
    initial=native.sample()
    assert initial["memory_limit"]==1<<30 and initial["active_process_limit"]==1
    meter=make_meter(native)
    receipts={"native_one_process":True}
    two=lambda c,v:named_record("fixed-double-star",("u","v"),(("u","v"),),{"u":c,"v":v})
    three=lambda c,w,v:named_record("fixed-core-path",("u","w","v"),
                                      (("u","w"),("w","v")),{"u":c,"w":w,"v":v})

    # Even original degrees and s=1 force odd error for every one-gap frame.
    one=evaluate_frame(two(1,3),{"u":0,"v":5},None,meter)
    assert not one["scalar"]["exact"] and one["scalar"]["residue"]==1
    assert one["screens"]["matching"]["pass"] and not one["screens"]["parity"]["pass"]
    receipts["one_gap_parity_obstruction"]=one

    observed=[]
    frame_panel=geometry(two(1,3),meter,observed.append)
    geometry_rows=[x for x in observed if x["kind"]=="frame"]
    assert {k:sum(x["lane"]==k for x in geometry_rows) for k in ("G0","G1","G2")}=={
        "G0":6,"G1":8,"G2":4}
    panels=observed[-1]
    assert panels["kind"]=="panels"
    assert len(set(f["id"] for f in frame_panel))==len(frame_panel)
    assert all(f["admissible"] and f["scalar"]["exact"] for f in frame_panel)
    assert all(f["screens"]["pass"] for f in frame_panel if f["panel"]=="B")
    assert all(f["lane"]!="G0" for f in frame_panel)
    receipts["fixed_geometry_and_panel"]=panels

    # Same issued adjacent-unit selector on two odd-odd double-star examples.
    for c,v,want in ((3,3,2),(1,3,1)):
        record=two(c,v)
        n=c+v
        f,r=exact(record,{"u":0,"v":n},n+1,"G1",meter,checker)
        assert r["N_h"]==want and r["parity"]==want%2 and r["B_u"]=={"u":want,"v":0}
        receipts[f"double_star_{c}_{v}"]={"frame":f,"count":r}

    control=two(1,3)
    for h,z in (({"u":3,"v":4},5),({"u":2,"v":1},0)):
        f=evaluate_frame(control,h,z,meter)
        reference=literal_totals(h,{"u":1,"v":3},f["R"],z,1)
        assert holds(f)==reference
        assert f["scalar"]["exact"]==any(15 in row for row in reference.values())
        receipts["nonadjacent_"+str(z)]={"frame":f,"independent_totals":reference}
    assert receipts["nonadjacent_5"]["independent_totals"]==receipts["nonadjacent_0"]["independent_totals"]

    f,r=exact(three(2,0,2),{"u":0,"w":6,"v":5},None,"G0",meter,checker)
    assert r["N_h"]==0 and 5 in f["screens"]["unsupported"]["differences"]
    hall=f["screens"]["matching"]
    assert not hall["pass"] and len(hall["rows"])>len(hall["neighbors"])
    receipts["balanced_but_empty"]={"frame":f,"count":r}
    for n,want in ((7,2),(8,3)):
        f,r=exact(three(3,1,n-4),{"u":0,"w":n+2,"v":n+1},None,"G0",meter,checker)
        assert r["N_h"]==want and r["canonical_count"]==0 and n not in r["canonical_subset"]
        receipts[f"canonical_failure_{n}"]={"frame":f,"count":r}

    try:
        evaluate_frame(two(1,3),{"u":0,"v":2},None,meter)
    except ValueError as exc:
        assert str(exc) == "remaining label set is not consecutive"
        receipts["holey_reserve_denied_without_exceptional_label"]=True
    else:
        raise AssertionError("holey reserve was treated as consecutive")
    f=evaluate_frame(two(1,3),{"u":0,"v":2},1,meter)
    assert f["screens"]["matching"]["pass"] and f["screens"]["parity"]["pass"]
    assert not f["screens"]["capacity"]["v"]["pass"]
    receipts["support_with_quota_failure"]=f

    h,q,R,D={"A":0,"B":4},{"A":1,"B":1},(1,3),(1,3)
    screen=_screens(h,q,R,D,None,meter)
    assert screen["pass"]
    colored=[tuple(abs(x-h[u]) for x,u in zip(R,word,strict=True))
             for word in (("A","B"),("B","A"))]
    assert all(sorted(ds)!=list(D) for ds in colored)
    receipts["pure_residual_screens_are_necessary_only"]={"screens":screen,"quota_words":colored}

    proof=receipts["double_star_1_3"]["count"]["witnesses"]["first"]
    record=two(1,3)
    assert verify_certificate(record["graph"],proof["labels"],record["graph_digest"])["valid"]
    broken={**record["graph"],"edges":record["graph"]["edges"][:-1]}
    assert not verify_graph(broken)["valid"]
    assert not verify_certificate(record["graph"],dict.fromkeys(proof["labels"],0),record["graph_digest"])["valid"]
    receipts["original_checker"]={"positive":True,"identity_rejected":True,"labels_rejected":True}
    receipts["missing_release_denial"]=closed_gate()
    assert receipts["missing_release_denial"]

    caps={"prefixes":2,"options":100,"screen":1000}
    stopped=make_meter(native,caps)
    f=receipts["double_star_1_3"]["frame"]
    try:
        count(record,f,stopped,lambda labels:checker(record,labels,stopped))
    except LimitReached:
        assert stopped.used["prefixes"]==2
        receipts["cap_exact_prefix"]=stopped.used
    else:
        raise AssertionError("fixture cap did not stop counting")
    raw=root/"fixture-interrupted.jsonl"
    try:
        with raw.open("xb") as stream:
            stream.write(b'{"fixed_evidence":"retained","status":"PARTIAL"}\n')
            stream.flush()
            signal.raise_signal(signal.SIGINT)
    except KeyboardInterrupt:
        save(root/"fixture-seal.json",{"status":"INCOMPLETE"})
    else:
        raise AssertionError("native interruption was not observed")
    try:
        raw.open("xb").close()
    except FileExistsError:
        receipts["exclusive_fixture_output"]=True
    else:
        raise AssertionError("existing evidence was overwritten")
    with ZipFile(root/"FIXTURE.zip","x") as archive:
        archive.write(raw,raw.name)
        archive.write(root/"fixture-seal.json","fixture-seal.json")
    with ZipFile(root/"FIXTURE.zip") as archive:
        assert archive.testzip() is None and archive.read(raw.name)==raw.read_bytes()
    receipts["interruption_and_archival"]="observed native signal, incomplete seal and exact ZIP readback"
    return receipts
