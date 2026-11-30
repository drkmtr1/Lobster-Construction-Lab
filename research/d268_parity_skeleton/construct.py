"""Symbolic D268 skeletons, matching lifts and returning operands."""

from collections import Counter

from research.d242_binary_interior_kernel.originals import original
from research.d253_size_six_cap import named
from research.d259_small_return.core import require, with_indices
from research.d267_even_packets import construct as even


MARKS = ((2,0),(2,1),(3,1),(3,2))
G5 = (("L1",4,6),("L2",3,4),("L3",8,8),("L4",2,1),("L5",7,5),
      ("L7",6,2),("H1",0,7),("H3",5,0),("H4",1,3))
G6B = (("L1",4,6),("L2",7,8),("L3",10,10),("L4",2,1),("L5",5,3),
       ("L6",8,5),("L8",9,4),("H1",0,9),("H2",1,7),("H4",6,0),("H5",3,2))
CAP = {
    5: ("LL L4 2 1; LU H1 7 4; LU H2 0 -2; LU H3 1 0; LU H4 3 3; LU H5 4 5; "
        "UU L1 -2 -4; UU L2 0 -1; UU L3 -3 -3; UU L5 -1 1; UU L8 1 6; UU L9 -4 2"),
    6: ("LL L4 2 1; LU H1 4 0; LU H2 1 -2; LU H3 8 6; LU H4 0 -1; LU H5 5 5; LU H6 3 4; "
        "UU L1 -3 -5; UU L2 -2 -3; UU L3 -4 -4; UU L5 -1 1; UU L6 0 3; UU L9 1 7; UU L10 -5 2"),
    7: ("LL L4 2 1; LU H1 3 -2; LU H2 5 1; LU H3 0 -3; LU H4 1 -1; LU H5 9 8; LU H6 6 6; "
        "LU H7 4 5; UU L1 -4 -6; UU L2 -3 -4; UU L3 -5 -5; UU L5 -2 0; UU L6 1 4; "
        "UU L7 -1 3; UU L10 0 7; UU L11 -6 2"),
}


def height(profile):
    return (len(profile[1])+len(profile[2])+3)//2


def quota(profile, branch):
    _, s, i = branch.split(":")
    return profile[int(s)][int(i)]


def marked_ports(profile, x, z, left_pairs=None, preservation=False):
    h = height(profile)
    cap_left = (len(profile[1])-2)//2
    if preservation:
        p, t, ends, forced = "L1","H4",("L2","H8"),{1,2,4,8}
        compulsory = [("H1","H2"), ("L4","L8",f"L{h+1}")]
        limit = h
    else:
        b, y = h+z, h+z-x
        d = y-x
        require(1<=x<y<h and 1<=d<h and d!=x and b in (h,h+1,h+2), "exact exchange marks")
        p, t, ends, forced = f"L{x}",f"L{y}",(f"H{d}",f"L{b}"),{x,d,y}
        compulsory = [(f"H{x}",f"L{d}"), (f"H{y}",*(f"L{k}" for k in (h,h+1,h+2) if k!=b))]
        limit = h-1
    free = set(range(1,limit+1))-forced
    selected = set(sorted(free)[:cap_left] if left_pairs is None else left_pairs)
    require(selected <= free and len(selected)==cap_left,"lawful whole-pair side capacities")
    result = {p:"b:0:0",t:"b:3:0"}
    for s, local in enumerate((selected,free-selected),1):
        roles = (*compulsory[s-1], *(f"{tag}{k}" for k in sorted(local) for tag in "LH"))
        require(len(roles)==len(profile[s]),"complete actual sides")
        result.update({role:f"b:{s}:{j}" for j, role in enumerate(roles)})
    return result, ends


def skeleton(profile, ports, ends):
    m = 2*height(profile)+2+sum(map(sum,profile))
    labels = {h:int(h[1:]) if h[0]=="L" else m-int(h[1:]) for h in (*ports,*ends)}
    return {branch:labels[h] for h,branch in ports.items()} | {
        "s:0":labels[ends[0]],"s:1":0,"s:2":m,"s:3":labels[ends[1]]}


def parity(profile, ports, ends):
    labels = skeleton(profile,ports,ends)
    e = sum(labels[v] for v in ports.values() if quota(profile,v)%2==0)
    target = sum(labels.values())-labels["s:2"]
    return (target-e)%2


def select_parity(profile):
    """Exact four-mark test with a constructive single parity-changing swap."""
    for x,z in MARKS:
        ports, ends = marked_ports(profile,x,z)
        if parity(profile,ports,ends)==0:
            return (x,z), ports, ends
        labels = skeleton(profile,ports,ends)
        for side in (1,2):
            options = {(quota(profile,v)%2,labels[v]%2):h for h,v in ports.items()
                       if v.startswith(f"b:{side}:")}
            for p in (0,1):
                if (0,p) in options and (1,1-p) in options:
                    first, second = options[0,p], options[1,1-p]
                    ports[first], ports[second] = ports[second], ports[first]
                    require(parity(profile,ports,ends)==0,"exact parity-changing swap")
                    return (x,z), ports, ends
    ports, ends = marked_ports(profile,0,0,preservation=True)
    require(parity(profile,ports,ends)==0,"second marking parity admission")
    return "preservation", ports, ends


def paired_labels(profile, indices, m):
    labels = {}
    for root, end, side in ((1,0,1),(2,3,2)):
        u = indices[f"s:{root}"]
        labels.update({f"s:{end}":2*u,f"s:{root}":m-2*u})
        for s in (end,side):
            for i in range(len(profile[s])):
                branch, terminal = f"b:{s}:{i}",f"l:{s}:{i}:0"
                z = indices[branch]
                even_label, odd_label = 2*z,m-2*z
                labels[branch], labels[terminal] = ((even_label,odd_label) if s==end
                                                    else (odd_label,even_label))
    return labels


def branch_names(profile, side):
    end = 0 if side==1 else 3
    return [f"b:{end}:0",*(f"b:{side}:{j}" for j in range(len(profile[side])))]


def one_flank(profile):
    require(all(q==1 for part in profile[1:3] for q in part) and min(profile[0][0],profile[3][0])==1,
            "unit interior and at most one enlarged flank")
    large = 1 if profile[0][0]>1 else 2
    other = 3-large
    high_names, low_names = branch_names(profile,other),branch_names(profile,large)
    s = len(low_names)
    max_index = s+len(high_names)+1
    indices = {f"s:{other}":s,f"s:{large}":max_index}
    indices.update(zip(high_names,range(s+1,max_index),strict=True))
    indices.update(zip(low_names,range(s),strict=True))
    m = 2*max_index+1
    labels = paired_labels(profile,indices,m)
    end = 0 if large==1 else 3
    require(labels[f"b:{end}:0"]==0,"nominated actual zero center")
    labels.update({f"l:{end}:0:{i}":m+i for i in range(1,profile[end][0])})
    return labels,{"auxiliary":indices,"max_before_growth":m}


def two_flanks(profile):
    require(profile[0]==[2] and profile[3]==[2] and all(q==1 for part in profile[1:3] for q in part),
            "two quota-two flanks and unit interiors")
    h = height(profile)
    k,q = 2*h+1,h-1
    m,a,c,H = 2*k+1,2*q,h+6,2*h
    small = 1 if len(profile[1]) < len(profile[2]) else 2
    other = 3-small
    sn,on = branch_names(profile,small),branch_names(profile,other)
    first = {2,a}
    blocked = {q,H-q,c,H-c}
    pairs = [(v,H-v) for v in range(1,h) if v!=2 and {v,H-v}.isdisjoint(blocked)]
    for pair in pairs[:len(sn)//2-1]:
        first.update(pair)
    if len(sn)%2:
        first.add(h)
    require(len(first)==len(sn) and q not in first and c not in first,"actual reflection orbit selection")
    indices = {f"s:{small}":H,f"s:{other}":0,sn[0]:a,on[0]:c}
    indices.update(zip(sn[1:],sorted(first-{a}),strict=True))
    indices.update(zip(on[1:],sorted(set(range(k+1))-first-{0,H,q,c}),strict=True))
    labels = paired_labels(profile,indices,m)
    small_end = 0 if small==1 else 3
    labels[f"l:{small_end}:0:1"] = 2*q
    labels[f"l:{3-small_end}:0:1"] = m-2*q
    return labels,{"auxiliary":indices,"removed_pair_index":q,"small-side-reflection":sorted(first)}


def ray(mark, t):
    require(t%2==1,"odd dominant exterior")
    M=t+9
    if tuple(mark)==(2,0):
        x=3 if M==14 else 1
        path=[("H5",0),("L1",M-4),("L5",M-1),("L2",M-2)]
        cycles=[[("H3",x),("L8",M-2-x),("H4",M-6-x),("L7",x+3)], [("H1",M//2)]]
    else:
        require(tuple(mark)==(3,1),"registered other dominant ray")
        y={10:6,12:6,14:8}.get(M,3)
        path=[("H2",0),("L8",M-1),("H5",M-5),("H3",1),("L1",M-3)]
        cycles=[[("H4",M//2-2),("L5",M//2-1)], [("L2",y),("L6",y+2)]]
    walk = [*path,("L3",M)]
    rows = [(h,x,y-1) for (h,x),(_,y) in zip(walk,walk[1:])]
    for cycle in cycles:
        rows.extend((h,x,y-1) for (h,x),(_,y) in zip(cycle,cycle[1:]+cycle[:1],strict=True))
    filled = {x for _,x,_ in rows} | {M}
    return with_indices([("L4",2,1),("L3",M,M),*rows,
                         *(("L4",i,i-1) for i in range(1,M) if i!=2 and i not in filled)])


def right_gap(seed, I, W, exterior, growth):
    require(growth>=0 and W-I==3-int(exterior[1:]),"exact nonnegative exterior gap")
    require(all(((i>=I)==(w>=W))==(h[0]=="L") for h,i,w in seed),"exact genuine raw skew")
    rows = [(h,i+growth*(i>=I),w+growth*(w>=W)) for h,i,w in seed]
    rows.extend((exterior,I+j,W+j) for j in range(growth))
    return with_indices(rows)


def source(g,mark,t,charge):
    if g==5:
        rows=right_gap(G5,3,2,"L4",t-1)
    elif tuple(mark)==(2,1):
        rows=right_gap(G6B,4,2,"L5",t-1)
    elif tuple(mark)==(3,2):
        rows=named.core_seed(t)
    else:
        rows=ray(mark,t)
    named.exact_rows(rows,charge,True)
    require(len(rows)==2*g-2+t,"exact source total")
    return rows


def terminal_cap(old,a,charge):
    if a==4:
        raw=named.P1
        rows=[(h,x+len(old)*(tag[0]=="U"),y+len(old)*(tag[1]=="U")) for h,tag,x,y in raw]
    else:
        rows=[]
        r=len(old)+a
        for token in CAP[a].split(";"):
            tag,h,x,y=token.split()
            i,w=int(x),int(y)
            rows.append((h,r-i if tag[0]=="U" else i,r-w if tag[1]=="U" else w))
    result, carries=named.append_packet(old,rows,a,a,False)
    named.exact_rows(result,charge)
    require({(h,e) for h,_,_,e in carries}=={(f"L{a+3}",0),(f"L{a+4}",0)},"actual cap replacement indices")
    old_carries={(named.shift(h,a),i+a,w,e) for h,i,w,e in old if (h,e) not in {("L3",0),("L4",0)}}
    require(old_carries | set(carries)<=set(result),"ordinary rows unchanged except exact transport")
    return result,carries


def reconstruct(profile, spec, charge):
    if spec["kind"]=="two":
        labels, trace=two_flanks(profile)
        return labels,trace,False
    if spec["kind"]=="one":
        labels, trace=one_flank(profile)
        return labels,trace,False
    g,a=spec["g"],spec["cap"]
    x,z=spec["mark"]
    before=source(g,(x,z),profile[3][0],charge)
    core=before
    packets=[]
    for q in spec["packets"]:
        require(q==2,"fixed homogeneous even restoration")
        core,carries=even.attach(core,even.P2,charge)
        packets.append({"q":q,"rows":core,"designations":carries})
    final,carries=terminal_cap(core,a,charge)
    ports,ends=marked_ports(profile,x,z,spec["left_pairs"])
    labels=skeleton(profile,ports,ends)
    h=height(profile)
    for role,i,w,index in final:
        branch=ports[role]
        vertex=f"l:{branch[2:]}:{index}"
        require(vertex not in labels and abs(h+3+i-labels[branch])==h+w,"literal indexed terminal edge")
        labels[vertex]=h+3+i
    require(Counter(role for role,*_ in final)=={r:quota(profile,v) for r,v in ports.items()},
            "complete frozen actual host quotas")
    require(set(labels)==set(original(profile)["vertices"]),"complete actual named vertices")
    return labels,{"seed":before,"returns":packets,"cap_replacements":carries,
                   "final_rows":final,"ports":ports,"marks":[x,h+z-x,h+z-2*x,h+z]},True
