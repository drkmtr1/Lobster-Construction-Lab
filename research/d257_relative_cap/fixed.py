"""Apply only the frozen D257 formulas and verify named original endpoints."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse
from research.d253_size_six_cap import named as retained
from research.d254_archived_donor.crosswalk import Meter
from research.d255_side_selective import core
from research.d256_size_seven_cap import audit, known, model, named
from . import operands, targets


EVIDENCE=Path("evidence/validation/D257_RELATIVE_CAP")


def supplied_cap(entry,charge):
    u,v,k=entry["u"],entry["v"],entry["k"]
    if entry["mode"] in {"shell","whole-three"}:
        if k==1:
            audit.require(u<=v and entry["gap"]==2,"one-triple literal scope")
            return operands.relative(operands.one_triple(charge),u,v,charge)
        floor=min(u,v)
        rows=known.left(u-floor+1,charge)
        for _ in range((v-floor)//2):
            rows=known.shell(rows,charge,selective=True)
        for _ in range(entry["gap"]//2 if k else 0):
            rows=operands.selective(rows,k,charge,whole_three=entry["mode"]=="whole-three")
        return operands.common(rows,floor,charge)
    h3=max(1,u-v+1)
    if entry["mode"]=="sparse":
        rows=operands.menu_a(k,charge,h3=h3)
    elif entry["mode"]=="threshold":
        rows=operands.menu_b(charge,h3=h3)
    else:
        raise ValueError("unregistered fixed control mode")
    floor=v if u>v else u
    quota=model.demands(tuple(entry["cap_quotas"][h]-(v-1 if h!="H3" else floor-1) for h in model.INTERIOR))
    rows=known.grow(rows,quota,charge)
    return operands.common(rows,v,charge) if u>v else operands.relative(rows,u,v,charge)


def core_and_ports(entry):
    profile=entry["profile"]
    left,right=entry["cap_hosts"]
    if entry["high_core"]:
        source=core.relocate(core.nine_corner(1,3,3,1,profile[3][0]),core.ALL_SHELL,6)
    else:
        source=named.quota_core(profile[1][len(left)],profile[3][0])
    ports={"L2":f"b:1:{len(left)}","L5":"b:3:0"}
    ports.update({h:f"b:2:{len(right)+i}" for i,h in enumerate(retained.CORE_R)})
    observed=Counter(h for h,*_ in source)
    for host,port in ports.items():
        _,s,index=port.split(":")
        audit.require(observed[host]==profile[int(s)][int(index)],"frozen physical core quota")
    return source,ports


def record(entry,rows,meter):
    source,ports=core_and_ports(entry)
    profile=entry["profile"]
    retained.exact_rows(source,meter.charge,True)
    log=[]
    restoration=entry["restore"]
    if restoration:
        f=len(source)
        packet=[(h,x+f*(a[0]=="U"),y+f*(a[1]=="U"))
                for h,a,x,y in (retained.P1 if restoration==1 else retained.P3)]
        source,log=retained.append_packet(source,packet,4*restoration,4,True)
        retained.exact_rows(source,meter.charge,True)
        ports={retained.shift(h,4):p for h,p in ports.items()}
        first=len(entry["cap_hosts"][1])+9
        for i in range(8):
            ports[f"{'LH'[i%2]}{i//2+1}"]=f"b:2:{first+i}"

    quota=model.demands(tuple(entry["cap_quotas"][h] for h in model.INTERIOR))
    n,marks=audit.verify(rows,quota,meter.charge,F=len(source))
    # The frozen host order itself identifies the original branch positions.
    names={"L3":"b:0:0"}
    for side,hosts in enumerate(entry["cap_hosts"],1):
        names.update({h:f"b:{side}:{i}" for i,h in enumerate(hosts)})
    audit.require(set(names)==set(model.INTERIOR)|{"L3"}
                  and tuple(map(set,entry["cap_hosts"]))==tuple(map(set,model.sides(entry["mask"]))),
                  "lawful actual whole-pair cap assignment")
    names.update({retained.shift(h,7):p for h,p in ports.items()})
    turn=len(source)+2*n-7
    joining=[(h,turn-x if a else x,turn-y if b else y) for h,a,x,b,y in rows]
    joined,cap_log=retained.append_packet(source,joining,n,7,False)
    advance=(profile[0][0]-1)//2
    width=len(joined)
    final=[(h,x+advance,y+advance,e) for h,x,y,e in joined]
    final.extend(("L3",x,x,i+1) for i,x in enumerate((*range(advance),*range(width+advance,width+2*advance))))
    retained.exact_rows(final,meter.charge)
    named.verify_packet_binding(final,rows,bool(restoration),len(source),joined,width,advance,log,cap_log,n)

    h=(len(profile[1])+len(profile[2])+3)//2
    m=2*h+2+len(final)
    audit.require(m+1<=224 and len(set(names.values()))==len(names),"fixed physical size ceiling")
    labels={"s:0":m-h+4,"s:1":0,"s:2":m,"s:3":h+2}
    labels.update({p:int(host[1:]) if host.startswith("L") else m-int(host[1:]) for host,p in names.items()})
    for host,x,y,index in final:
        p=names[host]
        terminal=f"l:{p[2:]}:{index}"
        audit.require(terminal not in labels and abs(h+3+x-labels[p])==h+y,"actual terminal index and edge")
        labels[terminal]=h+3+x
    witnesses=[]
    for position,(p,lab,exterior) in enumerate(((profile,labels,(0,3)),
            (profile[::-1],{reverse(k):v for k,v in labels.items()},(3,0)))):
        actual=original(p)
        digest=entry["identities"][position]
        audit.require(identity(actual)==digest and set(lab)==set(actual["vertices"])
                      and sorted(lab.values())==list(range(m+1)),"frozen original bijection")
        change={frozenset((f"s:{s}",f"b:{s}:0")):(f"s:{1 if s==0 else 2}",f"b:{s}:0") for s in exterior}
        old=[abs(lab[f"s:{s}"]-lab[f"b:{s}:0"]) for s in exterior]
        audit.require(sorted(old)==[3,m-h+1] and old==[abs(lab[a]-lab[b]) for a,b in change.values()][::-1],
                      "literal exterior edge exchange")
        spectra=[]
        for edges in (actual["edges"],[change.get(frozenset(e),e) for e in actual["edges"]]):
            differences=[abs(lab[a]-lab[b]) for a,b in edges]
            audit.require(sorted(differences)==list(range(1,m+1)),"actual original or folded spectrum")
            spectra.append({"differences":differences,"digest":sha256(canonical([lab,sorted(sorted(e) for e in edges)])).hexdigest()})
            meter.charge(8*len(edges))
        meter.named+=1
        audit.require(meter.named<=meter.limits["named_evaluations"],"fixed named evaluation cap")
        checked=verify_certificate(actual,lab,expected_graph_digest=digest)
        audit.require(checked["valid"] and checked["edge_differences"]==spectra[0]["differences"],
                      "protected original")
        witnesses.append({"labels":lab,"graph_digest":digest,"spectra":spectra})
    return {"id":entry["id"],"source_width":len(source),"packet":rows,"marks":marks,
            "joined_rows":final,"cap_carries":cap_log,"return_carries":log,"named":witnesses}


def rejects(action,expected):
    try:
        action()
    except ValueError as exc:
        audit.require(str(exc)==expected,"exact adverse regression disposition")
    else:
        raise ValueError("adverse fixture accepted")


def main():
    config=EVIDENCE/"REGISTRATION.json"
    limits=json.loads(config.read_bytes())["fixed"]
    meter=Meter(limits)
    originals=EVIDENCE/"ORIGINALS.json"
    if sys.argv[1:]==["freeze"]:
        meter.write(originals,targets.controls())
        print(json.dumps(meter.measurements()))
        return
    audit.require(not sys.argv[1:],"unregistered fixed command")
    frozen,digest,_=meter.read(originals)
    audit.require(frozen==targets.controls() and len(frozen["controls"])==16,"frozen independent named roster")
    known_quota=known.row_counts(known.PAIR_FIVE)
    rejects(lambda:audit.verify(known.PAIR_FIVE,known_quota,meter.charge,required=(4,)),"missing actual marked growth boundary")
    rejects(lambda:operands.check_projection((("L2",0,1),("L5",1,0)),2,meter.charge),
            "exact selective projected equation")
    rejects(lambda:operands.check_projection((("L2",0,1),("L4",0,0)),2,meter.charge),
            "exact selective projected permutations")
    rejects(lambda:named.verify_return_log([],True),"exact expected returning anchor indices")
    rejects(lambda:named.verify_return_log([("L7",0,0,0)]*2,True),"exact expected returning anchor indices")
    outcomes=[record(entry,supplied_cap(entry,meter.charge),meter) for entry in frozen["controls"]]
    for width,projected in operands.PROJECTED.items():
        operands.check_projection(projected,width,meter.charge)
    for k in range(1,9):
        operands.menu_a(k,meter.charge)
    log={"originals_sha256":digest,"controls":outcomes}
    meter.write(EVIDENCE/"FIXED_CERTIFICATES.json",log)
    print(json.dumps(meter.measurements()))
    meter.write(EVIDENCE/"FIXED_MEASUREMENTS.json",meter.measurements())


if __name__=="__main__":
    main()
