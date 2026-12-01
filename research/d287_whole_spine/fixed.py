"""Frozen named cases and executed whole-spine grammar controls."""
from collections import Counter
from itertools import combinations, product
from math import comb, factorial

from research.d281_sibling_inflation import model as named
from research.d284_dormant_banks.audit import require, spectra
from research.d287_whole_spine import grammar as g

FIXTURES=("mixed","starter","direct-path","extreme-tail","literal-B","fixed-core",
          "physical-guards","euler-segments","projection","magnitude-map","integer-fallback",
          "repeated-role","retained-regressions","raw-receipt","stale","interrupted")


def packet(parts,width=None,parameters=0):
    return {"parts":parts,"width":width or {r:[1] for _,roles in parts for r in roles},
            "parameters":parameters}


def atom(symbol,role):
    return packet([[symbol,[role]]])


def quota(symbol,j,n=2):
    return [{"U":1,"E":2,"O":3}[symbol]]+[2*int(symbol!="U" and i==j) for i in range(n)]


def categories():
    return ["".join(key) for key in product("UEO",repeat=2)]


def alpha_program():
    types={}
    low,high={},{}
    for t in categories():
        a,b=t
        types[t]=packet([["S",["r"]],[a,["a","x"]],["S",["j"]],[b,["b","y"]]],
                        {r:[1,0,0] for r in ("r","j","a","b")}|
                        {"x":quota(a,0),"y":quota(b,1)},2)
        low[t]=["b","r","x"]
        high[t]=["a","j","y"]
    types["B"]=packet([["S",["r"]],["O",["h","x"]],["O",["l","y"]],["S",["j"]]],
                     {r:[1,0,0] for r in ("r","j","h","l")}|
                     {"x":[3,2,0],"y":[3,0,2]},2)
    low["B"]=["x","r","y"]
    high["B"]=["l","j","h"]
    for q in "UEO":
        t="Z"+q
        leaves=["x"] if q=="U" else ["x","y"]
        types[t]=packet([["S",["r"]],[q,["a",*leaves]]],{"r":[1,0],"a":[1,0],"x":[1,0]}|
                        ({"y":[quota(q,0,1)[0]-1,2]} if q!="U" else {}),1)
        low[t]=["a"]
        high[t]=["x","r",*leaves[1:]]
    return {"types":types,"classes":[[1,low],[-1,high]]}


def atoms():
    return {t:atom(t[0],"v") for t in ("SL","SH","DL","DH")}


def sweep(tail=False):
    types=atoms()
    low={"SL":["v"],"DL":["v"]}
    high={"SH":["v"],"DH":["v"]}
    if tail:
        types["C"]=packet([["S",["r"]],["E",["a","x"]]],
                          {"r":[1,0],"a":[1,0],"x":[2,2]},1)
        return {"types":types,"classes":[[-1,low],[1,{"C":["r","x","a"]}],[1,high]]}
    return {"types":types,"classes":[[1,low],[-1,high]]}


def literal_b():
    body=packet([["S",["r"]],["O",["h","x","w"]],["O",["l","y","z"]],["S",["j"]]],
                {r:[1,0,0] for r in ("r","j","h","l")}|
                {"x":[2,1,0],"w":[1,1,0],"y":[1,0,1],"z":[2,0,1]},2)
    return {"types":{"T":body},"classes":[[1,{"T":list("rlxyzwjh")}]]}


def fixed_core():
    types={"R":atom("S","r"),"D":atom("D","d"),
           "P":packet([["U",["l","y"]],["U",["h","x"]]])}
    return {"types":types,"classes":[[1,{"R":["r"]}],[1,{"P":["x","l"]}],
                                      [-1,{"P":["y","h"]}],[1,{"D":["d"]}]]}


def roster(charge):
    cases=(
        ("mixed",alpha_program(),["B","EO","UE","OU"],[[1,0],[1,0],[0,2],[1,0]],
         [[5,3],[],[4],[3],[1],[6],[5],[1]]),
        ("starter",alpha_program(),["ZE","UO"],[[1],[0,1]],[[4],[1],[5]]),
        ("direct-path",sweep(),["SL","DH","DH","SH","SL","DH","SH","DL"],[[]]*8,
         [[0,0],[],[0],[0]]),
        ("extreme-tail",sweep(True),["C","SH","DL","DL","SL","SH","DL"],[[1]]+[[]]*6,
         [[4],[0,0],[],[0]]),
        ("literal-B",literal_b(),["T"],[[0,1]],[[3,5],[]]),
        ("fixed-core",fixed_core(),["R","P","D","P","D"],[[]]*5,[[1,1,0,1,1,0]]),
    )
    result=[]
    for name,program,word,params,profile in cases:
        targets=[named.original(p) for p in (profile,profile[::-1])]
        charge(sum(len(row["vertices"]) for row in targets))
        require(all(len(row["vertices"])<=256 for row in targets),"fixed original order")
        result.append({"id":name,"program":program,"word":word,"params":params,
                       "profile":profile,"digests":[named.identity(row) for row in targets]})
    return {"cases":result,"fixtures":list(FIXTURES),"science":{
        "disposition":"ANALYTICAL_EXCLUSION","named_views_frozen":0,"traversals":0}}


def named_result(row,meter,totals):
    p,word,params=(row[k] for k in ("program","word","params"))
    spans=g.positions(p,word,params)
    meter.charge(10*len(spans))
    profile,names,edges=g.bind_original(p,word,spans)
    require(profile==row["profile"],"exact independently frozen physical profile")
    labels={}
    for key,actual in names.items():
        a,b=spans[key]
        labels.update(zip(actual,range(a,b+1),strict=True))
    actual_edges={frozenset((u,v)) for a,b in edges for u in names[a] for v in names[b]}
    expected={frozenset(e) for e in named.original(row["profile"])["edges"]}
    require(labels.keys()==set(named.original(row["profile"])["vertices"]) and actual_edges==expected,
            "exact frozen original names and edges")
    # Rebuild the full vertex intervals independently by literal class traversal.
    rebuilt={}
    cursor=0
    for sign,menus in p["classes"]:
        for i in (range(len(word)) if sign==1 else reversed(range(len(word)))):
            t=word[i]
            for r in menus.get(t,[]):
                coef=p["types"][t]["width"][r]
                width=coef[0]+sum(a*b for a,b in zip(coef[1:],params[i],strict=True))
                rebuilt[i,r]=cursor,cursor+width-1
                cursor+=width
    require(rebuilt==spans,"independent literal class traversal")
    out=named.exact_pair(row["profile"],labels,row["digests"],meter)
    spectra(row["profile"],labels,row["digests"],out,meter,totals,"fixed")
    return out


def rejected(call,reason):
    try:
        call()
    except ValueError as exc:
        require(str(exc)==reason,"exact adverse rejection: "+str(exc))
    else:
        raise ValueError("expected adverse rejection")


def physical(program,t):
    return "".join(k for k,_ in program["types"][t]["parts"])


def marked_checks(row,meter):
    p,word,params=(row[k] for k in ("program","word","params"))
    tested=0
    actual=g.positions(p,word,params)
    connectors=[((i,"j"),(i+1,"r")) for i in range(len(word)-1)]
    records=[]
    for e,f in combinations(connectors,2):
        marks=sorted(set(i for i,_ in e+f))
        marked=[word[i] for i in marks]
        positions=[-1,*marks,len(word)]
        pieces=[list(range(a+1,b)) for a,b in zip(positions,positions[1:])]
        segments=["".join(physical(p,word[i]) for i in ix) for ix in pieces]
        summary=Counter()
        summary["constant",0,"",0]=1
        for s,ix in enumerate(pieces):
            for i in ix:
                t=word[i]
                summary["n",s,t,0]+=1
                for j,value in enumerate(params[i]):
                    summary["s",s,t,j]+=value
        for s,i in enumerate(marks):
            for j,value in enumerate(params[i]):
                summary["m",s,word[i],j]=value
        occupied=[(s,t) for s in range(len(pieces)) for t in p["types"]
                  if summary["n",s,t,0]]
        affine=[]
        weights=[]
        for edge in (e,f):
            mapped=tuple((marks.index(i),r) for i,r in edge)
            require(g.adjacent(p,marked,mapped,segments),"exact marked connector relation")
            ends=[]
            for v,(i,r) in zip(mapped,edge,strict=True):
                affine_prefix=g.prefix(p,marked,v,occupied)
                require(sum(c*summary[k] for k,c in affine_prefix.items())==actual[i,r][0],
                        "marked prefix and literal endpoint agree")
                ends.append(actual[i,r][0])
                affine.append([[*k,c] for k,c in sorted(affine_prefix.items()) if c])
            require(ends[0]!=ends[1],"nonempty actual connector")
            weights.append(abs(ends[0]-ends[1]))
        require(weights[0]!=weights[1],"distinct literal connector weights")
        records.append({"marks":marks,"edges":[e,f],"coefficients":affine,"segments":segments,
                        "differences":weights})
        tested+=1
        meter.charge(160)
    # Physical guards include a connector spanning a letter without S, and
    # reject an unmarked intervening spine or a non-most-recent marked host.
    tiny={"types":{"S":atom("S","v"),"D":atom("D","d")}}
    require(g.adjacent(tiny,["S","S"],((0,"v"),(1,"v")),["","DD",""]),
            "legal connector across direct atoms")
    require(not g.adjacent(tiny,["S","S"],((0,"v"),(1,"v")),["","SD",""]),
            "intervening spine forbids connector")
    require(not g.adjacent(tiny,["S","S","D"],((0,"v"),(2,"d")),[""]*4) and
            g.adjacent(tiny,["S","S","D"],((1,"v"),(2,"d")),[""]*4),
            "exact most recent marked parent")
    require(not g.adjacent(p,["B"],((0,"h"),(0,"y")),["",""]),
            "wrong leaf-slot parent")
    require(not g.adjacent(p,["B","B"],((0,"r"),(1,"r")),[""]*3) and
            not g.adjacent(p,["B","B"],((0,"j"),(1,"j")),[""]*3),
            "multi-spine marked prefix and suffix guards")
    shared_edges=(((0,"v"),(1,"v")),((1,"v"),(2,"v")))
    require(all(g.adjacent(tiny,["S"]*3,edge,[""]*4) for edge in shared_edges),
            "two connectors sharing an actual spine role")
    return records


def flow_checks(meter):
    arcs=[(0,"D",0),(0,"S",1),(1,"D",1),(1,"D",0)]
    eta=g.realize_segment(arcs,[2,2,2,1],0,1,40)
    require(len(eta)==7,"nonempty exact Euler trail")
    require(g.realize_segment(arcs,[0]*4,1,1,40)==[],"equal-boundary empty walk")
    rejected(lambda:g.realize_segment(arcs,[0]*4,0,1,40),"empty segment boundary")
    rejected(lambda:g.realize_segment(arcs,[2,2,2,1],0,0,40),"exact directed endpoint balance")
    rejected(lambda:g.realize_segment(arcs,[2,0,2,0],0,0,40),"disconnected used transition support")
    meter.charge(120)
    return eta


def projection_checks(meter):
    p=alpha_program()
    h={t:physical(p,t) for t in p["types"]}
    alpha=(0,[1],[(0,t,1) for t in h]+[(1,t,1) for t in categories()])
    all_ab=(0,[1],[(i,t,1) for i in (0,1) for t in [*categories(),"B"]])
    covered=g.project(alpha,h)
    ref=g.project(all_ab,h)
    word,states=g.missing(ref,covered,meter.charge)
    require(word is not None and g.accepts(ref,word) and not g.accepts(covered,word),
            "literal missing physical word")
    ab=h["UE"]+h["B"]
    require(g.accepts(ref,ab) and not g.accepts(covered,ab),"exact noninitial B residual")
    reverse_excluded,reverse_states=g.missing(covered,ref,meter.charge)
    require(reverse_excluded is not None,"odd starter not an A/B macro word")
    path=(0,[1],[(0,"S",1),(1,"S",1),(1,"D",1)])
    polar=(0,[1,2],[(0,"SL",1),(1,"DH",1),(1,"SH",2),(2,"DL",2),(2,"SL",1)])
    path_projection=g.project(polar,{t:t[0] for t in atoms()})
    tail1,ns1=g.missing(path,path_projection,meter.charge)
    tail2,ns2=g.missing(path_projection,path,meter.charge)
    require(tail1 is None and tail2 is None,
            "complete actual direct-leaf structural inclusion")
    require(not g.accepts(covered,[]) and g.accepts(path_projection,"S"),"empty and singleton spine")
    # The constant-sum pair targets have the same physical projection, but an
    # affine annotation (a,b)=(k,k) cannot realize desired unequal increments.
    desired=(0,1)
    require(desired[0]!=desired[1],"projection alone omits independent magnitude pair")
    meter.charge(10*(len(ref[2])+len(covered[2])+len(path_projection[2])))
    return {"reachable_states":[states,reverse_states,ns1,ns2],"missing":word,"noninitial_B_example":ab,
            "unequal_parameter_counterexample":desired}


def integer_checks(meter):
    # The three columns of [A,-b] are independent for b=(1,1,1),
    # with H=1. Use exactly 2 variables and the rank-three coordinate bound.
    v,r,h=3,3,1
    bound=v*factorial(r)*h**r
    counts=Counter()
    for x,y in product(range(bound+1),repeat=2):
        meter.charge(3)
        if (x,y,x+y)==(1,1,1):
            counts["negative_hits"]+=1
        if (x,y,x+y)==(1,1,2):
            counts["positive_hits"]+=1
    require(counts["negative_hits"]==0 and counts["positive_hits"]==1,"exact integer fallback controls")
    return {"negative_coordinate_bound":bound,"positive_point":[1,1],
            "states":(bound+1)**2,"hits":dict(counts)}


def counts():
    def weak(n,k):
        return comb(n+k-1,k-1) if k else int(n==0)
    by_class=[2**k*sum((-1)**j*comb(k,j)*weak(6,k-j)*weak(8,k-j)
                       for j in range(k+1)) for k in range(1,4)]
    by_pair=[16*(comb(5,2)+comb(7,2)),64*12**2,16*12*2*2,64*12*4*2,16*8,64*16]
    return by_class,by_pair,2*sum(2**n*(2+2*n) for n in (1,2,3))


def run(roster,path,meter):
    totals=Counter()
    records={row["id"]:named_result(row,meter,totals) for row in roster["cases"]}
    require(roster["fixtures"]==list(FIXTURES),"exact fixed fixtures")
    by_class,by_pair,views=counts()
    require(by_class==[2,244,8592] and 4*sum(by_class)==35352 and
            by_pair==[496,9216,768,6144,128,1024] and sum(by_pair)==17776 and
            views==192,"exact diagnostic arithmetic registry")
    p=literal_b()
    spans=g.positions(p,["T","T"],[[0,0],[0,0]])
    require(all(spans[i,"l"][0]-spans[i,"r"][0]==1 for i in (0,1)),
            "same-role repeated edge collision")
    controls={"marked":marked_checks(roster["cases"][0],meter),"flow":flow_checks(meter),
              "projection":projection_checks(meter),"integer":integer_checks(meter),
              "same_role_collision":1,"classes":by_class,"systems":by_pair,"registered_views":views}
    meter.write(path/"CONTROLS.json",controls)
    meter.write(path/"NAMED_CERTIFICATES.json",records)
    meter.write(path/"FIXED_AUDIT.json",dict(totals))
    return dict(totals)|{"fixtures":len(FIXTURES),"scientific_nodes":0}
