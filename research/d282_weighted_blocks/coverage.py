"""Known fixtures and bounded, map-preserving representative investigation."""
from collections import Counter

from research.d281_sibling_inflation import model as named
from . import model as m, search


def order_for(t, assigned):
    m.require(set(t["names"])==set(assigned),"exact fixed slot names")
    return sorted(range(len(t["names"])),key=lambda i:assigned[t["names"][i]])


def rejected(action, reason):
    try:
        action()
    except ValueError as e:
        m.require(str(e)==reason,"known contracted adverse control")
    else:
        raise ValueError("invalid fixed control passed")


def fixed(roster,path,meter):
    ctl=roster["controls"]
    t=ctl["weighted"]
    values={"s:0":0,"b:0:0":6,"b:0:1":3,"slot:0:0":7,"slot:1:0":1,"slot:2:0":4,"slot:2:1":5}
    order=order_for(t,values)
    compact=m.starts_for(order,[1]*len(order))
    weights=sorted(x for x,_ in m.blocks(t,compact,[1]*len(order)))
    m.require(weights==[1,2,2,4,5,6],"exact nongraceful unit compression")
    records={"weighted":m.certificate(t,order,[],meter)}

    direct=ctl["direct"]
    a,b=direct["groups"][0][1]
    records["direct"]=m.certificate(direct,[0,a,b],[[a,2,b,0]],meter)
    rejected(lambda:m.check_map(direct,direct,[0,b,a],meter.charge),"exact slot colors and widths")
    rejected(lambda:m.certificate(direct,[0,a,a],[[a,2,b,0]],meter),"exact slot order")

    opposite=ctl["opposite"]
    values={"s:0":0,"s:1":6,"b:0:0":7,"b:1:0":1,"slot:0:0":3,"slot:0:1":5,"slot:1:0":2,"slot:1:1":4}
    op=order_for(opposite,values)
    edges=m.blocks(opposite,m.starts_for(op,opposite["widths"]),opposite["widths"])
    edge_order=sorted(range(len(edges)),key=lambda i:edges[i][0])
    slopes=m.local_directions(opposite,op,edge_order,meter.charge)
    m.require(slopes and slopes[0][1::2]==[1,1],"actual opposite pair")
    x,y=opposite["groups"][0][1]
    rejected(lambda:m.certificate(opposite,op,[[x,2,y,0],slopes[1]],meter),"exact independent slope")
    wrong=list(range(len(op)))
    j=opposite["groups"][1][1][0]
    wrong[x],wrong[j]=wrong[j],wrong[x]
    rejected(lambda:m.check_map(opposite,opposite,wrong,meter.charge),"exact slot incidence map")
    records["opposite"]=m.certificate(opposite,op,slopes,meter)

    t=ctl["coupled"]
    vals={"s:0":1,"s:1":10,"s:2":4,"s:3":7,"b:0:0":11,"b:1:0":2,"b:2:0":8,"b:3:0":5,
          "slot:0:0":0,"slot:1:0":9,"slot:2:0":3,"slot:3:0":6}
    order=order_for(t,vals)
    widths=t["widths"]
    starts=m.starts_for(order,widths)
    e=m.blocks(t,starts,widths)
    rank=sorted(range(len(e)),key=lambda i:e[i][0])
    m.require(m.fits_in_order(e,rank),"coupled fixed baseline")
    big=widths.copy()
    for _,group,marked in t["groups"]:
        if marked:
            v=group[0]
            singleton=widths.copy()
            singleton[v]+=2
            m.require(not m.fits_in_order(m.blocks(t,m.starts_for(order,singleton),singleton),rank),
                      "pure growth fails at coupled port")
            big[v]+=2
    step=m.starts_for(order,big)
    m.require(m.fits_in_order(m.blocks(t,step,big),rank),"exact certified coupled result")
    records["coupled"]={"order":order,"edge_order":rank,"widths":big,
                         "base":named.exact_pair(t["base"],m.label_actual(t,starts,widths,t["base"]),t["digests"][0],meter),
                         "expanded":named.exact_pair(t["plus"],m.label_actual(t,step,big,t["plus"]),t["digests"][1],meter)}
    checks=[]
    for method,limits in zip((search.primary,search.independent),search.FIXED,strict=True):
        engine=search.Engine(meter,limits)
        r=engine.run(method,direct)
        m.require(r["status"]=="SUPPLIED","fixed prescribed positive traversal")
        m.certificate(direct,r["order"],r["directions"],meter)
        checks.append(engine.counts())
    meter.write(path/"FIXED_CERTIFICATES.json",records)
    return checks


def science(roster,path,meter):
    p=search.Engine(meter,search.INITIAL[0])
    i=search.Engine(meter,search.INITIAL[1])
    rows={}
    named_rows={}
    for bundle in roster["classes"]:
        rep=bundle["rep"]
        first=p.run(search.primary,rep)
        second=None if first["status"]=="SUPPLIED" else i.run(search.independent,rep)
        if second and second["status"]=="SUPPLIED":
            m.require(first["status"]!="EXHAUSTED","conflicting full traversal")
        witness=first if first["status"]=="SUPPLIED" else second
        status="SUPPLIED" if witness["status"]=="SUPPLIED" else (
            "JOINTLY_EXHAUSTED" if first["status"]==second["status"]=="EXHAUSTED" else "INCOMPLETE")
        rows[rep["key"]]={"status":status,"primary":first,"independent":second,
                         "members":[entry["key"] for entry,_ in bundle["members"]]}
        if status!="SUPPLIED":
            continue
        for entry, mapping in bundle["members"]:
            m.check_map(rep,entry,mapping,meter.charge)
            order=[mapping[v] for v in witness["order"]]
            dirs=[[mapping[a],x,mapping[b],y] for a,x,b,y in witness["directions"]]
            named_rows[entry["key"]]=m.certificate(entry,order,dirs,meter)
    meter.write(path/"CLASS_DISPOSITIONS.json",rows)
    meter.write(path/"NAMED_CERTIFICATES.json",named_rows)
    return {"primary":p.counts(),"independent":i.counts(),"class_census":Counter(v["status"] for v in rows.values()),
            "named_census":Counter(k for v in rows.values() for k in [v["status"]]*len(v["members"]))}
