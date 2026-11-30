"""Frozen targets and deterministic original-target certificates."""

from collections import Counter

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import identity, original, reverse
from research.d253_size_six_cap import named
from research.d267_even_packets import construct as even
from research.d268_parity_skeleton import construct as exchange
from research.d269_transfer_orders import construct as preservation
from research.d270_reflected_allocation import algebra as a
from research.d270_reflected_allocation.controls import local_cap, profile_for
from research.d271_parity_shells import shell

ROSTERS = ((4,2,0,1,1),(5,2,1,2,0),(6,3,1,3,0),(7,3,2,0,0))


def make_entry(key, profile, spec):
    return {"id":key,"profile":profile,"spec":spec,
            "graphs":[identity(original(profile)),identity(original(profile[::-1]))]}


def core_roles(x,z):
    b=6+z
    return [f"L{k}" for k in range(1,9) if k!=b]+[f"H{k}" for k in range(1,6) if k!=b-2*x]


def targets(roles, delta, parity, base=60):
    result={h:base+2*(j%4) for j,h in enumerate(roles)}
    width, high = divmod(parity, 2)
    if high:
        needed=1-width
        role=next(h for h in roles if h.startswith("H") and int(h[1:])%2==needed)
        result[role]+=1
    if width^high:
        result[f"L{delta}"]+=1
    return result


def recipe(cap,x,z,parity,packets):
    core=targets(core_roles(x,z),3,parity)
    fresh={f"{tag}{j}":58+2*(j%3) for tag in "LH" for j in range(1,cap+1)}
    for h in (("H1","L3") if cap%2 else ("L1","L3")):
        fresh[h]+=1
    ns=cap+4*packets
    demand={named.shift(role,ns):q for role,q in core.items()} | fresh
    if packets:
        demand.update({f"{tag}{cap+k}":2 for tag in "LH" for k in range(1,5)})
    return core,fresh,demand


def roster():
    entries=[
        make_entry("exception-A-362",[[362],[363,365,367,369],[362+2*(j%5) for j in range(15)],[363]],
                   {"kind":"preservation","mark":[1,4],"left":[3]}),
        make_entry("exception-B",[[59],[60+2*(j%4) for j in range(18)],[61,63,65],[60]],
                   {"kind":"preservation","mark":[1,4],"left":[3,5,6,7,9,10,11,12]}),
    ]
    for h,x,z,wanted in ((10,5,1,3),(13,3,2,1)):
        sizes=(1,4,2*h-7,1)
        stub=[[1]*n for n in sizes]
        ports,_=exchange.marked_ports(stub,x,z)
        qs=targets(list(ports),3,wanted)
        entries.append(make_entry(f"exchange-{h}",profile_for(ports,qs,sizes),
                                  {"kind":"exchange","mark":[x,z]}))
    for cap,x,z,parity,packets in ROSTERS:
        h=6+cap+4*packets
        sizes=(1,2,2*h-5,1)
        ports,_=exchange.marked_ports([[1]*n for n in sizes],x,z,[])
        _,_,demand=recipe(cap,x,z,parity,packets)
        entries.append(make_entry(f"compatible-{cap}", profile_for(ports,demand,sizes),
                       {"kind":"compatible","cap":cap,"mark":[x,z],"parity":parity,"packets":packets}))
    return {"schema":"lcl.d271.originals.v1","entries":entries}


def expanded(demand,delta,horizon,family,charge,anchored=False):
    prior=shell.seed(demand,delta,anchored)
    base=Counter(row[0] for row in prior)
    tagged,g,trace=shell.outer(demand,base,delta,horizon,family,charge,anchored)
    rows=a.outside(prior,tagged,g)
    width=len(rows)
    a.audit(rows,width,delta,demand,charge)
    trace.update({"seed":prior,"shell_width":g})
    return rows, trace


def ordinary(entry,meter):
    p,spec=entry["profile"],entry["spec"]
    h=exchange.height(p)
    is_preservation=spec["kind"]=="preservation"
    if is_preservation:
        ports=preservation.names(p,spec)
        delta,horizon=1,h
    else:
        ports,ends=exchange.marked_ports(p,*spec["mark"])
        delta,horizon=3,h-1
    demand={r:exchange.quota(p,v) for r,v in ports.items()}
    rows,trace=expanded(demand,delta,horizon,spec["kind"],meter.charge)
    if is_preservation:
        leaves={r:[] for r in ports}
        for r,i,_ in rows:
            leaves[r].append(h+2+i)
        labels=preservation.labels_from(p,spec,leaves)
    else:
        labels=exchange.skeleton(p,ports,ends)
        for role,i,_,index in indices(rows,False):
            labels[f"l:{ports[role][2:]}:{index}"]=h+3+i
    return labels,trace|{"rows":rows,"ports":ports}


def indices(rows, anchored):
    width=len(rows)
    pins={("L3",width-1,width-1),("L4",2,1)} if anchored else set()
    a.require(pins<=set(rows), "both pinned row coordinates")
    used=Counter()
    result=[]
    for role,i,w in sorted(rows,key=lambda row:(row not in pins,row)):
        result.append((role,i,w,used[role]))
        used[role]+=1
    return result


def compatible(entry,meter):
    p,spec=entry["profile"],entry["spec"]
    cap,(x,z),parity,packets=spec["cap"],spec["mark"],spec["parity"],spec["packets"]
    core,fresh,final=recipe(cap,x,z,parity,packets)
    raw, core_trace=expanded(core,3,5,"core",meter.charge,True)
    incoming=indices(raw,True)
    named.exact_rows(incoming,meter.charge,True)
    current,carry=(even.attach(incoming,even.P2,meter.charge) if packets else (incoming,[]))
    a.require(shell.invariant(fresh,3)==(0,cap%2,cap%2),"canonical cap parity")
    seed,n0=local_cap(len(current),cap,1)
    base=Counter({h:1 for h in fresh})
    tagged,g,cap_trace=shell.outer(fresh,base,3,cap,"cap",meter.charge,cap=cap)
    n=n0+g
    operands=[(h,i+g,w+g) for h,i,w in seed]+a.decode(tagged,len(current)+2*n)
    joined,cap_carries=named.append_packet(current,operands,n,cap,False)
    named.exact_rows(joined,meter.charge)
    a.audit([r[:3] for r in joined],len(joined),3,final,meter.charge)
    ports,ends=exchange.marked_ports(p,x,z,[])
    labels=exchange.skeleton(p,ports,ends)
    h=exchange.height(p)
    for role,i,w,index in joined:
        terminal=f"l:{ports[role][2:]}:{index}"
        a.require(terminal not in labels and abs(h+3+i-labels[ports[role]])==h+w,"actual indexed terminal")
        labels[terminal]=h+3+i
    ordinary_carries={(named.shift(role,cap),i+n,w+n-cap,j) for role,i,w,j in current
                      if (role,j) not in {("L3",0),("L4",0)}}
    a.require(ordinary_carries<=set(joined) and {(role,j) for role,_,_,j in cap_carries}
              =={(f"L{cap+3}",0),(f"L{cap+4}",0)},"exact designated and ordinary cap carries")
    return labels,{"rows":joined,"incoming":incoming,"current":current,"cap_rows":operands,
                   "return_carries":carry,"cap_carries":cap_carries,"ports":ports,
                   "core":core_trace,"cap":cap_trace}


def verify_ends(entry, labels, meter):
    result=[]
    profile=entry["profile"]
    for k in (0,1):
        graph=original(profile if k==0 else profile[::-1])
        values=labels if k==0 else {reverse(v):q for v,q in labels.items()}
        m=len(graph["edges"])
        a.require(m<12_000 and set(values)==set(graph["vertices"])
                  and sorted(values.values())==list(range(m+1)), "frozen actual vertex bijection")
        a.require(identity(graph)==entry["graphs"][k],"literal named graph digest")
        fold_map={("s:0","b:0:0"):"s:1",("s:3","b:3:0"):"s:2"}
        actual=[]
        folded=[]
        special=[]
        for v,w in graph["edges"]:
            actual.append(abs(values[v]-values[w]))
            folded.append(abs(values[fold_map.get((v,w),v)]-values[w]))
            if (v,w) in fold_map:
                special.append((actual[-1],folded[-1]))
        keep=[x for x,_ in special]
        swap=keep if entry["spec"]["kind"]=="preservation" else keep[::-1]
        a.require(len(keep)==2 and [y for _,y in special]==swap,"literal folded exterior branches")
        a.require(sorted(actual)==sorted(folded)==list(range(1,m+1)),"actual edge difference bijections")
        meter.charge(9*m)
        meter.named+=1
        a.require(meter.named<=meter.limits["named_evaluations"],"fixed protected checker cap")
        check=verify_certificate(graph,values,expected_graph_digest=entry["graphs"][k])
        a.require(check["valid"] and check["edge_differences"]==actual,"unchanged actual-target checker")
        result.append({"labels":values,"actual":actual,"folded":folded,"graph":entry["graphs"][k]})
    return result
