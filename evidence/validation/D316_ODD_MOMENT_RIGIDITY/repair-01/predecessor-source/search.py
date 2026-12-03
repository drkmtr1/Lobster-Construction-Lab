"""One selected comparison per frame with resumable disposition records."""
from time import perf_counter, process_time

from research.d314_mirror import model as mirror
from research.d315_independent import geometry
from research.d315_independent import search as prior
from research.d316_residual import audit, model, pairing


def seed_frames(row,budget):
    state,mask = geometry.matching(row,budget)
    order = geometry.longest_sweep(state,budget)[0]
    vectors = []
    for least in (True,False):
        remaining = [state["U"][i]-state["s"][i] for i in (0,1)]
        capacity = state["U"].copy()
        vector = {}
        for host,leaves in state["pool"].items():
            budget.charge(10)
            lane = state["phase"][host]
            capacity[lane] -= len(leaves)
            value = max(0,remaining[lane]-capacity[lane]) if least else min(len(leaves),remaining[lane])
            remaining[lane] -= value
            vector[host] = value
        if remaining != [0,0]:
            raise ValueError("opposite-pendant capacities")
        if vector not in vectors:
            budget.charge(14+len(vector),"surplus")
            vectors.append(vector)
    frames = []
    for vector in vectors:
        budget.charge(21+12*len(order))
        exceptional = {i for i,pair in enumerate(state["pairs"]) if any(vector.get(v,0) for v in pair)}
        partition = pairing.folded_partition(order,exceptional)
        for seed,origin in ((order,"first oriented D290"),(partition,"stable exceptional-first folded order")):
            if seed == order and origin.startswith("stable"):
                continue
            budget.add_frame()
            F = mirror.frame(state,seed,vector,(0,)*len(order),budget)
            description = prior.frame_descriptor(F)
            description["order_source"] = origin
            description["folded_pairs"] = [description["pairs"][i] for i in pairing.folded_positions(len(order))]
            frames.append((seed,vector,F,description))
    return state,mask,frames


def fresh():
    return dict(status="UNVISITED",tested=0,connector_conflicts=0,allocation_failures=0,
                exceptional_rejections=0,moment_rejections=0,moment_admitted=0,other_region=0,
                pair_bound_rejections=0,inversion_rejections=0,folded_rank_failures=0)


def run_region(row,state,seed,vector,F,description,i,region,report,budget):
    budget.switch(region,i)
    budget.where = dict(frame=i,region=region)
    report["status"] = "STARTED"
    try:
        base = description["S"]
        for B,turn,corners,receipt in pairing.placements(F,state["s"],region,budget,report):
            budget.where |= dict(stage="connector and isolate check",B=B,turn=turn,corners=corners)
            shaped = mirror.frame(state,seed,vector,corners,budget)
            h = geometry.common(shaped,B,turn)
            witness = prior.candidate(row,shaped,base,turn,B,h,"C" if h is not None else "T",i,report,budget)
            if witness is not None:
                report.update(raw_positive=witness,unit_receipt=receipt)
                budget.switch("audit")
                budget.where = dict(frame=i,region=region,stage="independent positive audit",B=B,C=witness["C"])
                report["audit"] = audit.check_witness(row,description,witness,receipt,region,budget)
                report["status"] = "PROVISIONAL_POSITIVE"
                return True
        report["status"] = "PROVISIONAL_PRIMARY_NONFINDING"
        return True
    except model.Capped as cap:
        report.update(status="INCOMPLETE",cap=str(cap),where=budget.interrupted(),cap_phase=budget.phase)
        return cap.local and budget.phase == region


def optional_low_audit(row,description,report,budget):
    budget.switch("audit")
    budget.where["direct_L"] = True
    ledger = budget.audit
    budget.optional = (ledger["events"]+5_000_000,ledger["counts"]["trials"]+35_000,
                       process_time()+2,perf_counter()+3)
    try:
        report["independent_checked"] = audit.audit_low_nonfinding(row,description,budget)
        report["status"] = "PROVISIONAL_CORROBORATED_NONFINDING"
        return True
    except model.Capped as cap:
        report["independent_audit_interrupted"] = str(cap)
        return cap.local
    finally:
        budget.optional = None


def execute(row,meter,budget_type=model.Budget):
    budget = budget_type(meter)
    result = dict(id=row["id"],frames=[])
    try:
        state,mask,frames = seed_frames(row,budget)
        result["mask"] = mask
        result["frames"] = [description | dict(L=fresh(),W=fresh()) for _,_,_,description in frames]
        audit.validate_frames(row,mask,result["frames"],budget)
    except model.Capped as cap:
        result["selection_incomplete"] = dict(cap=str(cap),where=budget.interrupted())
        return result | budget.trace()
    for i,(seed,vector,F,description) in enumerate(frames):
        L,W = (result["frames"][i][region] for region in ("L","W"))
        if not run_region(row,state,seed,vector,F,description,i,"L",L,budget):
            break
        if L["status"] == "PROVISIONAL_PRIMARY_NONFINDING":
            if not optional_low_audit(row,description,L,budget):
                break
            if not run_region(row,state,seed,vector,F,description,i,"W",W,budget):
                break
    return result | budget.trace()
