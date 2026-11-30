"""Independent named checks for fixed physical and newly supplied relative operands."""

from collections import Counter
from hashlib import sha256
import json

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse
from research.d253_size_six_cap import known, model, named
from research.d254_archived_donor.crosswalk import Meter, recover, require
from research.d254_archived_donor.verification import bind_named, regressions
from . import core, selective
from .crosswalk import D253, D253_TARGETS, D254_CUSTODY, EVIDENCE, donor_rows


def check(graph, labels, key, meter):
    meter.named+=1
    require(meter.named<=meter.limits["named_evaluations"],"exact protected evaluation ceiling")
    verdict=verify_certificate(graph,labels,expected_graph_digest=key)
    meter.charge(5*len(graph["edges"]))
    return verdict


def relative(target, link, support, levels, sources, meter):
    require(target["id"]==link["key"] and target["family"]==support["family"] and link["support"]==support["id"] and
            support["hosts"]==model.cap_roles(support["mask"])[target["elevated"]],"literal relative support, key and mask binding")
    source=sources[link["donor"]]
    packet=known.grow_to(donor_rows(source,meter),model.demands(link["target"]),meter.charge)
    grown=selective.lift(packet,support,levels,meter.charge)
    output=[]
    counts=0
    for stage,rows in enumerate((packet,grown)):
        _,q,_=recover(rows,meter.charge)
        outcome=named.variant(target,q,support["mask"],rows,stage,
                              lambda g,l,k:check(g,l,k,meter),meter.charge)
        counts+=bind_named(target,support["mask"],stage,outcome,rows,meter)
        output.append({"packet":rows,"named":outcome})
    return {"key":target["id"],"link":link,"levels":sorted(levels),"source":source,
            "differences":counts,"variants":output}


def adopted_packet(profile,sizes,archive,references,inventory,shells,meter):
    sides=[sorted(profile[j][:n]) for j,n in enumerate(sizes,1)]
    low=min(x for side in sides for x in side)
    upper=max(x for side in sides for x in side)
    # The three known selective cases start from the exact all-unit operand.
    support=next((k for k,(side,count) in {"617-24":(1,6),"1626-7":(0,7),"220-16":(1,8)}.items()
                  if len(sides[side])==count and set(sides[side])=={upper} and set(sides[1-side])=={low} and low<upper),None)
    if support:
        mask=int(support.split('-')[1])
        hosts=model.cap_roles(mask)[0 if support=="1626-7" else 1]
        packet=selective.shift(known.rows(known.UNIT),{"hosts":hosts},shells[support],upper-low,meter.charge)
    elif low==upper:
        mask=(1<<((sizes[0]-1)//2))-1
        packet=known.rows(known.UNIT)
    else:
        shape=tuple(tuple(min(q-low+1,5) for q in side) for side in sides)
        key=references[shape]
        label=f"type-{key:03}.json"
        chosen,_,_=meter.read(archive/label,inventory[label]["sha256"])
        candidate=chosen["candidate"]
        source,_,_=meter.read(archive/candidate,inventory[candidate]["sha256"])
        mask=chosen["mask"]
        roles=model.cap_roles(mask)
        q=model.demands(source["vector"])
        for actual,side_hosts in zip(sides,roles,strict=True):
            for value,host in zip(actual,sorted(side_hosts,key=lambda h:(q[h],h)),strict=True):
                q[host]=value-low+1
        packet=known.grow_to(source["rows"],q,meter.charge)
    for _ in range((low-1)//2):
        packet=known.shell(packet,meter.charge)
    _,q,_=recover(packet,meter.charge)
    require(model.shape(q,mask)==tuple(map(tuple,sides)),"exact homogeneous cap assignment")
    return packet,mask


def original_control(case, core_rows, core_roles, cap, mask, sizes, meter):
    profile=case["profiles"][0]
    _,q,_=recover(cap,meter.charge)
    names={"L3":"b:0:0"}
    for side,hosts in enumerate(model.cap_roles(mask),1):
        names.update({h:f"b:{side}:{j}" for j,h in enumerate(hosts)})
    names.update({named.shift(host,6):name for host,name in core_roles.items()})
    n=model.size(q)
    ref=len(core_rows)+2*n-6
    rows,anchors=named.append_packet(core_rows,[(h,ref-i if a else i,ref-w if b else w) for h,a,i,b,w in cap],n,6,False)
    require({(h,e) for h,_,_,e in anchors}=={("L9",0),("L10",0)},"literal homogeneous inherited identities")
    g=(profile[0][0]-1)//2
    f=len(rows)
    rows=[(h,i+g,w+g,e) for h,i,w,e in rows]
    rows.extend(("L3",x,x,e+1) for e,x in enumerate((*range(g),*range(f+g,f+2*g))))
    named.exact_rows(rows,meter.charge)
    target=original(profile)
    h=12
    m=len(target["edges"])
    require(m+1<=224 and m==2*h+2+len(rows) and len(set(names.values()))==len(names),"exact homogeneous physical names")
    labels={"s:0":m-h+4,"s:1":0,"s:2":m,"s:3":h+2}
    for slot,name in names.items():
        k=int(slot[1:])
        labels[name]=k if slot.startswith("L") else m-k
    used=Counter()
    for slot,i,w,e in rows:
        parent=names[slot]
        name=f"l:{parent[2:]}:{e}"
        require(name not in labels and abs(h+3+i-labels[parent])==h+w,"exact homogeneous terminal endpoint")
        labels[name]=h+3+i
        used[parent]+=1
    for name,q_ in used.items():
        _,section,index=name.split(':')
        require(profile[int(section)][int(index)]==q_,"exact homogeneous parent demand")
    outcomes=[]
    for j,(graph,labs,ends) in enumerate(((target,labels,(0,3)),(original(profile[::-1]),{reverse(k):v for k,v in labels.items()},(3,0)))):
        key=case["graph_digests"][0][j]
        require(identity(graph)==key and set(labs)==set(graph["vertices"]) and sorted(labs.values())==list(range(m+1)),"exact original bijection")
        transform={frozenset((f"b:{s}:0",f"s:{s}")):(f"b:{s}:0",f"s:{1 if s==0 else 2}") for s in ends}
        outside=[abs(labs[f"b:{s}:0"]-labs[f"s:{s}"]) for s in ends]
        require(outside==[abs(labs[a]-labs[b]) for a,b in transform.values()][::-1] and sorted(outside)==[3,m-h+1],"literal physical exterior exchange")
        spectra=[]
        for edges in (graph["edges"],[transform.get(frozenset(e),e) for e in graph["edges"]]):
            diffs=[abs(labs[a]-labs[b]) for a,b in edges]
            require(sorted(diffs)==list(range(1,m+1)),"physical graph difference partition")
            spectra.append({"differences":diffs,"digest":sha256(canonical([labs,sorted(sorted(e) for e in edges)])).hexdigest()})
            meter.charge(8*len(edges))
        verdict=check(graph,labs,key,meter)
        require(verdict["valid"] and verdict["edge_differences"]==spectra[0]["differences"],"protected exact named original")
        outcomes.append({"labels":labs,"graph_digest":key,"spectra":spectra})
    return {"id":case["id"],"sides":sizes,"mask":mask,"core":core_rows,"cap":cap,"rows":rows,"anchors":anchors,
            "names":names,"outcomes":outcomes}


def fixed(frozen, relation, cfg, meter):
    custody,_,_=meter.read(D254_CUSTODY,cfg["d254_fixed_artifact_register"])
    label="evidence/validation/D254_ARCHIVED_DONOR/SHELL_OPERANDS.json"
    small,_,_=meter.read(D254_CUSTODY.parent/"SHELL_OPERANDS.json",custody["artifacts"][label]["sha256"])
    originals,_,_=meter.read(D253_TARGETS,cfg["d253_originals"])
    inventory,_,_=meter.read(D253/"INVENTORY.json",cfg["d253_inventory"])
    references={tuple(map(tuple,t["cap"])):t["id"] for t in originals["types"]}
    shells=selective.symbolic(relation["supports"])
    results=[]
    for case in frozen["homogeneous_controls"]:
        rows,roles,sizes=core.homogeneous_pairing(case["profiles"][0],small["exact_rows"],meter.charge)
        cap,mask=adopted_packet(case["profiles"][0],sizes,D253,references,inventory,shells,meter)
        results.append(original_control(case,rows,roles,cap,mask,sizes,meter))
    return results


def main():
    cfg=json.loads((EVIDENCE/"REGISTRATION.json").read_bytes())
    meter=Meter({"events":4_000_000,"cpu_seconds":45,"wall_seconds":70,"input_mib":32,"output_mib":16,"named_evaluations":450})
    frozen,sha,_=meter.read(EVIDENCE/"ORIGINALS.json")
    relation,_,_=meter.read(EVIDENCE/"CROSSWALK.json")
    require(sha==relation["originals_sha256"],"frozen actual targets")
    homogeneous=fixed(frozen,relation,cfg,meter)
    controls=regressions({"controls":frozen["restoration_controls"]},meter)
    shells=selective.symbolic(relation["supports"])
    supports={s["id"]:s for s in relation["supports"]}
    results={}
    for link in relation["links"].values():
        key,support=link["key"],link["support"]
        if key in results or not selective.eligible(shells,support):
            continue
        results[key]=relative(frozen["keys"][key],link,supports[support],shells[support],relation["donors"],meter)
    meter.write(EVIDENCE/"FIXED_CERTIFICATES.json",{"homogeneous":homogeneous,"restoration":controls,"symbolic_shells":shells,"relative":results})
    counts={"homogeneous":len(homogeneous),"restoration":len(controls),"relative":sorted(results),"meter":meter.measurements()}
    meter.write(EVIDENCE/"FIXED_MEASUREMENTS.json",counts)
    print(json.dumps(counts))


if __name__=="__main__":
    main()
