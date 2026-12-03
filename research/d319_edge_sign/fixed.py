"""Disjoint named control invocations and exact historical exclusion readback."""
from copy import deepcopy
from itertools import permutations, product

from lcl.verify import verify_certificate
from research.d311_global_release import admission
from research.d314_mirror import model as mirror
from research.d318_cyclic_quotient import source
from research.d319_edge_sign import audit, cohort, model, search, signs


def operand(row,pairs,counts,vertices,budget):
    state = mirror.from_matching(row,pairs,budget)
    op = source.quotient(row,state,counts,budget)
    g = {op["psi"][u]:value for u,value in vertices.items()}
    base = {u:g[op["psi"][u]] for u in row["original"]["vertices"]}
    phase = op["phase"]
    classes = [[u,v,phase[u],abs(base[u]-base[v])] for u,v in row["original"]["edges"] if phase[u]==phase[v]]
    record = dict(row=row,frame=0,g=g,base=base,classes=classes,operand=op,science=True,F=True)
    audit.check_source(record,budget.charge)
    return record


def exercise(frozen,meter,folder,extreme):
    rows = {row["id"]:row for row in frozen["rows"]}
    checks = []
    b = model.Budget(meter,"H")

    def check(ok,name):
        meter.charge(9)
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
    singleton = rows["Fsingle"]
    check(verify_certificate(singleton["original"],{"s":0},singleton["original_digest"])["valid"],
          "literal singleton")
    meter.named += 1
    row = rows["Fstrict"]
    record = operand(row,[("a","h")],{"a":2,"h":2},{"a":0,"b":1,"d":2,"j":3,"k":4},b)
    director = dict(indices=dict(a=0,b=1,d=3,e=2,f=4,h=0,j=2,k=4,u=1,v=3))
    checked = audit.certify(record,director,"F",b)
    check(checked["classification"]=="H" and checked["exchanges"]==[2,3] and
          checked["labels"]==dict(a=0,b=2,d=6,e=4,f=8,h=9,j=5,k=1,u=7,v=3) and
          len([x for x in checked["components"] if not x["circular"]])==2,
          "Director strict edge-sign control and both complementary exchanges")
    searched = search.execute(record,"H",meter)
    arbitrary = search.execute(record,"F",meter)
    check(searched["status"]==arbitrary["status"]=="PROVISIONAL_POSITIVE" and
          searched["audit"]["classification"]=="H","executed H pivot and independent F searches on disjoint control")
    bad_receipt = deepcopy(searched["raw_positive"])
    changed = next(item for item in bad_receipt["geometry"] if item["signs"])
    changed["signs"][0] *= -1
    refuse(lambda:audit.certify(record,bad_receipt,"H",b),"independent signed edge receipt")
    block = next(c for c in signs.layout(record,b) if c["root"]=="a")
    literal,strict = signs.options(block,5,0,b,dict(internal_collisions=0,short_overflow=0,pair_rejections=0))
    names = block["names"]
    got = {tuple(a["indices"][u] for u in names) for a,_,_ in literal+strict}
    direct = set()
    affine = set()
    for coords in permutations(range(5),len(names)):
        b.charge(36,"trials")
        x = dict(zip(names,coords,strict=True))
        if all(abs(x[u]-x[v]) in (d,5-d) for u,v,_,d in block["edges"]):
            direct.add(coords)
        if any(all((x[u]-x["a"]-orientation*(record["base"][u]-record["base"]["a"]))%5==0 for u in names)
               for orientation in (-1,1)):
            affine.add(coords)
    check(got==direct and len(got)==len(literal)+len(strict),
          "both-sign local placements equal literal direct permutations")
    check(affine=={tuple(a["indices"][u] for u in names) for a,_,_ in literal} and bool(strict),
          "all D318 component maps included, distinct strict extensions")
    one = dict(indices=director["indices"]|{"j":3,"v":2})
    refuse(lambda:audit.certify(record,one,"F",b),"actual complementary exchanges")
    clash = dict(indices=director["indices"]|{"d":1})
    refuse(lambda:audit.certify(record,clash,"F",b),"actual lane inventory")
    wrong_rev = deepcopy(record)
    wrong_rev["row"]["reverse_digest"] = "0"*64
    refuse(lambda:audit.certify(wrong_rev,director,"F",b),"unchanged original/reversal checker")
    wrong_orig = deepcopy(record)
    wrong_orig["row"]["original_digest"] = "0"*64
    refuse(lambda:audit.certify(wrong_orig,director,"F",b),"unchanged original/reversal checker")

    row = rows["Fodd"]
    paired = [("p",row["pools"]["p"][0]),("q",row["pools"]["q"][0])]
    z = row["pools"]["q"][1]
    odd = operand(row,paired,dict(p=0,q=1),{"p":1,"q":0,z:2},b)
    positive = audit.certify(odd,dict(indices=odd["base"]),"F",b)
    check(positive["classification"]=="I","odd case with physical short lane and retained singleton")
    overflow = dict(indices=odd["base"]|{paired[0][1]:2})
    refuse(lambda:audit.certify(odd,overflow,"F",b),"actual lane inventory")

    row = rows["Ffour"]
    a,z = row["pools"]["p"][0],row["pools"]["q"][0]
    pair = operand(row,[("p",a),("q",z)],dict(p=0,q=0),{"p":0,"q":1},b)
    block2 = next(v for v in signs.layout(pair,b) if len(v["names"])==2)
    uniform,mixed = signs.options(block2,2,0,b,dict(internal_collisions=0,short_overflow=0,pair_rejections=0))
    check(len(uniform)==2 and mixed==[] and all(t[0]["signs"]==[1] for t in uniform),
          "self-complementary sign deduplication")
    offsets = [{"p":0,"q":1},{a:0},{z:1}]
    edges = [(0,1,"p",a,3),(0,2,"q",z,1)]
    actual = set(signs.modular_inverse(2,[0,1,1],offsets,edges))
    direct = {v for v in product(range(2),repeat=3) if (v[0]+v[1])%2==1 and (v[0]+v[2])%2==1}
    check(actual==direct and (0,1,1) in actual,"inverse against small direct modular anchor oracle")
    refuse(lambda:audit.certify(pair,dict(indices={"p":0,"q":1,a:1,z:0}),"F",b),"literal odd folded ranks")
    row = rows["Fedge"]
    sole = operand(row,[("a","b")],{},{"a":0},b)
    check(audit.certify(sole,dict(indices=sole["base"]),"F",b)["differences"]==[[1],[1]],
          "single edge with empty even ownership and singleton components")

    verified = audit.check_source(extreme,b.charge)
    owners = [x for x in verified["owned_halfweights"] if x[3] in (1,9)]
    excluded = signs.extreme_exclusion(extreme)
    check(extreme["row"]["id"]=="H6" and len(owners)==2 and all(x[2]==1 for x in owners) and
          excluded==owners and not extreme["science"],"H6/3 historical source custody and symbolic exclusion only")

    class Refused(model.Budget):
        def charge(self,n=1,key=None):
            if key=="trials":
                raise model.Capped("fixed prospective trial refusal")
            super().charge(n,key)
    stopped = search.execute(pair,"H",meter,Refused)
    check(stopped["status"]=="INCOMPLETE" and stopped["interrupted"]["counts"]["trials"]==0,
          "prospective H refusal with exact stopped trial prefix")
    check("unstable input" in admission.controls(folder/"publication-controls",meter),
          "closed-file atomic nonreplacement and unstable input refusal")
    return dict(checks=checks,fixture_invocations=len(rows)+1,science_starts=0)
