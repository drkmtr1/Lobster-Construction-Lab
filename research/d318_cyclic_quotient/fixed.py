"""Disjoint executed D318 mathematical and lifecycle controls."""
from copy import deepcopy
from itertools import product

from lcl.verify import verify_certificate, verify_graph
from research.d310_core_edge_split.cohort import graph
from research.d311_global_release import admission
from research.d314_mirror import audit as direct
from research.d314_mirror import model as mirror
from research.d318_cyclic_quotient import audit, cohort, cyclic, model, search, source


def placement(row,op,g,shifts,budget):
    base,blocks = cyclic.components(row,op,g,budget)
    x,records,exchanges = {},[],[]
    for b in blocks:
        budget.charge(30+18*len(b["names"]))
        h = shifts.get(b["names"][0],0)
        slots = {v:(base[v]+h)%len(g) for v in b["names"]}
        literal = cyclic.is_literal(b["names"],base,slots)
        records.append(dict(sign=1,shift=h,slots=slots,literal=literal))
        x.update(slots)
        exchanges.extend(d for u,v,d in b["edges"] if abs(slots[u]-slots[v])!=d)
    return dict(maps=records,indices=x,exchanges=sorted(exchanges))


def exercise(frozen,meter,folder):
    rows = {r["id"]:r for r in frozen["rows"]}
    checks = []
    budget = model.Budget(meter)

    def check(ok,name):
        meter.charge(11)
        if not ok:
            raise ValueError(name)
        checks.append(name)

    def refuse(fn,phrase):
        try:
            fn()
        except ValueError as err:
            check(phrase in str(err),"expected refusal: "+phrase)
        else:
            raise ValueError("adverse accepted: "+phrase)

    for row in rows.values():
        cohort.inspect(row,meter.charge)
    row = rows["Fsingle"]
    meter.named += 1
    check(verify_certificate(row["original"],{"s":0},row["original_digest"])["valid"],"singleton original boundary")
    for key in ("Fedge","Feven"):
        result = search.execute(rows[key],meter)
        check(any(f["I"]["status"]=="PROVISIONAL_POSITIVE" for f in result["frames"]),
              "independent fresh ordinary quotient and even literal supply "+key)

    row = rows["Fclaw"]
    pairs = [("u","h"),("v1","b1"),("v2","b2")]
    state = mirror.from_matching(row,pairs,budget)
    direct_state = direct.unpack(row,pairs,budget)
    op = source.quotient(row,state,dict(u=1,h=0,b1=0,b2=0),budget)
    audit.verify_map(row,direct_state,op,budget)
    pair = op["psi"]
    A = {pair["h"]:0,pair["b1"]:2,pair["b2"]:3,pair["z"]:1}
    B = {pair["h"]:0,pair["b1"]:1,pair["b2"]:3,pair["z"]:2}
    audit.certify_source(op,A,budget)
    audit.certify_source(op,B,budget)
    shifts = {"u":3,"b1":2,"v1":3,"v2":3}
    good = placement(row,op,A,shifts,budget)
    cross,labels = cyclic.odd_receipt(row,op,A,good,budget)
    full = dict(labels=labels,cross=cross,reversal={row["reverse_map"][v]:6-x for v,x in labels.items()})
    audit.certify_geometry(row,op,A,good,"R",budget,full)
    check(good["exchanges"]==[1,3] and labels==dict(h=1,u=6,z=0,b1=5,v1=2,b2=3,v2=4),
          "exact Director strict circular fixture and both complementary exchanges")
    old,blocks = cyclic.components(row,op,A,budget)
    for report in good["maps"]:
        for u,v in row["original"]["edges"]:
            budget.charge(20)
            if u in report["slots"] and v in report["slots"]:
                expected = abs(old[u]-old[v])!=abs(good["indices"][u]-good["indices"][v])
                check(cyclic.signature(4,1,report["shift"],old,u,v)==expected,"literal cut signature")
    check(not list(cyclic.draw(row,op,A,"I",search.fresh(),budget)) and
          len(list(cyclic.draw(row,op,A,"R",search.fresh(),budget)))>0,
          "Director source A: no literal even geometry and circular strict supply")
    check(not list(cyclic.draw(row,op,B,"I",search.fresh(),budget)) and
          not list(cyclic.draw(row,op,B,"R",search.fresh(),budget)),
          "Director source B: complete fixed even failure in both menus")
    block = next(b for b in blocks if b["names"]==["u","z"])
    literal_maps = {tuple(opt["slots"][v] for v in block["names"])
                    for opt,_,_ in cyclic.options(4,1,block,old,"I",search.fresh(),budget)}
    directly = set()
    for sign,h in product((1,-1),range(-4,5)):
        budget.charge(20,"trials")
        slots = tuple(sign*old[v]+h for v in block["names"])
        if all(0<=v<4 for v in slots):
            directly.add(slots)
    check(literal_maps==directly,"independently literal translations/reflections all included in modular I")
    check(not cyclic.signature(2,-1,1,{"m":0,"n":1},"m","n"),"self-complementary half-weight fixed")
    one = placement(row,op,A,{"b1":2},budget)
    refuse(lambda:audit.certify_geometry(row,op,A,one,"R",budget),"base/transformed even")
    bad = deepcopy(good)
    bad["indices"]["v1"] = bad["indices"]["v2"]
    refuse(lambda:audit.certify_geometry(row,op,A,bad,"R",budget),"whole literal lane occupancy")
    refuse(lambda:audit.certify_geometry(row,op,A,placement(row,op,A,{},budget),"I",budget),
           "whole literal lane occupancy")
    invalid = deepcopy(op)
    invalid["quotient"]["edges"].append([pair["b1"],pair["b2"]])
    refuse(lambda:audit.verify_map(row,direct_state,invalid,budget),"quotient edge projection")
    wrong = deepcopy(op)
    wrong["psi"]["v1"] = pair["u"]
    refuse(lambda:audit.verify_map(row,direct_state,wrong,budget),"quotient fibers")
    refuse(lambda:audit.certify_source(op,dict.fromkeys(A,0),budget),"graceful quotient")
    meter.named += 1
    check(not verify_certificate(row["original"],dict.fromkeys(labels,0),row["original_digest"])["valid"],
          "same-target false-labeling refusal")
    meter.named += 1
    check(not verify_certificate(rows["Ffour"]["original"],labels,rows["Ffour"]["original_digest"])["valid"],
          "wrong literal original refused")

    phases = [op["phase"][b["names"][0]] for b in blocks]
    oriented = [{v:old[v] for v in b["names"]} for b in blocks]
    index = {v:i for i,b in enumerate(blocks) for v in b["names"]}
    edges = [(index[u],index[v],u,v,s) for u,v,s,q in cross]
    direct_shifts = []
    for candidate in product(range(4),repeat=len(blocks)):
        budget.charge(15+9*len(edges),"trials")
        if all((candidate[i]+candidate[j]+old[u]+old[v]-s)%4==0 for i,j,u,v,s in edges):
            direct_shifts.append(candidate)
    check(set(direct_shifts)==set(cyclic.inverse(4,phases,oriented,edges)),
          "modular inverse equals independent direct shift product")
    refuse(lambda:cyclic.inverse(4,phases,oriented,edges+[edges[0]]),"not a tree")
    sums = [1,1]
    proposed = [3,1]
    offsets = [{"b":0,"c":1},{"a":0},{"d":1}]
    adverse_edges = [(0,1,"b","a",3),(0,2,"c","d",1)]
    check((0,1,1) in cyclic.inverse(2,[0,1,1],offsets,adverse_edges) and
          {cyclic.fold(s,3) for s in proposed}=={0,1} and
          all((u-v)%2==0 for u,v in zip(sums,proposed,strict=True)) and
          sorted(cyclic.fold(s,3) for s in sums)==[1,1],
          "P4 congruence-only false positive with both phases full and self-complementary even 1")

    nonalpha = rows["Fnonalpha"]
    pairings = [(v,nonalpha["pools"][v][0]) for v in nonalpha["core"]]
    ns = mirror.from_matching(nonalpha,pairings,budget)
    op2 = source.quotient(nonalpha,ns,{"h":0,"p1":1,"p2":1,"p3":1},budget)
    p2 = op2["psi"]
    g2 = {p2[u]:x for u,x in {"h":1,"p1":6,"p2":5,"p3":3,
          "leaf:p1:2":0,"leaf:p2:2":2,"leaf:p3:2":4}.items()}
    audit.certify_source(op2,g2,budget)
    audit.certify_geometry(nonalpha,op2,g2,placement(nonalpha,op2,g2,{},budget),"I",budget)
    check(len(op2["quotient"]["edges"])==6,"supplied non-alpha subdivided claw exact even geometry")
    F0 = {"I1":["x0"],"I2":["x1","x2"],"I3":["x3"]}
    F1 = {"J1":["y0","y1"],"J2":["y2","y3"]}
    paired = [("x0","y0"),("x1","y1"),("x2","y2"),("x3","y3")]
    ports = {v:f"e{i}" for i,uv in enumerate(paired) for v in uv}
    owner = {v:C for C,vertices in (F0|F1).items() for v in vertices}
    overlay = graph(owner.values(),[(owner[x],owner[y]) for x,y in paired])
    overlay["vertices"] = sorted(set(overlay["vertices"]))
    glued = graph(sorted(set(ports.values())),
                  [(ports[x],ports[y]) for x,y in [("x1","x2"),("y0","y1"),("y2","y3")]])
    check(verify_graph(overlay)["valid"] and verify_graph(glued)["valid"] and
          {frozenset(e) for e in glued["edges"]}=={frozenset(("e0","e1")),frozenset(("e1","e2")),
                                                   frozenset(("e2","e3"))},
          "actual incidence-port pairing and exact glued overlay edges")

    class Refusal(model.Budget):
        def charge(self,n=1,key=None):
            if self.phase=="I" and key=="trials":
                raise model.Capped("I_fixed_control",True)
            super().charge(n,key)

    capped = search.execute(rows["Ffour"],meter,Refusal)
    check(capped["frames"][0]["I"]["status"]=="INCOMPLETE" and
          capped["frames"][0]["R"]["status"]!="UNVISITED",
          "local I refusal preserves interruption with separate R eligible")
    check("unstable input" in admission.controls(folder/"publication-controls",meter),
          "closed-file atomic nonreplacement and unstable input refusal")
    return dict(controls=len(checks)+len(rows),checks=checks,science_starts=0)
