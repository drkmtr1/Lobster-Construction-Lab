"""Prelabel identity freeze and independent named joins for D265 controls."""

from collections import Counter
from pathlib import Path

from research.d242_binary_interior_kernel.originals import identity, original
from research.d244_terminal_cap import audit as cap_audit
from research.d253_size_six_cap import named
from research.d259_small_return import packets, fixed as retained
from research.d262_common_seven import joins
from research.d263_balanced_pair.fixed import verify_named
from research.d264_small_right import reconstruction as independent
from . import construct

ORDER = ("L1","H1","L2","H2","L3","H3","L4","H4")
CAP_ORDER = tuple(h for h in ORDER if h!="L3")
ARCHIVE = Path("evidence/runs/d244-terminal-cap-kernel-001")
CAP_SOURCE = ARCHIVE/"candidate-0007.json"
CAP_CROSSWALK = ARCHIVE/"type-314.json"
CAP_BINDINGS = {
    CAP_SOURCE.as_posix():"95bbfe937f910cf7a4d645d8251ad9ab99c056938095b09a9e41b5c814b3e5b7",
    CAP_CROSSWALK.as_posix():"68f5ed2429e4817a4ac8f8609b7d64fdfedc2ea3ef019315e60913e845427341",
}
require = construct.require


def profile(spec):
    u,e,right,t,p,j,packet_q,cap_q,flavor = spec
    sides = [[],[]]
    def add(side,q):
        position = len(sides[side-1])
        sides[side-1].append(q)
        return f"b:{side}:{position}"
    demands = construct.demand(u,e,right,t)
    ports = {"L4":"b:3:0"}
    for h in construct.FIVE_ROLES:
        side = 2 if flavor=="right-core-pair" and h in ("L2","H2") else 1
        ports[h] = add(side,demands[h])
    packet_right = flavor=="forced-binary-right-packet"
    packet = {h:add(2 if packet_right and h in ("L1","H1") else 1,packet_q) for h in ORDER}
    for h in construct.RIGHT:
        ports[h] = add(2,demands[h])
    right_cap = j==5 and not packet_right and flavor!="right-core-pair"
    cap = {"L3":"b:0:0"}
    cap.update({h:add(2 if right_cap and h in ("L4","H4") else 1,
                      (1 if h=="H3" else 3) if packet_right else cap_q) for h in CAP_ORDER})
    require(tuple(map(len,sides))==(23-j,j),"complete reduced split")
    extra = {h:add(2,3) for h in ORDER} if flavor=="return-p3" else {}
    actual = [[p],*sides,[t]]
    return {"spec":list(spec),"profile":actual,"g5":ports,"packet":packet,"extra":extra,"cap":cap,
            "originals":[identity(original(a)) for a in (actual,actual[::-1])]}


def roster():
    keys = [k for k in construct.BASE_KEYS
            if not (k[0]==1 and k[2]==2 or k[0]==5 and k[1] in (1,4) and k[2] in (1,2))]
    specs = [(u,e,list(construct.BINARY[m]),1,3 if m%2 else 1,3,3,u,"base") for u,e,m in keys]
    specs.extend([
        (1,1,[1,1,3],7,3,5,1,3,"forced-binary-right-packet"),
        (9,2,[1,3,5],5,5,3,5,9,"common4-repeat"),
        (5,3,[3,9,7],9,5,5,3,5,"right-cap-pair"),
        (3,0,[7,9,5],9,1,3,3,3,"return-p3"),
        (7,0,[1,3,3],3,5,5,3,1,"right-core-pair"),
        (11,0,[1,1,7],3,1,3,5,7,"pure-high"),
        (11,0,[1,1,1],7,3,3,5,5,"transported-mark"),
        (5,1,[3,3,3],7,1,3,3,3,"terminal-after-exterior"),
    ])
    entries = [profile(spec) for spec in specs]
    require(len(entries)==len({tuple(e["originals"]) for e in entries})==32,"32 distinct frozen original pairs")
    return entries


def quota(actual,name):
    _,s,j = name.split(":")
    return actual[int(s)][int(j)]


def validate_ports(entry,wanted):
    g,p,e,c = (entry[x] for x in ("g5","packet","extra","cap"))
    actual = entry["profile"]
    names = [*g.values(),*p.values(),*e.values(),*c.values()]
    require(len(names)==len(set(names)) and set(names)=={f"b:{s}:{j}" for s,a in enumerate(actual)
                                                        for j in range(len(a))},"literal port partition")
    require({h:quota(actual,n) for h,n in g.items()}==wanted,"exact frozen g5 quota assignment")
    def side(name):
        return name.split(":")[1]
    require(g["L4"]=="b:3:0" and c["L3"]=="b:0:0" and side(g["L1"])==side(c["H3"])=="1"
            and all(side(g[h])=="2" for h in construct.RIGHT),"literal singleton/exterior assignment")
    for ports,ks in ((g,(2,3)),(p,(1,2,3,4)),(c,(1,2,4)),(e,(1,2,3,4) if e else ())):
        require(all(side(ports[f"L{k}"])==side(ports[f"H{k}"]) for k in ks),"literal same-side whole pairs")


def cap_source(entry,meter):
    target = {h:quota(entry["profile"],n) for h,n in entry["cap"].items()} | {"L3":1,"L7":1,"L8":1}
    p = entry["spec"][-2]
    if entry["spec"][-1]=="forced-binary-right-packet":
        cross,_,_ = meter.read(CAP_CROSSWALK,CAP_BINDINGS[CAP_CROSSWALK.as_posix()])
        donor,_,_ = meter.read(CAP_SOURCE,CAP_BINDINGS[CAP_SOURCE.as_posix()])
        require(cross["type"]==314 and cross["side_mask"]==7 and cross["candidate"]==CAP_SOURCE.name,
                "exact retained compatible cap")
        n,_ = cap_audit.verify(donor["rows"],target,meter.charge)
        tagged = [(h,"LU"[a]+"LU"[b],x,y) for h,a,x,b,y in donor["rows"]]
        cap = packets.reflected(tagged,n)
    else:
        cap,n = packets.raw_packet(1)
        for _ in range((p-1)//2):
            upper = 2*n+7
            cap = [(h,tag,x+7,y+7) for h,tag,x,y in cap]
            for h,x,y in joins.NEUTRAL:
                for a in (0,1):
                    b = a ^ h.startswith("H")
                    cap.append((h,"LU"[a]+"LU"[b],x+a*upper,y+b*upper))
            n += 7
    require(packets.checked_packet(cap,n,False,meter.charge)==target,"exact actual cap demands")
    return cap,n


def verify(entry,rows,mark,meter):
    u,e,right,t,p,j,packet_q,cap_q,flavor = entry["spec"]
    expected = construct.demand(u,e,right,t)
    independent.audit([r[:3] for r in rows],expected,mark,meter.charge)
    validate_ports(entry,expected)
    names = entry["g5"]
    actual = entry["profile"]
    packet,n = packets.raw_packet(1) if packet_q==1 else joins.homogeneous(packet_q,meter.charge)
    require(all(quota(actual,name)==packet_q for name in entry["packet"].values()),"actual homogeneous first packet")
    stage,carry1 = packets.attach(rows,packet,n,True,meter.charge)
    require({(h,e) for h,x,y,e in carry1}=={("L7",0),("L8",0)} and
            sorted(e for h,x,y,e in stage if h=="L8")==list(range(t)),"literal first return and exterior")
    names = retained.add_names(names,entry["packet"])
    out = {"profile":actual,"g5":rows,"first":stage,"packet":packet,"first_designated":carry1}
    if entry["extra"]:
        extra,n = packets.raw_packet(3)
        require(all(quota(actual,name)==3 for name in entry["extra"].values()),"admitted additional P3")
        stage,carry = packets.attach(stage,extra,n,True,meter.charge)
        names = retained.add_names(names,entry["extra"])
        out.update(extra=extra,extra_designated=carry)
    cap,n = cap_source(entry,meter)
    joined,carry2 = packets.attach(stage,cap,n,False,meter.charge)
    names = retained.add_names(names,entry["cap"])
    rise = (p-1)//2
    final = [(h,i+rise,w+rise,index) for h,i,w,index in joined]
    f = len(joined)
    final.extend(("L3",x,x,index) for index,x in enumerate((*range(rise),*range(f+rise,f+2*rise)),1))
    named.exact_rows(final,meter.charge)
    require({(h,x-rise,y-rise,i) for h,x,y,i in final if (h,i) in {("L7",0),("L8",0)}}==set(carry2),
            "exact cap designated indices after flank growth")
    labels = verify_named(actual,names,final,entry["originals"],400,meter)
    return out | {"before_cap":stage,"cap":cap,"cap_designated":carry2,"final":final,"names":names,"named":labels}
