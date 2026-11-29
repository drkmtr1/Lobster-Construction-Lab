"""One D244 bounded attempt or isolated known-behavior qualification."""
import argparse
import heapq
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
    if (digest(path)!=expected or receipt.get("schema")!="lcl.d252.admission.v1"
            or receipt.get("authority_sha256")!=digest(ROOT/binding["authority"])
            or receipt.get("d251_acceptance")!=binding["d251_acceptance"]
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


def checker(budget):
    def check(g,l,key):
        budget.charge(5*len(g["edges"]))
        budget.check()
        return verify_certificate(g,l,expected_graph_digest=key)
    return check


def materials(config,budget):
    path=ROOT/config["originals"]
    if path.stat().st_size>2_000_000:
        raise ValueError("frozen originals byte ceiling")
    frozen=unique_json(path)
    if frozen["schema"]!="lcl.d252.originals.v1" or len(frozen["types"])!=891:
        raise ValueError("exact frozen target registry")
    budget.charge(1+path.stat().st_size//32)
    return frozen


def certificate(t,q,mask,packet,changed,newq,budget):
    check=checker(budget)
    return [named.variant(t,values,mask,rows,stage,check,budget.charge)
            for stage,(values,rows) in enumerate(((q,packet),(newq,changed)))]


def scientific(evidence,budget,config):
    frozen=materials(config,budget)
    targets=frozen["types"]
    rel=model.registry(targets,budget.charge)
    supplied=set()
    written=0
    checked={}
    attempts=[]
    current=None
    detail=None
    capped=0

    def remaining(v):
        budget.charge(1+len(rel[v]))
        return set(rel[v])-supplied

    def promote(v,rows,origin):
        nonlocal written
        ids=remaining(v)
        if not ids:
            return
        q=model.demands(v)
        # Reserve raw candidate before independent audit and physical promotion.
        file=evidence.write(f"candidate-{written:03}.json",
                            {"rows":rows,"vector":v,"origin":origin,"available":sorted(ids)})
        written+=1
        _,marks=audit.verify(rows,q,budget.charge)
        changed,newq=known.lifted(rows,q,budget.charge)
        for key in sorted(ids):
            mask=rel[v][key]
            proof=certificate(targets[key],q,mask,rows,changed,newq,budget)
            evidence.write(f"type-{key:03}.json",{"id":key,"candidate":file,"mask":mask,
                                                 "marks":marks,"variants":proof})
            supplied.add(key)

    status="COMPLETE"
    symbolic_count=0
    try:
        for packet,label in known.hard(budget.charge):
            vector=known.vector(known.quota(packet))
            promote(vector,packet,label)
        if not set(frozen["hard"]+frozen["units"])<=supplied:
            raise ValueError("hard gate lacks a whole-type identity")
        evidence.write("hard-gate.json",{"ids":frozen["hard"],"unit_control_ids":frozen["units"],
                                        "symbolic_only":True,"status":"PASS"})
        unit=known.rows(known.UNIT)
        q=known.quota(unit)
        changed,newq=known.lifted(unit,q,budget.charge)
        for t in frozen["controls"]:
            evidence.write(t["id"]+".json",certificate(t,q,0,unit,changed,newq,budget))
        for vector,rows,origin in known.prepass(budget.charge,remaining):
            promote(vector,rows,origin)
        symbolic_count=len(supplied)
        evidence.write("symbolic.json",{"covered":sorted(supplied),"count":symbolic_count})
        # A stale heap priority is optimistic because covered types only grow.
        heap=[]
        for v in rel:
            ids=remaining(v)
            if not ids:
                continue
            q=model.demands(v)
            high=sum(q[f"H{k}"] for k in range(1,6))
            goal=model.required(q)
            if any(s>0 and high<5+2*s for s in goal):
                capped+=1  # mathematical placement prefilter; independent of discovery
                continue
            heapq.heappush(heap,(-len(ids),len(goal),-high,v))
        while len(supplied)<891 and heap and len(attempts)<256:
            width,mark_count,neg_high,v=heapq.heappop(heap)
            ids=remaining(v)
            if not ids:
                continue
            if -len(ids)!=width:
                heapq.heappush(heap,(-len(ids),mark_count,neg_high,v))
                continue
            current=v
            local=Local(budget,500_000,primary=True)
            detail=local
            evidence.write(f"attempt-{len(attempts):03}.json",{"placement":v,"intended_types":sorted(ids),
                           "analysis":"marked","local_ceiling":500000})
            try:
                found=search.solve(model.demands(v),local.charge)
            except Limit as exc:
                if str(exc)!="aggregate work cap":
                    raise
                found=None
                code="PLACEMENT_CAP"
            else:
                code="PRIMARY_NO_WITNESS" if found is None else "MARKED_POSITIVE"
            result={"placement":v,"disposition":code,"events":local.count}
            if found is not None:
                promote(v,found,"exact-row-cover")
            evidence.write(f"result-{len(attempts):03}.json",result)
            attempts.append(result)
            current=None
            # One matched unmarked contrast on the first unresolved primary placement.
            if code!="MARKED_POSITIVE" and not checked and len(attempts)<256:
                current=v
                contrast=Local(budget,500_000,primary=True)
                detail=contrast
                evidence.write(f"attempt-{len(attempts):03}.json",{"placement":v,"analysis":"unmarked contrast",
                                                                "local_ceiling":500000})
                try:
                    unmarked=search.solve(model.demands(v),contrast.charge,marked=False)
                except Limit as exc:
                    if str(exc)!="aggregate work cap":
                        raise
                    unmarked=None
                    contrast_code="PLACEMENT_CAP"
                else:
                    contrast_code="PRIMARY_NO_WITNESS" if unmarked is None else "UNMARKED_POSITIVE"
                if unmarked is not None:
                    audit.verify(unmarked,model.demands(v),budget.charge,need=False)
                checked={"placement":v,"analysis":"contrast","disposition":contrast_code,
                         "events":contrast.count,"rows":unmarked}
                evidence.write(f"result-{len(attempts):03}.json",checked)
                attempts.append(checked)
                current=None
        if len(supplied)!=891:
            status="INCOMPLETE_PLACEMENT_LIMIT" if len(attempts)>=256 else "PARTIAL_POSITIVE"
    except Limit as exc:
        status="INCOMPLETE_RESOURCE_LIMIT"
        evidence.write("effort-limit.json",{"reason":str(exc),"covered":len(supplied),
                       "current_vector":current,"local_events":detail.count if detail else None})
    return {"status":status,"covered":sorted(supplied),"unresolved":sorted(set(range(891))-supplied),
            "count":len(supplied),"symbolic_count":symbolic_count,"finished_placements":len(attempts),
            "proven_local_mark_count_prefilter":capped,"negative_types":[]}


def reject(action,reason):
    try:
        action()
    except ValueError as exc:
        if reason in str(exc):
            return True
        raise
    raise ValueError("fixture adverse path unexpectedly succeeded")


def qualification(evidence,budget,config):
    frozen=materials(config,budget)
    hard=set(frozen["hard"]+frozen["units"])
    matched=set()
    q0=model.demands((1,)*9)
    unit=known.rows(known.UNIT)
    _,marks=audit.verify(unit,q0,budget.charge)
    if marks:
        raise ValueError("unit cap unexpectedly marked")
    outputs=audit.coordinates(5)[1]
    adverses={
        "absent_tag_slot":reject(lambda:audit.at_mark(unit,outputs,5,0,1,budget.charge),"absent output"),
        "nonuniform_boundary":reject(lambda:audit.at_mark(unit,outputs,5,1,0,budget.charge),"boundary"),
        "false_mark":reject(lambda:audit.at_mark(unit,outputs,5,0,0,budget.charge),"false mark"),
        "wrong_demands":reject(lambda:audit.verify(unit,q0|{"H1":3},budget.charge),"actual demands"),
    }
    for packet,label in known.hard(budget.charge):
        q=known.quota(packet)
        _,m=audit.verify(packet,q,budget.charge)
        grown,newq=known.lifted(packet,q,budget.charge)
        for mask in range(16):
            shape=model.shape(q,mask)
            for key in hard-matched:
                t=frozen["types"][key]
                if shape==tuple(map(tuple,t["cap"])):
                    matched.add(key)
                    # At most one deliberately chosen named fixture per operand.
                    break
        if label=="isolated-five-left":
            local=Local(budget,180_000)
            pos=search.solve(q,local.charge)
            if pos is None:
                raise ValueError("known positive row-cover fixture")
            audit.verify(pos,q,budget.charge)
            if search.solve(q0|{"H1":5},budget.charge) is not None:
                raise ValueError("absent weight run should reject H1 mark")
            t=next(t for t in frozen["types"] if tuple(map(tuple,t["cap"]))==model.shape(q,0))
            evidence.write("fixture.json",certificate(t,q,0,packet,grown,newq,budget))
            adverses["wrong_side"]=reject(lambda:named.variant(t,q,1,packet,0,checker(budget),budget.charge),
                                           "physical cap")
    # Audit P1 and P3 with actual replacement indices and different exteriors.
    grown,newq=known.lifted(unit,q0,budget.charge)
    for t in frozen["controls"]:
        evidence.write(t["id"]+".json",certificate(t,q0,0,unit,grown,newq,budget))
    if matched!=hard:
        raise ValueError("symbolic hard gate incomplete")
    try:
        evidence.write("fixture.json",{})
    except FileExistsError:
        adverses["immutable_collision"]=True
    else:
        raise ValueError("immutable fixture replaced")
    evidence.write("fixture-tests.json",{"adverses":adverses,"hard_ids":sorted(matched),
                                        "target_discovery":False,"actual_search_fixture":"fixed known positive and proved scoped adverse"})
    return {"status":"QUALIFICATION_FIXTURES_PASSED","hard_and_unit":len(matched)}


def main():
    arg=argparse.ArgumentParser()
    arg.add_argument("--admission",type=Path,required=True)
    arg.add_argument("--admission-sha256",required=True)
    args=arg.parse_args()
    mode,directory,config=admission(args.admission,args.admission_sha256)
    budget=Budget(mode!="scientific")
    evidence=Evidence(directory,max_raw_bytes=(44 if mode=="scientific" else 3)*1024*1024)
    evidence.write("start.json",{"mode":mode,"admission_sha256":args.admission_sha256})
    if mode=="interruption":
        from time import sleep
        with (directory/"interrupted.json.tmp").open("xb") as stream:
            stream.write(b"D252 known controlled pending record\n")
            stream.flush()
            os.fsync(stream.fileno())
            sleep(30)
        raise ValueError("controlled interruption did not stop")
    try:
        end=scientific(evidence,budget,config) if mode=="scientific" else qualification(evidence,budget,config)
    except Exception as exc:
        evidence.write("failure.json",{"error":f"{type(exc).__name__}: {exc}"[:512]}|budget.stats())
        raise
    evidence.write("terminal.json",end|budget.stats())
    print(end["status"],flush=True)


if __name__=="__main__":
    main()
