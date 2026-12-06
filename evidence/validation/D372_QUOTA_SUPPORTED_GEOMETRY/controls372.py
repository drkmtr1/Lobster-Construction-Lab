"""Hand-sized, independently specified D.1 controls. No roster iterator."""
import json
from pathlib import Path
from threading import Timer
from tempfile import TemporaryDirectory
import _thread
import zipfile

from geometry372 import (all_gaps, core_maps, inspect_frame, raw_count, select_panels)
from reduction372 import indices, projected, reduce_support, binary_count
from roster372 import original


def literal(R,D,h):
    return [(x,d,u) for x in R for u,p in enumerate(h) if (d:=abs(x-p)) in D]


def exercise(w,directory,native,wall_start):
    meter=w.Meter(native,wall_start)
    results={}

    def checked(name, expr):
        assert expr, name
        results[name]="PASS"

    def exact(name,R,D,h,q,N,binary=None,moments=True):
        raw=literal(R,D,h)
        reduced=reduce_support(R,D,raw,q,h,meter,moments=moments)
        count,_=raw_count(R,D,raw,q,meter)
        checked(name,count==N and (binary is None or reduced["binary"]==binary))
        if binary:
            checked(name+"-binary-vs-raw",binary_count(reduced,meter)==N)
        return reduced

    parallel=exact("same-cell-hosts-and-forcing",[2,3],[1,2],[0,4],[1,1],1)
    checked("literal-single-before-projecting",parallel["forced"][0]==(3,1,1))
    both=exact("row-saturation-shared-components",[4,6,11,12,13],[1,2,3,4,6],
               [0,10,14],[2,1,2],1,True)
    checked("row-saturation-deletion",both["history"][0][0:3]==["saturated","row",0])
    col=exact("column-only-saturation",[1,3,7],[1,3,7],[2,0,10],[1,1,1],0,True)
    checked("column-saturation-deletion",col["history"][0][0:3]==["saturated","column",0])
    even=exact("zero-binary-switch",[0,1,3],[5,6,8],[6,8,9],[1,1,1],2,True)
    checked("same-load-different-literal-allocations",len(even["factors"])==1
            and even["factors"][0]["switch"]==[0,0,0]
            and even["factors"][0]["options"][0]!=even["factors"][0]["options"][1])
    exact("nonbinary-positive-even",[0,1,2],[5,6,7],[6,7,8],[1,1,1],2,False)
    odd=exact("nonbinary-positive-odd",[0,1,2,3],[2,3,4,5],[4,5,6],[1,2,1],3,False)
    checked("odd-control-reaches-fixed-point",odd["contradiction"] is None
            and max(odd["degrees"])==3)
    R,D=[7,9,10,11],[1,2,3,4]
    xr,_,_=indices(literal(R,D,[6,8,12,14]),R,D,meter)
    hall=projected(R,D,xr,meter)["hall"]
    expect_rows,expect_cols=[7,9,11],[1,3]
    checked("literal-Hall-deficiency",hall==[expect_rows,expect_cols]
            and set(expect_cols)=={d for x in expect_rows for _,d,_ in xr[x]})
    R,D=[1,3],[1,3]
    raw=literal(R,D,[0,2])
    counted=reduce_support(R,D,raw,[1,1],[0,2],meter,moments=False)
    # Direct projected support has both physical options at (1,1), unlike its unsupported side arc.
    xr,_,_=indices(raw,R,D,meter)
    proj=projected(R,D,xr,meter)
    checked("SCC-physical-parallel-options",proj["scc"]==[[1],[3]]
            and sum(t[:2]==(1,1) for t in raw)==2 and not counted["contradiction"])
    R,D=list(range(4)),list(range(10,14))
    raw=[(x,d,0) for x,cols in enumerate(([10,11],[10,11],[10,12,13],[12,13])) for d in cols]
    red=reduce_support(R,D,raw,[4],[20],meter,moments=False)
    checked("synthetic-SCC-elimination",red["history"][0][0]=="unsupported-scc"
            and red["history"][0][-1]==[(2,10,0)])
    low=inspect_frame((0,(0,3,0,0)),[0,4,5],[(0,1),(1,2)],[1,1,1],5,meter)
    high=inspect_frame((0,(0,2,1,0)),[0,3,5],[(0,1),(1,2)],[1,1,1],5,meter)
    checked("unit-transfer-changes-untouched-host-support-using-D",
            (1,1,0) in high["raw"] and (1,1,0) not in low["raw"]
            and (2,2,0) in low["raw"] and (2,2,0) not in high["raw"])
    invalid=inspect_frame((0,(0,0,0,0)),[0,1,2],[(0,1),(1,2)],[0,0,0],2,meter)
    checked("duplicate-core-spectrum",invalid["contradiction"]==["duplicate-core-spectrum"])
    fixture=original("fixture",["p0","p1","p2"],{},{"p0":1,"p1":0,"p2":1})
    maps=core_maps(fixture["physical"],meter)
    checked("core-sweep-and-named-bank-ties",maps[0]==["p0","p1","p2"]
            and dict(maps[1])[(0,2,1)]==["sweep-first","banks-quota-up","banks-quota-down"]
            and dict(maps[1])[(1,2,0)]==["sweep-last"])
    checked("exact-ordered-small-gap-menu",all_gaps(4,2,meter)==
            [(0,0,0,2),(0,0,1,1),(0,0,2,0),(0,1,0,1),(0,1,1,0),(0,2,0,0),
             (1,0,0,1),(1,0,1,0),(1,1,0,0),(2,0,0,0)])
    # Adjacent pair shape 0--1--2--3 but lexical candidate order need not be the path order.
    fake={(0,(0,3)):("binary",3,False,(3,)),(0,(1,2)):("nonbinary",3,False,(3,)),
          (0,(2,1)):("binary",3,True,(3,)),(0,(3,0)):("nonbinary",3,False,(3,))}
    pair,singles,keys=select_panels(fake,1,[(0,3),(1,2),(2,1),(3,0)],meter)
    checked("precount-pair-packing",pair["A"]=={"eligible_pairs":3,
            "selected":[((0,(0,3)),(0,(1,2))),((0,(2,1)),(0,(3,0)))]}
            and len(keys)==4 and not any(singles.values()))
    fixed_graph={"vertices":["a","b","c"],"edges":[["a","b"],["b","c"]],
                 "spine":["a","b","c"],"schema_version":1}
    digest=w.verify_graph(fixed_graph)["graph_digest"]
    checked("unchanged-checker-positive",w.check_witness(fixed_graph,digest,{"a":0,"b":2,"c":1})["valid"])
    checked("unchanged-checker-corrupt",not w.verify_certificate(fixed_graph,{"a":0,"b":1,"c":2},digest)["valid"])
    corrupt=dict(fixture, graph={**fixture["graph"],"edges":fixture["graph"]["edges"][:-1]})
    try:
        w.bind_original(corrupt)
    except (AssertionError,ValueError):
        checked("original-binding-denies-corruption",True)
    else:
        raise AssertionError("wrong original enabled")
    try:
        w.gate("0"*64,"0"*64)
    except (FileNotFoundError,ValueError):
        checked("missing-release-denial",True)
    else:
        raise AssertionError("missing release enabled")
    normal=directory/"fixed-normal"
    checked("fixed-native-lifecycle",w.run_one(fixture,normal,native,wall_start,"fixed","fixed",
            caps=w.COUNTS)==0)
    from controller372 import retained_charge
    charge,status=retained_charge(normal,"fixture","fixed","fixed",0,0)
    checked("fixed-seal-and-raw-custody",status=="PROVISIONAL" and charge["geometry"]==20
            and charge["raw"]>0)
    stopped=directory/"fixed-cap"
    checked("geometry-cap-clean-stop",w.run_one(fixture,stopped,native,wall_start,"fixed","fixed",
            caps={**w.COUNTS,"geometry":1})==0)
    charge,status=retained_charge(stopped,"fixture","fixed","fixed",0,0)
    checked("incomplete-custody-no-rerun",status=="INCOMPLETE" and charge["geometry"]==1
            and not (stopped/"PANEL.json").exists())
    timer=Timer(.07,_thread.interrupt_main)
    timer.start()
    interrupted=False
    try:
        while not interrupted:
            w.time.sleep(.01)
    except KeyboardInterrupt:
        interrupted=True
    finally:
        timer.cancel()
        timer.join()
    w.save(directory/"INTERRUPT.json",{"requested":True,"caught":interrupted,"native":native.sample()})
    checked("actual-interruption-and-drain",interrupted and not timer.is_alive())
    archive=directory/"FIXTURE.zip"
    paths=sorted(normal.iterdir())
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as out:
        for p in paths:
            out.write(p,p.name)
    with zipfile.ZipFile(archive) as contents:
        checked("archive-roundtrip",contents.testzip() is None and
                all(contents.read(p.name)==p.read_bytes() for p in paths))
    with TemporaryDirectory(dir=directory) as where:
        destination=Path(where)
        for p in paths:
            (destination/p.name).write_bytes(p.read_bytes())
        with (destination/"TRACE.jsonl").open("ab") as stream:
            stream.write(b"corrupted\n")
        try:
            retained_charge(destination,"fixture","fixed","fixed",0,0)
        except ValueError:
            checked("broken-archive-receipt-denial",True)
        else:
            raise AssertionError("bad digest accepted")
        (destination/"TRACE.jsonl").write_bytes((normal/"TRACE.jsonl").read_bytes())
        bad=json.loads((normal/"SEAL.json").read_bytes())
        bad["preseal"]["read"]=256*(1<<20)-16
        (destination/"SEAL.json").write_text(json.dumps(bad),encoding="utf-8")
        try:
            retained_charge(destination,"fixture","fixed","fixed",0,0)
        except ValueError as exc:
            checked("controller-rejects-prospective-read-before-trace-open",
                    "prospective controller read" in str(exc))
        else:
            raise AssertionError("read preflight missed cap")
    return {"checks":results, "fixture_only":True, "native":native.sample(),
            "normal_archive_sha256":w.sha(archive),"cap_summary":json.loads((stopped/"SUMMARY.json").read_bytes())}
