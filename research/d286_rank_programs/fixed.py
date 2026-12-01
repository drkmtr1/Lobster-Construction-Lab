"""Prespecified rank-program fixtures, names and exact certificate audit."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from math import factorial, gcd

from research.d281_sibling_inflation import model as named
from research.d284_dormant_banks.audit import require, spectra
from research.d286_rank_programs import certificate as c

FIXTURES = (
    "unit-pairs", "odd-pairs", "direct-sweep", "heterogeneous", "empty-word",
    "fixed-common-even", "same-role", "malformed-program", "finite-samples",
    "integer-feasible", "residue", "rational-separation", "finite-box",
    "archive-regressions", "stale", "interrupted",
)


def branched(parameters, widths):
    # Role order lists the two actual retained centers first. Leaf roles list
    # the actual branch in the second field and the full affine width vector.
    return {"parameters":parameters,"roles":[
        [False,[1]+[0]*parameters,[False,0]],
        [False,[1]+[0]*parameters,[False,0]],
        *[[True,w,[True,host]] for host,w in widths],
    ]}


def equal_pair(quota, growth=False):
    slopes=[[2,0],[0,2]] if growth else [[],[]]
    return {"core":1,"old":[],
            "types":[branched(2 if growth else 0,[(1,[quota,*slopes[0]]),(0,[quota,*slopes[1]])])],
            "gaps":[[],[[1,[[2,0]]],[-1,[[3,1]]]]]}


def odd_pair():
    return {"core":2,"old":[[0,1]],"types":[branched(
        2,[(1,[2,1,0]),(1,[1,1,0]),(0,[1,0,1]),(0,[2,0,1])])],
        "gaps":[[],[[1,[[0]]],[1,[[2,4]]],[-1,[[5,3]]]],
                [[-1,[[1]]]]]}


def direct(host):
    return {"parameters":1,"roles":[[True,[2,1],[False,host]]]}


def heterogeneous():
    program=equal_pair(1)
    program["types"].append(direct(0))
    program["gaps"][1]=[[1,[[2,0],[]]],[-1,[[3,1],[]]],[1,[[],[0]]]]
    return program


def sweep():
    return {"core":2,"old":[[0,1]],"types":[direct(0),direct(1)],
            "gaps":[[],[[1,[[],[0]]]],[[1,[[0],[]]]]]}


def serial_bad(quota):
    program=equal_pair(quota)
    program["gaps"][1]=[[1,[[2,1]]],[-1,[[3,0]]]]
    return program


def roster(charge):
    # Profiles, words and parameters are fixed independently of assignments.
    cases=[
        ["unit-pairs",equal_pair(1),[0,0],[[],[]],[[1,1,1,1]]],
        ["odd-pairs",odd_pair(),[0,0],[[1,3],[2,0]],[[9,5,3,7],[]]],
        ["direct-sweep",sweep(),[1,0,1,0],[[0],[2],[3],[1]],[[0]*7,[0]*7]],
        ["heterogeneous",heterogeneous(),[1,0,1,0],[[1],[],[4],[]],
         [[0]*3+[1,1]+[0]*6+[1,1]]],
        ["empty-word",sweep(),[],[],[[],[]]],
        ["fixed-common-even",equal_pair(2),[0,0],[[],[]],[[2,2,2,2]]],
    ]
    fixed=[]
    for key,program,types,params,profile in cases:
        graphs=[named.original(p) for p in (profile,profile[::-1])]
        require(all(len(x["vertices"])<=256 for x in graphs),"fixed original order bound")
        charge(sum(len(x["vertices"]) for x in graphs))
        fixed.append({"key":key,"program":program,"word":types,"params":params,
                      "profile":profile,"hashes":[named.identity(g) for g in graphs]})
    return {"fixed":fixed,"fixture_inventory":list(FIXTURES),
            "science":{"EE":"ANALYTICAL_EXCLUSION","EO":"ANALYTICAL_EXCLUSION",
                       "OO":"ANALYTICAL_EXCLUSION"},
            "maximum_science_graph_views":168,"frozen_science_graph_views":0}


def exact_named(program, word, params, profile):
    spans,blocks,maximum=c.actual(program,word,params)
    labels={f"s:{r}":spans[-1,r][0] for r in range(program["core"])}
    group_at=[0]*program["core"]
    slot_names={(-1,r):[f"s:{r}"] for r in range(program["core"])}
    for i,t in enumerate(word):
        counts={}
        for r,(leaf,_,(fresh,p)) in enumerate(program["types"][t]["roles"]):
            lo,hi=spans[i,r]
            if fresh:
                branch=slot_names[i,p][0]
                names=["l"+branch[1:]+f":{counts[p]+j}" for j in range(hi-lo+1)]
                counts[p]+=hi-lo+1
            else:
                count=group_at[p]
                group_at[p]+=1
                if leaf:
                    names=[f"b:{p}:{count+j}" for j in range(hi-lo+1)]
                    group_at[p]+=len(names)-1
                else:
                    names=[f"b:{p}:{count}"]
                    counts[r]=0
            slot_names[i,r]=names
            labels.update(zip(names,range(lo,hi+1),strict=True))
    expected={frozenset(edge) for edge in named.original(profile)["edges"]}
    actual=set()
    for edge,a,b in c.actual_edges(program,word):
        differences=[]
        for u in slot_names[a]:
            for v in slot_names[b]:
                actual.add(frozenset((u,v)))
                differences.append(abs(labels[u]-labels[v]))
        start,end=blocks[edge]
        require(sorted(differences)==list(range(start,end+1)), "actual named edge block")
    require(actual==expected and len(labels)==maximum+1,"exact caller-retained incidence")
    return labels


def valid(intervals,maximum):
    return sorted(w for a,b in intervals.values() for w in range(a,b+1))==list(range(1,maximum+1))


def fail(action,why):
    try:
        action()
    except ValueError as exc:
        require(str(exc)==why,"unexpected fixed exception: "+str(exc))
    else:
        raise ValueError("known adverse unexpectedly passed")


def verify_result(columns,target,reason,operand,tick):
    """Check emitted decision evidence without trusting its predicate tag."""
    tick(4+len(columns))
    q=operand
    if reason=="SEPARATOR":
        require(min(q)>=0 and c.dot(q,target)>0 and all(c.dot(q,a)<=0 for a in columns),
                "independent rational separation")
    elif reason=="RESIDUE":
        g=0
        for a in columns:
            value=c.dot(q,a)
            require(value<=0,"exact residue supporting normal")
            if value==0:
                g=gcd(g,abs(a[0]))
        require(min(q)>0 and c.dot(q,target)==0 and
                (target[0]!=0 if g==0 else target[0]%g!=0),"independent residue exclusion")
    elif reason=="POINT":
        require(len(columns)==len(q) and all(type(z) is int and z>=0 for z in q)
                and all(sum(a[j]*z for a,z in zip(columns,q,strict=True))>=target[j] for j in (0,1)),
                "independent integer witness")
    else:
        require(reason=="BOUNDED" and operand==[],"exact finite decision tag")
        # Independent enumeration only for genuinely small fixed fallback systems.
        from itertools import product
        active=[a for a in columns if max(a)>0]
        h=max(1,*map(abs,target),*(abs(x) for a in columns for x in a))
        v=len(active)+3
        qmax=2*v*h*h
        require((qmax+1)**len(active)<=50_000,"fixed independent integer decision ceiling")
        for z in product(range(qmax+1),repeat=len(active)):
            tick(2+len(z))
            require(any(sum(a[j]*n for a,n in zip(active,z,strict=True))<target[j] for j in (0,1)),
                    "independent bounded infeasibility")


def counts():
    lengths=(4,5,5,6)
    return [sum(factorial(r+1) for r in lengths),
            sum(sum(factorial(j+1) for j in range(r+1)) for r in lengths),
            sum(factorial(r+1)*3**(r-4) for r in lengths),
            4*15+8*36,8*(15+36),2*3*sum(2+2*n for n in range(1,5))]


def run(roster,path,meter):
    totals=Counter()
    archive={}
    all_systems={}
    states=0
    def state(cost):
        nonlocal states
        states+=1
        require(states<=50_000,"independent fixed decision states per fixture")
        meter.charge(cost)
    # Four fixed traversal fixtures exercise both marked coefficient branches.
    for row in roster["fixed"]:
        p=row["program"]
        c.role_maps(p)
        labels=exact_named(p,row["word"],row["params"],row["profile"])
        actual=named.exact_pair(row["profile"],labels,row["hashes"],meter)
        spectra(row["profile"],labels,row["hashes"],actual,meter,totals,"fixed")
        archive[row["key"]]=actual
        if row["key"] in ("unit-pairs","odd-pairs","direct-sweep","heterogeneous"):
            states=0
            systems,decisions=c.certify(p,meter.charge)
            for _,_,_,_,columns,target,reason,value in systems:
                verify_result(columns,target,reason,value,state)
                require(reason!="POINT","universal positive fixture collided")
                totals[reason]+=1
            totals["decisions"]+=decisions
            totals["independent_decisions"]+=states
            all_systems[row["key"]]=systems
    bad=serial_bad(1)
    c.role_maps(bad)
    _,intervals,maximum=c.actual(bad,[0,0],[[],[]])
    require(not valid(intervals,maximum) and intervals[0,2]==intervals[1,2],
            "same-role distinct-copy collision")
    require(((0,0),(0,2),(1,2)) in c.pairs(bad), "must emit same-role distinct-copy case")
    before=c.edge_system(bad,c.role_maps(bad),(0,0),((0,2),(1,2)),[])
    require(before==((),(0,0))==c.by_probe(bad,(0,0),((0,2),(1,2)),[],meter.charge),
            "exact marked same-role collision")
    p=heterogeneous()
    wrong=deepcopy(p)
    wrong["types"][0]["roles"][2][2]=[True,0]
    row=roster["fixed"][3]
    fail(lambda:exact_named(wrong,row["word"],row["params"],row["profile"]),
         "exact caller-retained incidence")
    dup=deepcopy(p)
    dup["gaps"][1][0][1][0].append(2)
    fail(lambda:c.role_maps(dup),"duplicate vertex role")
    sign=deepcopy(p)
    sign["gaps"][1][0][0]=0
    fail(lambda:c.role_maps(sign),"exact signed class direction")
    wrong_sign=equal_pair(1)
    wrong_sign["gaps"][1][1][0]=1
    _,ranges,top=c.actual(wrong_sign,[0,0],[[],[]])
    require(not valid(ranges,top),"well-formed but incorrect signed orientation")
    fail(lambda:c.actual(p,[-1],[[0]]),"exact word and parameter roster")
    fail(lambda:c.realize(p,(),[],[1]),"empty support or wrong parameter vector")
    uncoupled=equal_pair(2,True)
    for n in range(1,5):
        _,rs,top=c.actual(uncoupled,[0]*n,[[0,0]]*n)
        require(valid(rs,top),"fixed equal-baseline samples")
    _,rs,top=c.actual(uncoupled,[0],[[1,0]])
    require(not valid(rs,top),"finite equal-baseline samples miss independent growth")
    require(counts()==[6600,7812,49800,348,408,168],"exact registered arithmetic census")
    arithmetic=[]
    for columns,target,desired in (
            (((2,-2),),(2,-2),"POINT"),
            (((2,-2),),(1,-1),"RESIDUE"),
            (((1,-1),),(2,-1),"SEPARATOR"),
            (((2,-2),(3,-3)),(1,-1),"BOUNDED")):
        states=0
        reason,value=c.feasible(columns,target,state)
        totals["decisions"]+=states
        require(reason==desired,"prespecified arithmetic outcome")
        states=0
        verify_result(columns,target,reason,value,state)
        totals["independent_decisions"]+=states
        arithmetic.append([columns,target,reason,value])
    require(2*Fraction(1,2)==1,"explicit rational half witness")
    require(roster["fixture_inventory"]==list(FIXTURES),"exact fixed fixture inventory")
    totals["fixtures"]=len(FIXTURES)
    require(totals["fixtures"]<=16 and totals["decisions"]<=200_000 and
            totals["independent_decisions"]<=200_000 and
            sum(map(len,all_systems.values()))<=200_000,"preparation fixture ceilings")
    meter.write(path/"SYSTEMS.json",all_systems)
    meter.write(path/"NAMED_CERTIFICATES.json",archive)
    meter.write(path/"FIXED_AUDIT.json",dict(totals))
    meter.write(path/"ARITHMETIC.json",arithmetic)
    return dict(totals)
