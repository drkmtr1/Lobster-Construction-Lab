"""Deterministic certificates for the independently frozen D277 controls."""

from collections import Counter

from research.d259_small_return import core, fixed as physical, packets
from research.d267_even_packets import construct as even
from research.d268_parity_skeleton import construct as cap
from research.d253_size_six_cap.named import shift
from . import construct


def transport(old, new, replacements, a, outgoing, charge):
    n = (len(new)-len(old))//2
    construct.exact_rows(new,charge,outgoing)
    core.require(len(new)==len(old)+2*n,"even fresh size")
    carries = {(shift(h,a),x+n,w+n-a,e) for h,x,w,e in old
               if (h,e) not in {("L3",0),("L4",0)}}
    core.require(len(replacements)==2 and {(h,e) for h,_,_,e in replacements}==
                 {(f"L{a+3}",0),(f"L{a+4}",0)} and carries|set(replacements)<=set(new),
                 "literal ordinary and designated carries")
    return {"rows":new,"replacements":replacements,"ordinary_count":len(carries)}


def certify(entry,meter,path):
    charge=meter.charge
    mode=entry["core"]
    if mode=="seven":
        seed=construct.common_seven_fixed(entry["q"],entry["t"],charge)
    elif mode=="333":
        seed=construct.triple_fixture(charge)
    else:
        core.require(mode=="midpoint","registered fixture")
        seed=construct.dominant_boundary(charge)
    rows=seed
    returns=[]
    if mode!="midpoint":
        raw,n=packets.raw_packet(1)
        returned,log=packets.attach(rows,raw,n,True,charge)
        returns.append(transport(rows,returned,log,4,True,charge))
        rows=returned
    if mode=="333":
        returned,log=even.attach(rows,even.P2,charge)
        returns.append(transport(rows,returned,log,4,True,charge))
        rows=returned
    a=6 if mode=="midpoint" else 4
    capped,log=cap.terminal_cap(rows,a,charge)
    terminal=transport(rows,capped,log,a,False,charge)
    profile=entry["profile"]
    rise=(profile[0][0]-1)//2
    final=[(h,x+rise,w+rise,e) for h,x,w,e in capped]
    final.extend(("L3",x,x,e) for e,x in enumerate((*range(rise),*range(len(capped)+rise,len(capped)+2*rise)),1))
    construct.exact_rows(final,charge)
    ports,_=cap.marked_ports(profile,3,2,())
    core.require(ports==entry["ports"] and Counter(h for h,*_ in final)==
                 {role:cap.quota(profile,port) for role,port in ports.items()},"independently frozen exact ports")
    candidate={"case":entry["case"],"incoming":seed,"returns":returns,"cap":terminal,"final":final}
    location=path/(entry["case"]+"-raw.json")
    meter.write(location,candidate)
    _,digest,_=meter.read(location)
    named=physical.verify_named(profile,ports,final,entry["digests"],meter)
    return candidate|{"named":named,"raw_sha256":digest}


def adverse(charge):
    unit,i,w=core.seed("unit",charge)
    widened=construct.exterior(unit,i,w,1,charge)
    odd=construct.exterior(unit,i,w,2,charge)
    core.verify(odd,i+1,w+1,charge,shared=True)
    physical.rejects(lambda:core.verify(widened,i,w,charge,shared=True),"exact g5 shared sum")
    physical.rejects(lambda:construct.widen(unit,i+1,w,(("L4",0,0),),charge),"actual threshold sides")
    physical.rejects(lambda:construct.widen(unit,i,w,(("L4",0,0),("L4",1,0)),charge),
                     "complete local gap permutations")
    corrupt=[(h,x,y,99 if h=="L4" and e==0 else e) for h,x,y,e in widened]
    physical.rejects(lambda:construct.exact_rows(corrupt,charge,True),"actual returned identities")
    new,log=packets.attach(widened,*packets.raw_packet(1),True,charge)
    physical.rejects(lambda:transport(widened,new,[log[0],log[0]],4,True,charge),
                     "literal ordinary and designated carries")
    odd_join,odd_log=packets.attach(odd,*packets.raw_packet(1),True,charge)
    odd_transport=transport(odd,odd_join,odd_log,4,True,charge)
    high=core.neutral_small(widened,charge)
    construct.verify(high,dict.fromkeys(construct.seven.SEVEN,3)|{"L1":3,"L4":2},charge)
    return {"odd_and_even_gaps":[odd,widened],"odd_transport":odd_transport,"even_g8":high,
            "rejections":["obsolete shared sum","misaligned cut","palette collision","wrong anchor index",
                          "duplicate replacement"]}
