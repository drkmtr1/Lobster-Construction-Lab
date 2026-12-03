"""Independent literal source and original certificate examination."""
from collections import Counter

from lcl.verify import verify_certificate


def need(ok,label):
    if not ok:
        raise ValueError(label)


def check_source(record,charge):
    row = record["row"]
    op = record["operand"]
    n = len(record["g"])
    N = len(row["original"]["vertices"])
    eps = N%2
    nodes,edges = row["original"]["vertices"],row["original"]["edges"]
    phase,psi = op["phase"],op["psi"]
    charge(145*N*N)
    need(n==N//2+eps and set(nodes)==set(phase)==set(psi) and
         all(type(p) is int and p in (0,1) for p in phase.values()),"actual source phases and named map")
    need(verify_certificate(op["quotient"],record["g"],op["digest"])["valid"],
         "independently graceful exact quotient identity")
    actual_edges = Counter(frozenset((psi[u],psi[v])) for u,v in edges if phase[u]==phase[v])
    need(actual_edges==Counter(map(frozenset,op["quotient"]["edges"])) and
         set(psi.values())==set(op["quotient"]["vertices"]),"literal source edge projection")
    wanted = set(op["quotient"]["vertices"])
    for lane in (0,1):
        if lane and eps:
            wanted = wanted-{psi[op["singleton"]]}
        images = [psi[u] for u in nodes if phase[u]==lane]
        need(len(images)==len(wanted) and set(images)==wanted,"actual lane projection bijection")
    base = {u:record["g"][psi[u]] for u in nodes}
    claims = [[u,v,phase[u],abs(base[u]-base[v])] for u,v in edges if phase[u]==phase[v]]
    need(base==record["base"] and claims==record["classes"] and
         sorted(e[3] for e in claims)==list(range(1,n)) and len(edges)-len(claims)==N//2,
         "literal base edge ownership and cross count")
    for u,v in op["pairs"]:
        need(frozenset((u,v)) in set(map(frozenset,edges)) and psi[u]==psi[v] and phase[u]!=phase[v],
             "actual genuine matching edge")
    return dict(quotient_digest=op["digest"],owned_halfweights=claims,
                singleton_index=None if not eps else record["g"][psi[op["singleton"]]])


def classify(record,indices,budget):
    n = len(record["g"])
    base = record["base"]
    budget.charge(110*len(base)**2)
    changed = []
    pairs = []
    for u,v,lane,d in record["classes"]:
        new = abs(indices[u]-indices[v])
        pairs.append(dict(edge=[u,v],phase=lane,base=d,actual=new))
        if new not in (d,n-d):
            changed.append(dict(edge=[u,v],base_class=[d,n-d],actual=new))
    if changed:
        return dict(classification="DIFFERENT_CLASSES",even=pairs,class_changes=changed,
                    exchanges=[],components=[])
    need(sorted(item["actual"] for item in pairs)==list(range(1,n)),"actual complementary exchanges and even inventory")
    components = []
    any_circular_failure = False
    all_literal = True
    unseen = set(base)
    while unseen:
        v = min(unseen)
        reached = {v}
        while True:
            following = reached | {i for i,j,_,_ in record["classes"] if j in reached} | {
                j for i,j,_,_ in record["classes"] if i in reached}
            if following==reached:
                break
            reached = following
        unseen -= reached
        signs = []
        for a,b,_,d in record["classes"]:
            if a not in reached or 2*d==n:
                continue
            before = (base[b]-base[a])%n
            after = (indices[b]-indices[a])%n
            need(after in (before,(-before)%n),"literal relative signed edge class")
            signs.append([a,b,1 if after==before else -1])
        points = sorted(reached)
        first = points[0]
        a = [base[u]-base[first] for u in points]
        x = [indices[u]-indices[first] for u in points]
        literal = x==a or x==[-u for u in a]
        circular = any(all((v-orient*u)%n==0 for u,v in zip(a,x,strict=True)) for orient in (1,-1))
        need(circular==(len({s for _,_,s in signs})<=1),"independent dihedral map equals uniform sign criterion")
        all_literal &= literal
        any_circular_failure |= not circular
        components.append(dict(names=points,nonself_signs=signs,literal=literal,circular=circular))
    return dict(classification="H" if any_circular_failure else "I" if all_literal else "R",
                even=pairs,class_changes=[],exchanges=sorted(t["base"] for t in pairs if t["base"]!=t["actual"]),
                components=components)


def certify(record,candidate,predicate,budget):
    row = record["row"]
    nodes,edges = row["original"]["vertices"],row["original"]["edges"]
    phase = record["operand"]["phase"]
    N = len(nodes)
    K = N//2
    c = 2*K-1
    x = candidate["indices"]
    budget.charge(85*N*N)
    need(set(x)==set(nodes) and all(type(v) is int for v in x.values()),"actual named integer indices")
    for lane in (0,1):
        need(sorted(x[u] for u in nodes if phase[u]==lane)==list(range(N-K if lane==0 else K)),
             "actual lane inventory, bounds and collisions")
    truth = classify(record,x,budget)
    if predicate=="H":
        need(truth["classification"]=="H","strict mixed-sign geometry only")
        literal_edges = {frozenset(edge) for edge in edges}
        roster = []
        for component in candidate["geometry"]:
            pts = component["indices"]
            root = component["root"]
            need(root in pts and component["anchor"]==x[root] and all(x[v]==t for v,t in pts.items()),
                 "actual component anchor and indices")
            expected = next((a for a in truth["components"] if set(a["names"])==set(pts)),None)
            need(expected is not None and bool(component["strict"])==(not expected["circular"]),
                 "independent component strict flag")
            todo = [root]
            available = set(pts)-{root}
            bits = []
            for u in todo:
                kids = sorted(v for v in available if frozenset((u,v)) in literal_edges)
                for v in kids:
                    available.remove(v)
                    todo.append(v)
                    before = (record["base"][v]-record["base"][u])%len(record["g"])
                    bits.append(1 if (x[v]-x[u])%len(record["g"])==before else -1)
            need(not available and bits==component["signs"],"independent signed edge receipt")
            roster.extend(pts)
        need(len(roster)==N and set(roster)==set(nodes),"complete disjoint component receipt")
    names = {u:(c-2*x[u] if phase[u] else 2*x[u]) for u in nodes}
    cross = [[u,v,x[u]+x[v],(c-abs(c-2*(x[u]+x[v])))//2] for u,v in edges if phase[u]!=phase[v]]
    need(sorted(edge[3] for edge in cross)==list(range(K)),"literal odd folded ranks")
    rev = {row["reverse_map"][u]:N-1-v for u,v in names.items()}
    spectra = []
    for side,labels in (("original",names),("reverse",rev)):
        graph = row[side]
        budget.charge(55*N*N)
        if not verify_certificate(graph,labels,row[side+"_digest"])["valid"]:
            raise ValueError("unchanged original/reversal checker")
        budget.meter.named += 1
        spectra.append([abs(labels[u]-labels[v]) for u,v in graph["edges"]])
    return truth | dict(labels=names,reversal=rev,odd=cross,differences=spectra)
