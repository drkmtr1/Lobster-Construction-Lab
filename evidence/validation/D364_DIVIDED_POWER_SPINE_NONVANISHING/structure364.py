"""Topology-only D364 registry, with no arithmetic candidate generation."""

from collections import defaultdict
import json
from math import comb, factorial, perm, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from lcl.model import build_graph, graph_digest, validate_graph


def literal_inventory(profile):
    spine = [f"s:{i}" for i in range(len(profile))]
    names = set(spine)
    edges = {tuple(sorted((u,v))) for u,v in zip(spine,spine[1:])}
    for i, branches in enumerate(profile):
        for j, quota in enumerate(branches):
            b = f"b:{i}:{j}"
            names.add(b)
            edges.add(tuple(sorted((spine[i],b))))
            for r in range(quota):
                x = f"l:{i}:{j}:{r}"
                names.add(x)
                edges.add(tuple(sorted((b,x))))
    return names, edges


def freeze_case(case_id, profile):
    current, reverse = build_graph(profile), build_graph(profile[::-1])
    names, edges = literal_inventory(profile)
    reversed_names, reversed_edges = literal_inventory(profile[::-1])
    assert names == set(current["vertices"]) and edges == {tuple(sorted(x)) for x in current["edges"]}
    assert reversed_names == set(reverse["vertices"]) and reversed_edges == {
        tuple(sorted(x)) for x in reverse["edges"]}
    assert validate_graph(current)["valid"] and validate_graph(reverse)["valid"]
    transport = {}
    for u in names:
        role, i, *rest = u.split(":")
        transport[u] = ":".join([role, str(len(profile)-1-int(i)), *rest])
    assert set(transport.values()) == reversed_names
    assert {tuple(sorted((transport[u],transport[v]))) for u,v in edges} == reversed_edges
    adj = {u:set() for u in names}
    for u,v in edges:
        adj[u].add(v)
        adj[v].add(u)
    core = sorted(u for u in adj if len(adj[u])>1)
    C = set(core)
    A = {u: adj[u] & C for u in C}
    P = {u for u in C if len(A[u]) > 1}
    assert P and all(len(A[u]&P) <= 2 for u in P)
    path=[]
    end=min(u for u in P if len(A[u]&P)<=1)
    while len(path)<len(P):
        path.append(end)
        next_names = (A[end]&P)-set(path)
        assert len(next_names)<=1
        if not next_names:
            break
        end=next(iter(next_names))
    assert set(path)==P
    quotas={u:len(adj[u]-C) for u in core}
    grouped=defaultdict(list)
    for u in sorted(C-P):
        assert len(A[u])==1 and next(iter(A[u])) in P and quotas[u]>0
        grouped[(next(iter(A[u])),quotas[u])].append(u)
    groups=[{"parent": v,"quota":q,"centers":centers}
            for (v,q),centers in sorted(grouped.items())]
    n,k,s=len(names),len(C),len(P)
    raw=factorial(k)*comb(n-1,k-1)
    divisor=prod(factorial(len(g["centers"])) for g in groups)
    assert raw%divisor==0 and sum(quotas.values())==n-k
    return {"id":case_id,"profile":profile,"original":current,"reversal":reverse,
            "original_sha256":graph_digest(current),"reversal_sha256":graph_digest(reverse),
            "reversal_map":dict(sorted(transport.items())), "core":core,
            "core_edges":[list(e) for e in sorted(edges) if set(e)<=C],
            "path":path,"groups":groups,"quotas":quotas,"pins":perm(n,s),
            "placements":raw//divisor,"raw_placements":raw}


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    issued=json.loads((HERE/"ISSUED_ROSTER.json").read_bytes())
    assert issued["task"]=="D364"
    result=[freeze_case(f"case-{i:02}",p) for i,p in enumerate(issued["profiles"],1)]
    assert [c["placements"] for c in result]==issued["placements"]
    assert [c["pins"] for c in result]==issued["pins"]
    assert sum(c["raw_placements"] for c in result)==302400
    with (HERE/"REGISTRATION.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump({"task":"D364","schema":1,"originals":result},out,indent=2)
        out.write("\n")


if __name__=="__main__":
    main()
