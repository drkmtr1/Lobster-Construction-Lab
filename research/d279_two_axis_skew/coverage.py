"""Frozen named source controls, deterministic crosswalk and audited residual."""

from pathlib import Path

from research.d242_binary_interior_kernel.originals import original
from research.d268_parity_skeleton import construct as exchange
from research.d271_parity_shells.controls import verify_ends
from . import construct as c, model as m, search

ARCHIVE=Path("evidence/runs/d242-binary-interior-kernel-001")


def audit_graph(entry,rows,cut,meter,limit):
    profile=entry["profile"]
    h=entry["h"]
    x,z=entry["spec"]["mark"]
    graph=original(profile)
    m.require(len(graph["vertices"])<=limit,"exact named order")
    ports,ends=exchange.marked_ports(profile,x,z,entry["left_pairs"])
    if entry["matched"]:
        named={branch:k for k,branch in ports.items()}
        a,b=named["b:2:0"],named["b:2:3"]
        ports[a],ports[b]=ports[b],ports[a]
    m.require(ports==entry["ports"],"exact original named roles")
    labels=exchange.skeleton(profile,ports,ends)
    m.check(rows,cut,meter.charge,pins=False)
    m.require(m.counts(rows)=={r:exchange.quota(profile,b) for r,b in ports.items()},"exact actual terminal demands")
    parents={b:a for a,b in graph["edges"] if b.startswith("l:")}
    for role,i,w,j in rows:
        a=ports[role]
        leaf=f"l:{a[2:]}:{j}"
        m.require(leaf not in labels and parents.get(leaf)==a and abs(h+3+i-labels[a])==h+w,
                  "exact named same-parent edge and weight")
        labels[leaf]=h+3+i
        meter.charge(1)
    return verify_ends(entry,labels,meter)


def certificate(entry,rows,cut,meter,path,limit=45):
    raw={"id":entry.get("id"),"incoming":rows,"cut":cut,"entry":entry}
    rawpath=path.with_name(path.stem+"-raw.json")
    meter.write(rawpath,raw)
    _,seal,_=meter.read(rawpath)
    m.require(m.counts(rows)==entry["q"],"exact frozen source quota")
    final,new,carry=c.transport(rows,cut,4,"cap",meter.charge)
    result={"raw_sha256":seal,"final":final,"cut":new,"carry":carry,
            "state":m.cut_state(len(rows),cut),"named":audit_graph(entry,final,new,meter,limit)}
    meter.write(path,result)
    return result


def exact_fixed(entry,meter,path):
    rows,cut=c.base(entry["arm"],entry["path"],meter.charge)
    incoming={"rows":rows,"cut":cut}
    trace=[]
    pins=True
    for step in entry["steps"]:
        if type(step[0]) is int:
            rows,cut,carry=c.transport(rows,cut,*step,meter.charge)
            pins=step[1]!="cap"
        else:
            host,g,j=step
            rows,cut=m.insert(rows,cut,host,g,j,meter.charge,pins=pins)
            carry=None
        trace.append({"rows":rows,"cut":cut,"carry":carry})
    raw={"entry":entry,"incoming":incoming,"trace":trace}
    rawpath=path.with_name(path.stem+"-raw.json")
    meter.write(rawpath,raw)
    _,seal,_=meter.read(rawpath)
    meter.write(path,{"raw_sha256":seal,"named":audit_graph(entry,rows,cut,meter,256),
                      "state":m.cut_state(len(rows),cut)})


def fixed(roster,meter,path):
    for tag,entry in roster["fixed"].items():
        exact_fixed(entry,meter,path/(tag+".json"))
    unit,cut=c.base("alternate","extra",meter.charge)
    zero,_=m.insert(unit,cut,"H5",0,0,meter.charge)
    m.require(unit==zero,"exact zero gap identity")
    raise_two,more=c.base("alternate","extra",meter.charge)
    positive_raised,raised_cut=m.insert(raise_two,more,"H5",2,0,meter.charge)
    bad=(4,6)
    q=m.demands("alternate",1,None)
    m.require(c.obstruction(q,bad,meter.charge)=="HOST_SLOT_L8","mandatory impossible source")
    spoiled=[(h,i,w,1 if h=="L4" else e) for h,i,w,e in unit]
    for rows,skew,meaning in ((unit,bad,"actual skew signs and bounds"),
                              (spoiled,cut,"exact same-parent terminal indices")):
        try:
            m.check(rows,skew,meter.charge)
        except ValueError as exc:
            m.require(str(exc)==meaning,"exact fixed adverse check")
        else:
            raise ValueError("corrupted fixed input was accepted")
    cases=((m.counts(unit),cut,True),(q,bad,False),(m.counts(positive_raised),raised_cut,True))
    results={}
    for method,total,local in ((search.primary,200_000,50_000),(search.independent,400_000,100_000)):
        work=search.Work(meter,total,local)
        for q,skew,expected in cases:
            work.start()
            found=method(q,skew,work)
            m.require((found is not None)==expected,"predeclared known traversal outcome")
            if found:
                m.check(found,skew,meter.charge)
        results[method.__name__]={"nodes":work.nodes,"visits":work.visits}
    meter.write(path/"controls.json",{"fixture_traversals":results,"zero_gap":True,"wrong_index_rejected":True,
                                     "wrong_sign_rejected":True,"L8_slot_forbidden":True})
    return results


def crosswalk(roster,meter,path):
    archives={}
    for file in sorted(ARCHIVE.glob("candidate-*.json")):
        data,_,_=meter.read(file)
        if data["kind"]!="core" or data["key"][0]!=6:
            continue
        rows=c.retained(data["rows"])
        key=tuple(sorted(m.counts(rows).items()))
        archives.setdefault(key,[]).append((file.name,rows))
    labels={}
    cut_checks=0
    for entry in roster["cases"]:
        eid=entry["id"]
        q=entry["q"]
        candidates=archives.get(tuple(sorted(q.items())),[])
        candidates=[("literal-growth",rows) for rows in c.symbolic(entry,meter.charge)]+candidates
        for c0 in entry["cuts"]:
            cut=tuple(c0)
            tag=eid+f"-{cut[0]}-{cut[1]}"
            cut_checks+=1
            blocked=c.obstruction(q,cut,meter.charge)
            if blocked:
                labels[tag]={"status":blocked}
                continue
            for source,rows in candidates:
                meter.charge(len(rows))
                if m.signs(rows,cut):
                    certificate(entry,rows,cut,meter,path/(tag+".json"))
                    labels[tag]={"status":"CONSTRUCTIVE","source":source}
                    break
            else:
                labels[tag]={"status":"RESIDUAL"}
    m.require(len(labels)==cut_checks==500,"exact deterministic cut records")
    panel={"cut_checks":cut_checks,"labels":labels}
    meter.write(path/"crosswalk.json",panel)
    return panel


def discover(roster,walk,meter,path):
    p=search.Work(meter,2_000_000,50_000)
    i=search.Work(meter,2_000_000,100_000)
    for entry in roster["cases"]:
        for cut in map(tuple,entry["cuts"]):
            tag=entry["id"]+f"-{cut[0]}-{cut[1]}"
            if walk["labels"][tag]["status"]!="RESIDUAL":
                continue
            q=entry["q"]
            p.start()
            try:
                rows=search.primary(q,cut,p)
            except search.Limit:
                decision={"status":"INCOMPLETE_PRIMARY","primary":p.used}
            else:
                if rows is not None:
                    cert=certificate(entry,rows,cut,meter,path/(tag+".json"))
                    decision={"status":"SUPPLIED","primary":p.used,"state":cert["state"]}
                else:
                    i.start()
                    try:
                        confirm=search.independent(q,cut,i)
                    except search.Limit:
                        decision={"status":"INCOMPLETE_CORROBORATION","primary":p.used,"independent":i.used}
                    else:
                        if confirm is not None:
                            meter.write(path/(tag+"-contradiction.json"),{"entry":entry,"cut":cut,"raw":confirm})
                            raise ValueError("independent positive contradicts primary exhaustion")
                        decision={"status":"JOINTLY_EXHAUSTED","primary":p.used,"independent":i.used}
            walk["labels"][tag]=decision
            meter.write(path/(tag+"-terminal.json"),decision)
    stats={"primary_visits":p.visits,"independent_visits":i.visits,"primary_nodes":p.nodes,"independent_nodes":i.nodes}
    meter.write(path/"coverage.json",walk|{"science":stats})
    return stats
