"""D254 named replay of new operands and targeted restoration regressions."""

from collections import Counter
from hashlib import sha256
import json

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse
from research.d253_size_six_cap import known, model, named
from .crosswalk import ARCHIVE, EVIDENCE, Meter, offset, recover, require


REPLACEMENTS = {("L9", 0), ("L10", 0)}


def projected_cap(rows):
    live = set(model.INTERIOR) | {"L3"}
    return [(host, x, w, index) for host,x,w,index in rows
            if host in live and (host!="L3" or index==0) or (host,index) in REPLACEMENTS]


def bind_named(target, mask, stage, record, packet, meter):
    profile = target["profiles"][stage]
    multiplicity = (len(profile[1])+len(profile[2])+3)//2
    advance = (profile[0][0]-1)//2
    all_rows = record["rows"]
    full_width = len(all_rows)
    n = (len(packet)-2)//2
    reflected = full_width-2*advance-6
    raw = [(host, (reflected-i if a else i), (reflected-w if b else w)) for host,a,i,b,w in packet]
    actual = projected_cap(all_rows)
    require(Counter((host,x-advance,w-advance) for host,x,w,_ in actual)==Counter(raw), "exact named cap packet")
    carries={(host,x,w,e) for host,x,w,e in record["cap_replacements"]}
    require(len(record["cap_replacements"])==2 and len(carries)==2 and
            carries=={(host,x,w,0) for host,x,w in raw if (host,0) in REPLACEMENTS}, "designated cap terminal carries")
    restored=record["return_replacements"]
    expected_return={ ("L7",0), ("L8",0) } if target["restore"] else set()
    require(len(restored)==len(expected_return) and {(host,e) for host,_,_,e in restored}==expected_return,
            "exact designated restoration carries")
    for host,x,w,e in restored:
        shifted=f"L{int(host[1:])+6}"
        require((shifted,x+n+advance,w+n-6+advance,e) in set(map(tuple,all_rows)), "literal restoration terminal carry")
    names = record["role_names"]
    require(names["L3"]=="b:0:0" and len(set(names.values()))==len(names), "exact original carrier and names")
    q=Counter(r[0] for r in packet)
    for section, hosts in enumerate(model.cap_roles(mask), 1):
        caplen=len(target["cap"][section-1])
        require({names[h] for h in hosts}=={f"b:{section}:{j}" for j in range(caplen)},"actual cap role mask")
        for host in hosts:
            name=names[host]
            require(profile[section][int(name.rsplit(":",1)[1])]==q[host],"exact named quota")
    exterior = [(x,w,e) for host,x,w,e in all_rows if host=="L3" and e!=0]
    identities = list(range(advance))+list(range(full_width-advance,full_width))
    require(exterior==[(x,x,j+1) for j,x in enumerate(identities)], "literal exterior growth rows")
    labels = record["original"]["labels"]
    for host,x,w,e in all_rows:
        parent=names[host]
        terminal=f"l:{parent[2:]}:{e}"
        require(labels[terminal]==multiplicity+3+x and abs(labels[parent]-labels[terminal])==multiplicity+w,
                "full raw named terminal endpoint")
    reversed_labels = {reverse(vertex): value for vertex,value in labels.items()}
    require(record["reverse"]["labels"]==reversed_labels, "literal original reversal")
    endpoint_count = 0
    for direction,p, labs in (("original",profile,labels),("reverse",profile[::-1],reversed_labels)):
        tree=original(p)
        m=len(tree["edges"])
        index=int(direction=="reverse")
        require(identity(tree)==target["graph_digests"][stage][index] and m+1<=224 and
                set(labs)==set(tree["vertices"]) and sorted(labs.values())==list(range(m+1)), "independent original bijection")
        ends=(0,3) if not index else (3,0)
        fold={frozenset((f"b:{s}:0",f"s:{s}")):(f"b:{s}:0",f"s:{1 if s==0 else 2}") for s in ends}
        real_outside=[abs(labs[f"b:{s}:0"]-labs[f"s:{s}"]) for s in ends]
        require(real_outside==[abs(labs[x]-labs[y]) for x,y in fold.values()][::-1] and
                sorted(real_outside)==[3,m-multiplicity+1],"literal exterior exchange")
        folded=[fold.get(frozenset(edge),edge) for edge in tree["edges"]]
        for edges,spectrum in zip((tree["edges"], folded),record[direction]["spectra"],strict=True):
            differences=[abs(labs[a]-labs[b]) for a,b in edges]
            require(sorted(differences)==list(range(1,m+1)) and differences==spectrum["differences"] and
                    sha256(canonical([labs,sorted(sorted(e) for e in edges)])).hexdigest()==spectrum["labeled"] and
                    identity(dict(tree,edges=edges))==spectrum["identity"],"independent actual spectrum and digest")
            endpoint_count+=len(edges)
            meter.charge(8*len(edges))
    return endpoint_count


def produce(target, mask, packet, meter):
    n,q,marks=recover(packet,meter.charge)
    require(all(offset(h) in marks for h in model.INTERIOR if q[h]==5),"whole-type growth marks")
    lift, grown = known.lifted(packet,q,meter.charge)
    _,q1,_=recover(lift,meter.charge)
    require(q1==grown,"independent lifted demands")

    def check(graph, labels, digest):
        meter.named+=1
        require(meter.named<=meter.limits["named_evaluations"],"named evaluation ceiling")
        meter.charge(5*len(graph["edges"]))
        return verify_certificate(graph,labels,expected_graph_digest=digest)

    variants = []
    total = 0
    for stage,(demands,rows) in enumerate(((q,packet),(grown,lift))):
        record=named.variant(target,demands,mask,rows,stage,check,meter.charge)
        total+=bind_named(target,mask,stage,record,rows,meter)
        variants.append(record)
    return {"id":target["id"],"mask":mask,"n":n,"marks":marks,"rows":packet,
            "endpoint_differences":total,"variants":variants}


def regressions(frozen, meter):
    controls = []
    packet=known.rows(known.UNIT)
    for target in frozen["controls"]:
        record=produce(target,0,packet,meter)
        for stage, variant in enumerate(record["variants"]):
            old_degree = target["restore"]
            inherited=[(h,e) for h,_,_,e in variant["rows"] if h in ("L9","L10")]
            require(Counter(inherited)==Counter((h,e) for h in ("L9","L10") for e in range(old_degree)),
                    "regression exact inherited quota-one or quota-three host")
            require({(h,e) for h,_,_,e in projected_cap(map(tuple,variant["rows"])) if h in ("L9","L10")}==REPLACEMENTS,
                    "regression only the named designated terminal projects")
            if old_degree==3:
                require(sum(h in ("L9","L10") for h,_,_,_ in variant["rows"])==6,
                        "old host-only predicate would select six rows")
                wrong=variant|{"return_replacements":[variant["return_replacements"][0]]*2}
                grown,_=known.lifted(packet,model.demands((1,)*11),meter.charge) if stage else (packet,None)
                try:
                    bind_named(target,0,stage,wrong,grown,meter)
                except ValueError as error:
                    require(str(error)=="exact designated restoration carries","exact omitted/duplicate regression")
                else:
                    raise ValueError("duplicate restoration identity accepted")
            require(bool(target["profiles"][stage][0][0]>1)==bool(stage), "exterior growth fixture")
        controls.append(record)
    return controls


def operands(frozen, crosswalk, meter):
    info={d["file"]:d for d in crosswalk["donors"]}
    targets={t["id"]:t for t in frozen["types"]}
    certificates=[]
    for key, link in crosswalk["direct"].items():
        donor=info[link["file"]]
        original,digest,_=meter.read(ARCHIVE/donor["file"],donor["sha256"])
        n, _, before=recover(original["rows"],meter.charge)
        packet=known.grow_to(original["rows"],model.demands(link["target"]),meter.charge)
        cert=produce(targets[int(key)],link["mask"],packet,meter)
        if int(key) in (58,215,216):
            expected={58:(18,19,{1:3,3:6},40),215:(16,17,{-1:3,1:5},36),216:(16,18,{-1:3,1:6},38)}[int(key)]
            require((n,cert["n"],{s:cert["marks"][s][0] for s in expected[2]},len(packet))==expected,
                    "exact Director operand cuts and row count")
        certificates.append(cert|{"donor":donor["file"],"donor_sha256":digest,"before_marks":before,"target":link["target"]})
    return certificates


def main():
    registration=json.loads((EVIDENCE/"REGISTRATION.json").read_bytes())
    meter=Meter(registration["verification_pass"])
    frozen,sha,_=meter.read(EVIDENCE/"ORIGINALS.json")
    crosswalk,_,_=meter.read(EVIDENCE/"DIRECT_CROSSWALK.json")
    require(crosswalk["originals_sha256"]==sha,"new certificate target binding")
    controls=regressions(frozen,meter)
    certificates=operands(frozen,crosswalk,meter)
    meter.write(EVIDENCE/"FIXED_CERTIFICATES.json", {"regressions":controls,"operands":certificates})
    measured=meter.measurements()
    meter.write(EVIDENCE/"FIXED_MEASUREMENTS.json",measured)
    print(json.dumps({"controls":[x["id"] for x in controls],"operands":[x["id"] for x in certificates],"meter":measured}))


if __name__=="__main__":
    main()
