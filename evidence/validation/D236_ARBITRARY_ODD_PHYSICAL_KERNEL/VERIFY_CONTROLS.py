"""Reconstruct only the fixed D236 hand controls. No search or project module imports."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path


UNIT_S2 = [
    ("L1", 5, 7), ("L2", 7, 8), ("L3", 10, 10), ("L4", 2, 1),
    ("L5", 8, 6), ("L6", 3, 0), ("L8", 9, 4), ("H1", 0, 9),
    ("H2", 6, 2), ("H3", 4, 3), ("H4", 1, 5),
]
SMALL_ROLES = (
    ("L1",), ("H1", "L9"),
    ("L2", "L3", "L4", "H2", "H3", "H4", "L5", "L6", "L7", "L8", "L12", "H5", "H6", "H7", "H8"),
    ("L10",),
)
LARGE_ROLES = (
    ("L1",), ("H1", "L13"),
    ("L2", "H2", "L3", "H3", "L4", "H4", "L9", "H9", "L10", "H10", "L11", "H11", "L12", "H12", "L16",
     "L5", "H5", "L6", "H6", "L8", "H8", "H7", "L7"),
    ("L14",),
)
FOLD = {("s:0", "b:0:0"): ("s:1", "b:0:0"), ("s:3", "b:3:0"): ("s:2", "b:3:0")}
ARCHIVE = Path("evidence/runs/d229-homogeneous-pair-finite-kernel-001/records")


def load_d229(name, expected_hash, expected_key, source_size):
    blob = (ARCHIVE / name).read_bytes()
    assert sha256(blob).hexdigest() == expected_hash
    record = json.loads(blob)
    assert record["key"] == expected_key and record["independent_endpoint_audit"] == "PASS"
    return [(kind + str(k), x + source_size*(a == "U"), y + source_size*(b == "U"))
            for (kind,k),(a,x),(b,y) in record["rows"]]


def center(host, m):
    kind, k = host[0], int(host[1:])
    return k if kind == "L" else m-k


def allocation(rows, h, counts):
    F = sum(counts.values())
    assert sorted(i for _,i,_ in rows) == sorted(w for _,_,w in rows) == list(range(F))
    assert Counter(host for host,_,_ in rows) == counts
    assert all(abs(h+3+i-center(host, 2*h+2+F)) == h+w for host,i,w in rows)


def transport(source, n, beta):
    F = len(source)
    anchor = {("L3", F-1,F-1), ("L4",beta,beta-1)}
    assert anchor <= set(source)
    return [(host[0]+str(4+int(host[1:])),i+n,w+n-4) for host,i,w in source
            if (host,i,w) not in anchor]


def unreflect(rows, F, n):
    peak = F+2*n-4
    return [(host, peak-x if a == "U" else x, peak-y if b == "U" else y)
            for host,a,b,x,y in rows]


def check_residual(rows, n, demand):
    inputs_l = (set(range(n)) - {2}) | {n+2}
    weights_l = (set(range(n-4)) - {1}) | {n-3}
    inputs_u, weights_u = set(range(-2,n-2)), set(range(-2,n+2))
    here = lambda lane, lower, upper: lower if lane == "L" else upper
    for host,a,b,x,y in rows:
        here(a,inputs_l,inputs_u).remove(x)
        here(b,weights_l,weights_u).remove(y)
        s = 3-int(host[1:])
        assert (a == b) == host.startswith("L")
        sign = 1 if a == b == "L" or a == "U" and b == "L" else -1
        assert y-x == sign*s
    assert not any((inputs_l,weights_l,inputs_u,weights_u))
    assert Counter(host for host,*_ in rows) == Counter(demand)


def h14_packet():
    n0 = 21
    old = [
        ("L1","L","L",1,3), ("L2","L","L",3,4), ("H4","L","U",4,5),
        ("H1","U","L",5,7), ("L8","L","L",7,2), ("H2","L","U",23,22),
        ("L7","U","U",17,21),
    ]
    old += [("L3","U","U",x,x) for x in (-2,-1,1,2,3,4,7)]
    old += [("L3","L","L",5,5)]
    old += [("H3","L","U",x,x) for x in (17,19,20)]
    unexpanded = [(16, "L3"), (0,"H3"), (6,"H3"), (18,"H3")]
    for x,host in unexpanded:
        tracks = ("LL","UU") if host == "L3" else ("LU","UL")
        old.extend((host,a,b,x,x) for a,b in tracks)
    banks = [
        ("L1",8,9,2), ("H1",10,11,3), ("L2",12,12,4),
        ("H2",13,13,5), ("L4",14,14,6), ("H4",15,15,7),
    ]
    n = n0 + sum(p for _,_,_,p in banks)
    assert n == 48

    def embed(x):
        return x + sum(p for _,_,b,p in banks if x > b)

    rows = [(host,a,b,embed(x),embed(y)) for host,a,b,x,y in old]
    for host,a,b,p in banks:
        s = 3-int(host[1:])
        step = abs(s)
        assert b-a+1 == step
        for r in range(step):
            progression = list(range(embed(a)+r,embed(a)+step+p,step))
            if s < 0:
                progression.reverse()
            for x,y in zip(progression,progression[1:]):
                if host.startswith("L"):
                    rows.extend(((host,"L","L",x,y),(host,"U","U",y,x)))
                else:
                    rows.extend(((host,"L","U",y,x),(host,"U","L",x,y)))
            x,y = progression[0], progression[-1]
            if host.startswith("L"):
                rows.extend((("H3","L","U",y,y),("H3","U","L",x,x)))
            else:
                rows.extend((("L3","L","L",x,x),("L3","U","U",y,y)))
    check_residual(rows,48,{"L1":5,"L2":9,"L3":18,"L4":12,"H1":7,"H2":11,"H3":17,"H4":15,"L7":1,"L8":1})
    return rows


def original_edges(profile):
    edges = [(f"s:{i}",f"s:{i+1}") for i in range(3)]
    for s, values in enumerate(profile):
        for b, q in enumerate(values):
            name = f"b:{s}:{b}"
            edges.append((f"s:{s}",name))
            edges.extend((name,f"l:{s}:{b}:{t}") for t in range(q))
    return edges


def digest(edges, labels):
    wire = json.dumps({"edges":edges,"labels":labels},sort_keys=True,separators=(",",":"))
    return sha256(wire.encode()).hexdigest()


def named_check(labels, profile, h=None):
    digests = []
    rev = {}
    for name,value in labels.items():
        kind, section, *rest = name.split(":")
        rev[":".join((kind,str(3-int(section)),*rest))] = value
    for p,labeling in ((profile,labels),(profile[::-1],rev)):
        edges = original_edges(p)
        m = len(edges)
        assert set(labeling) == {x for edge in edges for x in edge}
        assert sorted(labeling.values()) == list(range(m+1))
        options = [edges]
        if h is not None:
            options.append([FOLD.get(edge,edge) for edge in edges])
            exchanged = [abs(labeling[a]-labeling[b]) for a,b in FOLD]
            folded = [abs(labeling[a]-labeling[b]) for a,b in FOLD.values()]
            assert exchanged == folded[::-1] and set(exchanged) == {1,m-h}
        for incidence in options:
            assert sorted(abs(labeling[a]-labeling[b]) for a,b in incidence) == list(range(1,m+1))
            digests.append(digest(incidence,labeling))
    return {"m":len(original_edges(profile)), "profile":profile, "labels":labels,
            "spectrum_digests_original_fold_reverse":digests}


def name(rows, profile, roles, h):
    F = len(rows)
    m = 2*h+2+F
    counts = {}
    labels = {f"s:{s}":value for s,value in enumerate((m-h+1,0,m,h+1))}
    for s,(hosts,quotas) in enumerate(zip(roles,profile,strict=True)):
        for b,(host,q) in enumerate(zip(hosts,quotas,strict=True)):
            counts[host] = q
            labels[f"b:{s}:{b}"] = center(host,m)
    allocation(rows,h,counts)
    by_host = defaultdict(list)
    for host,i,_ in rows:
        by_host[host].append(h+3+i)
    for s, hosts in enumerate(roles):
        for b, host in enumerate(hosts):
            for t, value in enumerate(sorted(by_host[host])):
                labels[f"l:{s}:{b}:{t}"] = value
    return named_check(labels,profile,h)


def strict_named():
    core = load_d229("key-0131.json","2aa9a95b564469dc75440669c7f5f8161b9f2962d196bf048e7b01271ecc55fd",
                     {"beta":2,"h":6,"singles":[1,1,3],"triples":4},0)
    assert len(core) == 29
    interior = transport(core,48,2) + unreflect(h14_packet(),29,48)
    interior += [("L3",124,124),("L4",2,1)]
    cap = load_d229("key-0015.json","b4f1475ab14252f30273801848f5515d5feaaeff1f959293391890c468efdeef",
                    {"beta":2,"left_flank":1,"left_high":1,"pairs":[3,3,3]},125)
    profile = [[1],[1,1],[3]*15 + [5,7,9,11,13,15,17,19],[1]]
    return name(transport(interior,10,2)+cap,profile,LARGE_ROLES,14)


def matching_original():
    profile = [[5],[1,1],[1]*15,[1]]
    labels = {f"s:{s}":value for s,value in enumerate((40,1,35,6))}
    labels.update({"b:0:0":0,"b:1:0":39,"b:1:1":37,"b:3:0":38,
                   "l:1:0:0":2,"l:1:1:0":4,"l:3:0:0":3})
    labels.update({f"l:0:0:{i}":41+i for i in range(5)})
    for b in range(15):
        labels[f"b:2:{b}"] = 33-2*b
        labels[f"l:2:{b}:0"] = 8+2*b
    return named_check(labels,profile)


def triple_cap():
    cap = [
        ("L1",0,2), ("L1",15,17), ("L1",16,18), ("L2",18,19),
        ("L7",17,13), ("L8",19,14), ("H1",3,16), ("H2",7,11),
        ("H3",2,15), ("H4",4,12), ("L4",1,0), ("L3",20,20),
    ]
    return name(transport(UNIT_S2,5,2)+cap,[[3],[1,1],[1]*15,[1]],SMALL_ROLES,10)


def equal_edge_high_cap():
    reflected = [
        ("L1","U","U",2,0), ("L2","U","U",-1,-2), ("L7","U","U",3,7), ("L8","U","U",0,5),
        ("H1","U","L",-2,0), ("H1","U","L",1,3), ("H1","L","U",4,2),
        ("H1","L","U",5,3), ("H1","L","U",8,6), ("H2","L","U",0,-1),
        ("H3","L","U",1,1), ("H4","L","U",3,4),
    ]
    check_residual(reflected,6,{"L1":1,"L2":1,"L3":0,"L4":0,"H1":5,"H2":1,"H3":1,"H4":1,"L7":1,"L8":1})
    cap = unreflect(reflected,11,6) + [("L3",22,22),("L4",2,1)]
    return name(transport(UNIT_S2,6,2)+cap,[[1],[5,1],[1]*15,[1]],SMALL_ROLES,10)


def one_extra_at_minimum():
    carried = transport(UNIT_S2,6,2)
    carried.remove(("H7",10,5))
    cap = [
        ("H7",0,15), ("L1",10,12), ("L1",1,3), ("L1",3,5), ("L1",19,21), ("L1",18,20),
        ("L7",4,0), ("H1",8,13), ("H2",2,18), ("H3",5,14), ("H4",17,1),
        ("L8",21,16), ("L3",22,22), ("L2",16,17), ("L4",20,19),
    ]
    return name(carried+cap,[[5],[1,1],[1]*15,[1]],SMALL_ROLES,10)


def triple_spacer_source():
    # D229 S2 P3. U coordinates here are the old unreflected tag offsets.
    tagged = [
        ("L1","L","L",0,2), ("L2","L","L",3,4), ("L3","L","L",5,5), ("L4","L","L",7,6),
        ("L1","U","U",18,20), ("L1","U","U",16,18), ("L2","U","U",20,21), ("L2","U","U",21,22),
        ("L3","U","U",12,12), ("L4","U","U",15,14), ("L7","U","U",11,7), ("L8","U","U",22,17),
        ("H1","L","U",14,8), ("H1","L","U",11,11), ("H2","L","U",6,15), ("H2","L","U",8,13),
        ("H3","L","U",1,19), ("H3","L","U",4,16), ("H4","L","U",9,10), ("H4","L","U",10,9),
        ("H1","U","L",13,9), ("H2","U","L",14,7), ("H3","U","L",17,3), ("H4","U","L",19,0),
    ]
    actual = [(host,x+11*(a=="U"),y+11*(b=="U")) for host,a,b,x,y in tagged]
    return transport(UNIT_S2,12,2)+actual+[("L3",34,34),("L4",2,1)]


def one_extra_after_triple_spacer():
    source = triple_spacer_source()
    demanded = Counter({host[0]+str(4+int(host[1:])):1 for host,_,_ in UNIT_S2})
    demanded.update({f"{kind}{k}":3 for kind in "LH" for k in range(1,5)})
    allocation(source,10,demanded)
    carried = transport(source,6,2)
    carried.remove(("H7",34,5))
    tagged = [
        ("L7","L","L",4,0), ("L1","L","L",1,3), ("L1","L","L",3,5),
        ("H1","L","U",8,6), ("H7","L","U",0,4), ("H2","L","U",2,1), ("H3","L","U",5,5),
        ("H4","U","L",2,1),
        ("L1","U","U",9,7), ("L1","U","U",-1,-3), ("L1","U","U",0,-2),
        ("L2","U","U",1,0), ("L3","U","U",3,3), ("L4","U","U",-2,-1), ("L8","U","U",-3,2),
    ]
    roles = (
        ("L1",), ("H1","L13"),
        ("L5","H5","L6","H6","L7","H7","L8","H8",
         "L2","H2","L3","H3","L4","H4","L9","H9","L10","H10","L11","H11","L12","H12","L16"),
        ("L14",),
    )
    profile = [[5],[1,1],[3]*8+[1]*15,[1]]
    return name(carried+unreflect(tagged,35,6),profile,roles,14)


if __name__ == "__main__":
    records = {"h14_eight_nonbinary":strict_named(), "h10_flank_five_ordinary":matching_original(),
               "h10_flank_three_cap":triple_cap(), "h10_interior_five_cap":equal_edge_high_cap(),
               "h10_flank_five_one_extra":one_extra_at_minimum(),
               "h14_flank_five_after_p3":one_extra_after_triple_spacer()}
    print(json.dumps(records, indent=2, sort_keys=True))
