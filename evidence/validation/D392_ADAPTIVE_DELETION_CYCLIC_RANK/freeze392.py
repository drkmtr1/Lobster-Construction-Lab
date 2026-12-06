"""Independent topology-only D392 freeze, tree quotient and named isomorphisms."""
from collections import defaultdict, deque
from functools import cache
from hashlib import sha256
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[2]
SCRATCH=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR"))
from support366 import Native

ISSUED={
 "A":(4,{"p1":(1,2),"p2":(1,)},{}),
 "B":(4,{"p1":(2,),"p2":(2,)},{"p0":1,"p3":1}),
 "C":(5,{"p1":(1,),"p2":(2,)},{"p2":1}),
 "D":(5,{"p1":(1,),"p2":(1,),"p3":(1,)},{}),
 "E":(3,{"p1":(1,1,2)},{"p1":1}),
 "F":(6,{"p1":(1,),"p4":(1,)},{"p2":1,"p3":1}),
}
PAST={
 "D389":("D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION","0477cb5298cffedf4b94f06721105024a26a7dd07eb3e39c5d4385b6bc7b3e23"),
 "D391":("D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL","ba63ba94db937feda4ecf627c1203248a160aaa456e3c92c29bb9ec9c1b913af"),
}


def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode("utf-8")


def digest(value):
    return sha256(encode(value)).hexdigest()


def edge(u,v):
    assert u!=v
    return (u,v) if u<v else (v,u)


def adjacency(graph):
    neighbors={v:set() for v in graph["vertices"]}
    assert len(neighbors)==len(graph["vertices"]) and graph["vertices"]==sorted(neighbors)
    assert len(graph["edges"])==len(neighbors)-1
    for u,v in graph["edges"]:
        assert u<v and v not in neighbors[u]
        neighbors[u].add(v)
        neighbors[v].add(u)
    assert [list(e) for e in sorted({edge(u,v) for u in neighbors for v in neighbors[u]})]==graph["edges"]
    assert distances(neighbors,[min(neighbors)]).keys()==neighbors.keys()
    return neighbors


def distances(neighbors,sources):
    d=dict.fromkeys(sources,0)
    pending=deque(sources)
    while pending:
        v=pending.popleft()
        for u in neighbors[v]-d.keys():
            d[u]=d[v]+1
            pending.append(u)
    return d


def constructor(spec):
    s,branches,directs=spec
    spine=[f"p{i}" for i in range(s)]
    assert set(branches)|set(directs)<=set(spine)
    E={edge(u,v) for u,v in zip(spine,spine[1:])}
    for host in spine:
        E.update(edge(host,f"l:{host}:{i}") for i in range(directs.get(host,0)))
        for index,quota in enumerate(branches.get(host,())):
            center=f"b:{host}:{index}"
            E.add(edge(host,center))
            E.update(edge(center,f"l:{center}:{i}") for i in range(quota))
    graph={"edges":[list(e) for e in sorted(E)],"vertices":sorted({v for e in E for v in e})}
    assert len(graph["vertices"])<=13
    linked=adjacency(graph)
    assert max(distances(linked,spine).values())<=2
    return graph,spine,linked


def tree_shape(neighbors):
    @cache
    def rooted(v,parent=None):
        return "("+"".join(sorted(rooted(u,v) for u in neighbors[v] if u!=parent))+")"
    return rooted,min(rooted(v) for v in neighbors)


def named_isomorphism(Q1,root1,rooted1,Q2,root2,rooted2):
    pairs=[(root1,None,root2,None)]
    mapped={}
    for v,p,w,q in pairs:
        assert rooted1(v,p)==rooted2(w,q)
        assert v not in mapped
        mapped[v]=w
        a=sorted(Q1[v]-{p},key=lambda u:(rooted1(u,v),u))
        b=sorted(Q2[w]-{q},key=lambda u:(rooted2(u,w),u))
        pairs.extend((u,v,x,w) for u,x in zip(a,b,strict=True))
    assert set(mapped)==set(Q1) and set(mapped.values())==set(Q2)
    assert all({mapped[u] for u in ns}==Q2[mapped[v]] for v,ns in Q1.items())
    assert mapped[root1]==root2
    return mapped


def deleted_source(graph,removed):
    return {"vertices":[v for v in graph["vertices"] if v!=removed],
            "edges":[e for e in graph["edges"] if removed not in e]}


def frozen_case(spec):
    target,spine,neighbors=constructor(spec)
    logs=[]
    by_tree=defaultdict(list)
    rooted_log={}
    for removed in target["vertices"]:
        candidate=set(neighbors)-{removed}
        rest={v:neighbors[v]&candidate for v in candidate}
        connected=distances(rest,[min(candidate)]).keys()==candidate
        assert connected==(len(neighbors[removed])==1)
        if not connected:
            continue
        host,=neighbors[removed]
        graph=deleted_source(target,removed)
        smaller_spine=[v for v in spine if v!=removed]
        assert max(distances(rest,smaller_spine).values())<=2
        linked=adjacency(graph)
        rooted,key=tree_shape(linked)
        rooted_log[removed]=rooted(host)
        log=dict(removed=removed,host=host,graph=graph,digest=digest(graph))
        logs.append(log)
        by_tree[key].append((log,linked,rooted))
    classes=[]
    details=[]
    for key,members in sorted(by_tree.items(),key=lambda item:item[1][0][0]["removed"]):
        rep,first,shape1=members[0]
        mapped=[]
        for named,other,shape2 in members:
            for u in sorted(first):
                if shape1(u)!=shape2(named["host"]):
                    continue
                patch=named_isomorphism(first,u,shape1,other,named["host"],shape2)
                assert digest(named["graph"])==named["digest"]
                mapped.append(dict(host=u,removed=named["removed"],map=patch))
        mapped.sort(key=lambda row:(row["host"],row["removed"]))
        assert len({(m["host"],m["removed"]) for m in mapped})==len(mapped)
        assert {m["removed"] for m in mapped}=={x[0]["removed"] for x in members}
        hosts=sorted({x["host"] for x in mapped})
        seen=set(hosts)
        uncovered=[e for e in rep["graph"]["edges"] if not (set(e)&seen)]
        classes.append(dict(signature=key,representative=rep["removed"],hosts=hosts,mappings=mapped,
                            vertex_cover=not uncovered))
        details.append(dict(signature=key,representative=rep["removed"],hosts=hosts,
                            mappings=len(mapped),uncovered=uncovered,
                            member_roots={log["removed"]:rooted_log[log["removed"]] for log,_,_ in members}))
    return dict(target=target,digest=digest(target),spine=spine,logs=logs,classes=classes),details


def previous_topology():
    signatures=defaultdict(list)
    receipts={}
    for source,(folder,expected) in PAST.items():
        path=ROOT/"evidence/validation"/folder/"FROZEN_ROSTER.json"
        raw=path.read_bytes()
        assert 0<len(raw)<=1024**2 and sha256(raw).hexdigest()==expected
        receipts[source]=dict(bytes=len(raw),sha256=expected)
        rows=json.loads(raw)
        if source=="D389":
            for name,record in rows.items():
                for host,entry in record["targets"].items():
                    _,key=tree_shape(adjacency(entry["graph"]))
                    signatures[key].append(f"D389:{name}:{host}")
        else:
            for name,record in rows.items():
                _,key=tree_shape(adjacency(record["target"]))
                signatures[key].append(f"D391:{name}")
    return signatures,receipts


def main(path):
    assert not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert path.resolve().parent==SCRATCH and path.name=="FROZEN_ROSTER.json" and not path.exists()
    native=Native()
    before=native.sample()
    roster={}
    related={}
    historical,past=previous_topology()
    for case,shape in ISSUED.items():
        roster[case],details=frozen_case(shape)
        r=roster[case]
        _,key=tree_shape(adjacency(r["target"]))
        Qmatches={x["representative"]:historical[x["signature"]] for x in details if x["signature"] in historical}
        related[case]={"order":len(r["target"]["vertices"]),"target_digest":r["digest"],"logs":len(r["logs"]),
                       "classes":details,"prior_target_topology_matches":historical.get(key,[]),
                       "source_classes_matching_prior_target_topology":Qmatches}
    assert sum(v["logs"] for v in related.values())==36
    raw=encode(roster)
    with path.open("xb") as output:
        assert output.write(raw)==len(raw)
    fields={"status":"PASS","roster":str(path),"roster_bytes":len(raw),"roster_sha256":sha256(raw).hexdigest(),
            "source_sha256":sha256(Path(__file__).read_bytes()).hexdigest(),"historical_metadata":past,"details":related,
            "before":before,"after":native.sample()}
    print(json.dumps(fields,sort_keys=True))


if __name__=="__main__":
    assert len(sys.argv)==2
    main(Path(sys.argv[1]))
