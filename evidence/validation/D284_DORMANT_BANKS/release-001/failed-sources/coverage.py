"""Named reconstruction, prescribed qualification and registered chamber outcomes."""
from collections import Counter

from research.d281_sibling_inflation import model as named

from . import audit, search

require = named.require


def certificate(v,w,member,meter):
    owner=[j for j, bank in enumerate(w["banks"]) for _ in bank]
    width=[v["qbase"][j]//len(bank) for j,bank in enumerate(w["banks"]) for _ in bank]
    step=[2//len(w["banks"][j]) for j in owner]
    n=len(v["names"])
    by_label={val:member["retained"][i] for i,val in enumerate(w["labels"])}
    labels=[]
    for grow in (False,True):
        output={}
        cursor=0
        old_idx=[0]*len(w["banks"])
        plus_idx=old_idx.copy()
        for gap,group in enumerate(w["vertex"]):
            for z in group:
                j=owner[z]
                old,fresh=member["bank_leaves"][j]
                a=old_idx[j]
                b=plus_idx[j]
                block=old[a:a+width[z]]+(fresh[b:b+step[z]] if grow else [])
                for leaf in block:
                    require(leaf not in output,"fresh leaf used exactly once")
                    output[leaf]=cursor
                    cursor+=1
                old_idx[j]+=width[z]
                plus_idx[j]+=step[z] if grow else 0
                meter.charge(len(block)+1)
            if gap<n:
                output[by_label[gap]]=cursor
                cursor+=1
        phase=int(grow)
        profile=member["plus" if grow else "base"]
        labels.append(named.exact_pair(profile,output,member["digests"][phase],meter))
    return {"base":labels[0],"expanded":labels[1]}


def fixed_roster():
    names=["s:0","b:0:0","b:0:1","b:0:2","l:0:0:0","l:0:1:0","l:0:2:0","l:0:2:1"]
    base,plus=[[3,3,3]],[[5,5,5]]
    member={"key":"fixed-split","base":base,"plus":plus,"retained":names,"spine":[0],
            "bank_leaves":[[["l:0:0:1","l:0:0:2"],["l:0:0:3","l:0:0:4"]],
                           [["l:0:1:1","l:0:1:2"],["l:0:1:3","l:0:1:4"]],
                           [["l:0:2:2"],["l:0:2:3","l:0:2:4"]]],
            "digests":[[named.identity(named.original(q)) for q in (p,p[::-1])] for p in (base,plus)]}
    full={"names":names,"edges":[[0,1],[0,2],[0,3],[1,4],[2,5],[3,6],[3,7]],
          "spine":[0],"hosts":[1,2,3],"qbase":[2,2,1],"members":[member]}
    names=["s:0","b:0:0"]
    base,plus=[[0,0]],[[0,0,0,0]]
    member={"key":"fixed-sweep","base":base,"plus":plus,"retained":names,"spine":[0],
            "bank_leaves":[[["b:0:1"],["b:0:2","b:0:3"]]],
            "digests":[[named.identity(named.original(q)) for q in (p,p[::-1])] for p in (base,plus)]}
    small={"names":names,"edges":[[0,1]],"spine":[0],"hosts":[0],"qbase":[1],"members":[member]}
    return {"cases":[{"id":"fixed-split","variants":{"P":full}},{"id":"fixed-sweep","variants":{"P":small}}]}


def frozen_sweep(roster,charge):
    for case in roster["cases"]:
        case["symbolic"] = None
        for tag,v in case["variants"].items():
            w=search.sweep(v,charge)
            if w:
                case["symbolic"] = {"variant":tag,"witness":w}
                break


def reject(action,why):
    try:
        action()
    except ValueError as error:
        require(str(error)==why,"exact adverse control reason")
    else:
        raise ValueError("adverse case passed")


def fixed(roster,path,meter):
    control=roster["controls"]
    t=control["cases"][0]["variants"]["P"]
    u=control["cases"][1]["variants"]["P"]
    w={"labels":[0,7,1,6,2,5,3,4],"banks":[[3,6],[3,6],[3]],
       "vertex":[[],[],[],[0,2,4],[],[],[3,1],[],[]],
       "edge":[[],[1,2],[],[4],[3,0],[],[],[],[]]}
    require(search.affine_rows(t,w,meter.charge),"literal joint bank proof control")
    stars={"names":["r","a","b","c"],"edges":[[0,1],[0,2],[0,3]],"hosts":[1,3]}
    vals=[0,1,2,3]
    for i,p in ((0,1),(1,2)):
        local={"edges":stars["edges"],"hosts":[stars["hosts"][i]]}
        require(search.orders_for(local,vals,[(p,)],[0],meter.charge) is not None,"local positive singleton")
    require(search.orders_for(stars,vals,[(1,),(2,)],[0,1],meter.charge) is None,
            "foreign coefficient fails across locally valid banks")
    # Same-gap tokens below a host appear in reverse difference order.
    equal={"edges":[[0,1]],"hosts":[1]}
    eq=search.orders_for(equal,[0,1],[(1,1)],[0,1],meter.charge)
    require(eq and eq["edge"][0]==[1,0],"near-first order for equal gaps")
    require(search.orders_for(equal,[0,1],[(1,2)],[0,1],meter.charge) is None,"opposite-side pair")
    require(search.toposort([0,1,2],[(0,1),(1,2),(2,0)]) is None,"joint precedence cycle")
    # D281 coupled columns may cancel while each separate column fails.
    first,second=(1,-1),(-1,1)
    require(any(first) and any(second) and not any(a+b for a,b in zip(first,second,strict=True)),
            "independent directions cannot borrow another increment")
    check=[]
    for method,lim in zip((search.primary_cores,search.independent_cores),search.FIXED,strict=True):
        eng=search.Engine(meter,lim,{"core":0,"bank":0})
        result=search.attempt(u,method,eng)
        require(result["status"]=="SUPPLIED","prespecified core traversal fixture")
        check.append(result["counts"])
    sweep=search.sweep(u,meter.charge)
    require(sweep is not None,"independent extreme sweep")
    rows={}
    certs={}
    for key,v,witness in (("fixed-split",t,w),("fixed-sweep",u,sweep)):
        member=v["members"][0]
        rows[key]={"status":"SUPPLIED","variant":"P","witness":witness,"members":[member["key"]]}
        certs[key]=certificate(v,witness,member,meter)
    report=audit.verify(control,rows,certs,meter)
    bad=dict(certs)
    changed={**certs["fixed-split"],"base":[dict(v) for v in certs["fixed-split"]["base"]]}
    changed["base"][0]["digest"]="0"*64
    bad["fixed-split"]=changed
    reject(lambda:audit.verify(control,rows,bad,meter),"independently recreated archive certificate")
    wrong_members=[dict(v) for v in t["members"]]
    wrong=[list(x) for x in wrong_members[0]["bank_leaves"]]
    wrong[0]=wrong[1]
    wrong_members[0]["bank_leaves"]=wrong
    invalid={"cases":[{"id":"fixed-split","variants":{"P":t|{"members":wrong_members}}}]}
    reject(lambda:audit.verify(invalid,{"fixed-split":rows["fixed-split"]},
                               {"fixed-split":certs["fixed-split"]},meter),"actual bank parent incidence")
    meter.write(path/"DISPOSITIONS.json",rows)
    meter.write(path/"NAMED_CERTIFICATES.json",certs)
    meter.write(path/"AUDIT.json",report)
    return check


def priority(row):
    key=row["id"]
    start=("seed-016-15:A:1","seed-096-7:B:3","seed-102-7:B:3")
    return next((i for i,v in enumerate(start) if key.startswith(v+";")),3),key


def science(roster,path,meter):
    methods=(search.primary_cores,search.independent_cores)
    totals=[{"core":0,"bank":0},{"core":0,"bank":0}]
    visits=[0,0]
    classifications={}
    certs={}
    for row in sorted(roster["cases"],key=priority):
        name=row["id"]
        supplied=row["symbolic"]
        source="SYMBOLIC_SWEEP"
        tries={}
        if supplied is None:
            source="SCIENCE"
            for tag in ("P","R"):
                v=row["variants"][tag]
                entry={}
                for i,method in enumerate(methods):
                    visits[i]+=1
                    require(visits[i]<=88,"exact engine registry visits")
                    eng=search.Engine(meter,search.SCIENCE[i],totals[i])
                    run=search.attempt(v,method,eng)
                    entry[("primary","independent")[i]]=run
                    if run["status"]=="SUPPLIED":
                        require(i==0 or entry["primary"]["status"]!="EXHAUSTED","conflicting exact variants")
                        supplied={"variant":tag,"witness":run["witness"]}
                        break
                tries[tag]=entry
                if supplied:
                    break
        members=[m["key"] for m in row["variants"]["P"]["members"]]
        if supplied:
            v=row["variants"][supplied["variant"]]
            for member in v["members"]:
                key=member["key"]
                require(key not in certs,"unique supplied originals")
                certs[key]=certificate(v,supplied["witness"],member,meter)
            result={"status":"SUPPLIED","source":source,**supplied}
        else:
            complete=all(t[k]["status"]=="EXHAUSTED" for t in tries.values()
                         for k in ("primary","independent")) and len(tries)==2
            result={"status":"JOINTLY_EXHAUSTED" if complete else "INCOMPLETE"}
        classifications[name]=result|{"attempts":tries,"members":members}
    meter.write(path/"DISPOSITIONS.json",classifications)
    meter.write(path/"NAMED_CERTIFICATES.json",certs)
    report=audit.verify(roster,classifications,certs,meter)
    meter.write(path/"AUDIT.json",report)
    census=Counter(r["status"] for r in classifications.values())
    named_counts=Counter(r["status"] for r in classifications.values() for _ in r["members"])
    return {"visits":visits,"engines":totals,"census":census,"named_census":named_counts}
