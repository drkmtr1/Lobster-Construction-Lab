"""Read-only independent check of the D396 topology register and deletion ordering."""
from collections import Counter, deque
from hashlib import sha1, sha256
from itertools import combinations, zip_longest
import json
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[2]
SCRATCH=Path(__file__).resolve().parent
DOC=ROOT/"evidence/validation/D396_GUARDED_RECEIPT_CYCLES"
ROSTER_SHA="37844023b8d35787e68ec0ba21ded00119f42899bc1dfb90cba0379484e7e5fd"
ORDERS=(8,12,16,20,24,32)
FAMILIES=("stratified","branches","empty","direct")
SEED=202612061720395
sys.path.insert(0,str(ROOT/"evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR"))
from support366 import Native


def pack(o,lf=False):
    return (json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(",",":"))
            + ("\n" if lf else "")).encode("utf-8")


def identity(data):
    return {"bytes":len(data),"sha256":sha256(data).hexdigest(),
            "git_blob":sha1(f"blob {len(data)}\0".encode()+data).hexdigest()}


def digest(value):
    return sha256(pack(value)).hexdigest()


def load(path):
    assert 0<path.stat().st_size<=1<<20
    raw=path.read_bytes()
    assert len(raw)==path.stat().st_size
    return json.loads(raw),identity(raw)


def induced(graph,gone):
    return {"names":[v for v in graph["names"] if v not in gone],
            "edges":[e for e in graph["edges"] if not any(v in gone for v in e)],
            "spine":[u for u in graph["spine"] if u not in gone]}


def diameter_fallback(graph):
    near={u:[] for u in graph["names"]}
    for u,v in graph["edges"]:
        near[u].append(v)
        near[v].append(u)

    def last(start):
        chain=[start]
        previous={start:None}
        for u in chain:
            for v in near[u]:
                if v not in previous:
                    previous[v]=u
                    chain.append(v)
        return chain[-1],previous

    u,_=last(graph["names"][0])
    v,pred=last(u)
    path=[v]
    while pred[v] is not None:
        v=pred[v]
        path.append(v)
    return list(reversed(path))


def adjacency(graph):
    names=graph["names"]
    assert names and len(set(names))==len(names) and all(isinstance(v,str) and v for v in names)
    adj={v:set() for v in names}
    for e in graph["edges"]:
        assert len(e)==2
        u,v=e
        assert v not in adj[u] and u not in adj[v] and u!=v
        adj[u].add(v)
        adj[v].add(u)
    assert len(graph["edges"])==len(names)-1
    reached={names[0]}; queue=deque(reached)
    while queue:
        fresh=adj[queue.popleft()]-reached
        reached|=fresh
        queue.extend(fresh)
    assert reached==adj.keys()
    spine=graph["spine"]
    assert spine and len(set(spine))==len(spine) and set(spine)<=reached
    assert all(v in adj[u] for u,v in zip(spine,spine[1:]))
    at_most_one=set(spine)|{v for u in spine for v in adj[u]}
    assert at_most_one|{v for u in at_most_one for v in adj[u]}==reached
    return adj


def profile_graph(profile):
    spine=[f"s:{i}" for i in range(len(profile))]
    names=spine.copy(); edges=[list(e) for e in zip(spine,spine[1:])]
    for i,section in enumerate(profile):
        for j,q in enumerate(section):
            branch=f"b:{i}:{j}"
            names.append(branch); edges.append([spine[i],branch])
            for k in range(q):
                leaf=f"l:{i}:{j}:{k}"
                names.append(leaf); edges.append([branch,leaf])
    return {"names":names,"edges":edges,"spine":spine}


def seeded_profile(n,family):
    """Reproduce only the issued topology descriptors, without loading V5 or labels."""
    rng=random.Random(int(digest([SEED,n,family,0])[:16],16))
    k=1+rng.randrange(n)
    p=[[] for _ in range(k)]
    sites=list(range(k))
    if family=="empty" and k>1:
        sites.pop(rng.randrange(k))
    remain=n-k
    while remain:
        site=sites[rng.randrange(len(sites))]
        if family=="direct":
            q=0
        elif family=="branches" and remain>=2:
            q=1+rng.randrange(min(remain,7)-1)
        elif family=="branches":
            q=0
        else:
            q=rng.randrange(min(remain,5))
        p[site].append(q)
        remain-=q+1
    return p


def shape_id(adj):
    alive=set(adj)
    while len(alive)>2:
        outer={u for u in alive if len(adj[u]&alive)<=1}
        assert outer
        alive-=outer
    assert 1<=len(alive)<=2

    def rooted(u,prior):
        return ("",tuple(sorted(rooted(v,u) for v in adj[u] if v!=prior)))

    return digest(min(rooted(u,None) for u in alive))


def named_id(graph):
    return digest({"names":graph["names"],"spine":graph["spine"],
                   "edges":sorted(sorted(x) for x in graph["edges"])})


def inspect_topology(graph,n,family):
    adj=adjacency(graph)
    spine=graph["spine"]
    spine_set=set(spine)
    names=graph["names"]
    assert len(adj)==n
    profile=[]
    for u in spine:
        off=[v for v in names if v not in spine_set and v in adj[u]]
        profile.append([len(adj[v])-1 for v in off])
    assert profile==seeded_profile(n,family)
    literal=profile_graph(profile)
    assert all(graph[k]==literal[k] for k in literal)
    expected_meta={
        "profile":profile,"spine_word":profile,"order":n,
        "branch_counts":[sum(q>0 for q in sec) for sec in profile],
        "direct_leaves":[sec.count(0) for sec in profile],
        "empty_sections":[i for i,sec in enumerate(profile) if not sec],
        "endpoints":[spine[0],spine[-1]],"reverse":False,"family":family,
        "sampling":"baseline generator distribution" if family=="stratified" else "targeted stratum",
        "registry":{"member":False,"orientations":[],"coverage":"outside registry",
                    "open_remainder_membership":"undetermined"},
    }
    assert graph["meta"]==expected_meta
    return adj,profile


def deletion_info(graph,adj):
    names=graph["names"]
    leaves=[v for v in names if len(adj[v])==1]
    n=len(names)
    sizes=Counter()
    by_key={}
    for k in (1,2):
        for pair in combinations(names,k):
            gone=set(pair)
            sub=induced(graph,gone)
            if len(sub["edges"])!=n-k-1:
                continue
            if not sub["spine"]:
                sub["spine"]=diameter_fallback(sub)
            if k==1:
                (removed,)=pair
                assert removed in leaves
                kind="single"
            elif gone<=set(leaves):
                kind="two-leaf"
            else:
                (leaf,)=gone&set(leaves)
                (parent,)=gone-{leaf}
                assert len(adj[parent])==2 and adj[leaf]=={parent}
                kind="terminal-arm"
            topology=adjacency(sub)
            restored=[e for e in graph["edges"] if gone.intersection(e)]
            boundary=sorted((u,v) for x,y in restored for u,v in ((x,y),(y,x)) if u in topology and v in gone)
            assert len(boundary)==(2 if kind=="two-leaf" else 1)
            assert len(restored)==k
            sizes[kind]+=1
            by_key[frozenset(gone)]={"kind":kind,"actual_source_named_id":named_id(sub),
                                    "actual_source_shape_id":shape_id(topology),
                                    "restored_edges":restored,"boundary":boundary}

    singles=[(z,) for z in leaves]
    pairs=list(combinations(leaves,2))
    arms=[(next(iter(adj[z])),z) for z in leaves if len(adj[next(iter(adj[z]))])==2]
    all_ordered=[entry for triplet in zip_longest(singles,pairs,arms) for entry in triplet if entry]
    assert len(all_ordered)==len(by_key) and {frozenset(r) for r in all_ordered}==by_key.keys()
    assert sizes==Counter({"single":len(singles),"two-leaf":len(pairs),"terminal-arm":len(arms)})
    return sizes,[{"ordinal":i,"removed":seq,**by_key[frozenset(seq)]}
                  for i,seq in enumerate(all_ordered)]


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    out=SCRATCH/"ORIGINAL_REVIEW.json"
    assert not out.exists()
    native=Native()
    before=native.sample()
    frozen,stamp=load(DOC/"FROZEN_ROSTER.json")
    config,cfg_stamp=load(DOC/"CONFIG.json")
    assert stamp["sha256"]==ROSTER_SHA
    manifest=frozen["manifest"]
    assert manifest["allocation_contexts"]==config["allocation_contexts"]==8
    assert config["orders"]==list(ORDERS) and config["families"]==list(FAMILIES)
    assert type(config["seed"]) is int and config["seed"]==SEED
    assert all(manifest[key]==config[key] for key in config)
    assert len(frozen["jobs"])==len(manifest["roster"])==24
    keys=[(n,f) for n in ORDERS for f in FAMILIES]
    assert manifest["generation"]=={
        "attempted":{f"{f}/{n}/forward":1 for n,f in keys},
        "filled":{f"{f}/{n}/forward":1 for n,f in keys},
        "duplicates":{},"unfilled":0,"vacant_strata":[],
    }
    total=Counter(); registered=Counter(); names=set(); shapes=set(); cohorts=Counter()
    entries=[]
    for i,((n,family),job,row) in enumerate(zip(keys,frozen["jobs"],manifest["roster"],strict=True)):
        payload=job["payload"]; original=payload["original"]; graph=original["graph"]
        adj,profile=inspect_topology(graph,n,family)
        oid,sid=named_id(graph),shape_id(adj)
        assert original["id"]==oid and original["shape_id"]==sid
        assert oid not in names
        names.add(oid); shapes.add(sid)
        cohort="holdout" if int(sid[-8:],16)%100<config["holdout_percent"] else "development"
        cohorts[cohort]+=1
        assert row=={"id":oid,"shape_id":sid,"order":n,"ordinal":i,"cohort":cohort,
                     "stratum":f"{family}/{n}/forward"}
        assert payload=={"original":original,"ordinal":i,"cohort":cohort,"arm":"single",
                         "stratum":row["stratum"],"core_placements":[]}
        assert job["id"]==f"{i:05d}-single" and job["limit"]==sum(config["budget"].values())
        sizes,order=deletion_info(graph,adj)
        first=order[:manifest["allocation_contexts"]]
        assert first
        given=Counter(d["kind"] for d in first)
        total.update(sizes); registered.update(given)
        entries.append({"job":job["id"],"original":row,"profile":profile,
                        "exact_frozen_graph_sha256":digest(graph),
                        "connected_deletion_counts":sizes,"deletion_order":order,
                        "available_first_eight":first,
                        "registered_counts":given})
    assert manifest["max_units"]==sum(x["limit"] for x in frozen["jobs"])
    raw=Path(__file__).read_bytes()
    result={"status":"PASS","scope":"Topological independent original verification and exact V5 deletion menu registration only. "
            "No label candidates, source search, science, legacy, production access or existing archive reads.",
            "frozen_roster":stamp,"frozen_config":cfg_stamp,"review_source":identity(raw),
            "original_count":len(names),"distinct_shape_count":len(shapes),"cohorts":cohorts,
            "all_connected_deletions":total,"registered_first_eight_deletions":registered,
            "originals":entries,"native_before":before,"native_before_receipt":native.sample()}
    data=pack(result,lf=True)
    assert len(data)<=1<<20
    with out.open("xb") as stream:
        assert stream.write(data)==len(data)
    print(json.dumps({**{k:v for k,v in result.items() if k!="originals"},
                      "receipt":identity(data),"native_after":native.sample(),
                      "menus":{r["job"]:[sum(r["connected_deletion_counts"].values()),len(r["available_first_eight"])]
                               for r in entries}},sort_keys=True))


if __name__=="__main__":
    main()
