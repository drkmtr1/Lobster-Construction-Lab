"""One D244 bounded attempt or isolated known-behavior qualification."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from lcl.verify import verify_certificate

from . import audit, known, model, named, search
from .evidence import Budget, Evidence, Limit, Local, unique_json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def admission(path,expected):
    config=unique_json(HERE/"registration.json")
    binding=unique_json(HERE/"binding.json")
    path=path.resolve(strict=True)
    receipt=unique_json(path)
    if os.name!="nt" or not sys.dont_write_bytecode or Path.cwd().resolve()!=ROOT:
        raise ValueError("intended runtime required")
    if (digest(path)!=expected or receipt.get("schema")!="lcl.d244.admission.v1"
            or receipt.get("authority_sha256")!=digest(ROOT/binding["authority"])
            or receipt.get("d243_acceptance")!=binding["d243_acceptance"]
            or receipt.get("registration_sha256")!=digest(HERE/"registration.json")):
        raise ValueError("receipt binding")
    manifest=HERE/"source_manifest.json"
    files=unique_json(manifest)["files"]
    if (receipt["manifest_sha256"]!=digest(manifest)
            or receipt["runtime_sha256"]!=digest(ROOT/binding["runtime"])
            or any(digest(ROOT/f)!=h for f,h in files.items())):
        raise ValueError("frozen source and runtime bytes")
    mode=receipt.get("mode")
    if mode not in ("qualification","interruption","scientific"):
        raise ValueError("unregistered release")
    paths=config[mode]
    live=ROOT/(paths["output"]+"-live.json")
    proof=unique_json(live)["probe"]
    if (path!=ROOT/paths["receipt"] or receipt["attempt"]!=paths["attempt"]
            or receipt["current_closure_sha256"]!=digest(live)
            or set(proof["source_paths"])!={f for f in files if f.endswith(".py")}
            or proof["closure_cache_objects"]!=0):
        raise ValueError("unbound task-current source closure")
    if mode=="scientific":
        qualified=ROOT/binding["qualification_record"]
        if (receipt["qualification_sha256"]!=digest(qualified)
                or unique_json(qualified)["manifest_sha256"]!=digest(manifest)
                or unique_json(qualified)["status"]!="QUALIFIED"):
            raise ValueError("qualification not bound")
    return mode,ROOT/paths["output"],config


def materials(config,charge):
    target_doc=unique_json(ROOT/config["originals"])
    targets=target_doc["types"]
    charge(1000)
    for i,t in enumerate(targets):
        l,r=t["cap"]
        def grow(xs):
            return [x+2+2*(x==5) for x in xs]
        if (t["id"]!=i or t["base"]!=[[1],l+[1],r+[1]*9,[1]]
                or t["lifted"]!=[[1],grow(l)+[1],grow(r)+[1]*9,[1]]):
            raise ValueError("frozen profile identity")
    source=named.source_rows(ROOT/known.ARCHIVE/"candidate-016.json",charge)
    data=unique_json(ROOT/config["auxiliary"])
    aux=tuple(tuple(row) for row in data["cap"]["rows"])
    charge(4*len(aux))
    if sorted(x for _,x,_ in aux)!=list(range(7)) or sorted(y for _,_,y in aux)!=list(range(7)):
        raise ValueError("fixed neutral auxiliary palettes")
    return targets,source,aux


def checker(budget):
    def invoke(g,l,key):
        budget.charge(4*len(g["edges"]))
        budget.check()
        return verify_certificate(g,l,expected_graph_digest=key)
    return invoke


def scientific(evidence,budget,config):
    targets,source,aux=materials(config,budget.charge)
    rel=model.registry(targets,budget.charge)
    supplied=set()
    tried=[]
    candidate_count=0

    def on_witness(v,rows,origin):
        nonlocal candidate_count
        q=model.demands(v)
        new_ids=[(i,m) for i,m in rel[v].items() if i not in supplied]
        if not new_ids:
            return
        pathname=evidence.write(f"candidate-{candidate_count:04d}.json",
            {"vector":v,"rows":rows,"origin":origin,"related_types":sorted(rel[v])})
        candidate_count+=1
        _,marks=audit.verify(rows,q,budget.charge)
        changed,newq=known.lifted(rows,q,aux,budget.charge)
        for i,mask in sorted(new_ids):
            proof=named.certificate(targets[i],q,mask,rows,changed,newq,source,checker(budget),budget.charge)
            proof.update(candidate=pathname,marks=marks)
            evidence.write(f"type-{i:03d}.json",proof)
            supplied.add(i)

    def remaining(v):
        budget.charge(len(rel[v])+1)
        return set(rel[v])-supplied

    status="COMPLETE"
    symbolic_count=0
    current=None
    local=None
    try:
        for v,rows,origin in known.symbolic(ROOT,budget.charge,lambda v:not remaining(v)):
            on_witness(v,rows,origin)
        symbolic_count=len(supplied)
        evidence.write("symbolic.json",{"covered":sorted(supplied),"count":symbolic_count,
                                         "non_discovery":"fixed retained and hand seeds with exact marked insertions"})
        pending=set(rel)
        while len(supplied)<336 and pending:
            # Rescore after every positive; duplicate pair-side descriptions do not add weight.
            ranked=[]
            for v in sorted(pending):
                ids=remaining(v)
                if not ids:
                    continue
                q=model.demands(v)
                highs=sum(q[f"H{k}"] for k in range(1,5))
                goal=model.required(q)
                priority=(-len(ids),len(goal),-highs,v)
                ranked.append((priority,v,highs,goal))
            if not ranked:
                break
            _,v,highs,goal=min(ranked)
            pending.remove(v)
            current=v
            local=Local(budget,250_000)
            notes={"vector":v}
            if any(s>0 and highs<4+2*s for s in goal):
                notes["disposition"]="PROVED_LOCAL_MARK_COUNT"
            else:
                try:
                    local.charge()
                    rows=search.solve(model.demands(v),local.charge)
                except Limit as error:
                    if str(error)!="aggregate work cap":
                        raise
                    notes["disposition"]="CAPPED"
                else:
                    if rows is None:
                        notes["disposition"]="PRIMARY_ONLY_EXHAUSTED"
                    else:
                        notes["disposition"]="INDEPENDENTLY_AUDITED_POSITIVE"
                        on_witness(v,rows,"marked-row-cover")
            notes["primary_charges"]=local.count
            tried.append(notes)
            current=None
            if len(tried)%16==0:
                evidence.write(f"traversal-{len(tried):04d}.json",tried[-16:])
        if len(supplied)!=336:
            status="PARTIAL_POSITIVE"
    except Limit as error:
        status="INCOMPLETE_LIMIT"
        evidence.write("effort-limit.json",{"reason":str(error),"covered":len(supplied),
                        "current_vector":current,"current_primary_charges":local.count if current else None})
    if len(tried)%16:
        evidence.write("traversal-tail.json",tried[-(len(tried)%16):])
    return {"status":status,"covered":sorted(supplied),"count":len(supplied),
            "symbolic_types":symbolic_count,"examined_vectors":len(tried),
            "unresolved":sorted(set(range(336))-supplied),"marked_architecture_excluded":[]}


def rejects(fn,message):
    try:
        fn()
    except ValueError as error:
        if message not in str(error):
            raise
        return True
    raise ValueError("adverse fixture accepted")


def qualification(evidence,budget,config):
    targets,core,aux=materials(config,budget.charge)
    rel=model.registry(targets,budget.charge)
    unit=known.retained_cap(ROOT,0)
    q0=known.quotas(unit)
    _,marks=audit.verify(unit,q0,budget.charge)
    if marks:
        raise ValueError("unit boundary fixture")
    wide=known.retained_cap(ROOT,8)
    q=known.quotas(wide)
    _,target=audit.coordinates(5)
    audit.at_mark(wide,target,5,1,-1,budget.charge)
    adverse={
        "false_mark":rejects(lambda:audit.at_mark(wide,target,5,1,0,budget.charge),"false mark"),
        "outside_boundary":rejects(lambda:audit.at_mark(wide,target,5,-3,0,budget.charge),"boundary"),
        "absent_tagged_slot":rejects(lambda:audit.at_mark(unit,audit.coordinates(4)[1],4,0,1,
                                                        budget.charge),"absent output"),
    }
    rows=known.excursion(wide,1)
    rows=known.loop(rows,"L4",3)
    both=known.loop(known.loop(wide,"L4",1),"H4",1)
    audit.verify(both,known.quotas(both),budget.charge)
    quota=known.quotas(rows)
    _,multiple=audit.verify(rows,quota,budget.charge)
    if not {0,-1}<=multiple.keys():
        raise ValueError("distinct marked cut control")
    adverse["wrong_demands"]=rejects(lambda:audit.verify(wide,q0,budget.charge),"actual demands")
    h,a,x,b,y=wide[0]
    adverse["boolean_coordinate"]=rejects(lambda:audit.verify(((h,bool(a),x,b,y),)+wide[1:],q,budget.charge),
                                         "exact row integer")
    # Known feasible registered vector: exercise both actual endpoints and primary mark constraints.
    alloc=search.solve(quota,budget.charge)
    if alloc is None:
        raise ValueError("known exact positive rejected by row cover")
    audit.verify(alloc,quota,budget.charge)
    l1_only=q0 | {"L1":5}
    if search.solve(l1_only,budget.charge) is not None:
        raise ValueError("exact dominant L1 scoped adverse")
    v=tuple(quota[h] for h in model.INTERIOR)
    ident,mask=next(iter(rel[v].items()))
    changed,newquota=known.lifted(rows,quota,aux,budget.charge)
    roles=named.match(quota,mask,targets[ident])
    adverse["wrong_physical_assignment"]=rejects(
        lambda:named.verify_assignment(roles,quota,mask^1,targets[ident]),"crossed")
    cert=named.certificate(targets[ident],quota,mask,rows,changed,newquota,core,checker(budget),budget.charge)
    evidence.write("fixture.json",cert)
    try:
        evidence.write("fixture.json",{})
    except FileExistsError:
        adverse["immutable_collision"]=True
    else:
        raise ValueError("evidence collision")
    scope=set()
    for vector,rows,_ in known.symbolic(ROOT,budget.charge,lambda v:set(rel[v])<=scope):
        audit.verify(rows,model.demands(vector),budget.charge)
        scope.update(rel[vector])
    evidence.write("fixture-tests.json",{"adverse":adverse,"multiple_cuts":multiple,
                   "symbolic_types":sorted(scope),"symbolic_count":len(scope),"discovery":False})
    return {"status":"QUALIFICATION_FIXTURES_PASSED","symbolic_count":len(scope)}


def main():
    arg=argparse.ArgumentParser()
    arg.add_argument("--admission",type=Path,required=True)
    arg.add_argument("--admission-sha256",required=True)
    args=arg.parse_args()
    mode,directory,config=admission(args.admission,args.admission_sha256)
    budget=Budget(mode!="scientific")
    evidence=Evidence(directory,max_raw_bytes=(46 if mode=="scientific" else 3)*1024*1024)
    evidence.write("start.json",{"mode":mode,"admission_sha256":args.admission_sha256})
    if mode=="interruption":
        from time import sleep
        with (directory/"interrupted.json.tmp").open("xb") as stream:
            stream.write(b"D244 controlled pending record\n")
            stream.flush()
            os.fsync(stream.fileno())
            sleep(30)
        raise ValueError("controlled interruption did not stop")
    terminal=scientific(evidence,budget,config) if mode=="scientific" else qualification(evidence,budget,config)
    evidence.write("terminal.json",terminal|budget.stats())
    print(terminal["status"],flush=True)


if __name__=="__main__":
    main()
