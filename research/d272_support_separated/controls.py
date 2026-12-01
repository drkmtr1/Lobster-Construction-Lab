"""Actual-name sparse placement and fixed original/reversal constructions."""

from collections import Counter

from research.d253_size_six_cap import named
from research.d267_even_packets import construct as even
from research.d268_parity_skeleton import construct as ex
from research.d269_transfer_orders import construct as keep
from research.d270_reflected_allocation import algebra as a
from research.d270_reflected_allocation.controls import local_cap, profile_for
from research.d271_parity_shells import controls as retained
from research.d271_parity_shells import shell
from research.d272_support_separated import supply


def placement(profile,Q):
    h=ex.height(profile)
    need=57+2*Q
    a.require(all(q>=need for s in (0,3) for q in profile[s]),"support flanks")
    capacities=((len(profile[1])-2)//2,(len(profile[2])-3)//2)
    a.require(len(profile[1])==2*capacities[0]+2 and len(profile[2])==2*capacities[1]+3
              and min(capacities)>=0 and h>=10,"exact physical shape")
    small, dense = [], []
    q=lambda name: ex.quota(profile,name)
    for side in (1,2):
        names=ex.branch_names(profile,side)[1:]
        a.require(all(1<=q(v)<=Q or q(v)>=need for v in names),"quota in admitted sparse/support bands")
        small.append([v for v in names if q(v)<=Q])
        dense.append([v for v in names if q(v)>=need])
    windows=list(range(16,h-10,6))
    a.require(all(len(v)<=c for v,c in zip(small,capacities,strict=True))
              and sum(map(len,small))<=len(windows),"named sparse pair/window capacity")
    buffer_side=next((i for i,names in enumerate(dense) if {q(v)%2 for v in names}=={0,1}),None)
    atypical=next((v for i,names in enumerate(small) for v in names if q(v)%2!=q(dense[i][0])%2),None)
    kind="exchange"
    if buffer_side is not None:
        width=sum(map(sum,profile))
        mark=next((x,z) for x,z in ((2,0),(3,2)) if buffer_side==1 or (width+h+z-x)%2==1)
        branch="dense-buffer"
    elif atypical is not None:
        mark=(2,0)
        branch="whole-pair-toggle"
    else:
        mark,_,_=ex.select_parity(profile)
        if mark=="preservation":
            kind,mark="preservation",(1,4)
        branch="homogeneous-sides"

    x,z=mark
    if kind=="preservation":
        names=keep.slots(h,x,z,[])
        compulsory=[list(names[1]),list(names[2][:3])]
        free=set(range(1,h+1))-{x,2*x,z,2*z}
        flanks=(f"L{x}",f"H{z}")
        ends=(f"L{2*x}",f"H{2*z}")
    else:
        b=h+z
        y=b-x
        dx=y-x
        compulsory=[[f"H{x}",f"L{dx}"],[f"H{y}",*(f"L{k}" for k in (h,h+1,h+2) if k!=b)]]
        free=set(range(1,h))-{x,dx,y}
        flanks=(f"L{x}",f"L{y}")
        ends=(f"H{dx}",f"L{b}")
    ports=dict(zip(flanks,("b:0:0","b:3:0"),strict=True))
    swap_roles=None
    if buffer_side is not None:
        swap_roles=compulsory[buffer_side][-2:]
        for parity,role in enumerate(swap_roles):
            v=next(v for v in dense[buffer_side] if q(v)%2==parity)
            ports[role]=v
            dense[buffer_side].remove(v)
    for side,comp in enumerate(compulsory):
        for h0 in comp:
            if h0 not in ports:
                ports[h0]=dense[side].pop(0)

    pairs={}
    next_window=iter(windows)
    swap_pair=None
    for side in (0,1):
        for v in small[side]:
            k=next(next_window)
            a.require(k in free and k+1 in free,"two alternate free offsets")
            pairs[k]=[v,dense[side].pop(0)]
            free.remove(k)
            if v==atypical:
                swap_pair=(k,k+1)
    still_free=iter(sorted(free))
    for names in dense:
        a.require(len(names)%2==0,"physical complete mates")
        for i in range(0,len(names),2):
            pairs[next(still_free)]=names[i:i+2]

    def role_map():
        return ports|{f"{tag}{k}":v for k,pair in pairs.items() for tag,v in zip("LH",pair,strict=True)}

    delta=1 if kind=="preservation" else 3
    def check(mapping):
        return shell.complete_invariant({h0:q(v) for h0,v in mapping.items()},delta)
    changed=False
    if not check(role_map()):
        if swap_roles is not None:
            u,v=swap_roles
            ports[u],ports[v]=ports[v],ports[u]
        else:
            a.require(swap_pair is not None,"parity selector actual switch")
            u,v=swap_pair
            pairs[u],pairs[v]=pairs[v],pairs[u]
        changed=True
    mapping=role_map()
    a.require(check(mapping) and set(mapping.values())==set(ex.branch_names(profile,1)+ex.branch_names(profile,2)),
              "full actual names and parity")
    a.require(sum(names[0].startswith("b:1:") for names in pairs.values())==capacities[0]
              and all(p[0].split(":")[1]==p[1].split(":")[1] for p in pairs.values()),"lawful whole-pair sides")
    return mapping,ends,{"mode":kind,"mark":list(mark),"selector":branch,"toggled":changed,
                         "pairs":pairs,"small":[len(v) for v in small],"windows":windows[:sum(map(len,small))]}


def preset_compatible():
    core={h:64+2*(i%4) for i,h in enumerate(retained.core_roles(2,0))}
    core["L3"]+=1
    core["H5"]=3
    cap={f"{tag}{k}":64+2*(k%3) for tag in "LH" for k in range(1,5)}
    cap["H2"]+=1
    cap["H4"]=3
    demand={named.shift(h,8):q for h,q in core.items()}|cap|{f"{tag}{k}":2 for tag in "LH" for k in range(5,9)}
    return core,cap,demand


def roster():
    records=[]
    make=retained.make_entry
    h=45
    records.append(make("strict-preservation",[[66],[1]*4+[61+2*(i%4) for i in range(8)],
                        [62+2*(i%5) for i in range(2*h-15)],[63]],{"kind":"direct","Q":1}))
    h=33
    records.append(make("saturated-pair-toggle",[[66],[1,62,64,66],[2]+[62+2*(i%4) for i in range(2*h-8)],[64]],
                        {"kind":"direct","Q":2}))
    h=39
    records.append(make("dense-parity-buffer",[[66],[1,3,70,65,66,67,68,69],
                        [4]+[66+2*(i%4) for i in range(2*h-12)],[67]],{"kind":"direct","Q":4}))
    records.append(make("alternate-sparse-flanks",[[2],[63,65,67,69],[64+2*(i%4) for i in range(81)],[3]],
                   {"kind":"marked","Q":3,"mark":[8,21],"left":[9]}))
    sizes=(1,2,23,1)
    ports,_=ex.marked_ports([[1]*n for n in sizes],2,0,[])
    _,_,q=preset_compatible()
    records.append(make("anchored-and-cap",profile_for(ports,q,sizes),{"kind":"compatible"}))
    return {"schema":"lcl.d272.originals.v1","entries":records}


def direct(entry,meter):
    p=entry["profile"]
    Q=entry["spec"]["Q"]
    if entry["spec"]["kind"]=="marked":
        ports=keep.names(p,entry["spec"])
        x,y=entry["spec"]["mark"]
        ends=(f"L{2*x}",f"H{2*y}")
        trace={"mode":"preservation","mark":[x,y],"selector":"alternate sparse flanks"}
    else:
        ports,ends,trace=placement(p,Q)
    h=ex.height(p)
    kind=trace["mode"]
    delta,limit=(1,h) if kind=="preservation" else (3,h-1)
    q={r:ex.quota(p,v) for r,v in ports.items()}
    sparse={}
    for role,value in q.items():
        if value>Q:
            continue
        d=shell.d(role,delta)
        sparse[role]=supply.low_block(role,delta) if role.startswith("L") else supply.high_block(d,d+1,d,delta)
    m0=[shell.d(r,delta) for r in sparse]
    b0=trace["mark"][0]+trace["mark"][1] if delta==1 else h+trace["mark"][1]
    x,z=trace["mark"]
    omissions=(2*x-1,2*z) if delta==1 else (b0-3,b0-2*x)
    a.require(all(6<=r<=limit-2 and all(abs(r-b)>=5 for b in omissions) for r in m0)
              and all(t-r>=5 for r,t in zip(sorted(m0),sorted(m0)[1:])),"actual separated shifted holes")
    rows,details=supply.complete(q,sparse,delta,limit,kind,meter.charge)
    labels=ex.skeleton(p,ports,ends)
    for role,i,w,index in retained.indices(rows,False):
        v=ports[role]
        label=h+3-(delta==1)+i
        a.require(abs(label-labels[v])==h+(delta==1)+w,"literal terminal row")
        labels[f"l:{v[2:]}:{index}"]=label
    trace.update(details|{"rows":rows,"ports":ports})
    return labels,trace,kind


def compatible(entry,meter):
    p=entry["profile"]
    core,cap,final=preset_compatible()
    raw,ct=supply.complete(core,{"H5":supply.high_block(4,5,4,3)},3,5,"core",meter.charge,True)
    incoming=retained.indices(raw,True)
    current,log=even.attach(incoming,even.P2,meter.charge)
    seed,n0=local_cap(len(current),4,1)
    a.require(shell.invariant(cap,3)==(0,0,0),"canonical sparse cap parity")
    tagged,g,cap_trace=supply.construct(cap,Counter(dict.fromkeys(cap,1)),{"H4":supply.high_block(3,4,0,3)},
                                        3,4,"cap",meter.charge,cap=4)
    n=n0+g
    operands=[(h,i+g,w+g) for h,i,w in seed]+a.decode(tagged,len(current)+2*n)
    final_rows,carry=named.append_packet(current,operands,n,4,False)
    named.exact_rows(final_rows,meter.charge)
    a.audit([r[:3] for r in final_rows],len(final_rows),3,final,meter.charge)
    ports,ends=ex.marked_ports(p,2,0,[])
    labels=ex.skeleton(p,ports,ends)
    h=ex.height(p)
    for role,i,w,index in final_rows:
        v=ports[role]
        a.require(abs(h+3+i-labels[v])==h+w,"literal cap terminal row")
        labels[f"l:{v[2:]}:{index}"]=h+3+i
    ordinary={(named.shift(k,4),i+n,w+n-4,j) for k,i,w,j in current
              if (k,j) not in {("L3",0),("L4",0)}}
    a.require(ordinary<=set(final_rows) and {(k,j) for k,_,_,j in carry}=={("L7",0),("L8",0)},
              "actual return and cap carries")
    return labels,{"rows":final_rows,"incoming":incoming,"current":current,"cap_rows":operands,
                   "return_carries":log,"cap_carries":carry,"core":ct,"cap":cap_trace,"ports":ports},"compatible"
