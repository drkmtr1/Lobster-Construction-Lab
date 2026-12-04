"""Independently check retained D337 paths using literal named leaf permutations."""
from itertools import permutations
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fiber import HERE,read,require,save,sha,verifier
from worker import SCRATCH

REVIEW_LIMIT=6000000


def differences(g,labels):
    require(set(labels)==set(g["vertices"]) and all(type(x) is int for x in labels.values())
            and sorted(labels.values())==list(range(len(labels))),"LITERAL_ALPHABET")
    return [abs(labels[u]-labels[v]) for u,v in g["edges"]]


def phi(weights):
    return sum(abs(d-j) for j,d in enumerate(sorted(weights),1))


def replay(graph,names,free,core):
    best=None
    count=0
    for permutation in permutations(free):
        labeled=core|dict(zip(names,permutation,strict=True))
        score=phi(differences(graph,labeled))
        best=score if best is None else min(best,score)
        count+=1
    return best,count


def transpositions(graph,names,core,old,new):
    off=[name for name in core if old[name]!=new[name]]
    require(len(off) in (1,2),"WRONG_MACRO_ADJACENCY")
    arr=dict(old)
    moves=[]
    if len(off)==2:
        x,y=off
        require(arr[x]==new[y] and arr[y]==new[x],"WRONG_CORE_SWAP")
    else:
        x=off[0]
        y=next(n for n,v in old.items() if v==new[x])
        require(y in names,"REPLACEMENT_WAS_NOT_FREE")
    arr[x],arr[y]=arr[y],arr[x]
    moves.append({"names":[x,y],"phi":phi(differences(graph,arr))})
    for x in names:
        if arr[x]!=new[x]:
            y=next(n for n in names if arr[n]==new[x])
            arr[x],arr[y]=arr[y],arr[x]
            moves.append({"names":[x,y],"phi":phi(differences(graph,arr))})
    require(arr==new and len(moves)<=len(names),"MACRO_WITNESS_NOT_RECONSTRUCTED")
    return moves


def rows(path):
    with path.open("rb") as stream:
        return [json.loads(line) for line in stream]


def main():
    data=read(SCRATCH/"DISCOVERY_RESULT.json")
    orig={r["id"]:r for r in read(HERE/"ORIGINALS.json")["rows"]}
    seeds={r["id"]:r for r in read(HERE/"SEEDS.json")["rows"]}
    verify=verifier()
    reports=[]
    used=0
    for direction in data["records"]:
        if "result_sha256" not in direction:
            continue
        output=SCRATCH/direction["run"]
        report=read(output/"result.json")
        require(sha(output/"result.json")==direction["result_sha256"],"RESULT_BINDING_CHANGED")
        receipt=read(output/"receipt.json")
        require(receipt["worker_drain"]["pids"]==[] and receipt["returncode"]==0
                and receipt["result_sha256"]==direction["result_sha256"],"RECEIPT_NOT_DRAINED")
        row=orig[direction["case"]]
        fs=seeds[direction["case"]]["directions"][direction["direction"]]
        retained={}
        for lane in report["lanes"]:
            code=lane["lane"]
            dispos=lane["disposition"]
            if dispos.endswith("INHERITED_M"):
                require(retained["M"]["disposition"]=="PROVISIONAL_POSITIVE"
                        and not (output/"H.json").exists(),"INHERITED_H_WAS_SEARCHED")
                continue
            if dispos=="UNVISITED":
                continue
            result=read(output/f"{code}.json")
            cache=rows(output/f"{code}-cache.jsonl")
            entered=rows(output/f"{code}-retained.jsonl")
            expanded=rows(output/f"{code}-expanded.jsonl")
            counter=result["counts"]
            used+=len(cache)+len(entered)+len(expanded)
            require(len(entered)==counter["retentions"] and len(expanded)==counter["expansions"]
                    and len(cache)==counter["evaluations"],"RAW_COUNTER_SHAPE")
            require(len({tuple(x["h"]) for x in cache})==len(cache),"DUPLICATE_RAW_UNCACHED_FIBER")
            require(sum(x["completed_neighbors"] for x in expanded)==counter["neighbors"],"RAW_NEIGHBOR_COUNT")
            path=result["path"]
            checked=[]
            g,back=row["original"],row["reverse"]
            core=row["core"]
            names=sorted(set(g["vertices"])-set(core))
            former=None
            for state in path:
                h=state["core"]
                labeled=state["named_labels"]
                require([labeled[x] for x in core]==h,"PATH_CORE_MISMATCH")
                actual=differences(g,labeled)
                require([actual.count(k) for k in range(row["order"])]==state["hist"],"PATH_HIST_MISMATCH")
                rev={row["reversal"][name]:x for name,x in labeled.items()}
                reversed_w=differences(back,rev)
                require(sorted(actual)==sorted(reversed_w) and phi(actual)==state["psi"],"PATH_EDGE_HISTOGRAM")
                free=sorted(set(range(row["order"]))-set(h))
                best,count=replay(g,names,free,dict(zip(core,h,strict=True)))
                used+=count
                require(used<=REVIEW_LIMIT,"AUDIT_RECORD_BOUND")
                require(best==state["psi"],"PATH_LITERAL_MINIMUM")
                chosen=[] if former is None else transpositions(g,names,core,former,labeled)
                checked.append({"core":h,"psi":best,"original":labeled,"reversed":rev,
                                "weights":actual,"reversed_weights":reversed_w,"macro_literal":chosen,
                                "literal_permutations_checked":count})
                former=labeled
            if dispos=="PROVISIONAL_POSITIVE":
                require(path[0]["core"]==fs["core"] and path[0]["psi"]==fs["psi"] and path[-1]["psi"]==0,
                        "POSITIVE_PATH_ENDPOINT_BINDING")
                energies=[step["psi"] for step in path]
                require((code!="M" or energies==sorted(energies,reverse=True))
                        and max(energies)<=fs["psi"],"LANE_CEILING")
                endpoint=checked[-1]
                require(verify.verify_certificate(g,endpoint["original"],row["digest"])["valid"] and
                        verify.verify_certificate(back,endpoint["reversed"],row["reverse_digest"])["valid"],
                        "UNCHANGED_CHECKER_REJECTED")
            retained[code]={"disposition":dispos,"path":checked,"raw_rows":{
                "cache":len(cache),"fixed_ceiling_exclusions":sum(x["kind"]=="lower" for x in cache),
                "retained":len(entered),"expansion":len(expanded)}}
        reports.append({"case":direction["case"],"direction":direction["direction"],"review":retained})
    save(HERE/"READBACK.json",{"reviewed_records":used,"research_neighbor_regeneration":False,"rows":reports})
    print("Retained-only verification",len(reports),"directions and",used,"charged records.")


if __name__=="__main__":
    main()
