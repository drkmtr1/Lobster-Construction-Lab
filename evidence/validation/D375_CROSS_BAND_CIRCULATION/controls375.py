"""D.1 executed fixed controls. No research geometry is accessed."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Timer
import _thread
import json
import zipfile

from circulation375 import all_widths, check_frame, recipes, select_panels
from controller375 import retained_charge
from graded375 import circulation, raw_words
from roster375 import original


def literal(R,D,h):
    return [(x,d,u) for x in R for u,p in enumerate(h) if (d:=abs(x-p)) in D]


def independent(R,D,h,quota,bands):
    """Literal fixed tiny oracle, independent of raw DFS; no invocation on the roster."""
    assert len(R)<=4
    out=Counter()
    if bands:
        sr={x:i for i,w,r,d in bands for x in range(r,r+w)}
        sw={x:i for i,w,r,d in bands for x in range(d,d+w)}
    for targets in permutations(D):
        for assignment in product(range(len(h)),repeat=len(R)):
            if [assignment.count(u) for u in range(len(h))]!=quota:
                continue
            if any(abs(x-h[u])!=d for x,d,u in zip(R,targets,assignment,strict=True)):
                continue
            t=sum(sr[x]!=sw[d] for x,d in zip(R,targets,strict=True)) if bands else 0
            out[t]+=1
    return dict(out)


def exercise(w,directory,native,wall_start):
    meter=w.Meter(native,wall_start)
    results={}

    def checked(label,passed):
        assert passed,label
        results[label]="PASS"

    def compare(name,R,D,h,quota,bands,expected):
        observed=Counter()
        chosen=[]
        def visit(assignment):
            report=circulation(R,D,h,assignment,bands,meter)
            observed[report["crossing"]]+=1
            chosen.append(report)
        N=raw_words(R,D,literal(R,D,h),quota,meter,visit)
        checked(name,dict(observed)==independent(R,D,h,quota,bands)==expected and N==sum(expected.values()))
        return chosen

    three=[(0,1,1,1),(1,2,2,2),(2,1,4,4)]
    compare("literal-even-F1-with-odd-F0-and-F2",[1,2,3,4],[1,2,3,4],[0,5],[2,2],three,{0:1,2:1})
    compare("physical-host-quota-impossible",[1,2,3,4],[1,2,3,4],[0,5],[1,3],three,{})
    compare("shared-host-same-projection-even-cross-only",[1,2,3,4],[1,2,3,4],[0,5],[2,2],
            [(0,2,1,1),(1,2,3,3)],{2:2})
    compare("literal-odd-one-physical-choice",[1,2,3,4],[1,2,3,4],[0,5],[4,0],three,{0:1})
    compare("parallel-physical-same-cell",[1],[1],[0,2],[0,1],[(0,1,1,1)],{0:1})
    star=compare("unit-star-p9-branching-composite",[2,4,6,8],[1,3,5,7],[3,5,7,9],
                 [1,1,1,1],[(i,1,2*i,2*i-1) for i in range(1,5)],{3:1})
    checked("canonical-unit-star-cycles-and-signed-loads",star[0]["cycles"]==[[2,8,6],[4]] and
            star[0]["literal_weights"]==[7,3,1,5] and sorted(map(len,star[0]["used_scc"]))==[1,3]
            and all(n==1 for _,_,n in star[0]["signed_loads"]))
    fixture=original("fixture",["p0","p1","p2","p3"],{},{"p0":1,"p1":2,"p2":0,"p3":1})
    layouts=recipes(fixture,meter)
    compared=check_frame(layouts[1],(0,3,0,0),(1,(0,3,0,0)),meter)
    ordinary=check_frame(layouts[0],(0,3,0,0),(0,(0,3,0,0)),meter)
    checked("raw-duplicate-comparator-can-admit-stretched-frame",layouts[1]["g"]==[4,2,3,1]
            and layouts[1]["threshold"] is None and compared["weights"]==[2,1,5,7]
            and compared["R"]==[2,3,4] and compared["D"]==[3,4,6] and "bands" not in compared)
    checked("actual-D290-bands-vs-comparator-inventory",ordinary["R"]==[2,3,4] and ordinary["D"]==[2,3,4]
            and "bands" in ordinary and ordinary["bands"]==[(2,3,2,2)])
    checked("small-lex-width-menu",all_widths(2,3,meter)==
            [(0,0,2),(0,1,1),(0,2,0),(1,0,1),(1,1,0),(2,0,0)])
    def fact(own,ext=(False,False),D=(1,),scc=1):
        return {"full":True,"necessary":False,"ext":ext,"D":D,"own":own,"scc":scc}
    bits=[(0,1),(1,0)]
    facts={(0,bits[0]):fact(False),(0,bits[1]):fact(True,(True,False)),(1,bits[0]):fact(None,D=(2,)),
           (2,bits[0]):fact(True),(3,bits[0]):fact(None,D=(2,))}
    panel=select_panels(facts,[{"threshold":v} for v in ([1,2],None,[1,2],None)],bits,meter,lambda _:None)
    checked("preselection-priority-blocking-and-C",
            panel["pairs"]["A"]["selected"]==[((0,bits[0]),(0,bits[1]))] and
            panel["pairs"]["B"]["qualifying"]==1 and not panel["pairs"]["B"]["selected"] and
            panel["pairs"]["C"]["selected"]==[((2,bits[0]),(3,bits[0]))] and
            not any(c["selected"] for c in panel["additional"].values()))
    checked("physical-freeze-verification", bool(w.bind_original(fixture)))
    corrupt=dict(fixture,graph={**fixture["graph"],"edges":fixture["graph"]["edges"][:-1]})
    try:
        w.bind_original(corrupt)
    except (AssertionError,ValueError):
        checked("exact-original-binding-denies-corruption",True)
    else:
        raise AssertionError("wrong original enabled")
    g={"vertices":["a","b","c"],"edges":[["a","b"],["b","c"]],"spine":["a","b","c"],"schema_version":1}
    gsha=w.verify_graph(g)["graph_digest"]
    checked("unchanged-checker-positive",w.check_witness(g,gsha,{"a":0,"b":2,"c":1})["valid"])
    checked("unchanged-checker-adverse",not w.verify_certificate(g,{"a":0,"b":1,"c":2},gsha)["valid"])
    try:
        w.gate("0"*64,"0"*64)
    except (FileNotFoundError,ValueError):
        checked("missing-immutable-release-denial",True)
    else:
        raise AssertionError("missing release unexpectedly enabled")
    normal=directory/"fixed-normal"
    checked("actual-native-fixture-lifecycle",w.run_one(fixture,normal,native,wall_start,"fixed","fixed",caps=w.COUNTS)==0)
    charge,status=retained_charge(normal,"fixture","fixed","fixed",0,0)
    checked("actual-fixed-sealed-count-panel",status=="PROVISIONAL" and charge["geometry"]==80 and
            charge["counted"]>0 and charge["raw"]>0)
    summary=json.loads((normal/"SUMMARY.json").read_bytes())
    panel=json.loads((normal/"PANEL.json").read_bytes())
    checked("freeze-panel-exact-count-identities",panel==summary["panel"] and
            [r["key"] for r in summary["completed"]]==panel["keys"])
    stopped=directory/"fixed-cap"
    checked("actual-geometry-cap-clean-stop",w.run_one(fixture,stopped,native,wall_start,"fixed","fixed",
            caps={**w.COUNTS,"geometry":1})==0)
    charge,status=retained_charge(stopped,"fixture","fixed","fixed",0,0)
    checked("sealed-incomplete-no-count",status=="INCOMPLETE" and charge["geometry"]==1
            and charge["counted"]==0 and not (stopped/"PANEL.json").exists())
    timer=Timer(.07,_thread.interrupt_main)
    timer.start()
    caught=False
    try:
        while not caught:
            w.time.sleep(.01)
    except KeyboardInterrupt:
        caught=True
    finally:
        timer.cancel()
        timer.join()
    w.save(directory/"INTERRUPT.json",{"requested":True,"caught":caught,"native":native.sample()})
    checked("actual-interruption-and-drain",caught and not timer.is_alive())
    archive=directory/"FIXTURE.zip"
    paths=sorted(normal.iterdir())
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            z.write(p,p.name)
    with zipfile.ZipFile(archive) as z:
        checked("archive-member-byte-roundtrip",z.testzip() is None and
                all(z.read(p.name)==p.read_bytes() for p in paths))
    with TemporaryDirectory(dir=directory) as where:
        scratch=Path(where)
        for p in paths:
            (scratch/p.name).write_bytes(p.read_bytes())
        with (scratch/"TRACE.jsonl").open("ab") as out:
            out.write(b"changed\n")
        try:
            retained_charge(scratch,"fixture","fixed","fixed",0,0)
        except ValueError:
            checked("corrupt-trace-denies-receipt",True)
        else:
            raise AssertionError("corrupt trace unexpectedly accepted")
        (scratch/"TRACE.jsonl").write_bytes((normal/"TRACE.jsonl").read_bytes())
        bad=json.loads((normal/"SEAL.json").read_bytes())
        bad["preseal"]["read"]=512*(1<<20)-16
        (scratch/"SEAL.json").write_text(json.dumps(bad),encoding="utf-8")
        try:
            retained_charge(scratch,"fixture","fixed","fixed",0,0)
        except ValueError as exc:
            checked("prospective-controller-read-preflight",str(exc)=="prospective controller read exceeds case headroom")
        else:
            raise AssertionError("read preflight missed cap")
    return {"checks":results,"fixture_only":True,"native":native.sample(),
            "normal_archive_sha256":w.sha(archive),"friendly_count":summary["completed"]}
