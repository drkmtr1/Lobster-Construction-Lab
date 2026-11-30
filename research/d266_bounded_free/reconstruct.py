"""Fixed original and exact first-return/cap bindings for D266."""

from pathlib import Path

from research.d242_binary_interior_kernel.originals import identity, original
from research.d244_terminal_cap import audit as cap_audit
from research.d253_size_six_cap import named
from research.d259_small_return import packets, fixed as retained
from research.d262_common_seven import construct as seven, joins
from research.d263_balanced_pair import joins as spread
from research.d263_balanced_pair.fixed import verify_named
from research.d264_small_right import reconstruction as independent
from research.d265_adjacent_five import construct as adjacent
from research.d265_adjacent_five.reconstruct import CAP_ORDER, ORDER, quota, validate_ports
from . import construct as c

ARCHIVE = Path("evidence/runs/d244-terminal-cap-kernel-001")
DONORS = {
    "T_A": (43,0,"candidate-0080.json",
            "9da30511a6d601fa3a58e14664113c3432b62b2fbd34c907d9ef859ef8eed538",
            "e8626106057617e5a74edea3a470bf74dcf0484a9c9dc5cb85512b95b1184657"),
    "T_B": (140,1,"candidate-0066.json",
            "9b405ab50960057e04579c6f943c4044c2b5fcccc2948dc1bd58d7202752a531",
            "b2d30dbc2472df415386d161ade2bad478b3da7ac69693d6ab54fb521c739614"),
}
DEPENDS = {str((ARCHIVE/file).as_posix()):sha for number,mask,candidate,cs,ts in DONORS.values()
           for file,sha in ((candidate,cs),(f"type-{number:03d}.json",ts))}
require = c.require


def wanted(q,u,pair,right,t):
    return ({"L1":q,"L4":t} | {h:u+2*(h in c.raised_hosts(q,u,pair)) for h in c.FREE}
            | dict(zip(c.common.RIGHT,adjacent.right_order(right),strict=True)))


def record(name,key,actual,ports,packet,cap,extra):
    return {"name":name,"key":[key[0],key[1],list(key[2])],"profile":actual,"g5":ports,
            "packet":packet,"cap":cap,"extra":extra,"originals":[identity(original(p)) for p in (actual,actual[::-1])]}


def hard(which):
    j = 21 if which=="T_A" else 19
    right = [5]*(5 if j==21 else 4)+[7]*4+[9]*4+[11]*4+[13]*(4 if j==21 else 3)
    left = [1,3] if j==21 else [1,1,3,3]
    actual = [[1],left,right,[1]]
    available = [[(q,f"b:{s}:{k}") for k,q in enumerate(actual[s])] for s in (1,2)]
    def take(s,q):
        index = next(k for k,(v,name) in enumerate(available[s-1]) if v==q)
        return available[s-1].pop(index)[1]
    g = {"L1":take(1,1),"L4":"b:3:0"}
    g.update({h:take(2,5) for h in c.FREE})
    p = {h:take(2,(9,11,11,9)[(k//2)]) for k,h in enumerate(ORDER)}
    g.update({h:take(2,q) for h,q in zip(c.common.RIGHT,(13,7,7),strict=True)})
    cap_demands = ({"H3":(1,3),"L1":(2,5),"H1":(2,7),"L2":(2,13),"H2":(2,13),
                    "L4":(2,7),"H4":(2,13)} if j==21 else
                   {"H3":(1,1),"L1":(1,3),"H1":(1,3),"L2":(2,7),"H2":(2,7),
                    "L4":(2,13),"H4":(2,13)})
    cap = {"L3":"b:0:0"} | {h:take(*source) for h,source in cap_demands.items()}
    require(not any(available),"complete literal discriminator name partition")
    return record(which,(1,5,(0,0)),actual,g,p,cap,{})


def synthetic(name,ell,key,right,t,p,pair_sides,packet_left,packet_quota,cap_quota,extra=False):
    q,u,pair = key
    ports = {"L4":"b:3:0"}
    sides = [[],[]]
    def add(side,value):
        pos = len(sides[side-1])
        sides[side-1].append(value)
        return f"b:{side}:{pos}"
    demands = wanted(q,u,pair,right,t)
    ports["L1"] = add(1,q)
    ports.update({h:add(pair_sides[k//2],demands[h]) for k,h in enumerate(c.FREE)})
    packet = {h:add(1 if k//2<packet_left else 2,packet_quota) for k,h in enumerate(ORDER)}
    ports.update({h:add(2,demands[h]) for h in c.common.RIGHT})
    leftpairs = (ell-2)//2 - pair_sides.count(1) - packet_left
    require(0<=leftpairs<=3,"lawful cap pairs")
    cap = {"L3":"b:0:0","H3":add(1,cap_quota)}
    cap.update({h:add(1 if k//2<leftpairs else 2,cap_quota)
                for k,h in enumerate(("L1","H1","L2","H2","L4","H4"))})
    require(tuple(map(len,sides))==(ell,23-ell),"exact reduced split")
    extra_ports = {h:add(2,3) for h in ORDER} if extra else {}
    return record(name,key,[[p],*sides,[t]],ports,packet,cap,extra_ports)


def roster():
    return [hard("T_A"),hard("T_B"),
            synthetic("l2-binary-high",2,(5,1,(2,2)),(1,3,3),3,7,(2,2),0,1,3),
            synthetic("l4-binary-mixed",4,(3,1,(0,1)),(3,3,3),7,1,(2,2),0,1,3),
            synthetic("l6-opposite-homogeneous",6,(7,5,(0,2)),(3,5,11),5,3,(1,2),1,3,5),
            synthetic("l8-marked-mixed",8,(11,5,(1,2)),(3,3,3),5,7,(1,2),1,3,5),
            synthetic("l10-free4",10,(9,9,(1,1)),(1,3,7),9,3,(2,1),2,5,3),
            synthetic("l12-binary-optional-right",12,(3,1,(0,1)),(1,3,3),7,3,(1,2),3,1,3),
            synthetic("l14-common-seven",14,(3,1,(0,0)),(1,1,1),9,7,(2,2),4,3,1),
            synthetic("l16-middle-thirteen",16,(13,13,(0,0)),(1,3,5),3,7,(1,1),4,3,5),
            synthetic("l18-small-right-overlap",18,(5,5,(1,1)),(1,1,3),3,1,(1,1),3,1,3),
            synthetic("l20-additional-p3",20,(1,1,(0,0)),(1,1,1),7,3,(1,1),4,1,3,True)]


def cap_operand(entry,meter):
    target = {h:quota(entry["profile"],n) for h,n in entry["cap"].items()} | {"L3":1,"L7":1,"L8":1}
    floor = min(target[h] for h in CAP_ORDER)
    variant = entry["name"]
    if variant in DONORS:
        number,mask,filename,cs,ts = DONORS[variant]
        source,_,_ = meter.read(ARCHIVE/filename,cs)
        relation,_,_ = meter.read(ARCHIVE/f"type-{number:03d}.json",ts)
        require(relation["type"]==number and relation["side_mask"]==mask and relation["candidate"]==filename,
                "exact archived cap disposition")
        relative = {h:target[h]-floor+1 for h in CAP_ORDER}
        demand = {h:min(q,5) for h,q in relative.items()} | {"L3":1,"L7":1,"L8":1}
        tagged = source["rows"]
        n,marks = cap_audit.verify(tagged,demand,meter.charge)
        for h in CAP_ORDER:
            while demand[h]<relative[h]:
                tagged = joins.loop(tagged,h,marks[3-int(h[1:])],meter.charge)
                demand[h] += 2
                n,marks = cap_audit.verify(tagged,demand,meter.charge,need=False)
        raw = spread.decode(tagged,n)
    else:
        raw,n = packets.raw_packet(1)
    for _ in range((floor-1)//2):
        upper = 2*n+7
        raw = [(h,tag,x+7,y+7) for h,tag,x,y in raw]
        for h,x,y in joins.NEUTRAL:
            for a in (0,1):
                b = a ^ h.startswith("H")
                raw.append((h,"LU"[a]+"LU"[b],x+a*upper,y+b*upper))
        n += 7
    require(packets.checked_packet(raw,n,False,meter.charge)==target,"exact cap demands at actual names")
    return raw,n


def verify(entry,meter):
    q,u,pair = entry["key"]
    t = entry["profile"][3][0]
    actual = entry["profile"]
    right = tuple(quota(actual,entry["g5"][h]) for h in c.common.RIGHT)
    demand = wanted(q,u,tuple(pair),right,t)
    validate_ports(entry,demand)
    if entry["name"]=="l14-common-seven":
        rows,_ = seven.supplied(q,t,1,meter.charge)
    else:
        rows = c.expand(c.base_seed(q,u,tuple(pair),meter.charge),right,t,meter.charge)
    independent.audit([r[:3] for r in rows],demand,None,meter.charge)
    p = [quota(actual,entry["packet"][h]) for h in ORDER]
    if entry["name"] in DONORS:
        packet,n,_ = spread.returning({"kind":"spread","low":p[::2],"high":p[1::2]}, {}, meter)
    else:
        require(len(set(p))==1,"exact homogeneous fixture packet")
        packet,n = packets.raw_packet(1) if p[0]==1 else joins.homogeneous(p[0],meter.charge)
    joined,carry1 = packets.attach(rows,packet,n,True,meter.charge)
    require({(h,e) for h,x,y,e in carry1}=={("L7",0),("L8",0)}
            and sorted(e for h,x,y,e in joined if h=="L8")==list(range(t)),"first exact anchor replacements")
    maps = retained.add_names(entry["g5"],entry["packet"])
    out = {"g5":rows,"packet":packet,"first":joined,"first_designated":carry1}
    if entry["extra"]:
        raw,n = packets.raw_packet(3)
        joined,carry = packets.attach(joined,raw,n,True,meter.charge)
        maps = retained.add_names(maps,entry["extra"])
        out.update(extra=raw,extra_designated=carry)
    out["before_cap"] = joined
    cap,n = cap_operand(entry,meter)
    joined,carry2 = packets.attach(joined,cap,n,False,meter.charge)
    maps = retained.add_names(maps,entry["cap"])
    f,r = len(joined),(actual[0][0]-1)//2
    final = [(h,x+r,y+r,e) for h,x,y,e in joined]
    final.extend(("L3",x,x,e) for e,x in enumerate((*range(r),*range(f+r,f+2*r)),1))
    named.exact_rows(final,meter.charge)
    require({(h,x-r,y-r,e) for h,x,y,e in final if (h,e) in {("L7",0),("L8",0)}}==set(carry2),
            "exact cap projection after flank growth")
    names = verify_named(actual,maps,final,entry["originals"],400,meter)
    return out | {"profile":actual,"cap":cap,"cap_designated":carry2,"final":final,"names":maps,"named":names}
