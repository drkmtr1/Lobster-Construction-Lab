"""Frozen hard targets, named reconstruction and independent endpoint checks."""

from collections import Counter
from hashlib import sha256

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse
from research.d253_size_six_cap import named as retained
from . import audit, known, model


def target(key,left,right,*,restore=0,v=1,lift_v=None,hard=None):
    if lift_v is None:
        lift_v=v
    def profile(l,r,p,t,q):
        return [[p],list(l)+[q],list(r)+[1]*9+[restore]*8*bool(restore),[t]]
    p0=profile(left,right,1,1,v)
    l1=[q+2+2*(q==5) for q in left]
    r1=[q+2+2*(q==5) for q in right]
    if key in ("T5","T7-9"):
        l1,r1=[lift_v],[1]*12
    if key=="unit-base":
        l1,r1=[5],[5]*12
    if key=="raised-H1":
        # Upper seed H1=7 with marked independent increments, common rise twice tested elsewhere.
        l1,r1=[3],sorted([11]+[9]*11)
    p1=profile(l1,r1,7,5,lift_v)
    return {"id":key,"cap":[list(left),list(right)],"profiles":[p0,p1],
            "identities":[[identity(original(p)),identity(original(p[::-1]))] for p in (p0,p1)],"restore":restore,"hard":hard}


def freeze():
    targets=[]
    for mode in ("five","unit"):
        for nl in range(1,14,2):
            nr=13-nl
            for side in (0,1):
                if side==1 and not nr:
                    continue
                common,special=(1,5) if mode=="five" else (5,1)
                caps=[[common]*nl,[common]*nr]
                caps[side][0]=special
                targets.append(target(f"{mode}-{nl}-{'left' if side==0 else 'right'}",*map(sorted,caps),hard=mode))
    controls=[target("T5",[5],[1]*12,v=5),target("T7-9",[7],[1]*12,v=7,lift_v=9),
              target("unit-base",[1],[1]*12),target("return-P1",[1],[1]*12,restore=1),
              target("return-P3",[1],[1]*12,restore=3),target("raised-H1",[1],[5]*11+[7])]
    audit.require(len(targets)==26 and len(controls)==6,"exact bounded hard and additional registry")
    return {"schema":"lcl.d256.originals.v1","targets":targets,"controls":controls}


def quota_core(q,t):
    if q==1:
        return retained.core_seed(t)
    # These exact small left rays are retained in D246's checked source.
    literals={5:((3,7,10,11,12),((1,3),(14,14),(2,1),(8,6),(13,10),(4,0),(6,7),(9,2),(5,5),(0,9)),(7,5)),
              7:((3,4,8,9,11,13,14),((1,3),(16,16),(2,1),(15,13),(5,2),(10,6),(7,8),(6,7),(12,0),(0,11)),(8,6))}
    def skew(source,c):
        i,w=c
        audit.require(all(((x>=i)==(y>=w))==h.startswith("L") for h,x,y in source),"exact fixed core exterior cut")
        d=t-1
        return [(h,x+d*(x>=i),y+d*(y>=w)) for h,x,y in source]+[("L5",i+k,w+k) for k in range(d)]
    if q in literals:
        ix,places,cut=literals[q]
        hosts=("L1","L3","L4","L5","L6","L7","H1","H3","H4","H5")
        raw=skew([(h,*loc) for h,loc in zip(hosts,places,strict=True)]+[("L2",i,i+1) for i in ix],cut)
    elif q==9:
        # D246 nine-center skew with its exact five-column outer prefix.
        inside=[("L6",3,0),("L7",8,4),("H3",2,3),("H5",1,2)]
        inside.extend(("L2",i,i+1) for i in (0,4,5,6,7))
        prefix=[("H4",0,0,1,4),("H1",1,1,0,0),("L1",0,1,0,3),("L2",0,3,0,4),
                ("L5",0,4,0,2),("L2",1,2,1,1),("L2",1,3,1,2),("L2",1,4,1,3)]
        top=q+t+8
        raw=[(h,top-i if a else i,top-w if b else w) for h,a,i,b,w in prefix]
        raw.extend((h,i+5,w+5) for h,i,w in skew(inside,(4,2)))
        raw.extend([("L4",2,1),("L3",top,top)])
    else:
        raise ValueError("unregistered finite L2 control quota")
    counts=Counter()
    top=len(raw)-1
    result=[]
    for h,i,w in sorted(raw,key=lambda row:(row not in {("L4",2,1),("L3",top,top)},row)):
        result.append((h,i,w,counts[h]))
        counts[h]+=1
    audit.require(counts["L2"]==q and counts["L5"]==t,"actual L2 and right-flank controls")
    return result


def verify_return_log(return_log,restored):
    audit.require(len(return_log)==(2 if restored else 0)
                  and {(h,e) for h,_,_,e in return_log}==({("L7",0),("L8",0)} if restored else set()),
                  "exact expected returning anchor indices")


def verify_packet_binding(rows,packet,restored,source_width,joined,F2,advance,return_log,cap_log,n):
    # Keep the exact designated indices when inherited same-host ordinary rows also survive.
    actual={(h,i,w,e) for h,i,w,e in rows}
    verify_return_log(return_log,restored)
    for host,x,w,index in return_log:
        audit.require((retained.shift(host,7),x+n+advance,w+n-7+advance,index) in actual,"literal retained returning row")
    trace=source_width+2*n-7
    cap_expected=Counter((h,trace-x if a else x,trace-w if b else w) for h,a,x,b,w in packet)
    selected=Counter((h,x-advance,w-advance) for h,x,w,index in rows
                     if h in model.INTERIOR or (h,index) in {("L3",0),("L10",0),("L11",0)})
    audit.require(selected==cap_expected and len(cap_log)==2 and {(h,e) for h,_,_,e in cap_log}=={("L10",0),("L11",0)}
                  and all(cap_expected[h,x,w]==1 and (h,x+advance,w+advance,e) in actual for h,x,w,e in cap_log),"exact designated cap projection and carries")
    ordinary={(h,x+advance,w+advance,e) for h,x,w,e in joined}
    extra=actual-ordinary
    expected={("L3",x,x,k+1) for k,x in enumerate((*range(advance),*range(F2+advance,F2+2*advance)))}
    audit.require(ordinary<=actual and extra==expected,"exact left exterior growth identities")


def certify(entry,stage,packet,mask,meter):
    profile=entry["profiles"][stage]
    left_count,right_count=map(len,entry["cap"])
    names={"L3":"b:0:0"}
    source=quota_core(profile[1][left_count],profile[3][0])
    retained.exact_rows(source,meter.charge,True)
    core_names={"L2":f"b:1:{left_count}","L5":"b:3:0"}
    core_names.update({h:f"b:2:{right_count+i}" for i,h in enumerate(retained.CORE_R)})
    return_log=[]
    if entry["restore"]:
        r=entry["restore"]
        origin=len(source)
        old=[(h,x+origin*(tag[0]=="U"),y+origin*(tag[1]=="U")) for h,tag,x,y in (retained.P1 if r==1 else retained.P3)]
        source,return_log=retained.append_packet(source,old,4*r,4,True)
        retained.exact_rows(source,meter.charge,True)
        core_names={retained.shift(h,4):key for h,key in core_names.items()}
        for k in range(1,5):
            core_names[f"L{k}"]=f"b:2:{right_count+9+2*(k-1)}"
            core_names[f"H{k}"]=f"b:2:{right_count+10+2*(k-1)}"
    quota=known.row_counts(packet)
    n,marks=audit.verify(packet,quota,meter.charge,F=len(source))
    for side,hosts in enumerate(model.sides(mask),1):
        cap_count=(left_count,right_count)[side-1]
        slots=list(range(cap_count))
        for host in hosts:
            j=next((j for j in slots if quota[host]==profile[side][j]),None)
            audit.require(j is not None,"exact numerical quotas on their real branch names")
            slots.remove(j)
            names[host]=f"b:{side}:{j}"
        audit.require(not slots,"no unused actual cap name")
    turn=len(source)+2*n-7
    joined,cap_log=retained.append_packet(source,[(h,turn-x if a else x,turn-w if b else w) for h,a,x,b,w in packet],n,7,False)
    names.update({retained.shift(h,7):key for h,key in core_names.items()})
    advance=(profile[0][0]-1)//2
    F2=len(joined)
    rows=[(h,i+advance,w+advance,e) for h,i,w,e in joined]
    rows.extend(("L3",x,x,j+1) for j,x in enumerate((*range(advance),*range(F2+advance,F2+2*advance))))
    retained.exact_rows(rows,meter.charge)
    verify_packet_binding(rows,packet,bool(entry["restore"]),len(source),joined,F2,advance,return_log,cap_log,n)
    h=(len(profile[1])+len(profile[2])+3)//2
    graph=original(profile)
    m=len(graph["edges"])
    audit.require(m==2*h+2+len(rows) and m+1<=224 and len(set(names.values()))==len(names),"exact actual vertex bounds and branch names")
    labels={"s:0":m-h+4,"s:1":0,"s:2":m,"s:3":h+2}
    labels.update({name:int(slot[1:]) if slot.startswith("L") else m-int(slot[1:]) for slot,name in names.items()})
    for slot,x,w,index in rows:
        parent=names[slot]
        v="l:"+parent[2:]+f":{index}"
        audit.require(v not in labels and abs(h+3+x-labels[parent])==h+w,"exact terminal edge and actual index")
        labels[v]=h+3+x
    witnesses=[]
    difference_count=0
    for j,(p,lab,exterior) in enumerate(((profile,labels,(0,3)),(profile[::-1],{reverse(k):v for k,v in labels.items()},(3,0)))):
        actual=original(p)
        ident=entry["identities"][stage][j]
        audit.require(identity(actual)==ident and set(lab)==set(actual["vertices"]) and sorted(lab.values())==list(range(m+1)),"frozen original bijection")
        change={frozenset((f"s:{s}",f"b:{s}:0")):(f"s:{1 if s==0 else 2}",f"b:{s}:0") for s in exterior}
        before=[abs(lab[f"s:{s}"]-lab[f"b:{s}:0"]) for s in exterior]
        audit.require(sorted(before)==[3,m-h+1] and before==[abs(lab[a]-lab[b]) for a,b in change.values()][::-1],"literal exterior exchange and reversal")
        spectra=[]
        for edges in (actual["edges"],[change.get(frozenset(e),e) for e in actual["edges"]]):
            differences=[abs(lab[u]-lab[v]) for u,v in edges]
            audit.require(sorted(differences)==list(range(1,m+1)),"actual edge spectrum")
            spectra.append({"differences":differences,"digest":sha256(canonical([lab,sorted(sorted(e) for e in edges)])).hexdigest()})
            difference_count+=len(edges)
            meter.charge(8*len(edges))
        meter.named+=1
        audit.require(meter.named<=meter.limits["named_evaluations"],"protected named evaluation ceiling")
        protected=verify_certificate(actual,lab,expected_graph_digest=ident)
        audit.require(protected["valid"] and protected["edge_differences"]==spectra[0]["differences"],"protected actual original")
        witnesses.append({"labels":lab,"graph_digest":ident,"spectra":spectra})
    return {"id":entry["id"],"packet":packet,"mask":mask,"marks":marks,"source_width":len(source),"rows":rows,
            "cap_carries":cap_log,"return_carries":return_log,"named":witnesses,"actual_differences":difference_count}
