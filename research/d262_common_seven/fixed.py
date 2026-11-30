"""Fixed-only named checks and elected custody fixtures."""

from hashlib import sha256
import json

from research.d253_size_six_cap import named
from research.d254_archived_donor.crosswalk import Meter, unique
from research.d259_small_return import core, fixed as physical, packets
from research.d261_exceptional_basis import basis
from . import construct, joins, targets


require = construct.require
EVIDENCE = targets.EVIDENCE


def lifecycle(meter, registration_digest):
    unit, _, _ = core.seed("unit", meter.charge)
    original = list(unit)
    corrupt = unit.copy()
    h, x, _, e = corrupt[0]
    corrupt[0] = h, x, corrupt[1][2], e
    reports = []
    for case in ("qualified-positive", "wrong-identity", "bad-inventory", "controlled-interruption"):
        folder = EVIDENCE/"lifecycle"/case
        folder.mkdir(parents=True, exist_ok=False)
        claimed = "0"*64 if case == "wrong-identity" else registration_digest
        status = "REJECTED_ADMISSION"
        if claimed == registration_digest:
            meter.write(folder/"admission.json", {"fixture":case,"registration":claimed,"source":"retained-unit"})
            completion = folder/"completion.json"
            meter.write(completion, {"fixture":case,"rows":corrupt if case=="bad-inventory" else original})
            record, digest, size = meter.read(completion)
            try:
                if case == "controlled-interruption":
                    raise InterruptedError("fixture stopped between publication and audit")
                basis.width_check([tuple(row) for row in record["rows"]], meter.charge)
                status = "AUDITED_FIXED_POSITIVE"
            except InterruptedError:
                status = "INTERRUPTED_UNAUDITED"
            except ValueError as exc:
                require(case == "bad-inventory" and str(exc) == "joined exact palettes", "exact adverse lifecycle error")
                status = "REJECTED_AUDIT"
            packet = completion.read_bytes()
            meter.input += len(packet)
            meter.output += len(packet)
            require(len(packet) == size and sha256(packet).hexdigest() == digest
                    and meter.input <= meter.limits["input_mib"]*1024**2
                    and meter.output <= meter.limits["output_mib"]*1024**2, "verified raw archival source and limits")
            with (folder/"archive-raw.json").open("xb") as out:
                out.write(packet)
            _, verified, _ = meter.read(folder/"archive-raw.json", digest)
            meter.write(folder/"terminal.json", {"status":status,"raw_sha256":verified,"raw_bytes":size})
        else:
            meter.write(folder/"terminal.json", {"status":status,"claimed_identity":claimed})
        reports.append(status)
    require(reports == ["AUDITED_FIXED_POSITIVE","REJECTED_ADMISSION","REJECTED_AUDIT","INTERRUPTED_UNAUDITED"],
            "exact lifecycle outcomes")
    return reports


def regressions(charge):
    original = construct.literal(5, 3, charge)
    anchors = original.copy()
    h, x, y, _ = anchors[0]
    anchors[0] = h, x, y, 99
    physical.rejects(lambda: basis.width_check(anchors, charge), "actual returned identities")
    overlap = original.copy()
    h, _, y, e = overlap[1]
    overlap[1] = h, overlap[0][1], y, e
    physical.rejects(lambda: basis.width_check(overlap, charge), "joined exact palettes")
    swapped = original.copy()
    j = next(j for j, row in enumerate(swapped) if row[0]=="H2")
    # H2 at (6,6) is also an L3 identity. Change just the host to exercise demand enforcement.
    _, x, y, _ = swapped[j]
    swapped[j] = "L3", x, y, 1
    physical.rejects(lambda: basis.width_check(swapped, charge), "exact odd g5 demands")
    for n, t in ((7,1),(9,3),(10,3)):
        physical.rejects(lambda: construct.ray(n,t,charge), "director ray exact domain")
    unit, _, _ = core.seed("unit", charge)
    old = basis.extract(unit, "L1", charge)
    physical.rejects(lambda: basis.place(old, 51, charge), "joined exact normalized equation")
    row=("L7",0,0,0)
    for fixture in ([],[row,row],[row,("L8",0,0,1)]):
        physical.rejects(lambda: packets.check_log(fixture, True), "exact width-four designated replacements")
    return ["bad-designated-index","input-collision","wrong-host-demands","isolated-ray-widths",
            "D261-small-pattern-tail","missing-duplicate-unexpected-restoration-entries"]


def attach(rows, raw, n, returns, charge):
    out, carries = packets.attach(rows,raw,n,returns,charge)
    return out, {"n":n,"rows":raw,"width_before":len(rows),"designations":carries}


def certify(entry, binding, meter):
    profile = entry["profile"]
    charge = meter.charge
    g5, construction = construct.supplied(*entry["core_spec"], charge)
    cap_growth = None
    extra = None
    if entry["literal_family"]:
        names = entry["core_names"]
        raw, n = joins.homogeneous(7, charge)
        joined, first = attach(g5,raw,n,True,charge)
        names = physical.add_names(names,entry["packet_names"])
        pre_cap = joined
        raw_cap, n, cap_growth = joins.cap76(binding,meter)
        capped, cap = attach(pre_cap,raw_cap,n,False,charge)
        names = physical.add_names(names,entry["cap_names"])
    else:
        blocks = [entry["core"],entry["first"]]+([entry["other"]] if entry["other"] else [])+[entry["cap"]]
        core_names, first_names, *later = physical.bind_names(blocks)
        names = core_names | {"L4":"b:3:0"}
        joined, first = physical.add_packet(g5,entry["first_kind"],charge)
        names = physical.add_names(names,first_names)
        pre_cap = joined
        if entry["other"]:
            pre_cap, extra = physical.add_packet(joined,entry["other_kind"],charge)
            names = physical.add_names(names,later[0])
        capped, cap = physical.add_packet(pre_cap,entry["cap"]["quotas"]["H3"],charge,cap=True)
        names = physical.add_names(names,later[-1] | {"L3":"b:0:0"})
    require(sorted(e for h,_,_,e in joined if h=="L8") == list(range(profile[3][0])),
            "all actual L8 outsider terminal indices")
    rise = (profile[0][0]-1)//2
    width = len(capped)
    final = [(h,x+rise,y+rise,e) for h,x,y,e in capped]
    final.extend(("L3",x,x,e) for e,x in enumerate((*range(rise),*range(width+rise,width+2*rise)),1))
    named.exact_rows(final,charge)
    inherited = {(h,x-rise,y-rise,e) for h,x,y,e in final if (h,e) in {("L7",0),("L8",0)}}
    require(inherited == set(cap["designations"]), "exact actual cap projection by role and index")
    witnesses = physical.verify_named(profile,names,final,entry["identities"],meter)
    return {"id":entry["id"],"construction":construction,"g5":g5,"first":first,"joined":joined,"extra":extra,
            "pre_cap":pre_cap,"cap":cap,"cap_growth":cap_growth,"final":final,"names":names,"named":witnesses}


def read_registration(expected):
    raw = (EVIDENCE/"REGISTRATION.json").read_bytes()
    require(sha256(raw).hexdigest() == expected, "exact D262 registration identity")
    data = json.loads(raw, object_pairs_hook=unique)
    require(data["schema"]=="lcl.d262.common-seven-registration.v1" and data["worker"]==1
            and data["systems"]==list(map(list, targets.SYSTEMS)), "exact common-seven authority")
    return data


def run(reg, original_digest, reg_digest):
    limit = reg["fixed_suballocation"]
    meter = Meter(dict(cpu_seconds=limit["cpu_s"],wall_seconds=limit["wall_s"],events=limit["events"],
                       input_mib=limit["input_mib"],output_mib=limit["output_mib"],named_evaluations=limit["checker_calls"]))
    frozen, digest, _ = meter.read(EVIDENCE/"ORIGINALS.json",original_digest)
    cases = frozen["profiles"]
    require(frozen["schema"]=="lcl.d262.fixed-originals.v1" and frozen["systems"]==reg["systems"]
            and cases==targets.controls() and 0<len(cases)<=reg["profiles_cap"],
            "exact independently frozen named profile roster")
    require(all(4+sum(map(len,e["profile"]))+sum(map(sum,e["profile"]))<=reg["order_cap"] for e in cases),
            "exact registered named orders")
    adverse = regressions(meter.charge)
    steps = lifecycle(meter,reg_digest)
    finite = [{"q":q,"t":t,"rows":construct.literal(q,t,meter.charge)} for q,t in targets.SYSTEMS]
    ray_checks = [{"n":n,"t":t,"rows":construct.ray(n,t,meter.charge)} for n,t in ((8,1),(8,3),(11,3),(21,1),(21,3))]
    ray_checks.append({"n":11,"t":3,"alternate":True,"rows":construct.alternate_t3(11,meter.charge)})
    certs = [certify(case,reg["cap_donor"],meter) for case in cases]
    meter.write(EVIDENCE/"FIXED_CERTIFICATES.json",{"originals_sha256":digest,"adverse":adverse,"lifecycle":steps,
                "finite":finite,"ray_checks":ray_checks,"named_controls":certs})
    meter.write(EVIDENCE/"FIXED_MEASUREMENTS.json",meter.measurements())
    return meter.measurements()
