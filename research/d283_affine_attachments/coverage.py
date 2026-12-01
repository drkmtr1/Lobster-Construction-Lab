"""Predeclared controls and bounded class-to-original evidence."""
from collections import Counter

from . import model as m, search


def fixed_roster(charge):
    t = m.old.template("empty-direct", [[0],[]], 1)
    t["leaf_at_edge"] = m.leaf_edges(t)
    p = m.input_program(t, {"order":[0,2,3,1], "edge_order":[1,2,0],
                             "directions":[[2,1,3,1]]}, charge)
    pos = [
        ("A", 1, "here", "odd"),
        ("B", 0, "left", "even"),
        ("B", 1, "right", "odd"),
        ("A", 0, "here", "one"),
    ]
    controls = {f"control-{i}":{"template":t,"program":p,"operation":op,
                              "host":t["names"].index(f"s:{s}"),
                              "named":m.build_named(t,s,op,end,c,charge)}
                for i,(op,s,end,c) in enumerate(pos)}
    return controls


def record(t,p,op,host,target,witness,meter):
    return m.receipt(t,p,op,host,target,witness["layout"],witness["order"],
                     witness["edge_order"],witness["direction"],meter)


def expected_reject(fn, message):
    try:
        fn()
    except ValueError as error:
        m.require(str(error) == message, "expected exact fixed rejection")
    else:
        raise ValueError("adverse fixed check passed")


def fixed(roster,path,meter):
    results = {}
    for key,value in roster["controls"].items():
        t,p,op,h,nt = (value[k] for k in ("template","program","operation","host","named"))
        c = nt["chamber"]
        pos = {"representative":t,"program":p,"operation":op,"host":h,"extreme":True}
        entry = search.symbolic(pos,meter)[c]
        results[key] = record(t,p,op,h,nt,entry,meter)
    fixed_case = roster["controls"]["control-3"]
    t,p,op,h,nt = (fixed_case[k] for k in ("template","program","operation","host","named"))
    x = m.add_slots(t,p,op,h,(1,))
    counts = []
    for method,limits in zip((search.primary,search.independent),search.FIXED,strict=True):
        engine = search.Engine(meter,limits)
        r = engine.run(method,x,("one","odd"))
        m.require(all(s=="SUPPLIED" for s in r["status"].values()), "fixed known positive traversal")
        record(t,p,op,h,nt,r["witnesses"]["one"]|{"layout":[1]},meter)
        counts.append(engine.counts())

    contraction = m.normalize(t,p,meter.charge)
    m.require(contraction["widths"]==[1,1,0,1] and contraction["core_order"]==3,
              "formal empty leaf block has length zero")
    incorrect = t["leaf_at_edge"].copy()
    incorrect[incorrect.index(2)] = None
    m.require(not m.equations(t|{"leaf_at_edge":incorrect},p["order"],p["edge_order"],contraction["widths"]),
              "reject spurious unit edge at a zero slot")
    selected = search.symbolic({"representative":t,"program":p,"operation":op,"host":h,
                                "extreme":True},meter)["one"]
    d = selected.copy()
    d["order"] = list(reversed(selected["order"]))
    expected_reject(lambda:record(t,p,op,h,nt,d,meter),"same relative old vertex order")
    d["order"] = selected["order"]
    d["edge_order"] = list(reversed(selected["edge_order"]))
    expected_reject(lambda:record(t,p,op,h,nt,d,meter),"same relative old edge order")
    nt_bad = nt | {"center":"b:1:0"}
    expected_reject(lambda:record(t,p,op,h,nt_bad,selected,meter),"exact actual new center parent")
    expected_reject(lambda:m.map_program(t,t,[1,0,2,3],p,p,meter.charge),"exact slot incidence map")

    prior = m.old.template("coupled",[[1],[1],[1],[1]],6,split=False)
    prior["leaf_at_edge"] = m.leaf_edges(prior)
    labels = {"s:0":1,"s:1":10,"s:2":4,"s:3":7,"b:0:0":11,"b:1:0":2,"b:2:0":8,"b:3:0":5,
              "slot:0:0":0,"slot:1:0":9,"slot:2:0":3,"slot:3:0":6}
    order = sorted(range(len(prior["widths"])),key=lambda v:labels[prior["names"][v]])
    rows = search.endpoint_intervals(prior,order,prior["widths"])
    eo = sorted(range(len(rows)),key=rows.__getitem__)
    e = m.slope_vector(len(order),(9,10),(2,0))
    f = m.slope_vector(len(order),(9,10),(0,2))
    m.require(m.equations(prior,order,eo,prior["widths"])
              and not m.equations(prior,order,eo,e,constant=0)
              and not m.equations(prior,order,eo,f,constant=0)
              and m.equations(prior,order,eo,[a+b for a,b in zip(e,f,strict=True)],constant=0),
              "separate old slopes cannot be replaced by a coupled increment")
    meter.charge(80)
    meter.write(path/"FIXED_CERTIFICATES.json",results)
    return counts


def transfer(pos,chamber,witness,meter):
    result={}
    ref = pos["representative"]
    p = pos["program"]
    op=pos["operation"]
    for member in pos["members"]:
        t = member["template"]
        program = member["program"]
        mapping = member["map"]
        emap = m.map_program(ref,t,mapping,p,program,meter.charge)
        m.require(emap == member["emap"] and mapping[pos["host"]]==member["host"],"verified fixed actual host map")
        nt = next(row for row in member["named"] if row["chamber"]==chamber)
        limit = len(mapping)
        erange = len(emap)
        moved = witness | {
            "order":[mapping[v] if v<limit else v for v in witness["order"]],
            "edge_order":[emap[e] if e<erange else e for e in witness["edge_order"]]}
        key = f"{t['key']}:{op}:{nt['end']}:{nt['host']}:{chamber}"
        result[key] = record(t,program,op,member["host"],nt,moved,meter)
    m.require(len(result)==len(pos["members"]), "all exact named transfers")
    return result


def science(roster,path,meter):
    prim,other = (search.Engine(meter,limits) for limits in search.INITIAL)
    dispositions={}
    all_named={}
    for position in roster["positions"]:
        p = position["program"]
        t = position["representative"]
        op = position["operation"]
        h = position["host"]
        supplied = position["deductions"].copy()
        remaining = set(m.CHAMBERS) - supplied.keys()
        records = {}
        for layout in m.LAYOUTS:
            need = [q for q in search.options(layout) if q in remaining]
            if not need:
                continue
            m.require(not position["extreme"], "deduct extreme supplies before discovery")
            x = m.add_slots(t,p,op,h,layout)
            first = prim.run(search.primary,x,need)
            to_check = [q for q in need if q not in first["witnesses"]]
            second = other.run(search.independent,x,to_check) if to_check else None
            if second:
                m.require(all(first["status"][q]!="EXHAUSTED" for q in second["witnesses"]),
                          "independent positive cannot conflict with complete exhaustion")
            rows = first["witnesses"] | (second["witnesses"] if second else {})
            for c,row in rows.items():
                independent = search.literal_candidate(x,row["order"],(c,),meter)
                m.require(c in independent and independent[c]["edge_order"]==row["edge_order"],
                          "independent literal verification of positive order")
                if c!="one":
                    updated=x["widths"].copy()
                    for slot,d in zip(x["terminals"],row["direction"],strict=True):
                        updated[slot]+=d
                    m.require(search.literal_tiling(search.endpoint_intervals(x,row["order"],updated),
                                                   row["edge_order"],sum(updated)), "specific archived pure direction")
                supplied[c]=row|{"layout":list(layout),"source":"SCIENCE"}
                remaining.remove(c)
            records[",".join(map(str,layout))]={"primary":first,"independent":second}
        disposition={}
        for c in m.CHAMBERS:
            if c in supplied:
                named_results=transfer(position,c,supplied[c],meter)
                m.require(not set(named_results)&set(all_named),"unique actual outcome keys")
                all_named.update(named_results)
                disposition[c]={"status":"SUPPLIED","source":supplied[c]["source"],
                                "operand":supplied[c],"members":sorted(named_results)}
            else:
                relevant=[records[",".join(map(str,v))] for v in m.LAYOUTS if c in search.options(v)]
                exact=all(v["primary"]["status"][c]==v["independent"]["status"][c]=="EXHAUSTED"
                          for v in relevant)
                status="JOINTLY_EXHAUSTED" if exact else "INCOMPLETE"
                names=[]
                for member in position["members"]:
                    nt=next(n for n in member["named"] if n["chamber"]==c)
                    names.append(f"{member['template']['key']}:{op}:{nt['end']}:{nt['host']}:{c}")
                disposition[c]={"status":status,"members":sorted(names)}
        dispositions[position["id"]]={"layouts":records,"chambers":disposition}
    results=[r for block in dispositions.values() for r in block["chambers"].values()]
    class_counts=Counter(r["status"] for r in results)
    named_counts=Counter(r["status"] for r in results for _ in r["members"])
    origins=Counter(r["source"] for r in results if r["status"]=="SUPPLIED")
    m.require(sum(class_counts.values())==159 and sum(named_counts.values())==546,
              "complete registered disposition roster")
    meter.write(path/"DISPOSITIONS.json",dispositions)
    meter.write(path/"NAMED_CERTIFICATES.json",all_named)
    return {"primary":prim.counts(),"independent":other.counts(),"sources":origins,
            "representative_census":class_counts,"named_census":named_counts}
