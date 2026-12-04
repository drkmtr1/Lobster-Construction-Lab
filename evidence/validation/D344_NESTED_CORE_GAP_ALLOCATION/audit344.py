"""Independent literal verifier and B/F full-permutation comparator."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
from math import factorial
from pathlib import Path
from struct import Struct
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"D337_CORE_FIBER_REPAIR"))
from fiber import read,require,save,sha,verifier

HEADER=Struct("<IHB")


def classify(core,edges,pendants,m):
    rank={h:i for i,h in enumerate(sorted(core.values()))}
    pair=sorted((sorted((rank[core[u]],rank[core[v]])) for u,v in edges),key=lambda p:p[1]-p[0])
    if any(a>c or b<d for (a,b),(c,d) in zip(pair[1:],pair)):
        return 1
    coords=sorted(core.values())
    weights=sorted(abs(core[u]-core[v]) for u,v in edges)
    source={}
    previous=0
    for (a,b),weight in zip(pair,weights):
        prev_width=previous
        previous=weight
        lo,hi=coords[a],coords[b]
        if weight==weights[0]:
            gap=(lo,hi)
        else:
            old_low,old_high=last
            if lo<old_low:
                gap=(lo,old_low)
            else:
                gap=(old_high,hi)
        for label in range(gap[0]+1,gap[1]):
            source[label]=(prev_width+1,weight-1,{gap[0]-prev_width,gap[1]+prev_width})
        last=(lo,hi)
    for label in range(coords[0]):
        source[label]=(previous+1,m,{coords[-1]})
    for label in range(coords[-1]+1,m+1):
        source[label]=(previous+1,m,{coords[0]})
    z=True
    for v,u in pendants.items():
        w=abs(v-core[u])
        l,h,hosts=source[v]
        if not l<=w<=h:
            return 3
        z=z and core[u] in hosts
    return 15 if z else 7


def ordinal(hosts,quota):
    """Lexicographic rank of the multiset word, independent of primary recursion."""
    left=list(quota)
    rank=0
    factorials=[factorial(i) for i in range(sum(quota)+1)]
    for i,chosen in enumerate(hosts):
        for u in range(chosen):
            if left[u]:
                left[u]-=1
                den=1
                for q in left:
                    den*=factorials[q]
                rank+=factorials[len(hosts)-i-1]//den
                left[u]+=1
        require(left[chosen]>0,"AUDIT_BAD_HOST_WORD")
        left[chosen]-=1
    return rank


def injection_ordinal(coords,n):
    available=list(range(n))
    idx=0
    for i,v in enumerate(coords):
        j=available.index(v)
        idx+=j*factorial(n-i-1)//factorial(n-len(coords))
        available.pop(j)
    return idx


def trace_records(path,result):
    data=path.read_bytes()
    require(sha256(data).hexdigest()==result["trace_sha256"] and len(data)==result["trace_bytes"],
            "AUDIT_TRACE_DIGEST")
    offset=0
    rows=[]
    previous=-1
    counts=Counter()
    while offset<len(data):
        i,n,b=HEADER.unpack_from(data,offset)
        require(i==previous+1 and b in {0,1,3,7,128,129,131,135},"AUDIT_TRACE_HEADER")
        offset+=HEADER.size
        maps=data[offset:offset+n]
        require(len(maps)==n and all(x in {0,1,3,7,15} for x in maps),"AUDIT_TRACE_PAYLOAD")
        if not b&1:
            require(not n,"AUDIT_COLLISION_RECORD")
        if not b&128:
            require(bool(b&4)==(15 in maps),"AUDIT_Z_FLAG")
        if result["status"]=="PROVISIONAL_COMPLETE":
            require(not b&128,"AUDIT_PARTIAL_FLAG")
        rows.append(maps)
        counts.update(maps)
        offset+=n
        previous=i
    expected={int(k):v for k,v in result["classification"].items() if v}
    require(dict(counts)==expected,"AUDIT_CLASSIFICATION_TOTAL")
    if result["status"]=="PROVISIONAL_COMPLETE":
        require(len(rows)==result["counts"]["cores"] and sum(counts.values())==result["counts"]["maps"],
                "AUDIT_COMPLETE_TOTAL")
    return rows


def literal_case(row,trace):
    graph=row["original"]
    vertices=graph["vertices"]
    core=row["core"]
    n=len(vertices)
    require(n in (7,9),"AUDIT_DIRECT_ORDER")
    pos={v:i for i,v in enumerate(vertices)}
    index={u:i for i,u in enumerate(core)}
    cindexes=[pos[u] for u in core]
    actual=[(pos[u],pos[v]) for u,v in graph["edges"]]
    leaf_hosts=[(pos[v],u) for u,v in graph["edges"] if v not in index]
    base={p:i for i,p in enumerate(permutations(range(n),len(core)))}
    found=Counter()
    aggregates=Counter()
    attempts=0
    full=list(range(1,n))
    for p in permutations(range(n)):
        attempts+=1
        require(attempts<=factorial(n),"AUDIT_PERMUTATION_CAP")
        if sorted(abs(p[a]-p[b]) for a,b in actual)!=full:
            continue
        coordinates=tuple(p[i] for i in cindexes)
        labels=dict(zip(core,coordinates))
        pendants={p[i]:u for i,u in leaf_hosts}
        flag=classify(labels,row["core_edges"],pendants,n-1)
        injection=base[coordinates]
        word=[index[pendants[z]] for z in sorted(pendants)]
        map_id=ordinal(word,row["quota"])
        require(trace[injection][map_id]==flag,"AUDIT_PRIMARY_FLAG_DISAGREEMENT")
        found[injection,map_id]+=1
        aggregates[flag]+=1
    multiplier=1
    for q in row["quota"]:
        multiplier*=factorial(q)
    require(all(n==multiplier for n in found.values()),"AUDIT_SIBLING_FACTORIAL")
    require(sum(sum(bool(flag) for flag in frame) for frame in trace)==len(found),
            "AUDIT_PRIMARY_EXTRA_OR_MISSED")
    return {"literal_attempts":attempts,"positive_named":dict(aggregates),
            "successful_host_maps":len(found),"sibling_multiplier":multiplier}


def main():
    source=Path(sys.argv[1]).resolve()
    output=Path(sys.argv[2]).resolve()
    cstart,wstart=time.process_time(),time.monotonic()
    checked=verifier()
    data=read(HERE/"ORIGINALS.json")
    combo=read(source/"DISCOVERY_RESULT.json")
    outcomes={}
    unavailable={}
    observations=attempts=certificates=0
    for row in data["rows"]:
        key=row["id"]
        case=source/("science-"+key)
        summary=next(x for x in combo["rows"] if x["id"]==key)
        if summary["status"] in ("UNVISITED","INCOMPLETE_UNSEALED"):
            unavailable[key]=summary["status"]
            continue
        receipt=read(case/"receipt.json")
        result=read(case/"result.json")
        require(sha(case/"result.json")==receipt["result_sha256"]==summary["result_sha256"] and
                sha(case/"primary.bin")==receipt["trace_sha256"] and receipt["returncode"]==0 and
                receipt["worker_drain"]["job"]["active"]==0 and not receipt["worker_drain"]["pids"],
                "AUDIT_NATIVE_BINDING")
        trace=trace_records(case/"primary.bin",result)
        observations+=sum(map(len,trace))+len(trace)
        require(observations<=5_000_000,"AUDIT_OBSERVATIONS_CAP")
        for code,w in result["witnesses"].items():
            labels=w["labels"]
            graph=row["original"]
            require(checked.verify_certificate(graph,labels)["valid"] and
                    checked.verify_certificate(row["reverse"],w["reverse"])["valid"] and
                    {row["reversal"][u]:v for u,v in labels.items()}==w["reverse"] and
                    [abs(labels[u]-labels[v]) for u,v in graph["edges"]]==w["weights"],
                    "AUDIT_NAMED_CERTIFICATE")
            core={u:labels[u] for u in row["core"]}
            leaves={labels[v]:u for u,v in graph["edges"] if v not in core}
            coords=tuple(core.values())
            free=sorted(leaves)
            actual_hosts=[leaves[v] for v in free]
            require(list(coords)==w["coordinates"] and free==w["free"] and actual_hosts==w["actual_hosts"] and
                    injection_ordinal(coords,len(labels))==w["ordinal"] and
                    ordinal([row["core"].index(u) for u in actual_hosts],row["quota"])==w["map"],
                    "AUDIT_WITNESS_ORDINAL")
            require(classify(core,row["core_edges"],leaves,len(graph["edges"]))==int(code),
                    "AUDIT_WITNESS_CLASS")
            require(trace[w["ordinal"]][w["map"]]==int(code),"AUDIT_WITNESS_TRACE")
            certificates+=1
        if key in ("B","F") and result["status"]=="PROVISIONAL_COMPLETE":
            entry=literal_case(row,trace)
            outcomes[key]=entry
            attempts+=entry["literal_attempts"]
            require(attempts<=368_000,"AUDIT_AGGREGATE_ATTEMPTS")
    events=1000*attempts+100*observations+5000*certificates
    require(events<=1_500_000_000,"AUDIT_EVENTS_CAP")
    save(output,{"comparison":outcomes,"unavailable":unavailable,"observations":observations,"literal_attempts":attempts,
                 "witness_pairs":certificates,"charged_events":events,
                 "cpu_seconds":time.process_time()-cstart,"wall_seconds":time.monotonic()-wstart})


if __name__=="__main__":
    main()
