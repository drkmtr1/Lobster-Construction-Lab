"""Exact constructive verification on frozen D259 profiles. No search."""

from collections import Counter
from hashlib import sha256
import json

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse
from research.d253_size_six_cap import named
from research.d254_archived_donor.crosswalk import Meter
from . import core, packets, targets


EVIDENCE=targets.EVIDENCE


def bind_names(blocks):
    result=[{} for _ in blocks]
    for side in range(2):
        index=0
        for block,ports in zip(blocks,result,strict=True):
            for h in block["sides"][side]:
                ports[h]=f"b:{side+1}:{index}"
                index+=1
    return result


def add_names(names,more):
    out={named.shift(h,4):q for h,q in names.items()}
    core.require(not out.keys() & more.keys(),"fresh role band disjoint from carried names")
    out.update(more)
    return out


def fitted_core(entry,charge):
    rows,i,w=core.seed(entry["case"],charge)
    quota=entry["normalized"]
    rows,i,w=core.reservoir(rows,i,w,quota,map(tuple,entry["cycles"]),charge)
    t=entry["profile"][3][0]
    out=core.exterior(rows,i,w,t,charge)
    i,w=i+(t-1)//2,w+(t-1)//2
    normalized=list(out)
    if entry["mode"]=="early":
        for _ in range((entry["u"]-1)//2):
            out=core.neutral_small(out,charge)
            i,w=i+8,w+8
            core.verify(out,i,w,charge,shared=True)
    expect=entry["core"]["quotas"] if entry["mode"]=="early" else quota|{"L4":t}
    core.require(Counter(h for h,*_ in out)==Counter(expect),"exact frozen source demands")
    return normalized,out,(i,w)


def add_packet(rows,kind,charge,*,cap=False):
    packet,n=packets.raw_cap(kind) if cap else packets.raw_packet(kind)
    new,log=packets.attach(rows,packet,n,not cap,charge)
    return new,{"n":n,"rows":packet,"width_before":len(rows),"designations":log}


def verify_named(profile,names,rows,digests,meter):
    height=(len(profile[1])+len(profile[2])+3)//2
    size=len(rows)
    m=2*height+2+size
    actual=original(profile)
    core.require(m+1<=224 and m==len(actual["edges"]) and len(set(names.values()))==len(names),
                 "fixed physical size and disjoint named poles")
    for host,branch in names.items():
        _,side,index=branch.split(":")
        expected=profile[int(side)][int(index)]
        core.require(sorted(e for name,_,_,e in rows if name==host)==list(range(expected)),
                     "exact actual host quota and terminal index set")
    labels={"s:0":m-height+4,"s:1":0,"s:2":m,"s:3":height+2}
    labels.update({v:int(h[1:]) if h.startswith("L") else m-int(h[1:]) for h,v in names.items()})
    for host,x,y,index in rows:
        v=names[host]
        terminal=f"l:{v[2:]}:{index}"
        core.require(terminal not in labels and abs(height+3+x-labels[v])==height+y,
                     "actual indexed terminal edge")
        labels[terminal]=height+3+x
    witnesses=[]
    for position,(p,lab,exterior) in enumerate(((profile,labels,(0,3)),
                (profile[::-1],{reverse(v):a for v,a in labels.items()},(3,0)))):
        graph=original(p)
        digest=digests[position]
        core.require(identity(graph)==digest and set(lab)==set(graph["vertices"]) and
                     sorted(lab.values())==list(range(m+1)),"frozen original and exact label permutation")
        changes={frozenset((f"s:{s}",f"b:{s}:0")):(f"s:{1 if s==0 else 2}",f"b:{s}:0") for s in exterior}
        ordinary=[abs(lab[f"s:{s}"]-lab[f"b:{s}:0"]) for s in exterior]
        core.require(sorted(ordinary)==[3,m-height+1] and
                     ordinary==[abs(lab[a]-lab[b]) for a,b in changes.values()][::-1],
                     "literal exterior exchange")
        spectra=[]
        for edges in (graph["edges"],[changes.get(frozenset(edge),edge) for edge in graph["edges"]]):
            differences=[abs(lab[a]-lab[b]) for a,b in edges]
            core.require(sorted(differences)==list(range(1,m+1)),"exact named original/fold spectrum")
            spectra.append({"differences":differences,"digest":sha256(canonical([lab,sorted(sorted(e) for e in edges)])).hexdigest()})
            meter.charge(8*len(edges))
        meter.named+=1
        core.require(meter.named<=meter.limits["named_evaluations"],"registered named evaluation ceiling")
        checked=verify_certificate(graph,lab,expected_graph_digest=digest)
        core.require(checked["valid"] and checked["edge_differences"]==spectra[0]["differences"],
                     "unchanged protected original checker")
        witnesses.append({"labels":lab,"graph_digest":digest,"spectra":spectra})
    return witnesses


def certify(entry,meter):
    profile=entry["profile"]
    blocks=[entry["core"],entry["first"]]+([entry["other"]] if entry["other"] else [])+[entry["cap"]]
    core_names,first_names,*more=bind_names(blocks)
    names=core_names|{"L4":"b:3:0"}
    normalized,g5,skew=fitted_core(entry,meter.charge)
    first,first_packet=add_packet(g5,entry["first_kind"],meter.charge)
    names=add_names(names,first_names)
    g9=first
    if entry["mode"]=="postponed":
        for _ in range((entry["u"]-1)//2):
            g9=packets.neutral(g9,meter.charge)
    exterior=sorted(e for h,_,_,e in g9 if h=="L8")
    core.require(exterior==list(range(profile[3][0])),"actual inherited right exterior indices at L8")
    out=g9
    extra_packet=None
    if entry["other"]:
        out,extra_packet=add_packet(g9,entry["other_kind"],meter.charge)
        names=add_names(names,more[0])
    else:
        packets.check_log([],False)
    rows,cap=add_packet(out,entry["cap"]["quotas"]["H3"],meter.charge,cap=True)
    names=add_names(names,more[-1]|{"L3":"b:0:0"})
    advance=(profile[0][0]-1)//2
    width=len(rows)
    final=[(h,x+advance,y+advance,e) for h,x,y,e in rows]
    final.extend(("L3",x,x,j+1) for j,x in enumerate((*range(advance),*range(width+advance,width+2*advance))))
    named.exact_rows(final,meter.charge)
    inherited={("L7",0),("L8",0)}
    actual={(h,x-advance,y-advance,e) for h,x,y,e in final if (h,e) in inherited}
    core.require(actual==set(cap["designations"]),"exact terminal-cap anchor identity after exterior rise")
    witnessed=verify_named(profile,names,final,entry["identities"],meter)
    return {"id":entry["id"],"normalized_core":normalized,"g5_core":g5,"skew":skew,
            "first_packet":first_packet,"after_first":first,"g9_core":g9,
            "extra_packet":extra_packet,"pre_cap":out,"cap":cap,"final":final,"names":names,"named":witnessed}


def rejects(action,expected):
    try:
        action()
    except ValueError as exc:
        core.require(str(exc)==expected,"exact adverse fixture disposition")
    else:
        raise ValueError("adverse fixture was accepted")


def main():
    cfg=json.loads((EVIDENCE/"REGISTRATION.json").read_bytes())
    meter=Meter(cfg["fixed"])
    frozen,digest,_=meter.read(EVIDENCE/"ORIGINALS.json")
    core.require(frozen["controls"]==targets.controls() and len(frozen["controls"])==cfg["fixed_profiles"],
                 "independent named target roster")
    raw={}
    for case in ("unit","A","B"):
        rows,i,w=core.seed(case,meter.charge)
        raw[case]={"rows":rows,"cut":[i,w]}
    starting=raw["unit"]["rows"]
    a_goal=targets.BASE["A"]|{h:1 for h in targets.CORE if h not in targets.BASE["A"]}
    rejects(lambda:core.reservoir(starting,3,2,a_goal,(),meter.charge),"exact sorted reservoir guard")
    rejects(lambda:core.verify(starting,3,3,meter.charge),"exact g5 skew cut")
    row=("L7",0,0,0)
    rejects(lambda:packets.check_log([],True),"exact width-four designated replacements")
    rejects(lambda:packets.check_log([row]*2,True),"exact width-four designated replacements")
    rejects(lambda:packets.check_log([row,("L8",0,0,0)],False),"exact width-four designated replacements")
    cases=[certify(entry,meter) for entry in frozen["controls"]]
    meter.write(EVIDENCE/"FIXED_CERTIFICATES.json",{"frozen_originals_sha256":digest,"literal_seeds":raw,"controls":cases})
    print(json.dumps(meter.measurements()))
    meter.write(EVIDENCE/"FIXED_MEASUREMENTS.json",meter.measurements())


if __name__=="__main__":
    main()
