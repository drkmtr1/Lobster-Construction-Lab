"""D367 one retained-only read of exact indexed D366 witness records."""
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "D366_BALANCED_ENTRY_COORDINATED_REPAIR"
sys.path.insert(0, str(PRIOR))
from support366 import Native

MIB = 1 << 20


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class ReadWindow:
    def __init__(self):
        self.logical = 0

    def add(self, size):
        if size < 0 or self.logical + size > 64*MIB:
            raise RuntimeError("retained logical input ceiling")
        self.logical += size

    def file(self, path):
        self.add(path.stat().st_size)
        return path.read_bytes()

    def member(self, archive, expect):
        member = archive.getinfo(expect["path"])
        assert (member.file_size, member.CRC) == (expect["bytes"], expect["crc32"])
        self.add(member.file_size)
        raw = archive.read(member)
        assert len(raw) == expect["bytes"] and sha(raw) == expect["sha256"]
        return raw


def literal(graph, labels, cuts):
    names = tuple(sorted(graph["vertices"]))
    f = dict(zip(names, labels, strict=True))
    m = len(graph["edges"])
    assert sorted(f.values()) == list(range(m+1))
    weights = tuple(abs(f[u]-f[v]) for u,v in graph["edges"])
    counts = tuple(weights.count(j) for j in range(m+1))
    lam = tuple(sum((k-j)*(counts[j]-1) for j in range(1,k)) for k in range(m+1))
    return {"S":sum(weights),"P":sum(map(abs,lam)),"B":sum(abs(lam[k]) for k in cuts),
            "kappa":sum(c==0 for c in counts[1:]),"weights":weights,
            "lambda":lam,"histogram":counts}


def verify_map(graph, row, cuts):
    exact = literal(graph,row["labels"],cuts)
    for key, value in exact.items():
        assert row[key] == (list(value) if isinstance(value,tuple) else value),key


def effect(graph, old, new):
    names = tuple(sorted(graph["vertices"]))
    a,b = (dict(zip(names, row["labels"], strict=True)) for row in (old,new))
    affected = []
    for u,v in graph["edges"]:
        if a[u]!=b[u] or a[v]!=b[v]:
            affected.append({"edge":[u,v],"old_coordinates":[a[u],a[v]],"new_coordinates":[b[u],b[v]],
                             "old":abs(a[u]-a[v]),"new":abs(b[u]-b[v])})
    delta = [sum(max(0,k-e["new"])-max(0,k-e["old"]) for e in affected)
             for k in range(len(names))]
    assert delta == [b-a for a,b in zip(old["lambda"],new["lambda"],strict=True)]
    assert sum(e["new"]-e["old"] for e in affected) == new["S"]-old["S"]
    return {"affected_named":affected,"delta_lambda":delta,"delta_s":new["S"]-old["S"]}


def retain_rows(archive, index, window, name, ids):
    raw = window.member(archive,index[name])
    chosen = {}
    for line in raw.splitlines():
        obj=json.loads(line)
        if obj.get("event")=="retained" and obj["id"] in ids:
            assert obj["id"] not in chosen
            chosen[obj["id"]]=obj
    assert set(chosen)==set(ids),(name,ids,chosen.keys())
    return chosen


def run():
    native=Native()
    start=native.sample()
    w=ReadWindow()
    i_raw=w.file(PRIOR/"ARCHIVE_INDEX.json")
    g_raw=w.file(PRIOR/"FROZEN_ROSTER.json")
    registration={x["case"]:x for x in json.loads(g_raw)["entries"]}
    archives={x["case"]:x for x in json.loads(i_raw)["archives"]}
    cases={}
    for name in ("M4","U1","U2","U3","U4"):
        entry=archives[name]
        path=PRIOR/entry["path"]
        assert path.stat().st_size==entry["bytes"] and sha(w.file(path))==entry["sha256"]
        graph=registration[name]["graph"]
        index={r["path"]:r for r in entry["members"]}
        touched=[]
        selection={}
        with ZipFile(path) as z:
            summary=json.loads(w.member(z,index["SUMMARY.json"]))
            touched.append(index["SUMMARY.json"])
            assert summary["graph_digest"]==registration[name]["graph_digest"]
            by_lane={v["lane"]:v for v in summary["arms"]}
            if name=="M4":
                cuts=tuple(by_lane["MATCHED_SETUP"]["result"]["fixed_cuts"])
                assert cuts==(20,6)
                for arm, ids in (("C-B",(0,2,9,18)),("L",(0,1,9,41)),("C",(0,2,9,41))):
                    stream=arm+".jsonl"
                    rows=retain_rows(z,index,w,stream,ids)
                    touched.append(index[stream])
                    for row in rows.values():
                        verify_map(graph,row,cuts)
                    effects={str(k):effect(graph,rows[row["parent"]],row) for k,row in rows.items()
                             if row["parent"] in rows}
                    selection[arm]={"rows":rows,"consecutive_effects":effects,"arm_summary":by_lane[arm]}
            elif name=="U3":
                y=by_lane["C"]["result"]
                rows=retain_rows(z,index,w,"C.jsonl",(y["best_id"],))
                touched.append(index["C.jsonl"])
                row=rows[y["best_id"]]
                verify_map(graph,row,())
                raw=w.member(z,index["C.jsonl"])
                touched.append(index["C.jsonl"])
                events=[json.loads(line) for line in raw.splitlines()]
                expanded=any(o["event"]=="expanded" and o["id"]==row["id"] for o in events)
                selection["C"]={"row":row,"expanded":expanded,"arm_summary":by_lane["C"]}
            else:
                y=by_lane["ENTRY"]["result"]
                assert y["status"]=="ENTRY_HIT" and y["via"]=="entry_beam"
                raw=w.member(z,index["ENTRY.jsonl"])
                touched.append(index["ENTRY.jsonl"])
                events=[json.loads(line) for line in raw.splitlines()]
                hit,=[x for x in events if x["event"]=="retained" and x["id"]==y["best_id"]]
                parent,=[x for x in events if x["event"]=="retained" and x["id"]==hit["parent"]]
                verify_map(graph,hit,())
                verify_map(graph,parent,())
                crossing,=[x for x in events if x["event"]=="bracket_step" and x["target_crossed"]]
                selection["ENTRY"]={"hit":hit,"parent":parent,"crossing":crossing,
                                    "effect":effect(graph,parent,hit)}
        cases[name]={"graph_digest":registration[name]["graph_digest"],"graph":graph,
                     "archive":entry["path"],"archive_sha256":entry["sha256"],
                     "input_members":touched,"retained":selection}
    end=native.sample()
    receipt={"operation":"Specified D366 retained maps and actual incidences only",
             "source_sha256":{"index":sha(i_raw),"roster":sha(g_raw)},"logical_read_bytes":w.logical,
             "observed_native_start":start,"observed_native_pre_write":end,"science_replayed":False,
             "unretained_candidate_scores_evaluated":0,"cases":cases}
    raw=(json.dumps(receipt,indent=2,sort_keys=True)+"\n").encode()
    assert len(raw)<=16*MIB
    with (HERE/"RETAINED_SELECTION.json").open("xb") as f:
        f.write(raw)
    print("selected",len(cases),"cases; logical bytes",w.logical,"receipt bytes",len(raw),
          "native peak commit",end["peak_commit"])


if __name__=="__main__":
    run()
