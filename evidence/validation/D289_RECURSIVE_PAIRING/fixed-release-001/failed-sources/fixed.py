"""Prespecified hand constructions, independent release checks and native fixed audit."""
from collections import Counter
from math import factorial

from research.d281_sibling_inflation import model as named
from research.d284_dormant_banks.audit import require, spectra
from research.d288_paired_reduction import fixed as prior_fixed, model as prior
from research.d289_recursive_pairing import model

rejected = prior_fixed.rejected

FIXTURES = ("bases","recursive-quotient","P1-P2-P3","strict-split","old-obstruction",
            "hub-unit-arms","moving-frontier","odd-pinned-renewal","pendant-traversals",
            "invalid-locked-allocation","structural-guards","spectrum-and-pin-guards",
            "retained-regressions","raw-receipt","stale","interrupted")
P1 = [[2,2,0]]
P2 = [[2,2,0],[],[],[]]
P3 = [[2],[0],[],[2],[]]


def s(i):
    return f"s:{i}"


def b(i,j):
    return f"b:{i}:{j}"


def l(i,j,k):
    return f"l:{i}:{j}:{k}"


def pair(i,j,a=0,z=1):
    return ["siblings",b(i,j),l(i,j,a),l(i,j,z)]


def path(host,u,v):
    return ["path",host,u,v]


def siblings(host,u,v):
    return ["siblings",host,u,v]


def definitions():
    return (
        ("single",[[]],[]),
        ("edge",[[],[]],[]),
        ("P1",P1,[pair(0,0),pair(0,1),siblings(s(0),b(0,0),b(0,1))]),
        ("P2",P2,[path(s(1),s(2),s(3)),pair(0,0),pair(0,1),siblings(s(0),b(0,0),b(0,1)),
                  siblings(s(0),b(0,2),s(1))]),
        ("P3",P3,[pair(3,0),siblings(s(3),b(3,0),s(4)),path(s(1),s(2),s(3)),
                  path(s(0),s(1),b(1,0)),pair(0,0)]),
        ("strict",[[3],[3]],[pair(1,0,0,2),path(s(1),b(1,0),l(1,0,1)),pair(0,0,0,2),
                            path(s(0),b(0,0),l(0,0,1))]),
        ("star-even",[[1,1,0,0,0]],None),
        ("star-odd",[[1,1,1,0,0]],None),
        ("frontier",[[0,0,0],[0,0,0],[0]],
         [path(s(1),s(2),b(2,0)),siblings(s(1),b(1,1),b(1,2)),path(s(0),s(1),b(1,0)),
          siblings(s(0),b(0,1),b(0,2))]),
        ("pinned-renewal",[[0,0,0,0]],None),
    )


def roster(charge):
    records = []
    for key,p,log in definitions():
        actual, reverse = named.original(p),named.original(p[::-1])
        charge(2*len(actual["vertices"]))
        require(len(actual["vertices"])<=256,"fixed graph order")
        if log is None:
            log = model.canonical(actual,s(0))
        records.append(dict(id=key,profile=p,log=log,root=s(0),
                            digests=[named.identity(g) for g in (actual,reverse)]))
    return {"cases":records,"fixtures":list(FIXTURES),"science":{
        "disposition":"SYMBOLIC_SUPPLY","named_views_frozen":0,"traversals":0}}


def literal(spine, branches):
    out = {s(i):x for i,x in enumerate(spine)}
    for i,j,center,leaves in branches:
        out[b(i,j)] = center
        out.update((l(i,j,k),x) for k,x in enumerate(leaves))
    return out


def hub(profile, log):
    arms = sum(q==1 for q in profile[0])
    m = 2*arms
    labels = {s(0):0}
    for i in range(1,arms//2+1):
        labels[b(0,2*i-2)],labels[l(0,2*i-2,0)] = 2*i,m-2*i+1
        labels[b(0,2*i-1)],labels[l(0,2*i-1,0)] = m-2*i+2,2*i-1
    if arms%2:
        labels[b(0,arms-1)],labels[l(0,arms-1,0)] = arms+1,arms
    original = named.original(profile)
    core = model.quotient(original,s(0),log)
    odds = iter(range(m+1,len(original["vertices"]),2))
    evens = iter(range(m+2,len(original["vertices"]),2))
    for kind,_,u,v in log:
        if kind=="siblings":
            labels[u],labels[v] = next(evens),next(odds)
    if core["child"] is None:
        labels = {v:len(labels)-1-x for v,x in labels.items()}
    else:
        labels[core["child"]] = next(odds)
    return labels


def frontier(log):
    out = {s(0):0,b(0,0):1}
    for kind,host,u,v in reversed(log):
        m = len(out)-1
        require(out[host]==0,"actual extreme frontier")
        if kind=="siblings":
            out[u],out[v] = m+1,m+2
        else:
            out = {name:m+1-value for name,value in out.items()}
            out[u],out[v] = 0,m+2
    return out


def witness(row):
    key,profile,log = (row[x] for x in ("id","profile","log"))
    if key=="P1":
        return literal([0],[(0,0,6,[1,2]),(0,1,3,[4,5]),(0,2,7,[])])
    if key=="P2":
        return literal([10,4,2,9],[(0,0,0,[8,5]),(0,1,7,[3,6]),(0,2,1,[])])
    if key=="P3":
        return literal([0,10,2,9,4],[(0,0,11,[5,8]),(1,0,1,[]),(3,0,7,[3,6])])
    if key=="strict":
        return literal([8,1],[(0,0,0,[4,9,3]),(1,0,7,[5,2,6])])
    if key=="single":
        return {s(0):0}
    if key=="edge":
        return {s(0):0,s(1):1}
    if key=="frontier":
        return frontier(log)
    return hub(profile,log)


def independent_output(graph, fixed, phase, released, charge, locks=()):
    """Output-first slots, generated from raw endpoints without model menus."""
    size = len(graph["vertices"])
    used = set()
    free = set(range(size))-set(fixed.values())
    parents = {}
    locked = set()
    for a,b_ in graph["edges"]:
        if a in released:
            parents[a] = b_
        elif b_ in released:
            parents[b_] = a
        else:
            locked.add(abs(fixed[a]-fixed[b_]))
    targets = sorted(set(range(1,size,2))-locked)
    binding = {}
    for a,b_ in locks:
        if a in released or b_ in released:
            leaf,host = (a,b_) if a in released else (b_,a)
            require(parents[leaf]==host,"actual lock edge")
            binding[leaf] = 2*(size//2)-1-fixed[host]
        else:
            require(fixed[a]+fixed[b_]==2*(size//2)-1,"fixed raw complementary lock")
    out = {}

    def fill(i):
        charge(1)
        if i==len(targets):
            return out.keys()==released
        w = targets[i]
        for v,h in parents.items():
            if v in out:
                continue
            for x in (fixed[h]-w,fixed[h]+w):
                charge(1)
                if x in free-used and x%2==phase[v] and binding.get(v,x)==x:
                    out[v] = x
                    used.add(x)
                    if fill(i+1):
                        return True
                    used.remove(x)
                    del out[v]
        return False

    return out if fill(0) else None


def controls(roster, records, meter):
    lookup = {r["id"]:r for r in roster["cases"]}
    def graph(key):
        return named.original(lookup[key]["profile"])
    reject = prior_fixed.rejected
    for key in ("P1","P3"):
        try:
            prior.quotient(lookup[key]["profile"])
        except ValueError:
            pass
        else:
            raise ValueError("unexpected D288 even admission")
    for singleton in graph("P2")["vertices"]:
        try:
            prior.quotient(P2,singleton)
        except ValueError:
            pass
        else:
            raise ValueError("unexpected D288 singleton admission")
    sizes = []
    choices = []
    locked = []
    for key in ("P1","P2","P3"):
        row = lookup[key]
        g = graph(key)
        core = model.quotient(g,s(0),row["log"])
        sizes.append(len(g["vertices"])//2)
        choices.append(sum(kind=="siblings" for kind,*_ in row["log"]))
        locked.append(len(core["locks"]))
    census = [2**t*factorial(k)*factorial(k-j) for k,t,j in zip(sizes,choices,locked,strict=True)]
    require(census==[4608,230400,138240] and sum(2**t for t in choices)==32,"exact normalized census")
    strict = records["strict"]["split"]
    require(strict["indices"][l(0,0,0)]==strict["indices"][l(1,0,0)]==2 and
            strict["phase"][l(0,0,0)]!=strict["phase"][l(1,0,0)],"strict cross-pair index reuse")
    require(prior.tau(1,4,9)==prior.tau(3,2,9)==2 and
            prior.tau(1,2,9)==1 and prior.tau(3,4,9)==3,"retained D288 strict arithmetic")

    star = records["star-even"]
    require(prior.tau(1,0,7)!=1 and prior.tau(2,3,7)!=2 and
            star["split"]["even"]==[1,2,3],"retained star obstruction and relaxed supply")
    p2 = records["P2"]
    phase = p2["split"]["phase"]
    released = {l(0,0,1),s(3),b(0,2)}
    fixed = {v:x for v,x in p2["labels"].items() if v not in released}
    menus = model.pendant_inventory(graph("P2"),fixed,phase,released,pinned=(s(0),))
    primary = model.allocate(menus,meter.charge)
    independent = independent_output(graph("P2"),fixed,phase,released,meter.charge)
    require(primary==independent=={v:p2["labels"][v] for v in released},"two exact pendant traversals")
    reject(lambda:model.pendant_inventory(graph("P2"),fixed,phase,{s(2)},pinned=(s(0),)),
           "independent physical odd-pendant release")
    reject(lambda:model.pendant_inventory(graph("P2"),fixed,phase,{s(0)},pinned=(s(0),)),
           "independent physical odd-pendant release")
    old_locks = ((s(2),s(3)),)
    blocked = model.pendant_inventory(graph("P2"),fixed,phase,released,locks=old_locks,pinned=(s(0),))
    require(model.allocate(blocked,meter.charge) is None and
            independent_output(graph("P2"),fixed,phase,released,meter.charge,locks=old_locks) is None,
            "exact alternate rejection with retained genuine lock")
    row = lookup["P1"]
    wrong_log = [entry[:] for entry in row["log"]]
    wrong_log[0][1] = s(0)
    reject(lambda:model.quotient(graph("P1"),s(0),wrong_log),"actual peel host")
    reject(lambda:model.quotient(graph("P1"),s(0),row["log"][::-1]),"actual terminal sibling peel")
    p1 = records["P1"]["labels"]
    reject(lambda:model.phases(graph("P1"),s(0),row["log"],p1|{l(0,0,1):0}),
           "exact parity index alphabet")
    row = lookup["P3"]
    p3 = records["P3"]["labels"]
    reject(lambda:model.phases(graph("P3"),s(0),row["log"],p3|{b(0,0):9,s(3):11}),
           "retained genuine locks")
    row = lookup["P2"]
    reject(lambda:model.phases(graph("P2"),s(0),row["log"],
                                {v:10-x for v,x in p2["labels"].items()}),
           "actual singleton maximum pin")
    return {"registered_complete_assignments":census,"total":sum(census),
            "orientation_visits_if_released":32,"released_pendant_assignment":primary,
            "scientific_nodes":0,"literal_controls":"PASS"}


def audit(roster, records, meter):
    totals = Counter()
    require(records.keys()=={r["id"] for r in roster["cases"]},"exact archived case roster")
    for row in roster["cases"]:
        rec = records[row["id"]]
        spectra(row["profile"],rec["labels"],row["digests"],rec["certificates"],meter,totals,"fixed")
        complement = rec.get("complement")
        if len(rec["labels"])%2==0:
            expect = {v:len(rec["labels"])-1-x for v,x in rec["labels"].items()}
            require(complement["labels"]==expect,"exact physical global complement")
            spectra(row["profile"],complement["labels"],row["digests"],complement["certificates"],
                    meter,totals,"fixed")
        else:
            require(complement is None,"singleton pin in archive")
    return dict(totals)


def run(roster, path, meter):
    records = {}
    for row in roster["cases"]:
        graph = named.original(row["profile"])
        supplied = witness(row)
        split = model.phases(graph,row["root"],row["log"],supplied,retain=row["id"]!="frontier")
        core = model.quotient(graph,row["root"],model.canonical(graph,row["root"]))
        require(2*len(set(core["map"].values()))==len(supplied)+len(supplied)%2,"canonical quotient order")
        certificates = named.exact_pair(row["profile"],supplied,row["digests"],meter)
        rec = dict(labels=supplied,split=split,certificates=certificates)
        if len(supplied)%2==0:
            other = {v:len(supplied)-1-x for v,x in supplied.items()}
            rec["complement"] = dict(labels=other,certificates=named.exact_pair(
                row["profile"],other,row["digests"],meter))
        records[row["id"]] = rec
    meter.write(path/"CONTROLS.json",controls(roster,records,meter))
    meter.write(path/"NAMED_CERTIFICATES.json",records)
    loaded,_,_ = meter.read(path/"NAMED_CERTIFICATES.json")
    result = audit(roster,loaded,meter)
    meter.write(path/"FIXED_AUDIT.json",result)
    return result | {"fixtures":len(FIXTURES),"scientific_nodes":0}
