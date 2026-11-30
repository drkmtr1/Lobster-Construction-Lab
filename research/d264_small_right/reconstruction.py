"""Independent raw-row audit and literal D264 profile construction."""

from collections import Counter

from research.d242_binary_interior_kernel.originals import identity, original
from research.d253_size_six_cap import named
from research.d259_small_return import core, packets, fixed as retained
from research.d262_common_seven import joins
from research.d263_balanced_pair.fixed import verify_named
from .construct import KEYS, MULTISETS, RIGHT, orientations


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def audit(rows, expected, boundary, charge):
    f = sum(expected.values())
    require(all(type(x) is type(y) is int for h,x,y in rows),"literal integer row coordinates")
    require(len(rows) == f and sorted(r[1] for r in rows) == sorted(r[2] for r in rows) == list(range(f)),
            "complete independent raw palettes")
    require(Counter(h for h,_,_ in rows) == expected, "exact independent host quotas")
    require(("L4",2,1) in rows and ("L3",f-1,f-1) in rows, "literal anchors")
    for h,x,y in rows:
        k = int(h[1:])
        require((y-x == 3-k if h[0] == "L" else x+y+k+1 == f), "independent raw equation")
        charge()
    if boundary is None:
        return
    n = f//2
    c = boundary
    require(type(c) is int and 3 <= c <= n-4, "genuine uniform boundary")
    early = [x for x in range(c)] + [2*n-x for x in range(c)]
    used = {y for _,x,y in rows if x in early}
    expected_outputs = (set(early)-{c-1}) | {2*n-c}
    require(used == expected_outputs, "independent exact exterior mark")


def indexed(rows):
    f = len(rows)
    anchors = [("L4",2,1),("L3",f-1,f-1)]
    return core.with_indices(anchors+[r for r in rows if r not in anchors])


def pump(rows, c, charge):
    f = len(rows)
    counts = Counter(h for h,*_ in rows)
    require(sorted((h,e) for h,x,y,e in rows)==sorted((h,e) for h,q in counts.items() for e in range(q)),
            "exact old terminal indices")
    require({(h,x,y) for h,x,y,e in rows if e == 0 and h in {"L3","L4"}}
            == {("L4",2,1),("L3",f-1,f-1)}, "exact old designation")
    audit([r[:3] for r in rows], counts, c, charge)
    n = f//2
    result = []
    for h,i,w,e in rows:
        upper_i, upper_w = i > n, w > n
        x, y = (f-1-i if upper_i else i), (f-1-w if upper_w else w)
        move = int(x >= c)
        result.append((h, f+1-x-move if upper_i else x+move,
                       f+1-y-move if upper_w else y+move, e))
    result.extend([("L4",c,c-1,counts["L4"]),("L4",f+1-c,f-c,counts["L4"]+1)])
    counts["L4"] += 2
    audit([r[:3] for r in result], counts, c, charge)
    named.exact_rows(result, charge, True)
    return result


def profile_record(key,t,variant=None):
    u, m = key
    w = 7 if u == 5 else 5
    p = 3 if m%2 else 1
    profile = [[p],[u]*12+[w]*8,list(MULTISETS[m]),[t]]
    if variant=="right-pair":
        profile = [[p],[1]*18,[1,1,1,1,3],[t]]
        w = 1
    extra = {}
    order = ("L1","H1","L2","H2","L3","H3","L4","H4")
    if variant=="additional-return":
        profile[2] += [3]*8
        extra = {h:f"b:2:{j+3}" for j,h in enumerate(order)}
    ports = {"L1":"b:1:0","L2":"b:1:1","H2":"b:1:2",
             "L3":"b:1:3","H3":"b:1:4","L4":"b:3:0"}
    right = {}
    for orient in orientations(key):
        indices = (2,3,4) if variant=="right-pair" else (0,1,2)
        free = [(j,profile[2][j]) for j in indices]
        ordered = ports.copy()
        for h,q in zip(RIGHT, orient, strict=True):
            position = next(j for j,(_,v) in enumerate(free) if v == q)
            index,_ = free.pop(position)
            ordered[h] = f"b:2:{index}"
        right[",".join(map(str,orient))] = ordered
    packet = ({h:f"b:1:{12+j}" for j,h in enumerate(order)} if variant!="right-pair"
              else dict(zip(order,["b:2:0","b:2:1",*(f"b:1:{j}" for j in range(5,11))],strict=True)))
    start = 11 if variant=="right-pair" else 5
    cap = {"L3":"b:0:0"} | {h:f"b:1:{start+j}" for j,h in enumerate(h for h in order if h != "L3")}
    return {"key":list(key),"t":t,"profile":profile,"core_views":right,"packet":packet,"cap":cap,
            "packet_quota":w,"extra":extra,"variant":variant,
            "digests":[identity(original(prof)) for prof in (profile,profile[::-1])]}


def freeze():
    controls = [((1,1),7,"right-pair"),((3,2),9,None),((5,3),7,"additional-return"),((7,0),7,"marked")]
    result = [profile_record(key,1) for key in KEYS]
    result.extend(profile_record(key,t,v) for key,t,v in controls)
    require(len(result) == 32 and len({tuple(x["digests"]) for x in result}) == 32, "full frozen roster")
    return result


def verify_original(entry, g5, meter):
    profile = entry["profile"]
    orientation = tuple(Counter(h for h,*_ in g5)[h] for h in RIGHT)
    ports = entry["core_views"][",".join(map(str,orientation))]
    names = retained.add_names(ports,entry["packet"])
    if entry["extra"]:
        names = retained.add_names(names,entry["extra"])
    names = retained.add_names(names,entry["cap"])
    all_ports = [*ports.values(),*entry["packet"].values(),*entry["extra"].values(),*entry["cap"].values()]
    actual = {f"b:{s}:{j}" for s,side in enumerate(profile) for j in range(len(side))}
    require(len(all_ports) == len(set(all_ports)) and set(all_ports) == actual, "exact frozen physical names")
    def side(label):
        return label.split(":")[1]
    require(ports["L4"]=="b:3:0" and entry["cap"]["L3"]=="b:0:0" and side(ports["L1"])=="1"
            and side(entry["cap"]["H3"])=="1" and all(side(ports[h])=="2" for h in RIGHT),
            "exact frozen singletons and flanks")
    pair_maps = [(ports,(2,3)),(entry["packet"],(1,2,3,4)),(entry["cap"],(1,2,4))]
    if entry["extra"]:
        pair_maps.append((entry["extra"],(1,2,3,4)))
    for host_map,pairs in pair_maps:
        require(all(side(host_map[f"L{k}"])==side(host_map[f"H{k}"]) for k in pairs),
                "frozen physical same-side pairs")
    for h,x,y,e in g5:
        _,s,j = ports[h].split(":")
        require(0 <= e < profile[int(s)][int(j)], "actual core terminal index")
    p = entry["packet_quota"]
    packet,n = packets.raw_packet(1) if p==1 else joins.homogeneous(p,meter.charge)
    first, log1 = packets.attach(g5,packet,n,True,meter.charge)
    require({(h,e) for h,x,y,e in log1} == {("L7",0),("L8",0)}, "first designated carried indices")
    require(sorted(e for h,x,y,e in first if h == "L8") == list(range(profile[3][0])), "literal exterior after return")
    before_cap = first
    extra,log_extra = [],[]
    if entry["extra"]:
        extra,n = packets.raw_packet(3)
        before_cap,log_extra = packets.attach(first,extra,n,True,meter.charge)
    cap,n = packets.raw_packet(1)
    for _ in range((profile[1][0]-1)//2):
        upper = 2*n+7
        cap = [(h,tag,x+7,y+7) for h,tag,x,y in cap]
        for h,i,w in joins.NEUTRAL:
            for a in (0,1):
                b = a ^ h.startswith("H")
                cap.append((h,"LU"[a]+"LU"[b],i+a*upper,w+b*upper))
        n += 7
        packets.checked_packet(cap,n,False,meter.charge)
    joined,log2 = packets.attach(before_cap,cap,n,False,meter.charge)
    rise = (profile[0][0]-1)//2
    f = len(joined)
    final = [(h,i+rise,w+rise,e) for h,i,w,e in joined]
    final.extend(("L3",x,x,e) for e,x in enumerate((*range(rise),*range(f+rise,f+2*rise)),1))
    named.exact_rows(final,meter.charge)
    require({(h,i-rise,w-rise,e) for h,i,w,e in final if (h,e) in {("L7",0),("L8",0)}} == set(log2),
            "designated cap projection after flank rise")
    witness = verify_named(profile,names,final,entry["digests"],400,meter)
    return {"profile":profile,"names":names,"g5":g5,"packet":packet,"first":first,"cap":cap,
            "first_designated":log1,"extra":extra,"extra_designated":log_extra,"before_cap":before_cap,
            "cap_designated":log2,"final":final,"named":witness}
