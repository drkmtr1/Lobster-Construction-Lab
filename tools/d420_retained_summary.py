"""D420 sealed receipt summary and named contrast export, without candidate replay."""
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.parse import quote


CATEGORIES=("F-only","R-not-P","P")


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def dump(path,data):
    with path.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(data,stream,sort_keys=True,indent=2)
        stream.write("\n")


def host_components(witness):
    """Color-equation components, read from the retained row discrepancies."""
    hosts=sorted(set(witness["host_order"]))
    rows=defaultdict(set)
    for failure in witness["independent_failures"]:
        rows[tuple(failure["owner"])].add(failure["host"])
    components=[{h} for h in hosts]
    for edges in rows.values():
        parts=[part for part in components if part&edges]
        components=[part for part in components if part not in parts]+[set.union(*parts)]
    return sorted(sorted(part) for part in components)


def compute(run,roster):
    native=read(run/"NATIVE.json")
    assert native["within_allocation"] and sha(roster)==native["freeze"]
    roles=read(roster)["roles"]
    counts=Counter()
    grouping=defaultdict(Counter)
    by_kind=defaultdict(Counter)
    target_positive=Counter()
    target_case=defaultdict(Counter)
    witnesses=Counter()
    factorizations=Counter()
    r_rows=Counter()
    map_positive=defaultdict(set)
    storage=[]
    named=[]
    mechanisms={}
    for row in roles:
        key=row["key"]
        capsule=run/quote(key,safe="")
        completion=native["completed"].get(key)
        if completion is None:
            storage.append(dict(key=key,status="UNSEALED" if key in native["lost"] else "UNENTERED"))
            continue
        tape=capsule/"TARGETS.jsonl.gz"
        assert sha(tape)==completion["raw_sha256"]
        assert sha(capsule/"RECEIPT.json")==native["receipts"][key]
        specs={t["id"]:t for t in row["targets"]}
        vectors=[]
        with gzip.open(tape,"rt",encoding="utf-8") as lines:
            for line in lines:
                r=json.loads(line)
                t=specs[r["target_id"]]
                assert r["target_digest"]==t["digest"]
                kind=row["selection_record"].get("kind",row["selection"])
                mode="pair" if len(t["additions"])==2 else "double" if len(t["quota"])==2 else "triple"
                label=f"{kind} {mode}"
                hit=[c for c in CATEGORIES if r["counts"][c]]
                counts.update(r["counts"])
                by_kind[kind].update(r["counts"])
                grouping[label].update(r["counts"])
                target_case[label].update(hit)
                target_case[label]["entered"]+=1
                target_positive.update(hit)
                target_positive["any"]+=bool(hit)
                target_positive["ray"]+=bool({"R-not-P","P"}&set(hit))
                target_positive["ray_without_P"]+="R-not-P" in hit and "P" not in hit
                vectors.append(dict(id=r["target_id"],digest=t["digest"],status=r["status"],counts=r["counts"],
                                    tape_ordinals=r["tape"]["ordinals"],first_ordinals={
                                        c:[w["ordinal"] for w in r["witnesses"][c]] for c in CATEGORIES
                                    }))
                for c in hit:
                    map_positive[c].add(key)
                for c in CATEGORIES:
                    for w in r["witnesses"][c]:
                        witnesses[c]+=1
                        factorizations[c+" "+w["factorization"]]+=1
                        failure_types="/".join(sorted({f["owner"][0] for f in w["independent_failures"]}))
                        if c=="R-not-P":
                            r_rows[failure_types]+=1
                            descriptor=f"{c} {mode} {failure_types} {w['factorization']}"
                            if mode=="triple" and len(host_components(w))==2:
                                mechanisms.setdefault("three-host one equality",dict(key=key,target=t["id"],ordinal=w["ordinal"]))
                        elif c=="P":
                            r_rows["P single gap" if len(set(w["gap_tuple"]))==1 else "P multiple gaps"]+=1
                            descriptor=f"{c} {kind} {'one gap' if len(set(w['gap_tuple']))==1 else 'multiple gaps'}"
                        else:
                            descriptor=f"{c} {mode} {'inverts' if w['strict_old_inversions'] else 'ordered'} {w['factorization']}"
                        if descriptor not in mechanisms:
                            mechanisms[descriptor]=dict(key=key,target=t["id"],ordinal=w["ordinal"])
                            named.append(dict(mechanism=descriptor,source={k:row[k] for k in
                                ("key","prior_role","prior_map_index","graph","graph_digest","labels","lineage","pair","selection_record")},
                                target=t,result=w,
                                color_components=host_components(w) if c!="F-only" else None))
        assert len(vectors)==completion["targets"]
        storage.append(dict(key=key,status=completion["status"],raw_sha256=completion["raw_sha256"],row=completion["bound_row"],
                            receipt_sha256=native["receipts"][key],targets=vectors))
    assert sum(counts.values())<=native["counters"]["assignments"]
    return dict(mode="PROVISIONAL",native_sha256=sha(run/"NATIVE.json"),frozen_sha256=sha(roster),
                role_count=len(roles),targets_present=sum(len(r.get("targets",[])) for r in storage),
                complete_maps=sum(r["status"]=="COMPLETE" for r in storage),
                counters=native["counters"],category_counts=counts,targets_with=target_positive,
                maps_with={c:len(x) for c,x in map_positive.items()},by_obstruction=by_kind,
                assignment_groups=grouping,target_groups=target_case,retained_witnesses=witnesses,
                literal_factorization=factorizations,retained_ray_failed_rows=r_rows,raw_roles=storage,
                physical=native["physical"],elapsed=native["elapsed"]),named


if __name__=="__main__":
    run,roster,results,examples=map(Path,sys.argv[1:])
    summary,contrasts=compute(run,roster)
    dump(results,summary)
    dump(examples,contrasts)
