"""D419's issued named topology, exact source-only construction and role counters."""
from collections import Counter
import hashlib
import json
from math import comb
from pathlib import Path

from lcl.model import graph_digest
from lcl.verify import verify_certificate, verify_graph


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "evidence/validation/D419_GROWTH_CIRCULATION"
ACCEPTANCE = "c4e1e070e823d2b966f3982e74333a800af04024"
SCIENCE = "D419 issued exact original roster"
FIXTURE = "D419 disposable named controls"
ALLOCATION = ROOT / "runs/d419-circulation-4e63"
PER_ROLE = dict(dfs=2_000_000, local_tests=4_000_000, pair_attempts=4_800_000,
                global_nodes=4_800_000, checks=10_000, operations=2_000_000_000_000)
AGGREGATE = dict(dfs=138_000_000, local_tests=200_000_000, pair_attempts=340_000_000,
                 global_nodes=340_000_000, checks=500_000, operations=40_000_000_000_000)
CHARGE = dict(dfs=1024, local_tests=4096, pair_attempts=16384, global_nodes=4096, checks=262144)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def wire(record):
    return (json.dumps(record, sort_keys=True, ensure_ascii=True, separators=(",", ":")) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def put(path, record):
    raw = wire(record)
    with path.open("xb") as stream:
        stream.write(raw)
    return digest(raw)


def adjacency(graph):
    result = {v: set() for v in graph["vertices"]}
    for u,v in graph["edges"]:
        result[u].add(v)
        result[v].add(u)
    return result


def named_core(path_length, branches):
    spine = [str(i) for i in range(path_length)]
    edges = [[a,b] for a,b in zip(spine,spine[1:])]
    extra = [f"b:{i}:{j}" for i,quota in branches.items() for j in range(quota)]
    edges.extend([[v.split(":")[1],v] for v in extra])
    return dict(vertices=spine+extra,edges=edges,spine=spine)


def role(key, core, support, retained):
    graph = {field: list(entries) for field,entries in core.items()}
    for host in retained:
        leaf = f"residual:{host}"
        graph["vertices"].append(leaf)
        graph["edges"].append([host,leaf])
    require(verify_graph(graph)["valid"], "Invalid issued named source")
    require(set(retained)<=set(support), "Residual outside active support")
    return dict(key=key,graph=graph,digest=graph_digest(graph),core=core,core_digest=graph_digest(core),
                hosts=sorted(support),retained=sorted(retained))


def freeze():
    cores = dict(H1=named_core(4,{1:1,2:1}), H2=named_core(4,{1:2,2:2}),
                 H3=named_core(5,{1:1,2:1,3:1}), H4=named_core(6,{1:1,2:1,3:1,4:1}))
    rows = []
    for name,core in cores.items():
        for mode,support in (("leaves",[v for v,a in adjacency(core).items() if len(a)==1]),
                             ("all",core["vertices"])):
            residuals = [("zero",[]),("ones",support)]
            residuals.extend((f"at-{host}",[host]) for host in sorted(support))
            rows.extend(role(f"{name}-{mode}-{kind}",core,support,retained) for kind,retained in residuals)
    require(len(rows)==69 and max(len(row["graph"]["vertices"]) for row in rows)==20,
            "Issued roster cardinality drift")
    return dict(purpose=SCIENCE,cores=cores,roles=rows)


def budgets(scope):
    result = {}
    total = Counter()
    for row in scope["roles"]:
        n, k = len(row["graph"]["vertices"]), len(row["hosts"])
        # A bank has at most n weakly sorted gap choices on its larger side.
        # The other side has at least one gap; convexity maximizes the sum at n,1.
        # Allow separate small-menu scans plus four multiplicities and gap compilation.
        local = 16*k*(4*(n+1)+2*sum(comb(n+j-1,j)+1 for j in range(1,5)))
        bound = PER_ROLE | {"local_tests":min(local,PER_ROLE["local_tests"]),
                            "checks":min(16*(4+3*(k+2)),PER_ROLE["checks"]),
                            "operations":570_000_000_000}
        result[row["key"]] = bound
        total.update(bound)
    require(sum(v["local_tests"] for v in result.values())<=AGGREGATE["local_tests"],
            "Local direction reservation exceeds the allocation")
    require(all(total[k]<=AGGREGATE[k] for k in total),
            "Finite role reservations exceed aggregate")
    return result, dict(total)


class Limit(RuntimeError):
    pass


class Meter:
    def __init__(self, limits, pause, prior=None):
        self.limits = limits
        self.pause = pause
        self.count = Counter(prior or {})
        self.events = 0

    def __call__(self, event, count=1):
        if type(count) is not int or count<0 or event not in self.limits:
            raise ValueError("Invalid counter charge")
        self.events += 1
        if self.events % 128==1 and self.pause.exists():
            raise Limit("native_pause")
        cost = count*CHARGE.get(event,0)
        if self.count[event]+count>self.limits[event] or self.count["operations"]+cost>self.limits["operations"]:
            raise Limit(event)
        self.count[event] += count
        self.count["operations"] += cost


def caterpillar_maps(graph):
    adj = adjacency(graph)
    inner = {v for v,neighbors in adj.items() if len(neighbors)>1}
    if not inner:
        inner = {min(adj)}
    within = {v:adj[v]&inner for v in inner}
    if any(len(a)>2 for a in within.values()):
        return
    for first in sorted(v for v,a in within.items() if len(a)<2):
        spine = [first]
        while (following := within[spine[-1]]-set(spine)):
            spine.append(min(following))
        require(set(spine)==inner, "Invalid caterpillar path")
        for reverse in (False,True):
            n = len(adj)
            lo, hi = 1, n-1
            labels = {first:0}
            for i,host in enumerate(spine):
                order = sorted(adj[host]-inner,reverse=reverse)
                if i+1<len(spine):
                    order.append(spine[i+1])
                for v in order:
                    if i%2:
                        labels[v] = lo
                        lo += 1
                    else:
                        labels[v] = hi
                        hi -= 1
            yield labels


def check_source(graph, labels, expected, meter):
    meter("checks")
    require(verify_certificate(graph,labels,expected_graph_digest=expected)["valid"],
            "Independent checker rejected a named source")


def source_bank(row, meter, bank):
    """Construct before DFS. Stop on a retained prefix of 16 named maps."""
    graph, expected = row["graph"], row["digest"]
    adj = adjacency(graph)
    ranks = range(len(adj))
    seen = set()

    def keep(labels, method):
        fingerprint = tuple(labels[v] for v in sorted(adj))
        if fingerprint not in seen:
            check_source(graph,labels,expected,meter)
            seen.add(fingerprint)
            bank.append({"labels":dict(labels),"source":method})

    for labels in caterpillar_maps(graph):
        keep(labels,"D290 caterpillar sweep")
    core = row["core"]
    if set(row["retained"])==set(core["vertices"]):
        for base in caterpillar_maps(core):
            k = len(base)
            labels = {v:2*r for v,r in base.items()}
            labels.update({f"residual:{v}":2*(k-1-r)+1 for v,r in base.items()})
            keep(labels,"D294 unit corona of independently supplied D290 core")

    order = []
    while len(order)<len(adj):
        order.append(min(adj.keys()-set(order),key=lambda v: (-len(adj[v]&set(order)),-len(adj[v]),v)))
    assigned = {}

    def visit(depth, occupied, used):
        if len(bank)>=16:
            return
        if depth==len(order):
            keep(assigned,"bounded exact source-only DFS")
            return
        v = order[depth]
        for x in ranks:
            if occupied>>x&1:
                continue
            meter("dfs")
            mask = used
            for u in sorted(adj[v]):
                if u in assigned:
                    b = 1<<abs(assigned[u]-x)
                    if mask&b:
                        break
                    mask |= b
            else:
                assigned[v] = x
                visit(depth+1,occupied|1<<x,mask)
                del assigned[v]
            if len(bank)>=16:
                return

    visit(0,0,0)
    return "PREFIX_16" if len(bank)==16 else "COMPLETE_SOURCE_DFS"
