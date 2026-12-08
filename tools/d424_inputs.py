"""D424 exact retained frame selection. No new operand search in this module."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tools")]
from d422_inputs import base_graph,encode,require,sha,write
from d423_inputs import RHO,load
from lcl.verify import _check_graph

DOC=ROOT/"evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION"
ALLOC=ROOT/"runs/d424-rank-a924"
FROZEN=ALLOC/"FROZEN_PRIVATE.json"
ARCHIVE=ROOT/"runs/d423-shell-a40f/I-retained.zip"
INVENTORY=ARCHIVE.with_name("I-retained.inventory.json")
ARCHIVE_SHA="5a95ab04ee5a1c897b7f14ca410b348ac00b30145303ef4a11f37e412ba044d6"
INVENTORY_SHA="6f9d8a8fb0efbda52c2d7d6ffc925b5c1b9f2d54547c80da2ae52eaf48f0f809"
PREFIX="runs/d423-shell-a40f/I/"
AUTHORITY="a98219a920f0c62f6eb2021a0d7f594c422a03d6"
LIVE="cc78bbfedc29ebf145f075632b9e89a3d72f01e8"
PURPOSE="D424 exact D423 rank-release aliases and actual original graphs"
FIXTURE="D424 disposable fixture"
GROUP_OPS=10_000_000
GROUP_STATES=2_000_000

def selection():
    require(sha(ARCHIVE)==ARCHIVE_SHA and sha(INVENTORY)==INVENTORY_SHA,"D423 retained identities changed")
    expected=load(INVENTORY)["files"]
    rows=[]
    checked=0
    seen_aliases=0
    with ZipFile(ARCHIVE) as z:
        require(len(expected)==291 and set(z.namelist())==set(expected) and z.testzip() is None,
                "D423 archive inventory mismatch")
        def json_at(name):
            import json
            return json.loads(z.read(name))
        for name, rec in expected.items():
            b=z.read(name)
            require((len(b),sha256(b).hexdigest())==(rec["bytes"],rec["sha256"]) and
                    b==(ROOT/name).read_bytes(),"D423 original retained member changed")
        source=json_at("runs/d423-shell-a40f/FROZEN_PRIVATE.json")
        native=json_at(PREFIX+"NATIVE_FINAL.json")
        for row in source["rows"]:
            auth=native["results"][row["key"]]
            path=PREFIX+auth["path"]+"/"
            layouts=json_at(path+"FRAMES.json")
            result_rows=z.read(path+"RESULTS.jsonl").splitlines(keepends=True)
            import json
            source_banks={j["frame_id"]:(j["bank"],sha256(b).hexdigest())
                          for b in z.read(path+"BANKS.jsonl").splitlines(keepends=True)
                          for j in (json.loads(b),)}
            groups={}
            require(_check_graph(row["Q"])["valid"],"Actual retained graph is invalid")
            if "original" in row:
                remain=set(row["original"]["vertices"])-set(row["deleted"])
                rebuilt=base_graph(remain,[e for e in row["original"]["edges"] if set(e)<=remain])
                require(rebuilt==row["Q"],"Actual named deletion changed")
                restore=base_graph(row["original"]["vertices"],[e for e in row["original"]["edges"] if not set(e)<=remain])
                as_pairs=lambda es:sorted(tuple(sorted(e)) for e in es)
                require(as_pairs(restore["edges"])==as_pairs(row["restored"]),"Actual restored edges changed")
            for ordinal,raw in enumerate(result_rows,1):
                seen_aliases+=1
                rec=json.loads(raw)
                si,hi,gi=map(int,rec["frame_id"].split("/"))
                frame=layouts["selected"][si]
                hv=frame["h_maps"][hi]
                gr=frame["g_maps"][gi]["labels"]
                s=len(gr)-1
                singletons=sorted((p["attachment"],p["host"]) for p in frame["parts"] if len(p["names"])==1)
                if gr[RHO] not in (0,s) or len(singletons)<2:
                    continue
                require(gr[RHO]==0,"Canonical eligible quotient could not normalize at zero")
                components=[p for p in frame["parts"] if len(p["names"])>1]
                require(len(components)<=1,"More than one actual continuation")
                component=components[0] if components else None
                expected_names=set(row["Q"]["vertices"])-set(hv["labels"])
                require(set(v for v,_ in singletons)|set(component["names"] if component else [])==expected_names,
                        "Wrong shell boundary ownership")
                d=len(component["names"]) if component else 0
                ranks={v:gr[v] for v in component["names"]} if component else {}
                pool=list(range(d+1,s+1))
                require(sorted(gr[v] for v,_ in singletons)==pool and
                        sorted(ranks.values())==list(range(1,d+1)) and
                        (component is None or ranks[component["attachment"]]==d),"Noncanonical forward inventory")
                a=hv["cut"]
                h={v:r+s*(r>=a) for v,r in hv["labels"].items()}
                identity=dict(graph=row["key"],h=h,root=RHO,component=component,g=ranks,pool=pool)
                key=sha256(encode(identity)).hexdigest()
                if key not in groups:
                    groups[key]=dict(digest=key,h=h,a=a,s=s,d=d,component=component,g=ranks,pool=pool,
                                     shell=frame["H"],quotient=frame["K"],singletons=singletons,
                                     aliases=[],prior=None)
                group=groups[key]
                require(group["h"]==h and group["singletons"]==singletons and group["a"]==a and
                        group["quotient"]==frame["K"],"Alias not just singleton-rank permutation")
                original=dict(frame=rec["frame_id"],line=ordinal,result_sha=sha256(raw).hexdigest(),
                              bank_sha=rec.get("bank_sha"),source=rec["source"],I=rec["I_scope"],J=rec["J_scope"],
                              had_I=bool(rec["I_positive"]),had_J=bool(rec["J_positive"]),had_D=bool(rec["D_positive"]))
                group["aliases"].append(original)
                if rec["source"]=="SAT" and group["prior"] is None:
                    bank,digest=source_banks[rec["frame_id"]]
                    require(digest==rec["bank_sha"] and len(bank)==1,"D423 prior source bank changed")
                    group["prior"]=dict(labels=bank[0]["labels"],alias=rec["frame_id"],bank_sha=digest)
                checked+=1
            rows.append(row|dict(origin=path,groups=list(groups.values())))
    require(seen_aliases==2668 and checked==604 and sum(len(r["groups"]) for r in rows)==406,
            "D424 correct selection census differs")
    by_route={k:sum(len(r["groups"]) for r in rows if r["route"]==k) for k in ("D","IJ")}
    require(by_route=={"D":128,"IJ":278} and len(rows)==32,"Wrong fixed route counts")
    digest=write(FROZEN,dict(purpose=PURPOSE,archive_sha=ARCHIVE_SHA,inventory_sha=INVENTORY_SHA,
                            inspected=seen_aliases,eligible=checked,groups=406,rows=rows))
    public=[dict(key=row["key"],route=row["route"],graph_digest=_check_graph(row["Q"])["graph_digest"],
                 order=len(row["Q"]["vertices"]),origin=row["origin"],
                 groups=[dict(digest=x["digest"],aliases=x["aliases"],d=x["d"],s=x["s"],
                              prior_alias=x["prior"]["alias"] if x["prior"] else None) for x in row["groups"]])
            for row in rows]
    write(DOC/"FROZEN_PUBLIC.json",dict(sha256=digest,private=FROZEN.relative_to(ROOT).as_posix(),
                                      d423_archive_sha=ARCHIVE_SHA,by_route=by_route,rows=public))

if __name__=="__main__":
    selection()
