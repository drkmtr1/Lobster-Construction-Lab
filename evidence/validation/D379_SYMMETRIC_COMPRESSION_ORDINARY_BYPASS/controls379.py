"""Fixed arithmetic and lifecycle controls. No research recipe is evaluated here."""
import hashlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

from geometry379 import count_frame, guard378, inventory, migrations, original, stretch
from lcl.verify import verify_certificate
from support366 import LimitReached


def fixed_controls(Meter,native,run_case,gate,checked_seal,close_booked,root):
    checks = []
    meter = Meter(native)

    def need(name, condition):
        if not condition:
            raise ValueError("failed fixed control: "+name)
        checks.append(name)

    def count(record,h,v0=None,cap=(100_000,800_000)):
        return count_frame(record,h,v0,inventory(record,h,v0),meter,cap)

    edges = [["p0","p1"],["p1","p2"],["p2","p3"],["p3","p4"],
             ["p1","b1"],["p2","b2"],["p3","b3"]]
    spine = ["p0","p1","p2","p3","p4"]
    quotas = {"p0":1,"p1":0,"p2":0,"p3":0,"p4":1,"b1":2,"b2":2,"b3":1}
    b = original(spine,edges,quotas)
    b1 = original(spine,edges,{**quotas,"p2":1})
    hb = {"p0":5,"p1":3,"p2":12,"p3":1,"p4":14,"b1":7,"b2":2,"b3":13,"l:p4:0":0}
    fixed = inventory(b,hb,"l:p4:0")
    need("D378 source literal guard",guard378(b,hb,"l:p4:0",2,"p2",fixed)["pass"])
    reflected = {v:b["m"]-x for v,x in hb.items()}
    need("D378 mirrored guard",guard378(b,reflected,"l:p4:0",13,"p2",
                                       inventory(b,reflected,"l:p4:0"))["pass"])
    need("D378 named source count one", count(b,hb,"l:p4:0")["N"]==1)
    need("D378 width-one count one", count(b1,stretch(hb,2,1),"l:p4:0")["N"]==1)
    c = original(["p0","p1","p2","p3"],[["p0","p1"],["p1","p2"],["p2","p3"],["p1","b1"]],
                 {"p0":2,"p1":1,"p2":2,"p3":2,"b1":3})
    hc = {"p0":14,"p1":1,"p2":4,"p3":2,"b1":13,"l:p0:0":0}
    cgood = count(c,hc,"l:p0:0")
    need("D378 C literal unique pools", cgood["N"]==1 and cgood["witness"]["pools"]["p0"]==[9])
    low,high = "u","v"
    ev = original([low,high],[[low,high]],{low:2,high:2})
    even = count(ev,{low:0,high:5})
    need("D357 two host even count",even["N"]==2 and even["parity"]==0)
    no = count(ev,{low:0,high:1})
    need("finite zero is exact",no["N"]==0 and no["status"]=="EXACT")
    cap_result = count(ev,{low:0,high:5},cap=(1,800_000))
    need("cap without witness",cap_result["N"] is None and cap_result["status"]=="INCOMPLETE"
         and cap_result["witness"] is None and cap_result["parity"] is None)
    with_witness = count(ev,{low:0,high:5},cap=(6,800_000))
    need("cap after first witness",with_witness["N"] is None and with_witness["status"]=="INCOMPLETE"
         and with_witness["witness"] is not None and with_witness["parity"] is None)

    base = original([low,high],[[low,high]],{low:2,high:1})
    big = original([low,high],[[low,high]],{low:2,high:21})
    small = original([low,high],[[low,high]],{low:2,high:19})

    def word(rec,upper,low_pair):
        pools = {low:list(low_pair),high:sorted(set(range(1,upper))-set(low_pair))}
        labels = {low:0,high:upper}
        for u,pool in pools.items():
            labels.update(zip(rec["leaves"][u],pool,strict=True))
        return {"pools":pools,"labels":labels}

    bigword = word(big,24,(3,21))
    needs = migrations({low:0,high:4},2,20,high,inventory(base,{low:0,high:4}),bigword)
    need("pump exceptional indices and clean pair",[r[0] for r in needs["exceptional_new"]]==[1,19]
         and [8,11] in needs["clean_delete_pairs"])
    need("pump full old checker",verify_certificate(big["graph"],bigword["labels"],big["digest"])["valid"])

    def F(t):
        return t-int(t>8)-int(t>11)

    def G(t):
        return t+int(t>=8)+int(t>=10)

    smallword = word(small,22,(3,19))
    expected_small = {u:sorted(x if x<2 else x-2 if x>=22 else 2+F(x-2)
                              for x in pool if x not in (10,13))
                      for u,pool in bigword["pools"].items()}
    need("pump actual delete",expected_small==smallword["pools"] and
         verify_certificate(small["graph"],smallword["labels"],small["digest"])["valid"])
    inverse = {u:sorted([*(x if x<2 else x+2 if x>=20 else 2+G(x-2) for x in pool),
                        *([10,13] if u==high else [])]) for u,pool in smallword["pools"].items()}
    need("pump actual insert",inverse==bigword["pools"])
    corrupt = {**bigword["labels"],low:1}
    need("malformed certificate denied", not verify_certificate(big["graph"],corrupt,big["digest"])["valid"])
    need("changed graph identity denied",not verify_certificate(small["graph"],bigword["labels"],big["digest"])["valid"])
    need("duplicate labels denied",inventory(base,{low:1,high:1})["reject"]=="labels")
    bad = original(["a","b","c"],[["a","b"],["b","c"]],{"a":1,"b":1,"c":1})
    need("duplicate B weights denied","reject" in inventory(bad,{"a":0,"b":2,"c":4}))
    clean_base = {"a":0,"b":3,"c":5}
    need("small cut must actually test collisions","reject" not in inventory(bad,clean_base))
    stretched_bad = original(["a","b","c"],[["a","b"],["b","c"]],{"a":1,"b":1,"c":2})
    need("unsafe crossed small cut creates duplicate", "reject" in inventory(stretched_bad,stretch(clean_base,4,1)))
    wrong = {**inventory(ev,{low:0,high:5}),"leaves":{low:["l:u:0"],high:["l:v:0","l:v:1"]}}
    try:
        count_frame(ev,{low:0,high:5},None,wrong,meter)
    except ValueError:
        need("wrong quota rejection",True)
    else:
        need("wrong quota rejection",False)
    try:
        gate("bad","stale")
    except SystemExit:
        need("stale no-release gate",True)
    else:
        need("stale no-release gate",False)

    # A non-roster double star also exercises the actual menu/trace and sealing path.
    extra = original([low,high],[[low,high]],{low:2,high:3})
    item = {"base":ev,"target":extra,"receiver":high,"L":1}
    with tempfile.TemporaryDirectory(dir=root/"runs") as tmp:
        path = Path(tmp)
        out = run_case("FIXED",item,path/"normal",native)
        need("fixed lifecycle sealed",out["status"]=="COMPLETE" and (path/"normal"/"SEAL.json").is_file())
        trace = path/"normal"/"trace.jsonl"
        budget = {"frames":1,"prefixes":500_000,"options":4_000_000,"raw":4<<20}
        limited = run_case("FIXED-LIMIT",item,path/"limited",native,budget)
        need("cap seals incomplete actual prefix",limited["status"]=="INCOMPLETE"
             and limited["counters"]["frames"]==1 and (path/"limited"/"SEAL.json").is_file())
        first = [json.loads(line) for line in (path/"limited"/"trace.jsonl").read_bytes().splitlines()]
        need("mid-base cap retains actual first placement",len(first)==2 and first[0]["type"]=="probe"
             and first[1]["type"]=="base" and first[1]["h"]==first[0]["h"])
        sliced = run_case("FIXED-STRETCH-LIMIT",item,path/"part-stretch",native,{**budget,"frames":17})
        seen = [json.loads(line) for line in (path/"part-stretch"/"trace.jsonl").read_bytes().splitlines()]
        need("mid-target cap retains actual first target",sliced["status"]=="INCOMPLETE"
             and seen[-2]["type"]=="probe" and seen[-2]["lane"]=="stretch"
             and seen[-1]["type"]=="frame" and "h" in seen[-1])
        need("sealed success validates native headroom and exact files",checked_seal(path/"normal","FIXED")[0]==out)

        class ExitedFixture:
            def wait(self, timeout=None):
                return 0
            def poll(self):
                return 0

        def adverse(name, mutate, expected_cause):
            corrupt = path/name
            shutil.copytree(path/"normal",corrupt)
            mutate(corrupt)
            journal = io.BytesIO()
            accepted = close_booked(journal,corrupt,"FIXED",ExitedFixture)
            row = json.loads(journal.getvalue())
            need(name,not accepted and row["event"]=="unsealed" and expected_cause in row["cause"]
                 and row["conservative"]["read"]==128<<20 and row["conservative"]["frames"]==300)

        def forged_trace(folder):
            p = folder/"trace.jsonl"
            raw = p.read_bytes()
            p.write_bytes(b"["+raw[1:])

        def oversized_trace(folder):
            with (folder/"trace.jsonl").open("r+b") as stream:
                stream.truncate((16<<20)+1)

        adverse("wrong trace digest conservative closure",forged_trace,"sealed custody mismatch")
        adverse("oversized before trace digest",oversized_trace,"oversized case file")
        journal = io.BytesIO()

        def no_launch():
            raise OSError("fixture creation failure")

        need("startup failure conservative closure",not close_booked(journal,path/"never","FIXED",no_launch)
             and json.loads(journal.getvalue())["conservative"]["prefixes"]==5_000_000)
        kept = trace.read_bytes()
        try:
            run_case("FIXED-COLLISION",item,path/"normal",native)
        except FileExistsError:
            need("exclusive path collision retains existing bytes",trace.read_bytes()==kept)
        else:
            need("exclusive path collision",False)
        with zipfile.ZipFile(path/"archive.zip","x",zipfile.ZIP_DEFLATED) as z:
            z.write(trace,"normal/trace.jsonl")
        with zipfile.ZipFile(path/"archive.zip") as z:
            need("archive CRC and SHA",z.testzip() is None and hashlib.sha256(z.read("normal/trace.jsonl")).digest()
                 ==hashlib.sha256(kept).digest())
        # The fixed-controls process is already in a one-process Job. The
        # controller timeout is exercised from its separate standalone mode.
        need("fixed case burst raw custody",kept.startswith(b"{") and b'"menu-frozen"' in kept)
    return checks
