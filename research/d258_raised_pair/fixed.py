"""Apply fixed D258 controls and verify actual original, fold and reversal."""

from hashlib import sha256
from pathlib import Path
import json

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse
from research.d253_size_six_cap import named as retained
from research.d254_archived_donor.crosswalk import Meter
from research.d256_size_seven_cap import audit, known, model, named
from research.d257_relative_cap import operands as caps
from . import crosswalk, operands, targets


EVIDENCE=targets.EVIDENCE


def cap(entry,charge):
    u,v=entry["u"],entry["v"]
    vector=entry["selection"]["vector"]
    singleton=entry["cap_quotas"]["H3"]-u+1
    if vector=="001000":
        audit.require(singleton==1,"single-elevation singleton guard")
        quota=model.demands((1,)*13)
        quota["H4"]=v-u+1
        rows=known.grow(list(known.PAIR_FIVE),quota,charge)
    else:
        rows=known.left(singleton,charge)
        if vector=="222222":
            for _ in range((v-u)//2):
                rows=known.shell(rows,charge,selective=True)
        elif vector!="000000":
            k=sum(map(int,vector))
            for _ in range((v-u)//2):
                rows=caps.selective(rows,k,charge,whole_three=vector=="222000")
    rows=caps.common(rows,u,charge)
    quota=model.demands(tuple(entry["cap_quotas"][h] for h in model.INTERIOR))
    audit.verify(rows,quota,charge)
    return rows,quota


def record(entry,rows,meter):
    profile=entry["profile"]
    ports={"L5":"b:3:0"}
    for side,(a,b) in enumerate(zip(entry["cap_hosts"],entry["core_hosts"],strict=True),1):
        ports.update({h:f"b:{side}:{len(a)+i}" for i,h in enumerate(b)})
    source=operands.supply(entry,meter.charge)
    base_source=list(source)
    rest=entry["restore"]
    return_log=[]
    if rest:
        f=len(source)
        returning=[(h,x+f*(tag[0]=="U"),y+f*(tag[1]=="U"))
                   for h,tag,x,y in (retained.P1 if rest==1 else retained.P3)]
        source,return_log=retained.append_packet(source,returning,4*rest,4,True)
        retained.exact_rows(source,meter.charge,True)
        ports={retained.shift(h,4):p for h,p in ports.items()}
        first=len(profile[2])-8
        for i in range(8):
            ports[f"{'LH'[i%2]}{i//2+1}"]=f"b:2:{first+i}"
    packet,quota=rows
    n,marks=audit.verify(packet,quota,meter.charge,F=len(source))
    names={"L3":"b:0:0"}
    for side,hosts in enumerate(entry["cap_hosts"],1):
        names.update({h:f"b:{side}:{i}" for i,h in enumerate(hosts)})
    audit.require(set(names)==set(model.INTERIOR)|{"L3"} and
                  tuple(map(set,entry["cap_hosts"]))==tuple(map(set,model.sides(entry["selection"]["mask"]))),
                  "lawful actual whole-pair cap assignment")
    names.update({retained.shift(h,7):p for h,p in ports.items()})
    turn=len(source)+2*n-7
    raw=[(h,turn-x if a else x,turn-y if b else y) for h,a,x,b,y in packet]
    joined,cap_log=retained.append_packet(source,raw,n,7,False)
    advance=(profile[0][0]-1)//2
    width=len(joined)
    final=[(h,x+advance,y+advance,e) for h,x,y,e in joined]
    final.extend(("L3",x,x,i+1) for i,x in enumerate((*range(advance),*range(width+advance,width+2*advance))))
    retained.exact_rows(final,meter.charge)
    named.verify_packet_binding(final,packet,bool(rest),len(source),joined,width,advance,return_log,cap_log,n)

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
            differences=[abs(lab[u]-lab[v]) for u,v in edges]
            audit.require(sorted(differences)==list(range(1,m+1)),"actual original or folded spectrum")
            spectra.append({"differences":differences,"digest":sha256(canonical([lab,sorted(sorted(e) for e in edges)])).hexdigest()})
            meter.charge(8*len(edges))
        meter.named+=1
        audit.require(meter.named<=meter.limits["named_evaluations"],"fixed named evaluation cap")
        checked=verify_certificate(actual,lab,expected_graph_digest=digest)
        audit.require(checked["valid"] and checked["edge_differences"]==spectra[0]["differences"],"protected original")
        witnesses.append({"labels":lab,"graph_digest":digest,"spectra":spectra})
    return {"id":entry["id"],"source_width":len(source),"base_core_rows":base_source,
            "packet":packet,"marks":marks,"joined_rows":final,"cap_carries":cap_log,
            "return_carries":return_log,"named":witnesses}


def rejects(action,expected):
    try:
        action()
    except ValueError as exc:
        audit.require(str(exc)==expected,"exact adverse regression disposition")
    else:
        raise ValueError("adverse fixture accepted")


def main():
    limits=json.loads((EVIDENCE/"REGISTRATION.json").read_bytes())["fixed"]
    meter=Meter(limits)
    frozen,digest,_=meter.read(EVIDENCE/"ORIGINALS.json")
    catalog,dh,_=meter.read(EVIDENCE/"CROSSWALK.json",frozen["crosswalk_sha256"])
    audit.require(frozen["controls"]==targets.freeze(catalog) and len(frozen["controls"])==16,
                  "frozen independent named roster")
    rejects(lambda:operands.closed_band(5,5),"closed block crossing range")
    rejects(lambda:operands.cut([("L5",4,2)],4,3),"exact returning skew cut")
    row=("L7",0,0,0)
    rejects(lambda:named.verify_return_log([],True),"exact expected returning anchor indices")
    rejects(lambda:named.verify_return_log([row]*2,True),"exact expected returning anchor indices")
    rejects(lambda:named.verify_return_log([row,("L8",0,0,0)],False),"exact expected returning anchor indices")
    outcomes=[record(entry,cap(entry,meter.charge),meter) for entry in frozen["controls"]]
    stronger=[]
    for q,p,h3,t in ((5,3,7,5),(7,9,3,3)):
        rows,cut=operands.small(q,p,h3,t,meter.charge)
        retained.exact_rows(rows,meter.charge,True)
        quotas={host:sum(h==host for h,*_ in rows) for host in ("L2","L3","H3","L5")}
        audit.require(quotas=={"L2":q,"L3":p,"H3":h3,"L5":t},"exact independent small growth control")
        stronger.append({"quotas":quotas,"pre_growth_cut":cut,"core_rows":rows})
    meter.write(EVIDENCE/"FIXED_CERTIFICATES.json",{"originals_sha256":digest,"crosswalk_sha256":dh,
                                                  "controls":outcomes,"literal_independent_controls":stronger})
    print(json.dumps(meter.measurements()))
    meter.write(EVIDENCE/"FIXED_MEASUREMENTS.json",meter.measurements())


if __name__=="__main__":
    main()
