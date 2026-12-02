"""Independent direct gap/pair and host-subset oracle."""
from collections import Counter
from itertools import combinations
from lcl.verify import verify_certificate


def partition(R, D, core, quota, favor, budget):
    """Enumerate host subsets on an exact palette, independent of label-first search."""
    menus = []
    for v,n in quota.items():
        if not n:
            continue
        choices = []
        for xs in combinations(R,n):
            budget.where["host_subset"] = (v,xs)
            budget.tick(8*n+2)
            ds = frozenset(abs(x-core[v]) for x in xs)
            if len(ds)==n and ds<=D:
                gain = sum((x,v) in favor for x in xs)
                choices.append((frozenset(xs),ds,gain))
        if not choices:
            return None
        menus.append((v,choices))
    menus.sort(key=lambda m:(len(m[1]),m[0]))
    best = -1

    def visit(i, labels, weights, score):
        nonlocal best
        budget.where["depth"] = i
        budget.where["picked_labels"] = sorted(labels)
        budget.where["picked_differences"] = sorted(weights)
        budget.tick(4,"expanded")
        if i == len(menus):
            budget.tick(5,"allocations")
            if labels == set(R) and weights == D:
                best = max(best,score)
            return
        for x,d,gain in menus[i][1]:
            budget.where["next_host_subset"] = (menus[i][0],sorted(x),sorted(d))
            budget.tick(5+len(x)+len(d))
            if labels.isdisjoint(x) and weights.isdisjoint(d):
                budget.tick(5,"generated")
                visit(i+1,labels | x,weights | d,score+gain)
    budget.tick(1,"generated")
    visit(0,set(),set(),0)
    return None if best<0 else best


def require(got, msg):
    if not got:
        raise ValueError(msg)


def audit_witness(row, stream, item, witness, budget):
    f = item["f"]
    m = len(f)
    u,v = stream["hosts"]
    old = row["original"]["edges"]
    label, rev = witness["labels"],witness["reverse"]
    budget.tick(200+100*len(label))
    budget.meter.named += 2
    require(verify_certificate(row["original"],label,row["original_digest"])["valid"] and
            verify_certificate(row["reverse"],rev,row["reverse_digest"])["valid"],"audit actual witnesses")
    require(rev=={row["reverse_map"][v]:m-x for v,x in label.items()},"actual reversal transport")
    p = witness["gap"]
    host = {v:label[v] for v in row["core"]}
    require(host==witness["core"] and [label[u],label[v]]==list(witness["pair"]) and
            all(host[h]==f[h]+(f[h]>=p) for h in host if h not in (u,v)),"audit prescribed geometry")
    g = [abs(label[x]-label[y]) for x,y in row["core_edges"]]
    rows = {(label[leaf],abs(label[leaf]-host[v]),v) for v,pool in row["pools"].items() for leaf in pool}
    require(sorted(g)==witness["fixed"] and set(map(tuple,witness["rows"]))==rows and
            sorted(x for x,_,_ in rows)==list(witness["R"]) and
            sorted(d for _,d,_ in rows)==witness["D"],"audit literal residual palette")
    source = [(host,l) for host,pool in row["pools"].items() if host not in (u,v) for l in pool]
    retention = sum(label[l]==f[l]+(f[l]>=p) for _,l in source)
    old_valid = set()
    for h,l in source:
        budget.tick(9)
        x = f[l]+(f[l]>=p)
        d = abs(x-host[h])
        if x in witness["R"] and d in witness["D"]:
            old_valid.add((x,d,h))
    require(witness["retained"]==retention and witness["blocked"]==len(source)-len(old_valid) and
            witness["outside_changed"]==len(source)-retention and
            witness["additional"]==len(old_valid)-retention,"audit literal retention score")
    if p not in (0,m):
        return len(old)*2
    require(set(map(tuple,witness["M0"]))==old_valid,"audit old endpoint matching")
    signs = {(1,*r) for r in rows-old_valid} | {(-1,*r) for r in old_valid-rows}
    seen = set()
    used_vertices = set()
    path_count = 0
    displacement = Counter()
    for part in witness["components"]:
        edges = [tuple(x) for x in part["edges"]]
        require(len(edges)==len(set(edges)) and set(edges)<=signs-seen,"audit unique signed edges")
        seen.update(edges)
        incident = {}
        vector = Counter()
        links = {}
        for sign,x,d,h in edges:
            budget.tick(20)
            L,T = (0,x),(1,d)
            incident.setdefault(L,[]).append(sign)
            incident.setdefault(T,[]).append(sign)
            links.setdefault(L,set()).add(T)
            links.setdefault(T,set()).add(L)
            vector[h]+=sign
        require(used_vertices.isdisjoint(incident),"audit vertex-disjoint components")
        used_vertices.update(incident)
        queue = [next(iter(incident))]
        touched = set()
        while queue:
            v = queue.pop()
            if v not in touched:
                touched.add(v)
                queue.extend(links[v]-touched)
        require(touched==set(incident),"audit connected components")
        ends = sorted(k for k,s in incident.items() if len(s)==1)
        require(all(sorted(z) in ([1],[-1,1]) for z in incident.values()) and
                (not ends or [v[0] for v in ends]==[0,1]) and
                [tuple(v) for v in part["ends"]]==ends and
                part["kind"]==("path" if ends else "cycle") and
                part["displacement"]=={k:n for k,n in vector.items() if n},"audit alternating components")
        path_count += bool(ends)
        displacement.update(vector)
    expected = {h:len(pool)-sum(c==h for _,_,c in old_valid) for h,pool in row["pools"].items()}
    k = sum((u in e or v in e) and set(e)!={u,v} for e in row["core_edges"])
    require(witness["defect"]<=len(stream["merged_leaves"])+k+3 and
            seen==signs and path_count==len(rows)-len(old_valid)==witness["defect"] and
            witness["displacement"]==expected and all(displacement[k]==v for k,v in expected.items()),
            "audit path deficiency and total colors")
    return len(old)*2


def check(row,stream,item,result,budget,out):
    """Directly insert the vacancy in sorted names and replay the independent partition test."""
    m = len(item["f"])
    u,v = stream["hosts"]
    ordered = sorted(item["f"],key=item["f"].__getitem__)
    quotas = {h:len(p) for h,p in row["pools"].items()}
    outside = set(row["core"])-{u,v}
    outside_leaf = {leaf:h for h in outside for leaf in row["pools"][h]}
    degree_minus_one = {h:sum(h in edge for edge in row["original"]["edges"])-1 for h in row["core"]}
    indexed = {g["gap"]:g for g in result["gaps"]}
    out["gaps"] = []
    for p in [0,m,*range(1,m)]:
        budget.where = {"gap":p,"step":"audit gap"}
        budget.tick(10*m+20,"gaps")
        sequence = ordered[:p]+[None]+ordered[p:]
        coords = {v:i for i,v in enumerate(sequence) if v in outside}
        preferences = {(i,outside_leaf[x]) for i,x in enumerate(sequence) if x in outside_leaf}
        rest = sorted(set(range(m+1))-set(coords.values()))
        geometries = []
        for a in rest:
            for b in rest:
                if a==b:
                    continue
                budget.where = {"gap":p,"pair":(a,b),"step":"audit core"}
                budget.tick(8+5*len(row["core_edges"]),"pairs")
                host = coords | {u:a,v:b}
                weights = [abs(host[x]-host[y]) for x,y in row["core_edges"]]
                if len(set(weights))!=len(weights):
                    continue
                R = tuple(x for x in rest if x not in (a,b))
                D = set(range(1,m+1))-set(weights)
                budget.tick(12+7*len(preferences))
                blocked = sum(x not in R or abs(x-host[h]) not in D for x,h in preferences)
                if sum(host[h]*c for h,c in degree_minus_one.items())%2:
                    geometries.append([a,b,"parity",blocked,None])
                    continue
                budget.where["step"] = "audit partition"
                gain = partition(R,D,host,quotas,preferences,budget)
                geometries.append([a,b,"positive" if gain is not None else "infeasible",blocked,gain])
        budget.tick(3+8*len(geometries))
        done = indexed[p]
        require(done["done"] and geometries==done["geometry"],"independent placement/optimum disagreement")
        vals = [x[4] for x in geometries if x[4] is not None]
        require((done["best"]["retained"] if done["best"] else None)==max(vals,default=None),"exact best gap score")
        out["gaps"].append(dict(gap=p, distinct_core=len(geometries), positives=len(vals), best=max(vals,default=None)))
    endpoints = {(w["gap"],*w["pair"]):w for w in result["endpoint_witnesses"]}
    require(len(endpoints)==len(result["endpoint_witnesses"]) and
            set(endpoints)=={(g["gap"],*entry[:2]) for g in result["gaps"]
                             if g["gap"] in (0,m) for entry in g["geometry"] if entry[2]=="positive"},
            "one receipt per positive endpoint geometry")
    witnesses = [*endpoints.values(), *(g["best"] for g in result["gaps"] if g["best"] and g["gap"] not in (0,m))]
    for w in witnesses:
        budget.where = {"gap":w["gap"],"pair":w["pair"],"step":"audit literal witness"}
        budget.tick(4+6*len(indexed[w["gap"]]["geometry"]))
        geometry = next(entry for entry in indexed[w["gap"]]["geometry"] if entry[:2]==list(w["pair"]))
        require(geometry[4]==w["retained"] and geometry[3]==w["blocked"],"audit solution achieves optimum")
        # Literal witnesses were audited as they were retained, before score replay.
