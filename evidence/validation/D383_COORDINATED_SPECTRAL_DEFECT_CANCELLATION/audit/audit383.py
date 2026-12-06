"""D383 independent retained-only evidence reader.

No scientific candidate generation, DFS replay, count rerun, or archive
access. Fixed-word cut/multiplicity arithmetic checks retained positives only.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT=Path.cwd()
D=ROOT/"evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION"
SUPPORT=D.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
sys.path[:0]=[str(ROOT),str(SUPPORT)]
from lcl.verify import verify_graph, verify_certificate
from support366 import Native

ISSUED=json.loads("{\"A\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p1:0\",\"p1\"],[\"l:p3:0\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b2:0\",\"l:b2:1\",\"l:p0:0\",\"l:p1:0\",\"l:p3:0\",\"p0\",\"p1\",\"p2\",\"p3\"]},\"bytes\":294,\"sha256\":\"509a375e16a679ee89e030df79828b875c7e321acbc2607bf2dfffe5cc704e0c\",\"q\":{\"p0\":1,\"p1\":1,\"p2\":0,\"p3\":1,\"b1\":1,\"b2\":2},\"n\":12,\"m\":11,\"k\":6,\"Q\":6,\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[\"l:p1:0\"],\"p2\":[],\"p3\":[\"l:p3:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\",\"l:b2:1\"]},\"core\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"cuts\":{\"b1\":11,\"b2\":11,\"p0\":11,\"p1\":20,\"p2\":20,\"p3\":11}},\"B\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p1:0\",\"p1\"],[\"l:p2:0\",\"p2\"],[\"l:p3:0\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b2:0\",\"l:p0:0\",\"l:p1:0\",\"l:p2:0\",\"l:p3:0\",\"p0\",\"p1\",\"p2\",\"p3\"]},\"bytes\":294,\"sha256\":\"eab0b47d85537ef2fdb323d40914afd4beeb4834c8d89789adcd0667e18f7ae7\",\"q\":{\"p0\":1,\"p1\":1,\"p2\":1,\"p3\":1,\"b1\":1,\"b2\":1},\"n\":12,\"m\":11,\"k\":6,\"Q\":6,\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[\"l:p1:0\"],\"p2\":[\"l:p2:0\"],\"p3\":[\"l:p3:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\"]},\"core\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"cuts\":{\"b1\":11,\"b2\":11,\"p0\":11,\"p1\":20,\"p2\":20,\"p3\":11}},\"C\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p1\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p1\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"l:p2:1\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"spine\":[\"p0\",\"p1\",\"p2\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b2:0\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"l:p2:1\",\"p0\",\"p1\",\"p2\"]},\"bytes\":289,\"sha256\":\"2c8e49f27f9f028d1f837bd5c40f9eb53e76549e87975589cf926652ceb10083\",\"q\":{\"p0\":1,\"p1\":0,\"p2\":2,\"b1\":1,\"b2\":1,\"b3\":1},\"n\":12,\"m\":11,\"k\":6,\"Q\":6,\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[\"l:p2:0\",\"l:p2:1\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\"],\"b3\":[\"l:b3:0\"]},\"core\":[[\"b1\",\"p1\"],[\"b2\",\"p1\"],[\"b3\",\"p1\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"cuts\":{\"b1\":17,\"b2\":17,\"b3\":17,\"p0\":17,\"p1\":32,\"p2\":17}},\"D\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p1\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p1\"],[\"l:p0:0\",\"p0\"],[\"l:p1:0\",\"p1\"],[\"l:p2:0\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"spine\":[\"p0\",\"p1\",\"p2\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b2:0\",\"l:b3:0\",\"l:p0:0\",\"l:p1:0\",\"l:p2:0\",\"p0\",\"p1\",\"p2\"]},\"bytes\":289,\"sha256\":\"479d6f4f34f6129db20aac20db33565ef472ee9bda3ef25711cacf9f26a1908c\",\"q\":{\"p0\":1,\"p1\":1,\"p2\":1,\"b1\":1,\"b2\":1,\"b3\":1},\"n\":12,\"m\":11,\"k\":6,\"Q\":6,\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[\"l:p1:0\"],\"p2\":[\"l:p2:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\"],\"b3\":[\"l:b3:0\"]},\"core\":[[\"b1\",\"p1\"],[\"b2\",\"p1\"],[\"b3\",\"p1\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"cuts\":{\"b1\":17,\"b2\":17,\"b3\":17,\"p0\":17,\"p1\":32,\"p2\":17}},\"E\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p1\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"b4\",\"l:b4:0\"],[\"b4\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"b4\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:b4:0\",\"l:p0:0\",\"l:p2:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"bytes\":425,\"sha256\":\"c40ca976ca250b9b999d6d286743921d9c485d91e23c3b1464a45618e698307a\",\"q\":{\"p0\":1,\"p1\":0,\"p2\":1,\"p3\":0,\"p4\":1,\"b1\":2,\"b2\":2,\"b3\":1,\"b4\":1},\"n\":18,\"m\":17,\"k\":9,\"Q\":9,\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[\"l:p2:0\"],\"p3\":[],\"p4\":[\"l:p4:0\"],\"b1\":[\"l:b1:0\",\"l:b1:1\"],\"b2\":[\"l:b2:0\",\"l:b2:1\"],\"b3\":[\"l:b3:0\"],\"b4\":[\"l:b4:0\"]},\"core\":[[\"b1\",\"p1\"],[\"b2\",\"p1\"],[\"b3\",\"p3\"],[\"b4\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"cuts\":{\"b1\":41,\"b2\":41,\"b3\":41,\"b4\":41,\"p0\":41,\"p1\":80,\"p2\":81,\"p3\":80,\"p4\":41}},\"F\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p1\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"b4\",\"l:b4:0\"],[\"b4\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p1:0\",\"p1\"],[\"l:p2:0\",\"p2\"],[\"l:p3:0\",\"p3\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"b4\",\"l:b1:0\",\"l:b2:0\",\"l:b3:0\",\"l:b4:0\",\"l:p0:0\",\"l:p1:0\",\"l:p2:0\",\"l:p3:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"bytes\":425,\"sha256\":\"ad7cb6f888b8770f9c46f18c0f755fae9e79505efdc44b32123b363d6a4e96b8\",\"q\":{\"p0\":1,\"p1\":1,\"p2\":1,\"p3\":1,\"p4\":1,\"b1\":1,\"b2\":1,\"b3\":1,\"b4\":1},\"n\":18,\"m\":17,\"k\":9,\"Q\":9,\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[\"l:p1:0\"],\"p2\":[\"l:p2:0\"],\"p3\":[\"l:p3:0\"],\"p4\":[\"l:p4:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\"],\"b3\":[\"l:b3:0\"],\"b4\":[\"l:b4:0\"]},\"core\":[[\"b1\",\"p1\"],[\"b2\",\"p1\"],[\"b3\",\"p3\"],[\"b4\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"cuts\":{\"b1\":41,\"b2\":41,\"b3\":41,\"b4\":41,\"p0\":41,\"p1\":80,\"p2\":81,\"p3\":80,\"p4\":41}}}")

MIB=1<<20
GIB=1<<30
LANES=("I","S","B3","O")
ROOT_LIMIT={"tests":500_000,"ops":500_000_000,"cpu":60,"wall":90}
LANE_LIMIT={"roots":9,"tests":3_000_000,"ops":2_000_000_000,"cpu":300,"wall":450}
JOB_LIMIT={"roots":36,"tests":12_000_000,"ops":8_000_000_000,"cpu":1200,"wall":1800,
           "read":512*MIB,"write":512*MIB,"raw":64*MIB}

def need(ok,text):
    if not ok:
        raise ValueError(text)

def packed(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode("utf-8")

def checked_bytes(path,n=64*MIB):
    size=path.stat().st_size
    need(0<=size<=n,("bounded retained file",path.name,size))
    return path.read_bytes()

def exact_graph(case,graph):
    issued=ISSUED[case]
    need(graph==issued["graph"],"exact caller-retained D383 original")
    raw=packed(graph)
    need(sha256(raw).hexdigest()==issued["sha256"] and len(raw)==issued["bytes"],
         "independent canonical original graph digest")
    verify=verify_graph(graph)
    need(verify["valid"],"unchanged checker recognizes actual original")
    return verify["graph_digest"]

def orient(issued,root):
    graph=issued["graph"]
    core=set(issued["q"])
    need(root in core,"actual core root")
    links={u:[] for u in graph["vertices"]}
    for u,v in graph["edges"]:
        links[u].append(v)
        links[v].append(u)
    parent={root:None}
    order=[root]
    for u in order:
        for v in sorted(links[u]):
            if v in parent:
                continue
            parent[v]=u
            order.append(v)
    need(len(order)==issued["n"],"literal connected named original")
    return parent,order

def snapshot(parent,active):
    result=[]
    for v,u in parent.items():
        if u is None:
            continue
        while u not in active:
            u=parent[u]
        result.append(tuple(sorted((u,v))))
    return sorted(result)

def cut_map(case,root):
    """Independent topology-only cut identities; no numerical candidates."""
    o=ISSUED[case]
    parent,vertices=orient(o,root)
    cores=sorted(o["q"])
    r=cores.index(root)
    cuts={}
    for bits in range(1<<len(cores)):
        if not bits&(1<<r):
            continue
        active=frozenset(v for j,v in enumerate(cores) if bits&(1<<j))
        if not all(parent[u] is None or parent[u] in active for u in active):
            continue
        cuts[bits]=snapshot(parent,active)
    need(len(cuts)==o["cuts"][root],"exact declared structural cut cardinality")
    return parent,vertices,cores,cuts

def vector_clean(C):
    return {i:n for i,n in C.items() if n}

def literal_witness(case,graph,root,labels):
    """Verify one retained named witness and reconstruct its actual defects."""
    digest=exact_graph(case,graph)
    o=ISSUED[case]
    need(set(labels)==set(graph["vertices"]) and all(type(x) is int for x in labels.values()) and
         sorted(labels.values())==list(range(o["m"]+1)) and labels[root]==0,
         "actual normalised literal original alphabet")
    need(verify_certificate(graph,labels,digest)["valid"],"unchanged caller-original witness check")
    m=o["m"]
    need(sorted(abs(labels[u]-labels[v]) for u,v in graph["edges"])==list(range(1,m+1)),
         "independently checked actual original edge spectrum")
    parent,vertices,cores,cuts=cut_map(case,root)
    descendant={u:set() for u in vertices}
    for u in reversed(vertices):
        p=parent[u]
        if p is not None:
            descendant[p].update(descendant[u]|{u})
    E={}
    for v in cores:
        if v==root:
            continue
        u=parent[v]
        diff=Counter()
        for x in descendant[v]:
            diff[abs(labels[x]-labels[v])]+=1
            diff[abs(labels[x]-labels[u])]-=1
        E[v]=vector_clean(diff)
    zero=[]
    for mask,edges in cuts.items():
        actual=Counter(abs(labels[u]-labels[v]) for u,v in edges)
        implied=Counter(dict.fromkeys(range(1,m+1),1))
        for j,v in enumerate(cores):
            if mask&(1<<j) and v!=root:
                implied.update(E[v])
        need(vector_clean(actual)==vector_clean(implied),"literal retained cut projection and signed deficit identity")
        if all(n==1 for n in actual.values()) and len(actual)==m:
            zero.append(mask)
    first=1<<cores.index(root)
    last=(1<<len(cores))-1
    need(first in zero and last in zero,"retained fixed word star/full zero defect")
    # A second order uses sorted masks by active-set size, not producer order.
    width={first:0}
    best_union={first:None}
    for mask in sorted(zero,key=lambda v:(v.bit_count(),v)):
        if mask==first:
            continue
        compatible=[u for u in width if u&mask==u and u!=mask]
        need(compatible,"actual retained fixed-word bottleneck reachability")
        best=min(compatible,key=lambda u:(max(width[u],(mask^u).bit_count()),u))
        width[mask]=max(width[best],(mask^best).bit_count())
        best_union[mask]=best
    route=[last]
    while route[-1]!=first:
        route.append(best_union[route[-1]])
    return {"defects":E,"zero":sorted(zero),"start":first,"finish":last,"minimum":width[last],
            "canonical_minimum":route[::-1],
            "names":cores,"parent":parent,"snapshots":cuts,"literal_edges":m}

def schedule_check(facts,schedule,lane):
    cores=facts["names"]
    first,last=facts["start"],facts["finish"]
    need(schedule[0]==first and schedule[-1]==last and set(schedule)<=set(facts["zero"]),
         "retained schedule endpoints and exact zero-defect cuts")
    widths=[]
    for a,b in zip(schedule,schedule[1:]):
        gain=b^a
        need(a!=b and a&b==a,"retained activation chain is strict and precedence-compatible")
        w=gain.bit_count()
        widths.append(w)
        if lane=="I":
            need(w==1,"recorded I witness used larger batch")
        elif lane=="B3":
            need(1<=w<=3,"recorded B3 witness exceeded declared batch width")
        elif lane=="S":
            added={u for j,u in enumerate(cores) if gain&(1<<j)}
            need(any({v for v in cores if facts["parent"][v]==u}==added
                     for j,u in enumerate(cores) if a&(1<<j)),"recorded S witness lacks complete physical sibling group")
        else:
            need(lane=="O","unregistered activation lane")
    return max(widths,default=0)


def topology_roster(roster):
    need(list(roster)==list(ISSUED),"exact six original cases")
    summaries={}
    for case,issued in ISSUED.items():
        entry=roster[case]
        graph=entry["graph"]
        digest=exact_graph(case,graph)
        need(entry["digest"]==digest==issued["sha256"],"frozen original checker/canonical digest")
        index={u:i for i,u in enumerate(graph["vertices"])}
        names=graph["vertices"]
        core=sorted(issued["q"])
        need(list(entry["roots"])==core,"every original actual core root in registered name order")
        links={u:[] for u in names}
        for u,v in graph["edges"]:
            links[u].append(v)
            links[v].append(u)
        bit={u:1<<j for j,u in enumerate(core)}
        for r,plan in entry["roots"].items():
            p,_,core_order,legal=cut_map(case,r)
            need(plan["names"]==names and plan["root"]==index[r] and plan["core"]==[index[u] for u in core]
                 and core_order==core and plan["parent"]==[-1 if p[u] is None else index[p[u]] for u in names]
                 and plan["neighbors"]==[index[u] for u in links[r]],"frozen root, core and literal actual ancestry")
            queue=[r]
            for u in queue:
                queue.extend(sorted((v for v in links[u] if p[v]==u),key=lambda v:(-len(links[v]),v)))
            proposed=[u for u in queue if u in bit]+sorted((u for u in names if u not in bit),key=lambda u:(p[u],u))
            need(plan["order"]==[index[u] for u in proposed],"issued literal deterministic core-first order")
            need([x["mask"] for x in plan["cuts"]]==list(legal),"exact topological ancestor-closed cut IDs")
            edge_masks={}
            prev={lane:[] for lane in LANES[:-1]}
            sibling_groups={u:{v for v in core if p[v]==u} for u in core}
            items=list(legal.items())
            for j,(mask,edges) in enumerate(items):
                actual=[tuple(sorted((names[i],names[k]))) for i,k in plan["cuts"][j]["edges"]]
                need(sorted(actual)==edges,"exact literal nearest-active-ancestor snapshot")
                for u,v in edges:
                    edge=(index[u],index[v])
                    edge_masks[edge]=edge_masks.get(edge,0)|(1<<j)
                choices=dict.fromkeys(LANES[:-1],0)
                for i,(start,_) in enumerate(items[:j]):
                    if start&mask!=start:
                        continue
                    gain={v for v,b in bit.items() if mask&b and not start&b}
                    if len(gain)==1:
                        choices["I"]|=1<<i
                    if len(gain)<=3:
                        choices["B3"]|=1<<i
                    if any(start&bit[v] and gain==sibling_groups[v] for v in core):
                        choices["S"]|=1<<i
                for lane in LANES[:-1]:
                    prev[lane].append(choices[lane])
            need(plan["edge_masks"]==[[u,v,n] for (u,v),n in sorted(edge_masks.items())]
                 and plan["predecessors"]==prev,"exact topology-only snapshot incidences and predecessor masks")
        summaries[case]={"actual_original_digest":digest,"actual_order":issued["n"],
                         "actual_quota_count":issued["Q"],"actual_cuts_by_root":issued["cuts"]}
    return summaries


def witness_bound(case,graph,root,lane,witness):
    need(witness["root"]==root,"retained witness's actual booked core root")
    facts=literal_witness(case,graph,root,witness["labels"])
    defects={v:[[d,n] for d,n in sorted(q.items())] for v,q in facts["defects"].items()}
    need(witness["defects"]==defects and witness["minimum_width"]==facts["minimum"],
         "exact signed per-core-vertex defects and independently computed fixed-word minimum")
    names=facts["names"]
    bit={u:1<<j for j,u in enumerate(names)}
    def indices(groups):
        out=[]
        for g in groups:
            need(g==sorted(set(g)) and set(g)<=set(names),"actual ancestor-closed cut encoded by literal core names")
            out.append(sum(bit[u] for u in g))
        return out
    zero=indices(witness["zero_cuts"])
    need(zero==facts["zero"],"exact all literal zero-defect cuts on retained labeled original")
    minimum=indices(witness["minimum_schedule"])
    need(schedule_check(facts,minimum,"O")==facts["minimum"] and minimum==facts["canonical_minimum"],
         "literal canonical optimal fixed-word schedule")
    schedule=indices(witness["schedule"])
    width=schedule_check(facts,schedule,lane)
    if lane=="O":
        need(schedule==minimum,"unrestricted retained schedule matches its fixed-word minimum")
    E=facts["defects"]
    parent=facts["parent"]
    def sum_rows(group):
        v=Counter()
        for u in group:
            v.update(E[u])
        return [[d,z] for d,z in sorted(v.items()) if z]
    groups={u:[v for v in E if parent[v]==u] for u in names}
    sums={u:sum_rows(g) for u,g in groups.items() if g}
    def depth(u):
        out=0
        while parent[u] is not None:
            out+=1
            u=parent[u]
        return out
    levels={str(j):sum_rows(u for u in E if depth(u)==j) for j in sorted({depth(u) for u in E})}
    remaining=set(E)
    overlap=[]
    while remaining:
        reached={min(remaining)}
        weights=set(E[min(remaining)])
        while True:
            nxt={v for v in remaining-reached if weights&set(E[v])}
            if not nxt:
                break
            reached.update(nxt)
            weights.update(d for v in nxt for d in E[v])
        remaining.difference_update(reached)
        overlap.append({"vertices":sorted(reached),"weights":sorted(weights),"defect_sum":sum_rows(reached)})
    gains=[sorted(set(b)-set(a)) for a,b in zip(witness["minimum_schedule"],witness["minimum_schedule"][1:])]
    return {"class":lane,"root":root,"minimum_width":facts["minimum"],"lane_schedule_width":width,
            "sibling_group_defects":sums,"depth_level_defects":levels,"overlap_components":overlap,
            "minimum_batches":[{"activated":g,"physical_parents":sorted({parent[u] for u in g})} for g in gains],
            "zero_cuts":len(zero),"literal_certificate_edge_differences":facts["literal_edges"],
            "literal_snapshot_edges_checked":sum(len(s) for s in facts["snapshots"].values()),
            "defects":defects,"named_witness_sha256":sha256(packed(witness["labels"])).hexdigest(),
            "labels":witness["labels"],"schedule":witness["schedule"],"minimum_schedule":witness["minimum_schedule"]}

def usage(row,limits,keys):
    need(set(row)==set(keys),"exact scope counter key set")
    for k,n in row.items():
        need(type(n) is int and 0<=n<=limits[k],"integer individual scope budget")
    return row

def elapsed(row,limits):
    need(row["within_time"] is True,"exact recorded boundary")
    for name in ("cpu","wall"):
        need(type(row[name]) in (float,int) and 0<=row[name]<=limits[name],
             "actual root/lane measured time inside its ceiling")

def trace_check(row,plan,witness):
    trace=row["trace"]
    status=row["status"]
    n=len(plan["names"])
    tests=row["used"]["tests"]
    if trace is None:
        need(status=="INCOMPLETE" and tests==0,"no candidate receipt before initialization")
        return
    need(set(trace)=={"done","digest","pending","prefix","last_candidate"},"exact compact search receipt schema")
    done=trace["done"]
    digest=trace["digest"]
    pend=trace["pending"]
    last=trace["last_candidate"]
    prefix=trace["prefix"]
    need(type(done) is int and tests==done+int(pend is not None)
         and isinstance(digest,str) and len(digest)==64 and all(d in "0123456789abcdef" for d in digest),
         "completed and pending candidate counters agree with retained digest metadata")
    if not done:
        need(digest==sha256(b"").hexdigest() and last is None,"empty candidate digest/control")
    else:
        need(isinstance(last,list) and len(last)==3 and all(type(x) is int for x in last)
             and 1<=last[0]<n and 1<=last[1]<n and 0<=last[2]<=3,"last raw candidate receipt range")
    if pend is not None:
        need(status=="INCOMPLETE" and len(pend)==2 and all(type(x) is int and 1<=x<n for x in pend),
             "pending attempt remains expressly incomplete")
    names=plan["names"]
    order=plan["order"]
    need(len(prefix)<=n-1 and [u for u,_ in prefix]==order[1:1+len(prefix)]
         and all(type(x) is int and 1<=x<n for _,x in prefix)
         and len({x for _,x in prefix})==len(prefix),"literal active search prefix without replay")
    if status=="POSITIVE":
        need(pend is None and len(prefix)==n-1 and all(witness["labels"][names[u]]==v for u,v in prefix),
             "retained positive map equals its actual final prefix")
    if status=="EXHAUSTED":
        need(pend is None and not prefix,"recorded root completion has no pending or retained partial state")

def check_case(case,record,directory,finish):
    files={}
    expected={"EVENTS.jsonl","PULSE.json","OUTCOME.json","SEAL.json"}
    need({p.name for p in directory.iterdir()}==expected,"exact sealed scientific file inventory")
    for name in expected:
        p=directory/name
        need(p.resolve().is_relative_to(directory.resolve()),"safe contained scientific raw path")
        files[name]=checked_bytes(p,64*MIB if name=="EVENTS.jsonl" else 65536)
    seal=json.loads(files["SEAL.json"])
    out=json.loads(files["OUTCOME.json"])
    need(set(finish)=={"event","case","seal","poll","controller_io"} and finish["event"]=="sealed"
         and finish["case"]==case and finish["seal"]==sha256(files["SEAL.json"]).hexdigest()
         and case==seal["case"]==out["case"] and record["digest"]==out["graph_digest"],"actual closed case seal and original digest")
    sizes={name:{"bytes":len(raw),"sha256":sha256(raw).hexdigest()} for name,raw in files.items() if name!="SEAL.json"}
    need(sizes==seal["files"],"actual compact raw case hashes and lengths")
    need(files["EVENTS.jsonl"].endswith(b"\n"),"event framing before parsing")
    graph=record["graph"]
    roots=list(record["roots"])
    lanes={}
    positives={}
    witnessed=[]
    book=Counter()
    phase=0
    current=None
    lane_usage=Counter()
    root_usage=Counter()
    root_times=Counter()
    observed_lanes={}
    lane_ends=[]
    offset=0
    for line in files["EVENTS.jsonl"].splitlines(keepends=True):
        at=offset
        offset+=len(line)
        row=json.loads(line)
        event=row["event"]
        lane=row["lane"]
        need(phase<len(LANES) and lane==LANES[phase],"exact declared lane visitation order")
        listed=out["lanes"][lane]
        possible_source="I" if "I" in positives else next((l for l in ("S","B3") if l in positives),None)
        implied=possible_source is not None and ("I" in positives or lane=="O")
        if event=="implied":
            need(implied and current is None and not root_usage and not observed_lanes,
                 "no independent tests allowed under an implication")
            status=dict.fromkeys(roots,"UNVISITED")
            status[positives[possible_source]]="IMPLIED"
            a={"status":"IMPLIED","source":possible_source,"roots":status}
            need(a==listed and row=={"event":"implied","lane":lane,**a},"exact true fixed-word implication record")
            lanes[lane]=a
            phase+=1
        elif event=="root_start":
            need(not implied and current is None and len(observed_lanes)<len(roots)
                 and row["root"]==roots[len(observed_lanes)] and lane not in positives,"start at next actual declared root")
            current=row["root"]
            plan=record["roots"][current]
            need(row["cut_count"]==len(plan["cuts"])==ISSUED[case]["cuts"][current]
                 and row["order"]==plan["order"],"exact frozen topology-only root plan")
            lane_usage["roots"]+=1
        elif event=="root_finish":
            need(not implied and current is not None and current==row["root"],"charged terminal of one actual active root")
            state=row["status"]
            why=row["why"]
            witness=row["witness"]
            need(state in ("EXHAUSTED","POSITIVE","INCOMPLETE")
                 and (why is None if state!="INCOMPLETE" else isinstance(why,str) and why)
                 and (witness is not None)==(state=="POSITIVE"),"retained root completion and positive scope")
            usage(row["used"],ROOT_LIMIT,("tests","ops"))
            elapsed(row,ROOT_LIMIT)
            trace_check(row,record["roots"][current],witness)
            for k,n in row["used"].items():
                root_usage[k]+=n
            for k in ("cpu","wall"):
                root_times[k]+=row[k]
            observed_lanes[current]=state
            if witness is not None:
                positives[lane]=current
                proof=witness_bound(case,graph,current,lane,witness)
                proof["event_offset"]=at
                witnessed.append(proof)
            current=None
        elif event=="lane_finish":
            need(not implied and current is None and lane not in lanes,"one actual lane closure")
            used=usage(row["used"],LANE_LIMIT,("roots","tests","ops"))
            elapsed(row,LANE_LIMIT)
            need(used=={"roots":lane_usage["roots"],"tests":root_usage["tests"],"ops":root_usage["ops"]}
                 and all(root_times[k]<=row[k]+1e-7 for k in ("cpu","wall")),"root submeter charges and time reconcile to lane")
            checked=dict.fromkeys(roots,"UNVISITED")
            checked.update(observed_lanes)
            state="POSITIVE" if lane in positives else "EXHAUSTED" if set(checked.values())=={"EXHAUSTED"} else "INCOMPLETE"
            need(listed=={"status":state,"roots":checked,"reason":listed["reason"]}
                 and state==row["status"] and (state=="INCOMPLETE" or listed["reason"] is None),
                 "literal visited/exhausted/incomplete/unvisited scope and first positive stop")
            lanes[lane]=listed
            lane_ends.append({"lane":lane,"status":state,"charged":used,"cpu":row["cpu"],"wall":row["wall"]})
            book.update(used)
            phase+=1
            lane_usage.clear()
            root_usage.clear()
            root_times.clear()
            observed_lanes={}
        else:
            raise ValueError(("unrecognized retained event kind",event))
    need(phase==len(LANES) and current is None and lanes==out["lanes"]
         and dict(book)==usage(out["counters"],JOB_LIMIT,("roots","tests","ops")),
         "serial case terminal summaries and job aggregate counters")
    pulse=json.loads(files["PULSE.json"])
    need(pulse["job"]==out["counters"] and all(pulse[k] is None for k in ("lane","root","lane_used","root_used","report"))
         and type(pulse["wall_deadline"]) in (int,float),"final controller pulse preserves closed attribution")
    native=seal["native"]
    booked=seal["booked"]
    metrics={**native,"read":native["read"]+sum(x["bytes"] for x in sizes.values())+MIB,
             "write":native["write"]+MIB,"cpu":native["cpu"]+1,"wall":native["wall"]+1}
    byte_count=sum(map(len,files.values()))
    need(native["memory_limit"]==GIB and native["active_process_limit"]==1 and 0<native["peak_commit"]<=GIB
         and byte_count<=JOB_LIMIT["raw"] and booked==metrics
         and all(type(v) in (int,float) and 0<=v<=JOB_LIMIT[k] for k,v in booked.items() if k in ("read","write","cpu","wall"))
         and all(sum(row[k] for row in lane_ends)<=native[k]+1e-7 for k in ("cpu","wall")),
         "terminal physical/native scopes and exact conservative booking")
    poll=finish["poll"]
    io=finish["controller_io"]
    need(set(poll)=={"booked_bytes"} and type(poll["booked_bytes"]) is int
         and 0<=poll["booked_bytes"]<=40*MIB and poll["booked_bytes"]%2048==0,
         "bounded conservative watchdog read-only pulse booking")
    need(set(io)=={"read","write"} and all(type(n) is int and 0<=n<=64*MIB for n in io.values())
         and all(booked[k]+io[k]<=JOB_LIMIT[k] for k in io),"observed aggregate worker/controller native I/O")
    aggregate={k:booked[k]+io.get(k,0) for k in ("read","write","cpu","wall")}
    return {"case":case,"lanes":lanes,"lane_account":lane_ends,"checked_positive_witnesses":witnessed,
            "metered":out["counters"],"native_observed":native,"native_worker_booked":booked,
            "native_booked":aggregate,"controller_io":io,"controller_pulse_booked":poll,
            "logical_bytes":byte_count,"case_files":sizes,"seal":finish["seal"]}

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "actual standalone isolated CPython reader")
    need(len(sys.argv)==2,"one fresh result file in own ignored directory")
    output=Path(sys.argv[1]).resolve()
    need(output.parent==(ROOT/"runs"/"d383-independent-audit").resolve() and not output.exists(),
         "only a fresh isolated ignored audit output is written")
    runner=Native()
    start=runner.sample()
    try:
        inputs={p:checked_bytes(D/p,4*MIB) for p in ("FROZEN_ROSTER.json","SOURCE_FREEZE.json","RELEASE.json")}
        roster,freeze,release=(json.loads(inputs[p]) for p in ("FROZEN_ROSTER.json","SOURCE_FREEZE.json","RELEASE.json"))
        roster_sha,freeze_sha,release_sha=(sha256(inputs[p]).hexdigest() for p in
                                         ("FROZEN_ROSTER.json","SOURCE_FREEZE.json","RELEASE.json"))
        need(roster_sha=="438fb7eaee5fa45a3d1d95aa82ec61b16e85bd1d4e4a54d46eda821af4ede912",
             "exact independent pre-admission topology freeze identity")
        need(freeze_sha=="f7db2ea32704ff46f70187368739494aae0f8a0a26f1f99874262a4eb9162d58"
             and release_sha=="4ab8498a9c68bc744e99a23ec049289faae93627aca770a8c5f6051d1d833c73",
             "actual independently qualified final source freeze")
        rec=topology_roster(roster)
        need(freeze["limits"]=={"root":ROOT_LIMIT,"lane":LANE_LIMIT,"job":JOB_LIMIT}
             and freeze["group"]==release["group"]=="d383-initial"
             and release["cases"]==list(ISSUED) and release["envelope"]=="I"
             and release["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED","actual exact issued release identity, group and technical scopes")
        binding={}
        logical=sum(map(len,inputs.values()))
        for p,h in release["files"].items():
            need(Path(p).name==p,"exact local review artifact name")
            b=inputs[p] if p in inputs else checked_bytes(D/p,4*MIB)
            if p not in inputs:
                logical+=len(b)
            binding[p]=sha256(b).hexdigest()
            need(binding[p]==h,"actual executed release gate file")
        frozen_sources={}
        for path,digest in freeze["environment"]["files"].items():
            where=(ROOT/path).resolve()
            need(where.is_relative_to(ROOT.resolve()),"recorded local source closure path")
            contents=inputs[where.name] if where.parent==D and where.name in inputs else checked_bytes(where,4*MIB)
            if not(where.parent==D and where.name in inputs):
                logical+=len(contents)
            frozen_sources[path]=sha256(contents).hexdigest()
            need(frozen_sources[path]==digest,"exact frozen implementation, original, control and checker sources")
        root=ROOT/"runs"/release["group"]
        journal=checked_bytes(root/"JOURNAL.jsonl",65536)
        logical+=len(journal)
        need(journal.endswith(b"\n"),"actual closed controller journal")
        events=[json.loads(line) for line in journal.splitlines()]
        need(0<len(events)<=2*len(ISSUED) and len(events)%2==0,"serial bounded initial original scope")
        cases={}
        scopes=[]
        aggregate=Counter()
        for case,(opening,finish) in zip(ISSUED,zip(events[::2],events[1::2],strict=True)):
            need(opening=={"event":"book","case":case,"freeze":freeze_sha,"release":release_sha}
                 and finish["case"]==case,"exact original serial controller binding")
            if finish["event"]=="sealed":
                report=check_case(case,roster[case],root/case,finish)
                primary=report["native_booked"]
                cases[case]=report
                logical+=report["logical_bytes"]
                scopes.append([case,"sealed"])
                aggregate.update({**report["metered"],**{k:primary[k] for k in ("read","write","cpu","wall")},
                                  "raw":report["logical_bytes"]})
            else:
                need(finish["event"]=="unsealed" and finish==events[-1] and finish["booked_upper_bound"]==JOB_LIMIT,
                     "actual unsealed booking conservatively charged")
                scopes.append([case,"unsealed"])
                aggregate.update(JOB_LIMIT)
        need(all(0<=n<=len(ISSUED)*JOB_LIMIT[k] for k,n in aggregate.items()),
             "actual per-packet initial envelope")
        own=Path(__file__).read_bytes()
        logical+=len(own)
        end=runner.sample()
        report={"status":"PASS_RETAINED_ONLY" if len(cases)==len(ISSUED) else "PASS_RETAINED_SEALED_SCOPE_PARTIAL",
                "scope":"Exact frozen topology and all sealed retained case receipts, every stored witness and literal cut/schedule, no numerical search, candidate digest replay, old archive or provisional promotion.",
                "roster_sha256":roster_sha,"source_freeze_sha256":freeze_sha,"release_sha256":release_sha,
                "controller_sha256":sha256(journal).hexdigest(),"audit_source_sha256":sha256(own).hexdigest(),
                "scope_files":binding,"frozen_source_files":frozen_sources,"initial_cases":scopes,"unvisited_originals":list(ISSUED)[len(scopes):],
                "roster":rec,"cases":cases,"booked_initial_envelope":dict(aggregate),
                "logical_read_bytes":logical,"native_start":start,"native_prewrite":end}
        result=packed(report)+b"\n"
        need(len(result)<16*MIB,"bounded new documentary result")
        with output.open("xb") as f:
            f.write(result)
        print(report["status"],len(result),sha256(result).hexdigest(),flush=True)
    except Exception:
        print("D383_AUDIT_FAILURE_NATIVE",start,runner.sample(),flush=True)
        raise

if __name__=="__main__":
    main()
