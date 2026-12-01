"""Prespecified controls and audited packet dispositions."""
from collections import Counter

from research.d283_affine_attachments import model as d283
from research.d284_dormant_banks import search as d284

from . import audit, model as m, search


def rejected(action,reason):
    try:
        action()
    except ValueError as e:
        m.require(str(e)==reason,"exact adverse check: "+str(e))
    else:
        raise ValueError("known adverse input passed")


def frozen_deductions(r,meter):
    result={}
    for c in r["cases"]:
        key=c["id"]
        if len(c["kind"])==1:
            result[key]={"status":"ANALYTICAL_EXCLUSION","source":"SINGLE_ARM_PRIORITY_CLASSES"}
        elif key=="S/UU":
            result[key]={"status":"ANALYTICAL_EXCLUSION","source":"UNIT_PAIR_SINGLETON_CORE"}
        else:
            w=m.symbolic(c,meter.charge)
            if w:
                result[key]={"status":"SUPPLIED","source":"ODD_PAIR_INTERVALS","witness":w}
    m.require(len(result)==22,"exact pre-release supplied and excluded deductions")
    return result


def fixed(r,path,meter):
    fixture=r["controls"]
    positive,negative,odd=fixture["cases"]
    w=m.symbolic(positive,meter.charge)
    slope=m.symbolic(odd,meter.charge)
    rows={"fixed-direct":{"status":"SUPPLIED","witness":w},
          "fixed-negative":{"status":"ANALYTICAL_EXCLUSION","source":"SINGLE_ARM_PRIORITY_CLASSES"},
          "fixed-odd-pair":{"status":"SUPPLIED","witness":slope}}
    cert={"fixed-direct":m.certificates(positive,w,meter),"fixed-odd-pair":m.certificates(odd,slope,meter)}
    tested=[]
    for i,lim in enumerate(search.FIXED):
        total=dict.fromkeys(search.KEYS,0)
        first=search.attempt(positive,search.Engine(meter,lim,total,bool(i)))
        second=search.attempt(negative,search.Engine(meter,lim,total,bool(i)))
        m.require(first["status"]=="SUPPLIED" and second["status"]=="EXHAUSTED","fixed known traversal outcomes")
        # A pair word can pass both local order checks and still pull back cyclically.
        test=search.Engine(meter,lim,total,bool(i))
        m.require(search.triple_order([0,1,2],[0,1,3,2,4,5],0,3,test) is None,
                  "coherent pair words alone need not repeat")
        tested.append(total)
    known=fixture["heterogeneous"]
    label={"s:0":1,"b:0:0":4,"b:0:1":3,"l:0:0:0":0,"l:0:1:0":2}
    heterogeneous=m.named.exact_pair(known["profile"],label,known["digests"],meter)
    for index,expected in enumerate(([1,0,2],[0,1,2])):
        # Explicitly bind the retained actual root, center and one terminal.
        vals=[label["s:0"], label[f"l:0:{index}:0"], label[f"b:0:{index}"]]
        ranks=[sorted(vals).index(v) for v in vals]
        m.require(ranks==list(expected) and sorted((abs(ranks[0]-ranks[2]),abs(ranks[1]-ranks[2])))==[1,2],
                  "both prescribed heterogeneous local projections")

    cycles=[]
    for target,t in zip(fixture["cycle"],(3,4,2),strict=True):
        a,b=target["profile"][0]
        top=a+b+2
        lower=top-t
        right=[t*j for j in range(1,b+1)]
        left=sorted(set(range(1,top))-{lower,*right})
        m.require(len(left)==a,"exact forced-cycle leaf bands")
        values={"s:0":0,"b:0:0":top,"b:0:1":lower}
        values.update({f"l:0:0:{i}":v for i,v in enumerate(left)})
        values.update({f"l:0:1:{i}":v for i,v in enumerate(right)})
        cycles.append(m.named.exact_pair(target["profile"],values,target["digests"],meter))
    m.require(cycles[0][0]["labels"]["l:0:1:3"]<cycles[0][0]["labels"]["l:0:0:8"]
              and cycles[1][0]["labels"]["l:0:0:8"]<cycles[1][0]["labels"]["b:0:1"]
              and cycles[2][0]["labels"]["b:0:1"]<cycles[2][0]["labels"]["l:0:0:3"],
              "actual heterogeneous pair precedence triangle")
    star={"edges":[[0,1],[0,2],[0,3]],"hosts":[1,3]}
    for g,p in enumerate((1,2)):
        small={"edges":star["edges"],"hosts":[star["hosts"][g]]}
        m.require(d284.orders_for(small,[0,1,2,3],[(p,)],[0],meter.charge),"retained valid local bank")
    m.require(d284.orders_for(star,[0,1,2,3],[(1,),(2,)],[0,1],meter.charge) is None,
              "retained D284 foreign coefficient rejection")

    # Exercise the actual old coupled row interface, with its named retained M-run.
    old=d283.old.template("fixed-coupled",[[1],[1],[1],[1]],6,split=False)
    old["leaf_at_edge"]=d283.leaf_edges(old)
    vals={"s:0":1,"s:1":10,"s:2":4,"s:3":7,"b:0:0":11,"b:1:0":2,"b:2:0":8,"b:3:0":5,
          "slot:0:0":0,"slot:1:0":9,"slot:2:0":3,"slot:3:0":6}
    word=sorted(range(len(old["names"])),key=lambda v:vals[old["names"][v]])
    starts=d283.old.starts_for(word,old["widths"])
    rank=sorted(range(len(old["edges"])),key=lambda v:d283.old.blocks(old,starts,old["widths"])[v])
    x=d283.slope_vector(len(word),(9,10),(2,0))
    y=d283.slope_vector(len(word),(9,10),(0,2))
    m.require(d283.equations(old,word,rank,old["widths"])
              and d283.equations(old,word,rank,m.add(x,y),constant=0)
              and not any(d283.equations(old,word,rank,v,constant=0) for v in (x,y)),
              "retained D281 coupled program fails isolated growth")
    meter.charge(160)

    report=audit.verify(fixture,rows,cert,meter) | audit.verify_fixed_extras(
        fixture,{"heterogeneous":heterogeneous,"cycles":cycles},meter)
    altered=dict(rows)
    bad=dict(slope)
    bad["triple"]=[2 if v==4 else v for v in slope["triple"]]
    altered["fixed-odd-pair"]={"status":"SUPPLIED","witness":bad}
    try:
        audit.verify(fixture,altered,cert,meter)
    except ValueError:
        pass
    else:
        raise ValueError("duplicated structural identity was not rejected")
    corrupt={k:v for k,v in cert.items()}
    corrupt["fixed-odd-pair"]=[dict(q) for q in cert["fixed-odd-pair"]]
    corrupt["fixed-odd-pair"][0]["base"]=[dict(v) for v in cert["fixed-odd-pair"][0]["base"]]
    corrupt["fixed-odd-pair"][0]["base"][0]["digest"]="0"*64
    rejected(lambda:audit.verify(fixture,rows,corrupt,meter),"independently recreated archive certificate")
    actual=dict(cert["fixed-odd-pair"][0]["base"][0])
    assigned=actual["labels"].copy()
    a,b="l:0:0:0","l:0:1:0"
    assigned[a],assigned[b]=assigned[b],assigned[a]
    corrupt["fixed-odd-pair"][0]["base"][0]=actual|{"labels":assigned}
    rejected(lambda:audit.verify(fixture,rows,corrupt,meter),"independently recreated archive certificate")
    base={"edges":[[0,1]],"hosts":[1]}
    m.require(d284.orders_for(base,[0,1],[(1,1)],[0,1],meter.charge) is not None,
              "retained formal zero-width same-gap bank")
    meter.write(path/"DISPOSITIONS.json",rows)
    meter.write(path/"NAMED_CERTIFICATES.json",cert)
    meter.write(path/"AUDIT.json",report)
    meter.write(path/"FIXED_EXTRA.json",{"heterogeneous":heterogeneous,"cycles":cycles})
    return tested


def priority(case):
    if case["id"] in {"S/EE","S/EO","S/OO"}:
        return (0,case["id"])
    return (1 if case["K"]==3 and case["host"]==1 else 2,case["id"])


def science(r,deductions,path,meter):
    rows={}
    certificates={}
    totals=[dict.fromkeys(search.KEYS,0) for _ in range(2)]
    visits=[0,0]
    for c in sorted(r["cases"],key=priority):
        key=c["id"]
        if key in deductions:
            row=deductions[key]|{"attempts":{}}
        else:
            attempts={}
            row=None
            for i,method in enumerate(("primary","independent")):
                visits[i]+=1
                eng=search.Engine(meter,search.SCIENCE[i],totals[i],bool(i))
                result=search.attempt(c,eng)
                attempts[method]=result
                if result["status"]=="SUPPLIED":
                    m.require(not i or attempts["primary"]["status"]!="EXHAUSTED",
                              "conflicting exact independent results")
                    row={"status":"SUPPLIED","source":"SCIENCE","witness":result["witness"]}
                    break
            if row is None:
                row={"status":"JOINTLY_EXHAUSTED" if all(x["status"]=="EXHAUSTED"
                                                           for x in attempts.values()) else "INCOMPLETE"}
            row["attempts"]=attempts
        if row["status"]=="SUPPLIED":
            certificates[key]=m.certificates(c,row["witness"],meter)
        rows[key]=row
    report=audit.verify(r,rows,certificates,meter)
    meter.write(path/"DISPOSITIONS.json",rows)
    meter.write(path/"NAMED_CERTIFICATES.json",certificates)
    meter.write(path/"AUDIT.json",report)
    return {"engine_counts":totals,"case_visits":visits,
            "census":Counter(x["status"] for x in rows.values()),
            "sources":Counter(x["source"] for x in rows.values() if x["status"]=="SUPPLIED")}
