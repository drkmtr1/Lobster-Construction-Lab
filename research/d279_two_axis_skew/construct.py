"""Supplied cap/return consumers and static source deductions."""

from collections import Counter

from research.d253_size_six_cap import named
from research.d267_even_packets import construct as even
from research.d268_parity_skeleton import construct as exchange
from . import model as m

EXTRA_STD=(("H3",0,7),("H1",1,8),("L4",2,1),("H5",3,2),("L2",4,5),("L5",5,3),
           ("H4",6,0),("L1",7,9),("L7",8,4),("L6",9,6),("L3",10,10))
EXTRA_STD_EVEN=(("L1",7,9),("L2",5,6),("L3",11,11),("L4",2,1),("L5",9,7),("L5",10,8),
                ("L6",3,0),("L7",8,4),("H1",0,10),("H3",6,2),("H4",4,3),("H5",1,5))
EXTRA_ALT_EVEN=(("L1",5,7),("L2",8,9),("L3",11,11),("L4",2,1),("L5",7,5),("L5",10,8),
                ("L6",3,0),("L8",9,4),("H1",0,10),("H2",6,3),("H4",1,6),("H5",4,2))
RAISED_STD=(("L1",8,10),("L2",7,8),("L3",12,12),("L4",2,1),("L5",11,9),("L6",3,0),
            ("L7",10,6),("H1",0,11),("H1",9,2),("H1",6,5),("H3",5,4),("H4",1,7),("H5",4,3))
RAISED_ALT_EVEN=(("L4",2,1),("L6",3,0),("L5",4,2),("L5",11,9),("L1",10,12),("L2",9,10),
                 ("L3",13,13),("L8",12,7),("H1",1,11),("H1",7,5),("H1",8,4),
                 ("H5",0,8),("H2",5,6),("H4",6,3))


def base(arm,path,charge):
    m.require(path in {"usual","extra","extra-even"} or (arm,path) in {("standard","raised"),("alternate","raised-even")},
              "selected exact initial source")
    raw={("standard","extra"):EXTRA_STD,("standard","extra-even"):EXTRA_STD_EVEN,
         ("alternate","extra-even"):EXTRA_ALT_EVEN,("standard","raised"):RAISED_STD,
         ("alternate","raised-even"):RAISED_ALT_EVEN}.get((arm,path),m.UNIT[arm])
    cut={"usual":m.SK[arm],"extra-even":(4,4),"raised":(4,6),"raised-even":(5,7),"extra":(3,3)}[path]
    rows=m.indexed(raw)
    m.check(rows,cut,charge)
    return rows,cut


def transport(old,cut,a,mode,charge):
    d,A=m.check(old,cut,charge)
    returns=mode!="cap"
    if returns:
        m.require(a==4 and mode in {"P1","P2"},"exact returning operand choice")
        if mode=="P2":
            rows,log=even.attach(old,even.P2,charge)
        else:
            fresh=[(h,x+len(old)*(tag[0]=="U"),y+len(old)*(tag[1]=="U")) for h,tag,x,y in named.P1]
            rows,log=named.append_packet(old,fresh,4,4,True)
    else:
        rows,log=exchange.terminal_cap(old,a,charge)
    n=(len(rows)-len(old))//2
    m.require(n>=a and len(rows)==len(old)+2*n,"independent even fresh total")
    i,w=cut
    moved=(i+n,w+n-a)
    m.require(m.check(rows,moved,charge,pins=returns)==(d-a,A-a),"exact skew transport including replacements")
    carry={(named.shift(h,a),x+n,y+n-a,e) for h,x,y,e in old if (h,e) not in {("L3",0),("L4",0)}}
    m.require(len(log)==2 and {(h,e) for h,_,_,e in log}=={(f"L{a+3}",0),(f"L{a+4}",0)}
              and carry|set(log)<=set(rows),"same old names, both indexed designations")
    return rows,moved,{"replacement":log,"ordinary":len(carry),"width":a,"mode":mode}


def symbolic(entry,charge):
    out=[]
    if (entry["arm"],entry["t"],entry["raised"])==("standard",1,"H1"):
        out.append(base("standard","raised",charge)[0])
    if (entry["arm"],entry["t"],entry["raised"])==("alternate",2,"H1"):
        out.append(base("alternate","raised-even",charge)[0])
    paths=("usual","extra","extra-even") if entry["t"]==2 else ("usual","extra")
    for path in paths:
        rows,cut=base(entry["arm"],path,charge)
        recipes=[(rows,cut)]
        if path=="extra" and entry["arm"]=="standard":
            recipes.append((rows,(4,2)))
        if entry["t"]==2 and m.counts(rows)["L5"]==1:
            recipes=[m.insert(seed,skew,"L5",1,j,charge) for seed,skew in recipes
                     if m.cut_state(len(seed),skew)[0]==-2 for j in (0,1)]
        for seed,skew in recipes:
            if m.counts(seed)["L5"]!=entry["t"]:
                continue
            if not entry["raised"]:
                out.append(seed)
            elif m.cut_state(len(seed),skew)[1]==-int(entry["raised"][1:]):
                out.append(m.insert(seed,skew,entry["raised"],2,0,charge)[0])
    return out


def retained(rows):
    return m.indexed(tuple((f"{host[0]}{host[1]}",x[1],y[1]) for host,x,y in rows))


def local_options(q,cut):
    # Reserve the literal two pins first. The returned options are an exact superset
    # of every remaining row of a completed allocation.
    F=sum(q.values())
    I,W=cut
    options={}
    for h,count in q.items():
        left=[]
        right=[]
        if count-(h in {"L3","L4"})==0:
            options[h]=(left,right)
            continue
        for i in range(F):
            if i in (2,F-1):
                continue
            k=int(h[1:])
            w=i+3-k if h[0]=="L" else F-1-k-i
            if 0<=w<F and w not in (1,F-1) and (((i>=I)==(w>=W))==(h[0]=="L")):
                (left if i<I else right).append((i,w))
        options[h]=(left,right)
    return options


def obstruction(q,cut,charge):
    options=local_options(q,cut)
    charge(sum(q.values())*len(q))
    for h,count in q.items():
        both=options[h][0]+options[h][1]
        if len(both)<count-(h in {"L3","L4"}):
            return "HOST_SLOT_"+h
    h=sum(v for k,v in q.items() if k[0]=="H")
    d,A=m.cut_state(sum(q.values()),cut)
    for direction,need in ((0,(h-d)//2),(1,(h+d)//2)):
        seats=sum(min(v,len(options[k][direction])) for k,v in q.items() if k[0]=="H")
        if seats<need:
            return "HIGH_LANE_CAPACITY"
    for col,pins in ((0,{2,sum(q.values())-1}),(1,{1,sum(q.values())-1})):
        available={r[col] for sides in options.values() for lane in sides for r in lane}
        if available|pins!=set(range(sum(q.values()))):
            return "UNREACHABLE_RESOURCE"
    f=sum(q.values())
    i,w=cut
    total_high=sum((f-1-int(k[1:]))*v for k,v in q.items() if k[0]=="H")
    drift=sum((3-int(k[1:]))*v for k,v in q.items() if k[0]=="L")
    if (total_high+drift)%2:
        return "HIGH_SUM_PARITY"
    total_i=(total_high+drift)//2
    lu,ul=(h-d)//2,(h+d)//2
    for threshold,removed,before,after,total in (
            (i,{2,f-1},lu,ul,total_i), (w,{1,f-1},ul,lu,total_high-total_i)):
        lo=[x for x in range(threshold) if x not in removed]
        hi=[x for x in range(threshold,f) if x not in removed]
        if before>len(lo) or after>len(hi):
            return "HIGH_SUM_SLOT_COUNT"
        minimum=sum(lo[:before])+sum(hi[:after])
        maximum=sum(lo[len(lo)-before:])+sum(hi[len(hi)-after:])
        if not minimum<=total<=maximum:
            return "HIGH_SUM_BOUNDS"
    def extremal(kind,direction,needed,constant):
        mandatory=[]
        flexible=[]
        for k,v in q.items():
            if k[0]!=kind or k in ("L3","L4"):
                continue
            coefficient=(3-int(k[1:]) if kind=="L" else f-1-int(k[1:]))
            early=max(0,v-len(options[k][1-direction]))
            late=min(v,len(options[k][direction]))
            mandatory.extend([coefficient]*early)
            flexible.extend([coefficient]*(late-early))
        remaining=needed-len(mandatory)
        if not 0<=remaining<=len(flexible):
            return None
        fixed=sum(mandatory)+constant
        flexible.sort()
        return fixed+sum(flexible[:remaining]),fixed+sum(flexible[len(flexible)-remaining:])

    ll=extremal("L",0,i-lu-1,-1)  # One actual LL anchor with shift -1.
    high=extremal("H",1,ul,0)
    moment=total_i+w*(w-1)//2-i*(i-1)//2
    if ll is None or high is None or max(high[0],moment-ll[1])>min(high[1],moment-ll[0]):
        return "LOWER_PREFIX_MOMENT"
    if f==11 and cut==(4,4) and "H3" in q:
        return "STANDARD_4_4_EXACT"
    return None
