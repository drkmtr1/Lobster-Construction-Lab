"""Unrelated fixed controls for exact phase and literal original mechanics."""
from copy import deepcopy
from itertools import combinations, permutations
from tempfile import TemporaryDirectory
from pathlib import Path
from types import SimpleNamespace

import quota391 as q
from lcl.verify import verify_certificate, verify_graph
from support366 import LimitReached


def require(value, name, done):
    if not value:
        raise ValueError("fixed control failed: "+name)
    done.append(name)


def path(names):
    return q.graph_of(names, zip(names,names[1:]))


def fixture(spine, branches, directs):
    edges=list(zip(spine,spine[1:]))
    for row in branches:
        edges.append((row["host"],row["center"]))
        edges.extend((row["center"],v) for v in row["leaves"])
    edges.extend((u,v) for u,vs in directs.items() for v in vs)
    graph=q.graph_of(set(spine)|{v for e in edges for v in e},edges)
    adj=q.adjacency(graph["vertices"],graph["edges"])
    logs=[]
    for n in (1,2):
        for names in combinations(graph["vertices"],n):
            rem=q.induced(graph,set(graph["vertices"])-set(names))
            if not verify_graph(rem)["valid"]:
                continue
            kind="single" if n==1 else ("terminal-arm" if names[0] in adj[names[1]] else "two-leaves")
            logs.append({"removed":list(names),"kind":kind})
    return {"target":graph,"digest":q.identity(graph),"spine":spine,"directs":directs,
            "branches":branches,"logs":logs}


def oracle(f, final, removed):
    n=len(final["vertices"])
    results=set()
    for slots in combinations(range(n),len(removed)):
        usable=sorted(set(range(n))-set(slots))
        for assigned in permutations(slots):
            ff={**{v:usable[x] for v,x in f.items()},**dict(zip(removed,assigned))}
            weights={abs(ff[a]-ff[b]) for a,b in final["edges"]}
            if weights==set(range(1,n)):
                results.add((tuple(x-i for i,x in enumerate(slots)),assigned))
    return results


def weighted(f, graph):
    return [(abs(f[u]-f[v]),min(f[u],f[v]),max(f[u],f[v])) for u,v in graph["edges"]]


def math_controls(done):
    base=path(["e","f","g","h"])
    f={"e":0,"f":3,"g":1,"h":2}
    require(q.palette(base,f,2)==(0,0),"fixed independent alpha source",done)
    require(q.phase_type(0,0,1,1)==((-1,0),(0,0),(1,1),(0,0)),
            "opposite banks exact two chronological directions",done)
    one=q.split(f,2,"s","t")
    x=q.graph_of(one,base["edges"]+[["g","s"],["f","t"]])
    require(q.palette(x,one,3)==(1,1),"actual distinct noncrossing hosts",done)
    two=q.split(one,3,"v","u")
    x=q.graph_of(two,x["edges"]+[["g","u"],["f","v"]])
    require(q.palette(x,two,4)==(1,1),"reverse phase edge grows with both crossed",done)
    same=q.phase_type(0,0,0,0)
    sib=q.split({"r":0},1,"s","t")
    ss=q.graph_of(sib,[["r","s"],["r","t"]])
    require(same==((0,-1),(0,0),(1,0),(0,1)) and q.palette(ss,sib,2)==(1,0),
            "actual same-host siblings and empty endpoint bank",done)
    require(q.phase_type(0,0,0,1) is None,"type parity failure",done)
    remote=q.phase_type(2,0,2,0)
    require(q.euler((0,0),[same[:2],remote[:2]])[1]=="disconnected",
            "parity-passing disconnected leaf graph",done)
    require(q.euler((0,0),[])[0]==[],"zero quotas",done)
    require(q.euler((0,0),[((0,0),(1,0))]*2)[0] is not None,
            "D390 literal arm circuit with parallel edges",done)
    require(q.euler((0,0),[((0,0),(1,0)),((0,0),(-1,0))])[1]=="endpoint-parity",
            "D390 parity adverse",done)
    require(q.euler((0,0),[((2,0),(3,0))])[1]=="disconnected","D390 disconnected arm graph",done)
    require(q.displacement(2,weighted(sib,ss),(2,2)) & (1 << 1)==0,
            "terminal-arm order after first leaf pair",done)
    target=path(["n0","n1","n2","n3","n4"])
    removed=["n0","n4"]
    base=q.induced(target,{"n1","n2","n3"})
    f={"n1":2,"n2":0,"n3":1}
    ws=weighted(f,base)
    rows=set()
    for c1,c2 in q.ordered_cuts(2,2):
        miss=q.displacement(2,ws,(c1,c2))
        if miss is None:
            continue
        for x,y in permutations((c1,c2+1)):
            ff={**{v:r+int(r>=c1)+int(r>=c2) for v,r in f.items()},"n0":x,"n4":y}
            got=(1 << abs(ff["n0"]-ff["n1"])) | (1 << abs(ff["n4"]-ff["n3"]))
            if got==miss:
                rows.add(((c1,c2),(x,y)))
    require(rows==oracle(f,target,removed) and ((0,1),(0,2)) in rows,
            "independent literal all-gap oracle includes distinct cuts",done)
    fc={v:2-r for v,r in f.items()}
    require(oracle(fc,target,removed)=={(tuple(3-i for i in reversed(cs)),tuple(4-x for x in zs))
                                       for cs,zs in rows},"named complement transport",done)
    good=dict(zip(target["vertices"],(0,4,1,3,2)))
    require(verify_certificate(target,good)["valid"]
            and not verify_certificate(base,{"n1":0,"n2":0,"n3":1})["valid"]
            and not verify_certificate(target,good,verify_graph(base)["graph_digest"])["valid"],
            "unchanged checker source and target adverse rejection",done)


class StopMeter:
    def __init__(self, block):
        self.frontier=SimpleNamespace(pending=None)
        self.block=block

    def event(self, kind, units, key=()):
        if kind==self.block:
            raise LimitReached("precharged "+kind)

    def events(self, kind, count, units, key=()):
        self.event(kind,units,key)


def deny_before_generation(done):
    def forbidden(*args):
        raise ValueError("uncharged descriptor generation")
    original=q.product
    q.product=forbidden
    try:
        try:
            q.run_p(fixture(["u","v","w"],[],{}),StopMeter("P_menu_precharge"),lambda row:None)
        except LimitReached:
            require(True,"P stops before actual descriptor production",done)
        else:
            raise ValueError("P failed to stop")
    finally:
        q.product=original
    def forbidden_cut(*args):
        raise ValueError("uncharged cut generation")
        yield
    original=q.ordered_cuts
    q.ordered_cuts=forbidden_cut
    try:
        try:
            q.gap_test({"u":0,"v":1},["w"],[("u","w")],[(1,0,1)],StopMeter("G_cut_proposal"))
        except LimitReached:
            require(True,"G stops before next actual cut",done)
        else:
            raise ValueError("G failed to stop")
    finally:
        q.ordered_cuts=original


def born_control(done):
    names=["u","v","w"]
    branches=[{"host":"w","center":b,"leaves":[b+"0",b+"1"]} for b in ("A0","B0","C0")]
    rec=fixture(names,branches,{})
    rows=[]
    lane=q.Phases(rec,StopMeter("nothing"),rows.append)
    lane.born_signatures={}
    lane.kernel_scope="fixed"
    for visit,order in enumerate((("A0","B0","C0"),("B0","C0","A0"),("C0","A0","B0"),("A0","B0","C0"))):
        f={"w":0}
        cut,b=1,0
        history=[]
        for center in order:
            x=q.offset(f["w"],cut)
            crossing=x==2*b
            assert x in (2*b,2*b+1)
            bank=q.bank(f["w"],cut)^crossing
            leaf=center+"0"
            lower,upper=(center,leaf) if bank==0 else (leaf,center)
            history.append({"born_center":center})
            f=q.split(f,cut,lower,upper)
            cut,b=cut+1,b+int(not crossing)
        seed={"fixture":"one-vertex D390 arm kernel"}
        xs={v:q.offset(f[v],cut) for v in order}
        sides={v:q.bank(f[v],cut) for v in order}
        assert lane.observe_leaf_arrival({"seed":seed,"arm_history":history,
                                         "host_offsets":xs,"host_banks":sides,"b":b},(xs,sides,b))==visit+1
    require(sum(x["event"]=="born_signature" for x in rows)==3 and
            [x["signature_index"] for x in rows if x["event"]=="leaf_arrival"]==[0,1,2,0],
            "three distinct named born signatures retained and repeated arrival bound",done)


def run(root,native,run_case,seal,gate,preflight,clock,planned,pulse_book,caps,gate_receipt,trigger):
    done=[]
    (root/"runs").mkdir(exist_ok=True)
    math_controls(done)
    deny_before_generation(done)
    born_control(done)
    fixed_arm=fixture(["a","b","c"],[{"host":"a","center":"d","leaves":["e"]}],{})
    fixed_g=fixture(["i","j","k"],[],{"i":["q"]})
    with TemporaryDirectory(dir=root/"runs") as tmp:
        d=Path(tmp)
        armout=run_case("fixed-arm",fixed_arm,d/"arm",native)
        gout=run_case("fixed-g",fixed_g,d/"g",native)
        cap=deepcopy(caps)
        cap["P"]["events"]=1
        abort=run_case("fixed-cap",fixed_g,d/"cap",native,cap)
        gcap=deepcopy(caps)
        gcap["G"]["states"]=1
        gabort=run_case("fixed-g-cap",fixed_g,d/"gcap",native,gcap)
        for case,name in (("fixed-arm","arm"),("fixed-g","g"),("fixed-cap","cap"),("fixed-g-cap","gcap")):
            seal(d/name,case)
        require(armout["lanes"]["P"]["status"]=="POSITIVE" and
                armout["lanes"]["G"]["status"]=="UNVISITED" and not armout["g_gate"]["eligible"],
                "actual sealed P positive denies G",done)
        require(gout["lanes"]["P"]["status"]=="EXHAUSTED" and
                gout["lanes"]["G"]["status"]=="POSITIVE" and gout["g_gate"]["eligible"],
                "actual sealed P exhaustion, committed receipt and independent G positive",done)
        require(abort["lanes"]["P"]["status"]=="INCOMPLETE" and
                abort["lanes"]["G"]["status"]=="UNVISITED" and not abort["g_gate"]["eligible"],
                "actual P cap preserves partial and denies G",done)
        require(gabort["lanes"]["G"]["status"]=="INCOMPLETE" and
                gabort["lanes"]["G"]["measurement"]["pending"]["anchor"]==["i","j"],
                "actual G partial prefix preserves exact physical anchor",done)
        binding={"freeze":"FIXED","release":"FIXED"}
        for row,rec in ((armout,fixed_arm),(abort,fixed_g),(gout,fixed_g)):
            case=row["case"] if row is not gout else "wrong"
            try:
                trigger(case,rec,binding,row["lanes"]["P"],row["g_gate"])
            except ValueError:
                require(True,"explicit G denial for "+case,done)
            else:
                raise ValueError("improper G admission")
    try:
        gate("stale","stale")
    except ValueError:
        require(True,"stale release denied",done)
    else:
        raise ValueError("stale release admitted")
    require(planned(caps["job"]["wall"])==38_709_248 and planned(caps["job"]["wall"])<pulse_book,
            "full D391 watchdog booking",done)
    preflight({"booked":{"read":0,"write":0}},0,{"read":0,"write":0},{"read":0,"write":0})
    try:
        preflight({"booked":{"read":caps["job"]["read"],"write":0}},1,
                  {"read":0,"write":0},{"read":0,"write":0})
    except ValueError:
        require(True,"combined controller I/O pre-digest guard",done)
    else:
        raise ValueError("I/O excess admitted")
    require(clock((1.0,2.0),(0.0,0.0),{"cpu":1,"wall":2})[1],"exact clock inclusive",done)
    require(not clock((1.01,2.0),(0.0,0.0),{"cpu":1,"wall":2})[1],"overclock denied",done)
    return done
