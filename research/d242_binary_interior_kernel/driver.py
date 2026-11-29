"""One witnessed finite compatibility investigation, or isolated known-behavior fixtures."""
import argparse
from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import sys
from time import process_time

from . import independent, model, originals, physical, qualification, retained, search
from .evidence import Budget, Evidence, Limit, Local, unique_json

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
HISTORICAL = ROOT / "evidence/runs/d229-homogeneous-pair-finite-kernel-001/records"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def admission(path, digest):
    config = unique_json(HERE/"registration.json")
    binding = unique_json(HERE/"binding.json")
    path = path.resolve(strict=True)
    receipt = unique_json(path)
    if os.name != "nt" or not sys.dont_write_bytecode or Path.cwd().resolve() != ROOT:
        raise ValueError("frozen environment required")
    if sha(path) != digest or receipt["registration_sha256"] != sha(HERE/"registration.json"):
        raise ValueError("receipt hash or registration")
    manifest = HERE/"source_manifest.json"
    if (receipt["manifest_sha256"] != sha(manifest)
            or receipt["runtime_sha256"] != sha(ROOT/binding["runtime"])):
        raise ValueError("frozen identity")
    if (receipt["schema"] != "lcl.d242.admission.v1"
            or receipt["authority_sha256"] != sha(ROOT/binding["authority"])
            or receipt["d241_acceptance"] != binding["d241_acceptance"]):
        raise ValueError("receipt authority")
    if any(sha(ROOT/file) != expected for file,expected in unique_json(manifest)["files"].items()):
        raise ValueError("source byte custody")
    for mode in ("qualification", "scientific"):
        paths = config[mode]
        if path == ROOT/paths["receipt"] and receipt["mode"] == mode:
            if receipt["attempt"] != paths["attempt"]:
                raise ValueError("attempt identity")
            if mode == "scientific":
                if receipt["qualification_sha256"] != sha(ROOT/binding["qualification_record"]):
                    raise ValueError("qualification binding")
                if unique_json(ROOT/binding["qualification_record"])["status"] != "QUALIFIED":
                    raise ValueError("failed qualification")
            return mode, ROOT/paths["output"], config
    if (path == ROOT/config["interruption"]["receipt"] and receipt["mode"] == "interruption"
            and receipt["attempt"] == config["interruption"]["attempt"]):
        return "interruption", ROOT/config["interruption"]["output"], config
    raise ValueError("unregistered receipt")


def make_problem(kind, key, place, cut, charge):
    return (model.core_problem(key, place, cut, charge) if kind == "core"
            else model.cap_problem(key, charge))


def known(kind, key, budget):
    if kind == "core":
        budget.charge(55)
        return retained.core(key)
    if key[0] == 0:
        d1,d2,d4 = key[1:]
        file = HISTORICAL / ("key-"+retained.D229_CAPS[4*d1+2*d2+d4]+".json")
        record = unique_json(file)
        budget.charge(len(record["rows"])+1)
        if (record["status"] != "POSITIVE" or record["key"] !=
            {"beta":2,"left_flank":1+2*d1,"left_high":1+2*d1,"pairs":[1+2*d2,1,1+2*d4]}):
            raise ValueError("retained numerical operand key")
        return (), (), unpack(record["rows"])
    if key == (1,0,0,0):
        budget.charge(12)
        return (), (), retained.parse(retained.TRIPLE_H3)
    return None


def unpack(rows):
    return tuple(tuple(tuple(field) for field in row) for row in rows)


def candidate(evidence, budget, index, kind, key, data, source):
    place, cut, rows = data
    budget.charge(len(rows))
    record = {"kind":kind,"key":key,"placement":place,"cut":cut,"rows":rows,"source":source}
    file = evidence.write(f"candidate-{index:03d}.json", record)
    independent.verify(kind, key, place, cut, rows, budget.charge)
    return file


def domain_key(kind, key, budget):
    if kind != "core":
        return (((),()),)
    charge = budget.charge
    offsets = model.cuts(key)
    charge(len(offsets) + len(model.free(key[0])))
    domain = []
    for p in model.placements(key):
        for t in offsets:
            charge(1)
            domain.append((p,t))
    return domain


def numerical(evidence,budget):
    positive = {}
    excluded = set()
    summary = []
    all_keys = [("cap",key) for key in model.cap_keys()] + [("core",key) for key in model.core_keys()]
    for index,(kind,key) in enumerate(all_keys):
        # Retain a conservative reserve for the compatible joins and original/reversal audit.
        if budget.total >= 22_000_000 or process_time()-budget.start[1] >= 440:
            break
        status = {"kind":kind,"key":key,"index":index}
        start = budget.total
        hand = known(kind,key,budget)
        if hand is not None:
            positive[kind,key] = candidate(evidence,budget,index,kind,key,hand,"retained/symbolic")
            status.update(status="POSITIVE", attempts=[], skipped_reason="certified symbolic operand")
        else:
            bound = Local(budget, 1_000_000 if kind == "core" else 100_000)
            attempts = []
            full = True
            domain = domain_key(kind,key,budget)
            for place,cut in domain:
                local = Local(budget,200_000,bound)
                try:
                    local.charge()
                    if kind == "core":
                        g,c,_,a2,_,_ = key
                        size = 2*g-1+4*c+2*sum(key[2:])
                        if not g-2+c+a2 <= cut[0] <= size-2-c-a2:
                            attempts.append((place,cut,"PROVED_ANCHOR_CAPACITY",local.count))
                            continue
                    rows = search.solve(make_problem(kind,key,place,cut,local.charge),local.charge)
                except Limit as limit:
                    if str(limit) not in ("placement/cut work cap","aggregate work cap"):
                        raise
                    attempts.append((place,cut,"CAPPED",local.count))
                    full = False
                    if str(limit) == "aggregate work cap":
                        break
                else:
                    attempts.append((place,cut,"WITNESS" if rows is not None else "PRIMARY_EXHAUSTED",local.count))
                    if rows is not None:
                        positive[kind,key] = candidate(evidence,budget,index,kind,key,(place,cut,rows),"primary")
                        break
            status["attempts"] = attempts
            if (kind,key) in positive:
                status["status"] = "POSITIVE"
            elif full:
                audit = Local(budget,2_000_000)
                visited = 0
                try:
                    audit.charge(1<<(key[0]-3) if kind=="core" else 1)
                    other_domain = independent.independent_domain(key) if kind=="core" else (((),()),)
                    for place,cut in other_domain:
                        audit.charge()
                        witness = independent.exhaust(independent.negative_spec(kind,key,place,cut,audit.charge),audit.charge)
                        visited += 1
                        if witness is not None:
                            candidate(evidence,budget,index,kind,key,(place,cut,witness),"QUARANTINED_INDEPENDENT")
                            raise ArithmeticError("independent witness contradicts primary exhaustion")
                    if visited != len(domain):
                        raise ArithmeticError("independent domain census")
                except Limit as limit:
                    if str(limit) != "aggregate work cap":
                        raise
                    status["status"] = "UNRESOLVED_INDEPENDENT_CAP"
                else:
                    status["status"] = "CORROBORATED_EXCLUSION"
                    excluded.add((kind,key))
                status["audit"] = {"visited":visited,"charged":audit.count}
            else:
                status["status"] = "UNRESOLVED_PRIMARY_CAP"
        status["charges"] = budget.total-start
        if (kind,key) in positive:
            status["candidate"] = positive[kind,key]
        summary.append(status)
        if len(summary) == 8 or index == len(all_keys)-1:
            evidence.write(f"dispositions-{index:03d}.json",summary)
            summary = []
    if summary:
        evidence.write(f"dispositions-{summary[-1]['index']:03d}.json",summary)
    return positive,excluded


def joins(key, positive, excluded, charge):
    h,ell,a,b = key
    # Iterate five special bits; free demands are derived rather than searched.
    has_possible = False
    for a1,a2,a3,a4,b3 in product((0,1),repeat=5):
        charge(1)
        l,r = a-a1-b3, b-a2-a3-a4
        if l%2 or r%2 or not (0<=l<=ell-2 and 0<=r<=2*h-6-ell):
            continue
        for d1,d2,d4 in product((0,1),repeat=3):
            charge(1)
            c = (l+r)//2-d1-d2-d4
            if not 0<=c<=h-7:
                continue
            core,cap = ("core",(h-4,c,a1,a2,a3,a4)), ("cap",(b3,d1,d2,d4))
            if physical.compatibility(key,core[1],cap[1]) != (l//2,r//2):
                raise ArithmeticError("compatibility calculation")
            if core in positive and cap in positive:
                return (positive[core],positive[cap],l//2,r//2),True
            has_possible |= core not in excluded and cap not in excluded
    return None,has_possible


def freeze_originals(evidence,budget):
    frozen = {}
    block = []
    last_h = 10
    for key in originals.physical_keys():
        h = key[0]
        if h != last_h:
            evidence.write(f"originals-{last_h}.json",block)
            block = []
            last_h = h
        profile = originals.profile(key)
        budget.charge(2*(2*h+2+sum(sum(s) for s in profile)))
        hashes = (originals.identity(originals.original(profile)),
                  originals.identity(originals.original(profile[::-1])))
        frozen[key] = hashes
        block.append((key,*hashes))
    evidence.write(f"originals-{last_h}.json",block)
    if len(frozen)!=3408:
        raise ArithmeticError("physical census")
    return frozen


def coverage(frozen,positive,excluded,evidence,budget):
    tallies = {"COVERED":0,"UNRESOLVED":0,"ARCHITECTURE_EXCLUDED":0}
    pending = []
    for idx,(key,identities) in enumerate(frozen.items()):
        budget.charge()
        combination,possible = joins(key,positive,excluded,budget.charge)
        row = {"key":key}
        if combination is None:
            row["status"] = "UNRESOLVED" if possible else "ARCHITECTURE_EXCLUDED"
        else:
            core,cap,cl,cr = combination
            first,final = (unique_json(evidence.path/name) for name in (core,cap))
            rows=physical.lift(unpack(first["rows"]),unpack(final["rows"]),budget.charge)
            profile = originals.profile(key)
            labels,assignment = physical.labels_for(profile,rows,cl,budget.charge)
            digests=physical.independently_audit(profile,labels,assignment,budget.check,budget.charge,rows,identities)
            row.update(status="COVERED",references=combination,digests=digests)
        tallies[row["status"]]+=1
        pending.append(row)
        if len(pending)==96 or idx==3407:
            evidence.write(f"physical-{idx:04d}.json",pending)
            pending=[]
    return tallies


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--admission",type=Path,required=True)
    cli.add_argument("--admission-sha256",required=True)
    args=cli.parse_args()
    mode,path,config=admission(args.admission,args.admission_sha256)
    budget=Budget(mode!="scientific")
    evidence=Evidence(path,30*1024*1024 if mode=="scientific" else 3*1024*1024)
    evidence.write("start.json",{"mode":mode,"receipt_sha256":args.admission_sha256,
                                  "registration":config["schema"]})
    if mode=="interruption":
        qualification.interrupt(evidence)
        raise ArithmeticError("interruption control unexpectedly returned")
    tallies={}
    if mode=="qualification":
        qualification.run(evidence,budget)
        status="QUALIFICATION_FIXTURES_PASSED"
    else:
        try:
            frozen=freeze_originals(evidence,budget)
            positive,excluded=numerical(evidence,budget)
            tallies=coverage(frozen,positive,excluded,evidence,budget)
            status=("COMPLETE" if tallies["COVERED"]==3408 else "PARTIAL_REGISTERED_RELATION")
        except Limit as limit:
            print(str(limit),flush=True)
            status="INCOMPLETE_LIMIT"
        # All published negatives require complete primary AND independent traversal.
        # An exception from either traversal, a candidate audit, or the checker is not a negative.
    evidence.write("terminal.json",{"status":status,"tallies":tallies,**budget.stats()})
    print(status,flush=True)


if __name__=="__main__":
    main()
