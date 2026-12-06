"""Read only four specified D372 retained frames; no traversal or counter evaluation."""
from pathlib import Path
import hashlib
import json
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = HERE.with_name("D372_QUOTA_SUPPORTED_GEOMETRY")
SUPPORT = HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
    raise SystemExit("Use -I -S -B for the bounded read")
sys.path.insert(0,str(SUPPORT))
from support366 import Native

TARGET = {"C2-A": (2582337, 2584087), "C3-B": (4052742, 4070048)}
MIB = 1 << 20


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def checked_file(p, cap):
    if p.stat().st_size > cap:
        raise ValueError("oversized named input")
    return p.read_bytes()


def verified_metadata(z, table, name):
    member=table[name]
    assert member["bytes"] < 1*MIB
    raw=z.read(name)
    assert len(raw)==member["bytes"] and sha(raw)==member["sha256"]
    return json.loads(raw)


def literal_frame(row, physical, hosts):
    quota=[physical["quotas"][u] for u in hosts]
    h=dict(zip(hosts,row["h"],strict=True))
    edges=physical["core_edges"]
    m=len(physical["edges"])
    assert row["core_weights"]==[abs(h[u]-h[v]) for u,v in edges]
    assert row["R"]==sorted(set(range(m+1))-set(h.values()))
    assert row["D"]==sorted(set(range(1,m+1))-set(row["core_weights"]))
    raw=[(x,d,k) for x in row["R"] for k,u in enumerate(hosts)
         if quota[k] and (d:=abs(x-h[u])) in row["D"]]
    assert raw==list(map(tuple,row["raw"]))
    red=row["reduction"]
    for x,d,k in red["forced"]:
        assert (x,d,k) in raw and quota[k]>0
        quota[k]-=1
    assert quota==red["quotas"]
    assert sorted(red["labels"]+[x for x,_,_ in red["forced"]])==row["R"]
    assert sorted(red["differences"]+[d for _,d,_ in red["forced"]])==row["D"]
    alive=list(map(tuple,red["triples"]))
    assert set(alive)<=set(raw)
    named_cycles=[]
    for factor in red["factors"]:
        loads=[]
        named=[]
        for option in factor["options"]:
            words=[]
            load=[0]*len(hosts)
            for x,d,k in option:
                assert (x,d,k) in alive
                load[k]+=1
                words.append([x,d,hosts[k]])
            loads.append(load)
            named.append(words)
        assert loads==factor["loads"]
        assert [b-a for a,b in zip(*loads,strict=True)]==factor["switch"]
        named_cycles.append({"choices":named,"loads":loads,"switch":factor["switch"]})
    return {"coordinates":h,"forced_named":[[x,d,hosts[k]] for x,d,k in red["forced"]],
            "cycles_named":named_cycles,"raw_options":len(raw)}


def run():
    native=Native()
    start=native.sample()
    pins={}
    bound=0
    files={}
    for p in ("MANIFEST.json","ARCHIVE_INDEX.json","AUDIT.json","ARCHIVE_AUDIT.json",
              "FROZEN_ROSTER.json","SOURCE_FREEZE.json","RELEASE.json"):
        raw=checked_file(OLD/p,MIB)
        pins[p]={"sha256":sha(raw),"bytes":len(raw)}
        files[p]=json.loads(raw)
        bound+=len(raw)
    manifest={Path(r["path"]).name:r for r in files["MANIFEST.json"]["artifacts"]}
    assert sha((OLD/"MANIFEST.json").read_bytes())=="039c0270e16ff36675179484db1e1a8709e1b8fa1fa4335fdd6f39380731913a"
    bound+=pins["MANIFEST.json"]["bytes"]
    assert all(pins[p]["sha256"]==manifest[p]["sha256"] for p in pins if p!="MANIFEST.json")
    audit=files["AUDIT.json"]
    archive_audit=files["ARCHIVE_AUDIT.json"]
    assert audit["status"]=="PASS_RETAINED_ONLY"
    assert archive_audit["retained_independent_audit_sha256"]==pins["AUDIT.json"]["sha256"]
    assert archive_audit["index_sha256"]==pins["ARCHIVE_INDEX.json"]["sha256"]
    index={r["archive"]:r for r in files["ARCHIVE_INDEX.json"]}
    roster={r["physical"]["case"]:r for r in files["FROZEN_ROSTER.json"]}
    retained={}
    for case,offsets in TARGET.items():
        name=f"INITIAL_{case}.zip"
        expected=index[name]
        path=OLD/name
        members={x["member"]:x for x in expected["members"]}
        bound+=expected["bytes"]+sum(x["bytes"] for x in expected["members"])
        assert bound<64*MIB
        raw=checked_file(path,4*MIB)
        assert sha(raw)==expected["sha256"]==manifest[name]["sha256"]
        assert len(raw)==expected["bytes"]
        del raw
        assert {n.split("/")[-1]:a["sha256"] for n,a in members.items()}==audit["cases"][case]["raw_artifacts"]
        record=roster[case]
        with zipfile.ZipFile(path) as z:
            assert set(z.namelist())==set(members)
            for info in z.infolist():
                item=members[info.filename]
                assert item["bytes"]==info.file_size and item["crc32"]==f"{info.CRC:08x}"
            panel,seal,orig,summary=[verified_metadata(z,members,f"{case}/{part}.json")
                                    for part in ("PANEL","SEAL","START","SUMMARY")]
            assert all(item["case"]==case for item in (orig,seal,summary))
            assert orig["digest"]==record["digest"]==summary["physical_digest"]
            assert seal["summary_sha256"]==members[f"{case}/SUMMARY.json"]["sha256"]
            assert seal["trace_sha256"]==members[f"{case}/TRACE.jsonl"]["sha256"]
            assert orig["freeze"]==seal["freeze"]==pins["SOURCE_FREEZE.json"]["sha256"]
            assert orig["release"]==seal["release"]==pins["RELEASE.json"]["sha256"]
            assert summary["status"]=="PROVISIONAL" and panel==summary["panel"]
            slots=[panel["offsets"].index(n) for n in offsets]
            keys=[panel["keys"][j] for j in slots]
            assert keys in panel["pairs"]["A"]["selected"]
            results=[]
            stored={json.dumps(r["key"]):r for r in summary["completed"]}
            with z.open(f"{case}/TRACE.jsonl") as source:
                header=json.loads(source.readline(32768))
                assert header["event"]=="rank-maps"
                hosts=header["hosts"]
                for offset,key in zip(offsets,keys,strict=True):
                    source.seek(offset)
                    line=source.readline(65537)
                    assert len(line)<=65536 and line.endswith(b"\n")
                    row=json.loads(line)
                    assert row["event"]=="frame" and row["key"]==key
                    details=literal_frame(row,record["physical"],hosts)
                    scored=stored[json.dumps(key)]
                    results.append({"offset":offset,"line_bytes":len(line),"line_sha256":sha(line),
                                    "recorded_count":scored["N_h"],"recorded_parity":scored["parity"],
                                    "details":details,"frame":row})
        x,y=results
        hx=x["details"]["coordinates"]; hy=y["details"]["coordinates"]
        changed=[(u,hx[u],hy[u]) for u in hx if hx[u]!=hy[u]]
        assert len(changed)==1 and abs(changed[0][1]-changed[0][2])==1
        retained[case]={"archive":name,"archive_sha256":expected["sha256"],"members":members,
                        "physical":record["physical"],"original_digest":record["digest"],
                        "graph_digest":orig["graph_digest"],"hosts":hosts,"frames":results,
                        "actual_coordinate_change":changed}
    end=native.sample()
    print(json.dumps({"scope":"four explicit frame JSON records and necessary retained metadata; no search or recount",
                      "conservative_logical_input_ceiling":bound,"metadata":pins,"selected":retained,
                      "native_start":start,"native_prewrite":end},sort_keys=True,indent=2))


if __name__=="__main__":
    run()
