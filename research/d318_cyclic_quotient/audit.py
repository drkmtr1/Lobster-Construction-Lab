"""Direct graph, source and literal placement audit, independent of generation."""
from collections import Counter

from lcl.verify import verify_certificate, verify_graph
from research.d314_mirror import audit as matching_audit


def need(ok,message):
    if not ok:
        raise ValueError(message)


def verify_sources(row,mask,maps,budget):
    original = row["original"]
    normalized = row | {"original":original | {"vertices":sorted(original["vertices"])}}
    best = None
    for state in matching_audit.direct_matchings(normalized,budget):
        edges = {frozenset(p) for p in state["pairs"]}
        bits = tuple(int(frozenset(e) in edges) for e in row["core_edges"])
        if best is None or bits<best[0]:
            best = bits,state
    need(best is not None and tuple(mask)==best[0],"independent first balanced matching identity")
    state = best[1]
    names = sorted(state["pool"])
    expected_vectors = []
    for sequence in (names[::-1],names):
        need_left = list(state["need"])
        result = {}
        for host in sequence:
            budget.charge(13)
            lane = state["phase"][host]
            result[host] = min(need_left[lane],len(state["pool"][host]))
            need_left[lane] -= result[host]
        need(need_left==[0,0],"independent phase capacities")
        if result not in expected_vectors:
            expected_vectors.append(result)
    need([op["counts"] for op in maps]==expected_vectors,"independent physical same-count extrema")
    for op in maps:
        verify_map(row,state,op,budget)


def verify_map(row,state,op,budget):
    original = row["original"]
    nodes = original["vertices"]
    budget.charge(115*len(nodes)**2)
    pairs = {tuple(p) for p in state["pairs"]}
    need(pairs=={tuple(p) for p in op["pairs"]},"independent genuine pair roles")
    demands = op["counts"]
    need(set(demands)==set(state["pool"]) and
         all(type(t) is int and 0<=t<=len(state["pool"][u]) for u,t in demands.items()),
         "genuine same-phase host quotas")
    winners,losers = [[],[]],[[],[]]
    actual_phase = state["phase"].copy()
    for u,leaves in state["pool"].items():
        p = actual_phase[u]
        winners[p].extend(leaves[:demands[u]])
        losers[p].extend(leaves[demands[u]:])
    need(list(map(len,winners))==list(state["need"]),"independent same-phase pool balance")
    for pool in (*winners,*losers):
        pool.sort()
    z = winners[0].pop(0) if state["eps"] else None
    pairs_pendant = [list(p) for lane in (0,1) for p in zip(winners[lane],losers[lane],strict=True)]
    need(z==op["singleton"] and pairs_pendant==op["paired_leaves"],"independent singleton and mate identities")
    for _,v in pairs_pendant:
        actual_phase[v] ^= 1
    need(actual_phase==op["phase"] and set(op["psi"])==set(nodes),"exact literal physical phases and map")
    psi = op["psi"]
    fibers = [{u,v} for u,v in pairs]+[{u,v} for u,v in pairs_pendant]
    if z is not None:
        fibers.append({z})
    got = {}
    for v in nodes:
        got.setdefault(psi[v],set()).add(v)
    need({frozenset(x) for x in fibers}=={frozenset(x) for x in got.values()} and
         all(psi[u]==u for u,_ in pairs_pendant) and (not z or psi[z]==z),
         "literal named quotient fibers")
    for lane in (0,1):
        images = [psi[v] for v in nodes if actual_phase[v]==lane]
        expected = set(got)-({z} if lane else set())
        need(set(images)==expected and len(images)==len(expected),"lane projection bijection")
    q = op["quotient"]
    actual = Counter(frozenset((psi[u],psi[v])) for u,v in original["edges"] if actual_phase[u]==actual_phase[v])
    need(set(q["vertices"])==set(got) and Counter(map(frozenset,q["edges"]))==actual,
         "actual quotient edge projection")
    checked = verify_graph(q)
    need(checked["valid"] and checked["graph_digest"]==op["digest"],"literal quotient identity")
    # A tree is a lobster iff deleting its original leaves yields a caterpillar.
    adj = {v:set() for v in q["vertices"]}
    for u,v in q["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    core = {u for u,x in adj.items() if len(x)>1}
    band = {u for u in core if len(set(adj[u])&core)>1}
    need(all(len(set(adj[u])&band)<=2 for u in band),"smaller quotient is a lobster")


def certify_source(op,g,budget):
    q = op["quotient"]
    n = len(q["vertices"])
    budget.charge(95*n*n)
    need(verify_certificate(q,g,op["digest"])["valid"],"independent graceful quotient")
    budget.meter.named += 1
    return dict(digest=op["digest"],weights=[abs(g[u]-g[v]) for u,v in q["edges"]],
                singleton_index=None if op["singleton"] is None else g[op["singleton"]])


def certify_geometry(row,op,g,placement,menu,budget,full=None):
    vertices = row["original"]["vertices"]
    num = len(vertices)
    n = len(g)
    eps = num%2
    phase = op["phase"]
    x = placement["indices"]
    a = {v:g[op["psi"][v]] for v in vertices}
    edges = row["original"]["edges"]
    c = 2*(n-eps)-1
    budget.charge(155*num*num)
    need(set(x)==set(vertices) and all(type(t) is int for t in x.values()),"named physical coordinates")
    for lane in (0,1):
        actual = sorted(x[u] for u in vertices if phase[u]==lane)
        need(actual==list(range(n-eps*lane)),"whole literal lane occupancy")
    all_names = []
    internal = [(u,v) for u,v in edges if phase[u]==phase[v]]
    literal_maps = []
    for record in placement["maps"]:
        slots = record["slots"]
        all_names.extend(slots)
        group = set(slots)
        root = next(iter(group))
        reached = {root}
        while True:
            following = reached|{u for u,v in internal if v in reached}|{v for u,v in internal if u in reached}
            if following==reached:
                break
            reached = following
        need(group==reached,"literal monochromatic component")
        need(type(record["sign"]) is int and record["sign"] in (1,-1)
             and type(record["shift"]) is int and 0<=record["shift"]<n
             and type(record["literal"]) is bool and
             all(x[v]==slots[v]==(record["sign"]*a[v]+record["shift"])%n for v in slots),
             "literal named modular action")
        original_order = sorted(slots,key=a.__getitem__)
        old = [a[v]-a[original_order[0]] for v in original_order]
        new = [x[v]-x[original_order[0]] for v in original_order]
        literal = new==old or new==[-b for b in old]
        need(literal==record["literal"],"direct literal isometry membership")
        literal_maps.append(literal)
    need(len(all_names)==num and set(all_names)==set(vertices),"exact named component roster")
    need(all(literal_maps)==(menu=="I"),"I/R strict geometry boundary")
    even = [(u,v,abs(a[u]-a[v]),abs(x[u]-x[v])) for u,v in internal]
    need(sorted(t[2] for t in even)==sorted(t[3] for t in even)==list(range(1,n)),
         "independent base/transformed even half spectra")
    need(all(new in (old,n-old) for _,_,old,new in even) and
         sorted(old for _,_,old,new in even if old!=new)==placement["exchanges"],
         "paired complementary ownership")
    if full is None:
        return dict(even=even)
    labels = {u:(v*2 if not phase[u] else c-2*v) for u,v in x.items()}
    need(labels==full["labels"],"literal actual physical labels")
    ranks = [(u,v,x[u]+x[v],(c-abs(c-2*(x[u]+x[v])))//2) for u,v in edges if phase[u]!=phase[v]]
    need(ranks==full["cross"] and sorted(t[3] for t in ranks)==list(range(n-eps)),
         "independent actual folded ranks")
    rev = {row["reverse_map"][v]:num-1-a for v,a in labels.items()}
    need(rev==full["reversal"],"literal actual reversal")
    spectra = []
    for side,values in (("original",labels),("reverse",rev)):
        budget.charge(60*num*num)
        g_side = row[side]
        need(verify_certificate(g_side,values,row[side+"_digest"])["valid"],"unchanged actual target checker")
        budget.meter.named += 1
        spectra.append([abs(values[u]-values[v]) for u,v in g_side["edges"]])
    return dict(even=even,ranks=ranks,differences=spectra)
