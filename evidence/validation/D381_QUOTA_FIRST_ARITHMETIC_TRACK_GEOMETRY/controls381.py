"""Only literal previously supplied or synthetic fixed controls."""
from collections import Counter
import io
import json
from pathlib import Path
import shutil
import tempfile

from core381 import (SHAPES, allocate, compressed, flow, inventory, menus, original,
                     track_permutation, unrestricted, verify_certificate)


def fixed_controls(Meter,native,run_case,gate,checked_seal,close_booked,bind_original,root):
    checks=[]
    meter=Meter(native)
    def need(label,condition):
        if not condition:
            raise ValueError("D381 fixed check failed: "+label)
        checks.append(label)
    def rejected(label, action):
        try:
            action()
        except (ValueError, SystemExit):
            need(label,True)
        else:
            need(label,False)
    def literal(h,inv,pi):
        result=Counter()
        for i,j in enumerate(pi):
            x,d=inv["R"][i],inv["D"][j]
            mask=sum(1<<u for u,v in enumerate(h) if abs(x-v)==d)
            result[mask]+=1
        return result
    def check(label,o,h,tracks,expected):
        inv=inventory(o,h)
        pi=track_permutation(tracks,o["Q"])
        classes,cells=compressed(h,inv,tracks,meter,True)
        need(label+" literal-vs-compressed",classes==literal(h,inv,pi))
        assignment,cut=flow(classes,o["q"],meter)
        need(label+" integral named quota reconstruction",assignment is not None and cut is None
             and allocate(o,h,inv,pi,assignment,meter)==expected)
        need(label+" exact cell coverage",sum(r["hi"]-r["lo"] for r in cells)==o["Q"])
        return inv

    # D344 t=4: zeros at internal hosts are still literal potential choices.
    o=original(5,(),(4,0,0,0,4))
    h=[2,3,1,12,0]
    w={**dict(zip(o["names"],h)),**dict(zip(o["leaves"][0],[5,7,9,11])),
       **dict(zip(o["leaves"][4],[4,6,8,10]))}
    check("D344 t=4",o,h,[(0,2,1,2,4),(1,2,0,2,4)],w)

    # The two exact D380 reviewed compact words, without running their new menus.
    specs=[
      ("D380 D-L2",original(6,(1,4),(1,0,0,2,0,1,2,1)),
       [0,14,2,13,3,9,1,12],[(0,4,6,-6,2),(1,1,3,1,3),(5,1,2,-1,2)],
       [[7],[],[],[10,11],[],[8],[5,6],[4]]),
      ("D380 D-L5",original(6,(1,4),(1,0,0,5,0,1,2,1)),
       [4,3,11,2,17,0,10,1],[(0,1,2,2,2),(2,1,1,-1,2),(4,1,3,1,1),(5,1,5,1,5)],
       [[9],[],[],[12,13,14,15,16],[],[6],[7,8],[5]]),
    ]
    for label,o,h,tracks,words in specs:
        wanted=dict(zip(o["names"],h,strict=True))
        for names,xs in zip(o["leaves"],words,strict=True):
            wanted.update(zip(names,xs,strict=True))
        check(label,o,h,tracks,wanted)

    # Fixed B frame only: exact prior D380 v0 debit and parity obstruction.
    b=original(5,(1,2,3),(1,0,1,1,1,2,2,1))
    bh=[7,5,14,1,16,9,4,15]
    inv=inventory(b,bh)
    R=set(inv["R"])-{0};D=set(inv["D"])-{16}
    qr=list(b["q"]);qr[4]-=1
    need("D380 odd/odd fixed-frame ordinary parity rejection",sum(D)%2!=(sum(R)+sum(q*v for q,v in zip(qr,bh)))%2)

    # Independently graceful full path in actual vertex order 0,4,1,3,2.
    path=original(3,(),(1,0,1))
    ph=[4,1,3]
    exact={"p0":4,"p1":1,"p2":3,"l:p0:0":0,"l:p2:0":2}
    pinv=check("known caterpillar",path,ph,[(0,1,1,-1,2)],exact)
    need("known ordinary DFS",unrestricted(path,ph,pinv,meter)["labels"]==exact)
    need("unrestricted actual cap",unrestricted(path,ph,pinv,meter,(1,100))["status"]=="INCOMPLETE")
    for Q in (7,8,9):
        m=menus(Q,meter)
        expected={tuple((a+s*(i^1 if i<2*(Q//2) else i))%Q for i in range(Q))
                  for a in range(Q) for s in (-1,1)}
        need(f"wrap singleton parity menu Q={Q}",{tuple(r["pi"]) for r in m["P"]}==expected)
        need(f"unique C2 permutations Q={Q}",len({tuple(r["pi"]) for r in m["C2"]})==len(m["C2"]))
    empty=compressed(ph,pinv,[(0,1,1,-1,2),(0,1,0,1,0)],meter)[0]
    need("empty cells and tracks",empty==literal(ph,pinv,(1,0)))
    result,cut=flow(Counter({1:2}),[1,1],meter)
    need("Hall-deficient physical host subset",result is None and cut==1)
    rejected("wrong quota total",lambda:flow(Counter({1:2}),[1,0],meter))
    rejected("malformed image/source partition",lambda:track_permutation([(0,1,1,-1,1)],2))
    rejected("negative/zero invalid strides",lambda:track_permutation([(0,-1,0,0,2)],2))
    need("duplicate core differences denied",inventory(path,[0,1,2]).get("reject")=="duplicate-core-weight")
    bad=inventory(path,[0,0,9])
    rejected("invalid inverse placement",lambda:compressed([0,0,9],bad,[],meter))
    stub={"topology":"changed"}
    rejected("original identity mismatch",lambda:bind_original("A",stub))
    need("unchanged checker rejects named label corruption",not verify_certificate(path["graph"],{**exact,"p0":0},path["digest"])["valid"])
    rejected("stale release denial",lambda:gate("stale","stale"))

    # Entire lifecycle only on the unrelated five-vertex fixed path.
    with tempfile.TemporaryDirectory(dir=root/"runs") as temp:
        base=Path(temp)
        out=run_case("FIXED-PATH",path,base/"normal",native)
        need("fixed complete case & seal",out["status"]=="COMPLETE" and checked_seal(base/"normal","FIXED-PATH")[0]==out)
        caps={"geometry":1,"pairings":10000,"ops":1000000,"comparators":12,"prefixes":10000,"options":100000,"raw":2<<20}
        limited=run_case("FIXED-LIMIT",path,base/"limited",native,caps)
        rows=[json.loads(x) for x in (base/"limited"/"GEOMETRY.jsonl").read_bytes().splitlines()]
        need("mid-geometry cap retains actual prefix",limited["status"]=="INCOMPLETE" and
             len(rows)==2 and rows[0]["type"]=="probe" and rows[1]["type"]=="frame")
        pair_cap=run_case("FIXED-PAIR-CAP",path,base/"pair-limited",native,{**caps,"geometry":15000,"pairings":1})
        pair=(base/"pair-limited"/"PAIRINGS.bin").read_bytes()
        need("mid-pairing cap retains attempted and terminal records",pair_cap["status"]=="INCOMPLETE" and len(pair)==10)
        before_pair=(base/"normal"/"GEOMETRY.jsonl").stat().st_size
        before_pair+=sum(len(line) for line in (base/"normal"/"EVENTS.jsonl").read_bytes().splitlines(keepends=True)[:2])
        raw_cap=run_case("FIXED-RAW-START-CAP",path,base/"raw-start-cap",native,
                         {**caps,"geometry":15000,"raw":(1<<20)+before_pair+4})
        need("raw cap cannot charge undurable pairing start",raw_cap["status"]=="INCOMPLETE" and
             raw_cap["reason"]=="job-raw" and raw_cap["counters"]["pairings"]==0 and
             (base/"raw-start-cap"/"PAIRINGS.bin").stat().st_size==0)
        class Exited:
            def wait(self,timeout=None): return 0
            def poll(self): return 0
        corrupt=base/"corrupt"
        shutil.copytree(base/"normal",corrupt)
        f=corrupt/"GEOMETRY.jsonl"
        f.write_bytes(b"["+f.read_bytes()[1:])
        journal=io.BytesIO()
        need("tampered seal conservatively closes",not close_booked(journal,corrupt,"FIXED-PATH",Exited)
             and json.loads(journal.getvalue())["event"]=="unsealed")
        with f.open("r+b") as stream:
            stream.truncate((64<<20)+1)
        journal=io.BytesIO()
        need("oversized output denied before full hash",not close_booked(journal,corrupt,"FIXED-PATH",Exited)
             and "oversized" in json.loads(journal.getvalue())["cause"])
        def bad_launch(): raise OSError("fixed launch failure")
        journal=io.BytesIO()
        need("failed launch conservative booking",not close_booked(journal,base/"missing","FIXED-PATH",bad_launch)
             and json.loads(journal.getvalue())["conservative"]["geometry"]==15000)
    return checks
