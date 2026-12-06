"""Fixed support fixtures only, separate from the research roster."""
from collections import Counter
from itertools import product,permutations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Timer
import _thread
import zipfile
from circulation375 import band_maps,check_frame,recipes,all_widths
from controller377 import retained_charge
from counts377 import count_frame,lane,modular_parity
from graded375 import raw_words
from roster377 import original
from selection377 import anchors,pair_choices


def literals(R,D,h,q):
    return [(x,abs(x-h[u]),u) for x in R for u in range(len(h)) if q[u] and abs(x-h[u]) in D]


def tiny_oracle(R,D,h,q,bands,descriptors):
    assert len(R)<=4
    lb,db,_ = band_maps(bands)
    counts = Counter()
    for ds in permutations(D):
        for word in product(range(len(h)),repeat=len(R)):
            if any(word.count(u)!=n for u,n in enumerate(q)):
                continue
            if any(abs(x-h[u])!=d for x,d,u in zip(R,ds,word,strict=True)):
                continue
            external = {x for x,d in zip(R,ds,strict=True) if lb[x]!=db[d]}
            counts["G"] += 1
            counts["O"] += not external
            accepts = False
            for pair in descriptors:
                a,b = pair["pair"]
                rows = {x for x in R if lb[x] in (a,b)}
                if rows==external and all(word[R.index(x)]==pair["host"] and
                    db[ds[R.index(x)]]==(b if lb[x]==a else a) for x in rows):
                    accepts = True
            counts["W"] += accepts
    return tuple(counts[k] for k in ("W","O","G"))


def exercise(w,directory,native,wall_start):
    meter = w.Meter(native,wall_start)
    report = {}

    def check(label,condition):
        assert condition,label
        report[label] = "PASS"

    def trial(name,R,D,h,q,bands,anchor_map,expect,dup=False,orient=None):
        raw = literals(R,D,h,q)
        f = {"R":R,"D":D,"h":h,"bands":bands,"raw":raw}
        pairs = pair_choices(f,q,anchor_map,meter)
        if orient:
            check(name+"-orientation-and-debit", len(pairs)==1 and pairs[0]["viable"] and pairs[0]["orientation"]==orient)
        if dup:
            assert len(pairs)==1
            pairs += pairs[:1]
        counts = Counter()
        receipts = []
        def see(word):
            label,_,aux = lane(R,h,word,bands,pairs,anchor_map,meter)
            counts[label] += 1
            receipts.extend(aux)
        N = raw_words(R,D,raw,q,meter,see)
        check(name,(counts["W"],counts["O"],N)==expect==tiny_oracle(R,D,h,q,bands,pairs))
        return receipts,pairs

    bands=[(0,1,2,3),(1,1,4,1),(2,1,7,4)]
    hosts,q,owners=[5,1,3,11],[0,2,1,0],{0:0,1:0,2:3}
    receipts,_=trial("W-nonguaranteed-auxiliary", [2,4,7],[1,3,4],hosts,q,bands,owners,(1,0,1),
                     orient="upper-anchor")
    check("W-literal-auxiliary-receipt",receipts==[[7,4,2,3]])
    mirror=sorted([(i,z,11-r,d) for i,z,r,d in bands],key=lambda b:b[2])
    trial("W-opposite-orientation",[4,7,9],[1,3,4],[11-x for x in hosts],q,mirror,owners,(1,0,1),
          orient="lower-anchor")
    trial("W-duplicate-descriptor-boolean-union",[2,4,7],[1,3,4],hosts,q,bands,owners,(1,0,1),dup=True)
    trial("O-positive-W-zero",[2,4,7],[1,3,4],hosts,[2,0,0,1],bands,owners,(0,1,1))
    trial("two-pairs-crossed-neither-single-W",[2,4,6,10],[1,3,5,9],[5,1,15],[0,4,0],
          [(0,1,2,3),(1,1,4,1),(2,1,6,9),(3,1,10,5)],{0:0,1:0,2:2,3:2},(0,0,1))
    R,D,h,q=[3,8,9,10,11,17],[2,3,4,5,6,16],[19,1,5,14],[0,2,1,3]
    adverse=pair_choices({"R":R,"D":D,"h":h,"raw":literals(R,D,h,q),
                          "bands":[(0,1,3,16),(1,4,8,3),(2,1,17,2)]},q,{0:0,1:2,2:0},meter)
    check("post-pair-uncolored-capacity-does-not-prove-colored",len(adverse)==1 and
          "matching" in adverse[0]["projection"] and not adverse[0]["capacity_rejects"] and
          raw_words(R,D,literals(R,D,h,q),q,meter,lambda _:None)==0)

    for name,spine,quota,width,total in (
            ("uniform-a1-self",["p0","p1","p2"],{"p0":1,"p1":1,"p2":1},(0,1,1),1),
            ("uniform-a2-paired-even",["p0","p1","p2"],{"p0":3,"p1":1,"p2":2},(1,2,2),2),
            ("uniform-a2-paired-odd",["p0","p1","p2"],{"p0":2,"p1":2,"p2":2},(1,2,2),1),
            ("uniform-a2-exterior-impossible",["p0","p1","p2"],{"p0":1,"p1":2,"p2":3},(1,2,2),0),
            ("uniform-a3-paired-and-self",["p0","p1"],{"p0":3,"p1":3},(2,3),1)):
        stock=original(name,spine,{},quota)
        layout=recipes(stock,meter)[0]
        layout["anchors"]=anchors(layout,meter)
        frame=check_frame(layout,width,(0,width),meter)
        from selection377 import add_nested
        add_nested(frame,layout,meter)
        digest=w.bind_original(stock)
        found=count_frame(stock,layout,frame,meter,lambda labels:w.check_witness(stock["graph"],digest,labels))
        check(name,found["N_h"]==total and found["modular"]["parity"]==total%2)
        exterior=found["modular"]["forced_exterior_total"]
        for witness in found["representatives"]:
            value=witness["named_labels"]
            check(name+"-forced-exterior", set(range(exterior)) <= {value[x] for x in stock["leaves"]["p0"]})
    check("Frobenius-average-zero-no-divisibility",modular_parity([1,2,3],2,meter)[0]==0)
    check("small-width-ordinal",all_widths(2,3,meter)==[(0,0,2),(0,1,1),(0,2,0),(1,0,1),(1,1,0),(2,0,0)])

    fixture=original("fixture",["p0","p1","p2","p3"],{},{"p0":1,"p1":2,"p2":0,"p3":1})
    layouts=recipes(fixture,meter)
    ordinary=check_frame(layouts[0],(0,3,0,0),(0,(0,3,0,0)),meter)
    layouts[1]["threshold"]=None
    compared=check_frame(layouts[1],(0,3,0,0),(1,(0,3,0,0)),meter)
    check("actual-stretched-bands-vs-unbanded-spectrum",ordinary["D"]==[2,3,4] and compared["D"]==[3,4,6]
          and "bands" not in compared)
    bound=w.bind_original(fixture)
    bad={**fixture,"graph":{**fixture["graph"],"edges":fixture["graph"]["edges"][:-1]}}
    try:
        w.bind_original(bad)
    except ValueError:
        check("named-original-binding-denies-corruption",True)
    else:
        raise AssertionError("corrupt original")
    sample={"vertices":["a","b","c"],"edges":[["a","b"],["b","c"]],"spine":["a","b","c"],"schema_version":1}
    graph_id=w.verify_graph(sample)["graph_digest"]
    check("original-checker-positive",w.check_witness(sample,graph_id,{"a":0,"b":2,"c":1})["valid"])
    check("original-checker-adverse",not w.verify_certificate(sample,{"a":0,"b":1,"c":2},graph_id)["valid"])
    try:
        w.gate("0"*64,"0"*64)
    except (FileNotFoundError,ValueError):
        check("missing-immutable-release-denial",True)
    else:
        raise AssertionError("missing release unexpectedly enabled")
    normal=directory/"fixed-normal"
    check("actual-native-fixture-lifecycle",w.run_one(fixture,normal,native,wall_start,"fixed","fixed",caps=w.COUNTS)==0)
    charge,status=retained_charge(normal,"fixture","fixed","fixed",0,0)
    check("actual-fixed-sealed-count-panel",status=="PROVISIONAL" and charge["geometry"]==80
          and 6<=charge["counted"]<=22 and charge["raw"]>0)
    summary=json.loads((normal/"SUMMARY.json").read_bytes())
    panel=json.loads((normal/"PANEL.json").read_bytes())
    check("freeze-panel-exact-count-identities",len(panel["reference"])==6 and panel==summary["panel"] and
          [r["key"] for r in summary["completed"]]==panel["keys"])
    check("missing-categories-stay-unselected", any(not v["selected"] for v in panel["pairs"].values()))
    stopped=directory/"fixed-cap"
    check("actual-geometry-cap-clean-stop",w.run_one(fixture,stopped,native,wall_start,"fixed","fixed",
          caps={**w.COUNTS,"geometry":1})==0)
    charge,status=retained_charge(stopped,"fixture","fixed","fixed",0,0)
    check("sealed-incomplete-no-count",status=="INCOMPLETE" and charge["geometry"]==1 and
          charge["counted"]==0 and not (stopped/"PANEL.json").exists())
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
    check("actual-interruption-and-drain",caught and not timer.is_alive())
    archive=directory/"FIXTURE.zip"
    paths=sorted(normal.iterdir())
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            z.write(p,p.name)
    with zipfile.ZipFile(archive) as z:
        check("archive-member-byte-roundtrip",z.testzip() is None and all(z.read(p.name)==p.read_bytes() for p in paths))
    with TemporaryDirectory(dir=directory) as where:
        scratch=Path(where)
        for p in paths:
            (scratch/p.name).write_bytes(p.read_bytes())
        with (scratch/"TRACE.jsonl").open("ab") as out:
            out.write(b"changed\n")
        try:
            retained_charge(scratch,"fixture","fixed","fixed",0,0)
        except ValueError:
            check("corrupt-trace-denies-receipt",True)
        else:
            raise AssertionError("corrupt trace accepted")
        (scratch/"TRACE.jsonl").write_bytes((normal/"TRACE.jsonl").read_bytes())
        corrupted=json.loads((normal/"SEAL.json").read_bytes())
        corrupted["preseal"]["read"]=w.LIMITS["read"]-16
        (scratch/"SEAL.json").write_text(json.dumps(corrupted),encoding="utf-8")
        try:
            retained_charge(scratch,"fixture","fixed","fixed",0,0)
        except ValueError as exc:
            check("prospective-controller-read-preflight",str(exc)=="prospective controller read exceeds case headroom")
        else:
            raise AssertionError("read preflight missed cap")
    return {"checks":report,"fixture_only":True,"native":native.sample(),"fixture_graph":bound,
            "normal_archive_sha256":w.sha(archive),"friendly_count":summary["completed"]}
