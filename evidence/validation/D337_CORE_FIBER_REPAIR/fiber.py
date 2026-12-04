"""Named core fibers, integer lower bounds and quota-complete minimization."""
from collections import Counter
from hashlib import file_digest, sha256
from itertools import combinations
import json
from pathlib import Path
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CHECKER=ROOT/"lcl/verify.py"
CHECKER_SHA="230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"


def require(condition, why):
    if not condition:
        raise ValueError(why)


def sha(path):
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def read(path):
    def pairs(xs):
        out={}
        for k,v in xs:
            require(k not in out,f"DUPLICATE_KEY {k}")
            out[k]=v
        return out
    def reject(x):
        raise ValueError(f"NONFINITE_INPUT {x}")
    return json.loads(path.read_bytes(),object_pairs_hook=pairs,parse_constant=reject)


def record(obj):
    return (json.dumps(obj,separators=(",",":"),ensure_ascii=False,allow_nan=False)+"\n").encode("utf-8")


def save(path,obj):
    raw=record(obj)
    with path.open("xb") as f:
        f.write(raw)
    require(path.read_bytes()==raw,"OUTPUT_BYTES_CHANGED")


def signal(path,obj):
    require(not path.exists(),"PREEXISTING_IPC_SIGNAL")
    temporary=path.with_suffix(path.suffix+".staging")
    save(temporary,obj)
    # The bound Windows filesystem raises if a destination already exists.
    temporary.rename(path)


def verifier():
    raw=CHECKER.read_bytes()
    require(sha256(raw).hexdigest()==CHECKER_SHA,"STALE_CHECKER")
    mod=types.ModuleType("unchanged_original_checker")
    exec(compile(raw,str(CHECKER),"exec"),mod.__dict__)
    return mod


def graph_adjacency(graph):
    adj={v:set() for v in graph["vertices"]}
    for x,y in graph["edges"]:
        adj[x].add(y)
        adj[y].add(x)
    return adj


def make_case(row, verify):
    graph=row["original"]
    a,b=verify.verify_graph(graph),verify.verify_graph(row["reverse"])
    require(a["valid"] and b["valid"] and a["graph_digest"]==row["digest"]
            and b["graph_digest"]==row["reverse_digest"],"WRONG_ORIGINAL_GRAPH")
    rev=row["reversal"]
    require(a["n"]==b["n"] and set(rev)==set(graph["vertices"]) and set(rev.values())==set(row["reverse"]["vertices"]) and
            {tuple(sorted((rev[x],rev[y]))) for x,y in graph["edges"]}==
            {tuple(sorted(edge)) for edge in row["reverse"]["edges"]},"WRONG_ACTUAL_REVERSAL")
    adj=graph_adjacency(graph)
    core=tuple(sorted(v for v in adj if len(adj[v])>1))
    idx={v:i for i,v in enumerate(core)}
    children=tuple(tuple(sorted(adj[v]-idx.keys())) for v in core)
    return {"original":row,"m":a["m"],"core":core,"leaves":children,"degrees":tuple(len(adj[v]) for v in core),
            "core_edges":tuple((idx[x],idx[y]) for x,y in graph["edges"] if x in idx and y in idx),
            "quota":tuple(map(len,children))}


def seed_projection(case, direction):
    require(type(direction) is int and direction in (0,1),"INVALID_DIRECTION")
    row=case["original"]
    adj=graph_adjacency(row["original"])
    core=set(case["core"])
    if not core:
        return ()
    spine={x for x in core if len(adj[x]&core)>1} or {min(core)}
    label={}
    current=min(x for x in spine if len(adj[x]&spine)<=1)
    queue=[]
    while current is not None:
        queue.append(current)
        following=adj[current]&(spine-set(queue))
        require(len(following)<=1,"WRONG_CORE_SHAPE")
        current=next(iter(following),None)
    require(set(queue)==spine,"NOT_A_CORE_PATH")
    s=len(core)-1
    lo,hi=1,s
    label[queue[0]]=0
    for j, host in enumerate(queue):
        targets=sorted((adj[host]&core)-spine)
        if j+1<len(queue):
            targets.append(queue[j+1])
        for name in targets:
            require(name not in label and lo<=hi,"REPEATED_CORE_SWEEP_LABEL")
            if j%2==0:
                label[name]=hi
                hi-=1
            else:
                label[name]=lo
                lo+=1
    require(set(label)==core and set(label.values())==set(range(s+1)),"CORE_INVENTORY")
    values=tuple(label[x] if direction==0 else s-label[x] for x in case["core"])
    require(sorted(abs(values[u]-values[v]) for u,v in case["core_edges"])==list(range(1,s+1)),
            "CORE_NOT_GRACEFUL")
    return values


def setup(case,h):
    m=case["m"]
    require(len(h)==len(case["core"]) and all(type(x) is int and 0<=x<=m for x in h)
            and len(set(h))==len(h),"INVALID_CORE_INJECTION")
    free=tuple(x for x in range(m+1) if x not in h)
    require(len(free)==sum(case["quota"]),"ACTUAL_QUOTA_SUM")
    weights=tuple(abs(h[u]-h[v]) for u,v in case["core_edges"])
    return m,free,weights


def energy(hist):
    running=answer=0
    for count in hist[1:]:
        running+=count-1
        answer+=abs(running)
    return answer


def hist_of(ws,m):
    require(len(ws)==m and all(type(x) is int and 1<=x<=m for x in ws),"INVALID_ACTUAL_WEIGHTS")
    h=Counter(ws)
    return tuple(h.get(k,0) for k in range(m+1))


def lower(case,h,free,ws):
    m=case["m"]
    slots=sorted(x for x,q in zip(h,case["quota"],strict=True) for _ in range(q))
    small=[min(abs(x-a) for a in slots) for x in free]
    big=[max(abs(x-a) for a in slots) for x in free]
    target=m*(m+1)//2
    core_sum=sum(ws)
    s_min=core_sum+sum(abs(x-a) for x,a in zip(free,slots,strict=True))
    s_max=core_sum+sum(abs(x-a) for x,a in zip(free,reversed(slots),strict=True))
    count_min=Counter(big); count_max=Counter(small); fixed=Counter(ws)
    lo=hi=0
    intervals=0
    for k in range(1,m+1):
        lo+=fixed[k]+count_min[k]
        hi+=fixed[k]+count_max[k]
        intervals+=max(0,lo-k,k-hi)
    duplicates=len(ws)-len(set(ws))
    parity=sum((d-1)*x for d,x in zip(case["degrees"],h,strict=True))%2
    base=max(0,s_min-target,target-s_max,duplicates,intervals)
    return base+(parity-base)%2,{"smin":s_min,"smax":s_max,"duplicates":duplicates,
                                     "interval":intervals,"parity":parity}


def completion(case,h,owners):
    graph=case["original"]["original"]
    if not case["core"]:
        require(case["m"]<=1 and not h and not owners,"DEGENERATE_FIBER")
        f=dict(zip(graph["vertices"],range(case["m"]+1),strict=True))
    else:
        m,free,_=setup(case,h)
        require(len(owners)==len(free) and all(type(i) is int and 0<=i<len(h) for i in owners),"INVALID_HOST_ROWS")
        pools=[[] for _ in h]
        for x,i in zip(free,owners,strict=True):
            pools[i].append(x)
        require(tuple(map(len,pools))==case["quota"],"INCORRECT_ACTUAL_QUOTA")
        f=dict(zip(case["core"],h,strict=True))
        for actual, pool in zip(case["leaves"],pools,strict=True):
            f.update(zip(actual,pool,strict=True))
    require(set(f)==set(graph["vertices"]) and sorted(f.values())==list(range(len(f))),"INVALID_NAMED_BIJECTION")
    ws=[abs(f[x]-f[y]) for x,y in graph["edges"]]
    return f,ws,hist_of(ws,case["m"])


def verify_witness(case,h,owners,expected_hist):
    f, ws, hist=completion(case,h,owners)
    require(len(expected_hist)==len(hist) and all(type(x) is int and x>=0 for x in expected_hist)
            and tuple(expected_hist)==hist,"FALSE_FIBER_HISTOGRAM")
    rev=case["original"]["reversal"]
    rlabels={rev[name]:x for name,x in f.items()}
    rvalues=[abs(rlabels[x]-rlabels[y]) for x,y in case["original"]["reverse"]["edges"]]
    require(sorted(ws)==sorted(rvalues),"REVERSE_WEIGHTS_CHANGED")
    if energy(hist)==0:
        check=verifier()
        old=case["original"]
        a=check.verify_certificate(old["original"],f,old["digest"])
        b=check.verify_certificate(old["reverse"],rlabels,old["reverse_digest"])
        require(a["valid"] and b["valid"],"ORIGINAL_CHECKER_REJECTED")
    return {"labels":f,"weights":ws,"reverse_labels":rlabels,"reverse_weights":rvalues,"hist":hist,"phi":energy(hist)}


def evaluate(case,h,ceiling,meter):
    meter.use("evaluations",{"core":h})
    if not case["core"]:
        _,_,hist=completion(case,h,())
        return {"kind":"exact","h":h,"psi":0,"lb":0,"owners":(),"hist":hist,
                "mode":"elementary"}
    m,free,ws=setup(case,h)
    lb,bounds=lower(case,h,free,ws)
    if lb>ceiling:
        return {"kind":"lower","h":h,"lb":lb,"bounds":bounds,"excluded_ceiling":ceiling}
    rem=list(case["quota"])
    histogram=[0]*(m+1)
    for w in ws:
        histogram[w]+=1
    chosen=[]
    best=None
    best_owners=()
    best_hist=()

    def visit(i):
        nonlocal best,best_owners,best_hist
        cursor={"core":h,"free_index":i,"owners":tuple(chosen)}
        meter.use("nodes",cursor)
        if i==len(free):
            meter.use("allocations",cursor)
            value=energy(histogram)
            if best is None or value<best:
                best,best_owners,best_hist=value,tuple(chosen),tuple(histogram)
            return best==lb
        x=free[i]
        for j,q in enumerate(rem):
            if q:
                w=abs(x-h[j])
                chosen.append(j)
                rem[j]-=1
                histogram[w]+=1
                attained=visit(i+1)
                histogram[w]-=1
                rem[j]+=1
                chosen.pop()
                if attained:
                    return True
        return False

    attained=visit(0)
    require(best is not None and best>=lb and (best-lb)%2==0,"INCONSISTENT_EXACT_MINIMUM")
    return {"kind":"exact","h":h,"psi":best,"lb":lb,"bounds":bounds,"owners":best_owners,
            "hist":best_hist,"mode":"bound_witness" if attained else "complete_fiber"}


def neighbors(h,m):
    for a,b in combinations(range(len(h)),2):
        hit=list(h)
        hit[a],hit[b]=hit[b],hit[a]
        yield tuple(hit)
    free=[x for x in range(m+1) if x not in h]
    for i in range(len(h)):
        for label in free:
            yield h[:i]+(label,)+h[i+1:]
