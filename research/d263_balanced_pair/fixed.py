"""Fixed-only D263 named and custody checks."""

from collections import Counter
from hashlib import sha256
import json

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse
from research.d253_size_six_cap import named
from research.d254_archived_donor.crosswalk import Meter, unique
from research.d259_small_return import core, fixed as retained, packets
from research.d261_exceptional_basis import basis
from . import construct, joins, targets


EVIDENCE=targets.EVIDENCE
require=construct.require


def side(name):
    return int(name.split(":")[1])


def placement(entry):
    profile=entry["profile"]
    g,p,c=entry["core"],entry["packet"]["ports"],entry["cap"]["ports"]
    maps=[g,p,c]
    if entry["extra"]:
        maps.append(entry["extra_ports"])
    values=[v for ports in maps for v in ports.values()]
    require(len(values)==len(set(values)) and set(values)=={f"b:{s}:{j}" for s,part in enumerate(profile)
            for j in range(len(part))},"exact unique and exhaustive physical names")
    require(g["L4"]=="b:3:0" and c["L3"]=="b:0:0" and side(g["L1"])==side(c["H3"])==1
            and all(side(g[h])==2 for h in ("H4","L5","L6")), "exact physical singletons and exteriors")
    require(all(side(ports[f"L{k}"])==side(ports[f"H{k}"]) for ports,ks in
                ((g,(2,3)),(p,(1,2,3,4)),(c,(1,2,4))) for k in ks),"exact physical whole pairs")
    if entry["extra"]:
        extra=entry["extra_ports"]
        require(all(side(extra[f"L{k}"])==side(extra[f"H{k}"]) and
                    all(joins.actual_quota(profile,extra[f"{s}{k}"])==entry["extra"] for s in "LH")
                    for k in range(1,5)), "exact additional homogeneous restoration names")
    require(all(joins.actual_quota(profile,v)==entry["demands"][h] for h,v in g.items()),"exact core quotas on names")
    pair_values=[tuple(sorted(joins.actual_quota(profile,p[f"{s}{k}"]) for s in "LH")) for k in range(1,5)]
    selected=sorted(q for pair in pair_values for q in pair)
    require(Counter(pair_values)==Counter(zip(selected[::2], selected[1::2])),
            "exact adjacent packet pair multiset")


def attach(old,raw,n,returning,charge):
    rows,replacements=packets.attach(old,raw,n,returning,charge)
    return rows,{"width_before":len(old),"n":n,"rows":raw,"designations":replacements}


def verify_named(profile,names,rows,digests,order_cap,meter):
    h=(len(profile[1])+len(profile[2])+3)//2
    m=2*h+2+len(rows)
    graph=original(profile)
    require(m+1<=order_cap and len(graph["edges"])==m and len(set(names.values()))==len(names),
            "registered actual named order and roles")
    labels={"s:0":m-h+4,"s:1":0,"s:2":m,"s:3":h+2}
    labels.update({v:int(k[1:]) if k[0]=="L" else m-int(k[1:]) for k,v in names.items()})
    for k,v in names.items():
        require(sorted(e for host,_,_,e in rows if host==k)==list(range(joins.actual_quota(profile,v))),
                "actual per-parent terminal indices")
    for k,i,w,e in rows:
        name=names[k]
        terminal=f"l:{name[2:]}:{e}"
        require(terminal not in labels and abs(h+3+i-labels[name])==h+w,"actual terminal endpoints")
        labels[terminal]=h+3+i
    witnesses=[]
    for number,(pf,lab,exterior) in enumerate(((profile,labels,(0,3)),(profile[::-1],{reverse(v):a for v,a in labels.items()},(3,0)))):
        g=original(pf)
        require(identity(g)==digests[number] and set(lab)==set(g["vertices"]) and sorted(lab.values())==list(range(m+1)),
                "frozen original or literal reversal")
        replacements={frozenset((f"s:{s}",f"b:{s}:0")):(f"s:{1 if s==0 else 2}",f"b:{s}:0") for s in exterior}
        exterior_weights=[abs(lab[f"s:{s}"]-lab[f"b:{s}:0"]) for s in exterior]
        require(sorted(exterior_weights)==[3,m-h+1] and
                exterior_weights==[abs(lab[x]-lab[y]) for x,y in replacements.values()][::-1],
                "literal exterior difference exchange")
        spectra=[]
        for edges in (g["edges"],[replacements.get(frozenset(e),e) for e in g["edges"]]):
            ds=[abs(lab[x]-lab[y]) for x,y in edges]
            require(sorted(ds)==list(range(1,m+1)),"exact original/fold spectrum")
            spectra.append({"differences":ds,"digest":sha256(canonical([lab,sorted(sorted(e) for e in edges)])).hexdigest()})
            meter.charge(8*len(edges))
        meter.named+=1
        require(meter.named<=meter.limits["named_evaluations"],"registered checker ceiling")
        checked=verify_certificate(g,lab,expected_graph_digest=digests[number])
        require(checked["valid"] and checked["edge_differences"]==spectra[0]["differences"],"unchanged protected checker")
        witnesses.append({"labels":lab,"graph_digest":digests[number],"spectra":spectra})
    return witnesses


def certify(entry,reg,meter):
    placement(entry)
    profile=entry["profile"]
    charge=meter.charge
    g5,construction=construct.build(entry,charge)
    raw,n,packet_stages=joins.returning(entry["packet"],reg,meter)
    joined,first=attach(g5,raw,n,True,charge)
    require(sorted(e for h,_,_,e in joined if h=="L8")==list(range(profile[3][0])),
            "literal first return exterior indices")
    names=retained.add_names(entry["core"],entry["packet"]["ports"])
    before_cap,extra=joined,None
    if entry["extra"]:
        raw,n=packets.raw_packet(entry["extra"])
        before_cap,extra=attach(joined,raw,n,True,charge)
        names=retained.add_names(names,entry["extra_ports"])
    raw,n,cap_stages=joins.cap(entry,reg,meter)
    capped,cap=attach(before_cap,raw,n,False,charge)
    names=retained.add_names(names,entry["cap"]["ports"])
    rise=(profile[0][0]-1)//2
    f=len(capped)
    final=[(h,x+rise,y+rise,e) for h,x,y,e in capped]
    final.extend(("L3",x,x,e) for e,x in enumerate((*range(rise),*range(f+rise,f+2*rise)),1))
    named.exact_rows(final,charge)
    require({(h,x-rise,y-rise,e) for h,x,y,e in final if (h,e) in {("L7",0),("L8",0)}}
            ==set(cap["designations"]),"exact cap designation projection")
    return {"id":entry["id"],"construction":construction,"g5":g5,"first":first,"packet_stages":packet_stages,
            "joined":joined,"extra":extra,"before_cap":before_cap,"cap":cap,"cap_stages":cap_stages,
            "final":final,"names":names,"named":verify_named(profile,names,final,entry["identities"],reg["order_cap"],meter)}


def regressions(entries,charge):
    unit,i,w=core.seed("unit",charge)
    d=basis.width_check(unit,charge)
    retained.rejects(lambda:construct.gap(unit,(i,w),d|{"H4":7},"H4",[construct.FOUR_TWO],charge),"balanced block overdraw")
    retained.rejects(lambda:construct.gap(unit,(i,w),d|{"L1":3,"H4":5},"H4",[],charge),"insufficient sorted reserve")
    retained.rejects(lambda:construct.balanced(entries[0]["demands"]|{"L3":3,"L5":3},charge),
                     "mixed block requires a unit of both balances")
    only_one=[("b:2:0",3)]
    require(targets.claim(only_one,2,3)=="b:2:0","exact first name of a proposed pair")
    retained.rejects(lambda:targets.claim(only_one,2,3),"unavailable physical name of the exact quota")
    mutate=entries[0]|{"core":entries[0]["core"]|{"L2":entries[0]["core"]["H2"]}}
    retained.rejects(lambda:placement(mutate),"exact unique and exhaustive physical names")
    lost=[(h,x,y,1 if h=="L3" else e) for h,x,y,e in unit]
    retained.rejects(lambda:basis.width_check(lost,charge),"actual returned identities")
    old=basis.extract(unit,"L1",charge)
    retained.rejects(lambda:basis.place(old,51,charge),"joined exact normalized equation")
    row=("L7",0,0,0)
    for fixture in ([],[row,row],[row,("L8",0,0,1)]):
        retained.rejects(lambda:packets.check_log(fixture,True),"exact width-four designated replacements")
    return ["block-overdraw","short-reserve","missing-mixed-balance","unavailable-pair","wrong-name",
            "lost-anchor","D261-isolated-tail","missing-duplicate-unexpected-designations"]


def lifecycle(meter,digest):
    unit=core.seed("unit",meter.charge)[0]
    for case in ("positive","stale-binding","corrupt-inventory","interrupted"):
        folder=EVIDENCE/"lifecycle"/case
        folder.mkdir(parents=True,exist_ok=False)
        status="REJECTED_ADMISSION"
        if case=="stale-binding":
            meter.write(folder/"terminal.json",{"status":status,"claimed_sha256":"0"*64})
            continue
        meter.write(folder/"admission.json",{"fixture":case,"registration_sha256":digest})
        completion=folder/"completion.json"
        rows=unit[1:] if case=="corrupt-inventory" else unit
        meter.write(completion,{"rows":rows})
        raw,d,size=meter.read(completion)
        try:
            if case=="interrupted":
                raise InterruptedError("fixed interruption after raw completion")
            basis.width_check([tuple(v) for v in raw["rows"]],meter.charge)
            status="AUDITED_FIXED_POSITIVE"
        except InterruptedError:
            status="INTERRUPTED_UNAUDITED"
        except ValueError as exc:
            require(case=="corrupt-inventory" and str(exc)=="joined exact palettes","exact adverse inventory outcome")
            status="REJECTED_AUDIT"
        copied=completion.read_bytes()
        meter.input+=size
        meter.output+=size
        meter.charge(1+size//64)
        require(len(copied)==size and sha256(copied).hexdigest()==d and
                meter.input<=meter.limits["input_mib"]*1024**2 and meter.output<=meter.limits["output_mib"]*1024**2,
                "raw custody and metered limits")
        dest=folder/"archive-raw.json"
        with dest.open("xb") as out:
            out.write(copied)
        meter.read(dest,d)
        meter.write(folder/"terminal.json",{"status":status,"raw_sha256":d,"raw_bytes":size})


def read_registration(expected):
    raw=(EVIDENCE/"REGISTRATION.json").read_bytes()
    require(sha256(raw).hexdigest()==expected,"exact registered bytes")
    data=json.loads(raw,object_pairs_hook=unique)
    require(data["schema"]=="lcl.d263.balanced-pair-registration.v1" and data["worker"]==1 and
            data["science_releases"]==data["search_nodes"]==0,"exact fixed-only authority")
    return data


def run(reg,original_digest,reg_digest):
    limit=reg["fixed_suballocation"]
    meter=Meter(dict(cpu_seconds=limit["cpu_s"],wall_seconds=limit["wall_s"],events=limit["events"],
                     input_mib=limit["input_mib"],output_mib=limit["output_mib"],named_evaluations=limit["checker_calls"]))
    frozen,digest,_=meter.read(targets.ROSTER,original_digest)
    entries=frozen["profiles"]
    require(frozen["schema"]=="lcl.d263.fixed-originals.v1" and entries==targets.controls() and
            0<len(entries)<=reg["profiles_cap"],"exact independently frozen originals")
    faults=regressions(entries,meter.charge)
    lifecycle(meter,reg_digest)
    cases=[certify(e,reg,meter) for e in entries]
    meter.write(EVIDENCE/"FIXED_CERTIFICATES.json",{"originals_sha256":digest,"adverse":faults,"controls":cases})
    meter.write(EVIDENCE/"FIXED_MEASUREMENTS.json",meter.measurements())
    return meter.measurements()
