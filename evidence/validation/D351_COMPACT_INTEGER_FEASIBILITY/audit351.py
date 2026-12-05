"""Read-only checking of D351 retained endpoints, with no scientific search."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/"D337_CORE_FIBER_REPAIR"))
from fiber import verifier


def get(path):
    return json.loads(path.read_bytes())


def sequence(path):
    with path.open("rb") as stream:
        for encoded in stream:
            yield json.loads(encoded)


def evaluate(raw,x):
    if isinstance(raw,bool):
        return raw
    op=raw[0]
    if op=="not":
        return not evaluate(raw[1],x)
    if op=="or":
        return any(evaluate(term,x) for term in raw[1])
    if op=="and":
        return all(evaluate(term,x) for term in raw[1])
    a,c=raw[-2:]
    value=sum(u*v for u,v in zip(a,x,strict=True))+c
    if op=="ge":
        return value>=0
    if op!="div" or type(raw[1]) is not int or raw[1]<1:
        raise ValueError("unrecognized source atom")
    return value%raw[1]==0


def assembled(edges,quotas,lengths):
    result=[]
    for i,(edge,n) in enumerate(zip(edges,lengths,strict=True)):
        u,v=edge
        path=[u]+[f"edge{i}:{step}" for step in range(1,n)]+[v]
        result.extend([a,b] for a,b in zip(path,path[1:]))
    for host,n in sorted(quotas.items()):
        result.extend([host,f"leaf:{host}:{j}"] for j in range(1,n+1))
    return {"vertices":sorted({u for pair in result for u in pair}),"edges":result}


def main(scratch,dest):
    prior=base.parent/"D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE"
    initial=get(prior/"PORTFOLIO.json")["skeletons"]
    final={row["skeleton"]:row["union"] for row in get(prior/"FINAL_SUFFICIENT_UNIONS.json")["portfolio"]}
    frozen={q["id"]:q for q in get(base/"REGISTRATION.json")["queries"]}
    run=get(scratch/"DISCOVERY_RESULT.json")
    checks=verifier()
    counts=Counter()
    attempts=[]
    assert not run["stop_gate"]
    for row in run["rows"]:
        name=row["query"]
        registered=frozen[name]
        source=frozen[row["executed_as"]]
        assert registered["same_as"]==source["id"]
        for key in ("skeleton","sector","free","formula","full_normalized_formula"):
            assert registered[key]==source[key],key
        s=registered["skeleton"]
        group=initial[s]
        union=group["initial"] if registered["role"]=="initial" else final[s]
        lengths=row["lengths"]
        z=[n-1 for n in lengths]
        assert all(type(n) is int and n>=0 for n in z) and all(z[i]==0 for i in registered["sector"])
        assert not any(evaluate(u["formula"],z) for u in union)
        assert evaluate(registered["full_normalized_formula"],z)
        counts["vector_occurrences"]+=1
        if source["id"]==name:
            counts["unique_queries"]+=1
        if registered["role"]!="final":
            continue
        key=row["allocation_job"]
        operand=get(scratch/(key+"-ORIGINAL.json"))
        witnesses=[w for w in sequence(scratch/key/"trace.jsonl") if w.get("kind")=="verified_named_branch"]
        assert len(witnesses)==1
        witness=witnesses[0]
        lit=witness["literal"]
        graph=assembled(group["edges"],group["quota"],lengths)
        assert graph==operand["original"]["graph"]==lit["graph"]
        assert len(graph["vertices"])==operand["original"]["order"]
        assert witness["branch"]["lengths"]==lengths and witness["branch"]["sector"]==registered["sector"]
        assert evaluate(witness["branch"]["region"],z)
        rev=lit["reversal"]
        assert rev["graph"]=={"vertices":["rev:"+v for v in graph["vertices"]],
                              "edges":[["rev:"+a,"rev:"+b] for a,b in graph["edges"]]}
        assert rev["labels"]=={"rev:"+u:x for u,x in lit["labels"].items()}
        for occurrence in (lit,rev):
            g=occurrence["graph"]
            labels=occurrence["labels"]
            n=len(g["vertices"])
            assert all(type(v) is int for v in labels.values())
            assert set(labels)==set(g["vertices"]) and sorted(labels.values())==list(range(n))
            assert sorted(abs(labels[a]-labels[b]) for a,b in g["edges"])==list(range(1,n))
            identified=checks.verify_graph(g)
            assert identified["valid"] and checks.verify_certificate(g,labels,identified["graph_digest"])["valid"]
        counts["allocations"]+=1
        counts["labels_each_direction"]+=len(graph["vertices"])
        counts["edge_differences_each_direction"]+=len(graph["edges"])
        attempts.append({"sector":name,"lengths":lengths,"order":len(graph["vertices"]),
                         "literal_edges":len(graph["edges"]),
                         "trace_sha256":hashlib.sha256((scratch/key/"trace.jsonl").read_bytes()).hexdigest()})
    assert counts["vector_occurrences"]==42 and counts["unique_queries"]==25 and counts["allocations"]==21
    with dest.open("x",encoding="utf-8",newline="\n") as output:
        json.dump({"checks":dict(counts),"literal_endpoints":attempts},output,sort_keys=True,indent=2)
        output.write("\n")
    print(dict(counts))


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
