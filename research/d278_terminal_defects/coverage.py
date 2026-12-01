"""Independent endpoint checks and qualified fixed/discovery ledger."""

from collections import Counter
from pathlib import Path

from research.d242_binary_interior_kernel.originals import original
from research.d253_size_six_cap import named
from research.d268_parity_skeleton import construct as exchange
from research.d271_parity_shells.controls import verify_ends
from . import model as m, operands as o, search

ARCHIVE=Path("evidence/runs/d244-terminal-cap-kernel-001")


def certificate(entry, rows, meter, path, states, limit):
    q=entry["q"]
    n=sum(q)//2
    raw={"entry":entry,"rows":rows,"required":list(states)}
    raw_path=path.with_name(path.stem+"-raw.json")
    meter.write(raw_path,raw)
    _,raw_sha,_=meter.read(raw_path)
    marks=m.validate(rows,q,meter.charge)
    m.require(set(states)<=marks.keys(),"actual required joint marks")
    profile=entry["profile"]
    t=entry["t"]
    before=exchange.source(6,entry["spec"]["mark"],t,meter.charge)
    F=len(before)
    M=F+2*n-1
    ref=M-3
    graph=original(profile)
    m.require(len(graph["vertices"])<=limit and F>=9,"named size and incoming minimum")
    fresh=[(h,ref-x if a else x,ref-y if b else y) for h,a,x,b,y in rows]
    expect_i=set(range(M+1))-(set(range(n,F+n))-{n+2,F+n-1})
    expect_w=set(range(M+1))-(set(range(n-4,F+n-4))-{n-3,F+n-5})
    m.require({i for _,i,_ in fresh}==expect_i and {w for _,_,w in fresh}==expect_w,
              "independently decoded exact two complements")
    combined,replacements=named.append_packet(before,fresh,n,4,False)
    named.exact_rows(combined,meter.charge)
    m.require(len(replacements)==2 and {(h,e) for h,_,_,e in replacements}=={("L7",0),("L8",0)},
              "two actual indexed replacements")
    projected={(named.shift(h,4),i+n,w+n-4,e) for h,i,w,e in before
               if (h,e) not in {("L3",0),("L4",0)}}
    m.require(projected|set(replacements)<=set(combined),"ordinary same-index carry and two replacements")
    ports,ends=exchange.marked_ports(profile,entry["x"],entry["spec"]["mark"][1],())
    m.require(ports==entry["ports"],"independently frozen actual ports")
    labels=exchange.skeleton(profile,ports,ends)
    parents={leaf:b for b,leaf in graph["edges"] if leaf.startswith("l:")}
    m.require(Counter(h for h,*_ in combined)==Counter({h:exchange.quota(profile,b) for h,b in ports.items()}),
              "exact actual role quotas")
    for h,i,w,j in combined:
        parent=ports[h]
        leaf=f"l:{parent[2:]}:{j}"
        m.require(leaf not in labels and parents.get(leaf)==parent and abs(13+i-labels[parent])==10+w,
                  "actual named terminal edge")
        labels[leaf]=13+i
        meter.charge(1)
    result=verify_ends(entry,labels,meter)
    meter.write(path,{"raw_sha256":raw_sha,"marks":marks,"incoming":before,"combined":combined,
                      "replacements":replacements,"ordinary":len(projected),"named":result})


def fixed(roster,meter,path):
    for label,entry in roster["fixed"].items():
        rows=o.cone(entry["arm"],entry["q"])
        m.require(rows is not None,"literal fixed source")
        certificate(entry,rows,meter,path/(label+".json"),(),256)
    adverse=roster["matched_adverse"]
    m.require(adverse["standard"]["graphs"]==adverse["alternate"]["graphs"] and all(
        o.obstruction(e["q"],())=="LL_CLIPPED_MOMENT" for e in adverse.values()),"exact matched obstruction")
    positive=(2,1,1,1,2,1,1,1)
    negative=(4,1,1,1,2,1,1,1)
    known,_,_=meter.read(ARCHIVE/"candidate-0063.json")
    joint=[tuple(row) for row in known["rows"]]
    joint_q=o.counts(joint)
    m.require({0,1}<=m.validate(joint,joint_q,meter.charge).keys(),"prespecified known joint-positive donor")
    checks={}
    for method in (search.primary,search.independent):
        work=search.Work(meter,1_500_000,500_000)
        for data,states,outcome in ((positive,(),True),(negative,(),False),
                                    (joint_q,(0,1),True),(positive,(0,1),False)):
            work.start()
            rows=method(data,states,work)
            m.require((rows is not None)==outcome,"independently known search fixtures")
            if rows:
                m.require(set(states)<=m.validate(rows,data,meter.charge).keys(),"verified known fixture marks")
        checks[method.__name__]={"nodes":work.nodes,"visits":work.visits}
    # c=1 at both states may be separately legal but is not a joint assignment.
    at=m.masks(7)
    m.require(1 in at[-1] and 1 in at[1] and at[-1][1]!=at[1][1] and all(
        all(c!=d for (c,_),(d,_) in zip(spec,spec[1:])) for spec in m.nested(7,(-1,1))),
        "independently specified conflicting shared boundary")
    sample=o.parse(o.STANDARD)
    try:
        named.append_packet(exchange.source(6,(3,2),1,meter.charge),
                            [("L7",0,0),("L7",1,1)],5,4,False)
    except ValueError as exc:
        m.require(str(exc)=="one inherited row required","exact wrong replacement regression")
    else:
        raise ValueError("duplicate anchor accepted")
    m.validate(sample,positive,meter.charge)
    meter.write(path/"controls.json",{"pair_of_engines":checks,"known_conflict":True,
                                     "wrong_replacement":True,"matched":adverse})
    return checks


def coded(entry):
    return "".join(map(str,entry["q"]))


def symbolically_complete(entry):
    q=entry["q"]
    cone=o.cone(entry["arm"],q)
    if cone is None:
        return None
    if entry["x"]==3 and all(v==1 for j,v in enumerate(q) if j not in (2,6)):
        if q[2]%2==q[6]%2==0:
            return cone  # At actual magnitudes put the smaller even free demand at L2.
    # L3 neutral and L4 positive increments preserve the supported unit-high cone.
    need={m.H[j] for j,v in enumerate(q) if v>=3 and not(entry["x"]==3 and j==4)}
    return cone if need<={"L3","L4"} else None


def crosswalk(roster,meter,path):
    donors=o.donor_index(meter,ARCHIVE)
    coverage={}
    rejected={}
    for arm,groups in roster["cases"].items():
        for physical,entries in groups.items():
            label=arm+"-"+physical
            ruled={}
            for entry in entries:
                q=entry["q"]
                states=entry["required"]
                blocked=o.obstruction(q,states)
                rows=symbolically_complete(entry)
                if rows is not None:
                    how="quantified-unit-high-or-neutral"
                    states=()
                else:
                    if blocked:
                        ruled[coded(entry)]=blocked
                        continue
                    how=None
                    for rows2,q2,marks,source in donors.get(tuple(v%2 for v in q),()):
                        meter.charge(1)
                        rows=o.match(q,states,rows2,q2,marks,meter.charge)
                        if rows is not None:
                            how="D244-"+source
                            break
                if rows is not None:
                    certificate(entry,rows,meter,path/(label+".json"),states,58)
                    coverage[label]={"key":coded(entry),"source":how}
                    break
            rejected[label]=ruled
    result={"supplied":coverage,"restricted":rejected}
    meter.write(path/"crosswalk.json",result)
    return result


def discover(roster,walk,meter,path):
    p=search.Work(meter,4_000_000,250_000)
    i=search.Work(meter,4_000_000,500_000)
    result={}
    for arm,groups in roster["cases"].items():
        for physical,entries in groups.items():
            label=arm+"-"+physical
            if label in walk["supplied"]:
                continue
            tested={}
            supply=None
            for entry in entries:
                token=coded(entry)
                q=entry["q"]
                states=entry["required"]
                reason=o.obstruction(q,states)
                if reason is not None:
                    tested[token]={"disposition":reason}
                    continue
                p.start()
                try:
                    rows=search.primary(q,states,p)
                except search.Limit:
                    tested[token]={"disposition":"INCOMPLETE_PRIMARY","primary_nodes":p.used}
                    continue
                if rows is not None:
                    certificate(entry,rows,meter,path/(label+".json"),states,58)
                    tested[token]={"disposition":"SUPPLIED","primary_nodes":p.used}
                    supply=token
                    break
                i.start()
                try:
                    witness=search.independent(q,states,i)
                except search.Limit:
                    tested[token]={"disposition":"INCOMPLETE_CORROBORATION","primary_nodes":p.used,
                                   "independent_nodes":i.used}
                    continue
                if witness is not None:
                    meter.write(path/(label+"-contradiction.json"),{"entry":entry,"rows":witness})
                    raise ValueError("independent positive contradicts primary exhaustion")
                tested[token]={"disposition":"JOINTLY_EXHAUSTED","primary_nodes":p.used,"independent_nodes":i.used}
            result[label]={"supplied":supply,"ordered":tested}
            meter.write(path/(label+"-terminal.json"),result[label])
    counters={"primary_visits":p.visits,"independent_visits":i.visits,
              "primary_nodes":p.nodes,"independent_nodes":i.nodes}
    meter.write(path/"coverage.json",{"physical":result,"science":counters})
    return counters
