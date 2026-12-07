"""D395 registered vacancy comparison. No full-label search or new core order."""
from hashlib import sha256

from lcl.verify import verify_certificate
from repair395 import (assign, changed, cursor, deficit, delete, emit_charged, gap_start, identity,
                       initialize_partial, marks_from, maximum_screen, pack, pools, preserve_weight_hosts,
                       repair_components, resources, solve_fiber, validate)

CASES=tuple("ABCDEF")
LANES=("C",)


def descriptors(rec,lane,meter,tally):
    g=tuple(rec["gaps"])
    n=len(g)
    seen=set()
    if lane=="L0":
        stream=((j,) for j in range(n))
    elif lane=="L1":
        stream=((i,j,k) for i in range(n) if g[i]>0 for j in range(n) for k in range(j,n))
    else:
        raise ValueError("unknown registered lane")
    for lineage in stream:
        cursor(meter,lane=lane,lineage=lineage,G=None,phase="geometry-generation",predecessor=None,
               hole=None,removed=None,residual_labels=None,residual_weights=None,remaining=None,
               mask=None,residual_label=None,proposed=None,allocation_phase=None)
        meter.frontier.in_progress=[]
        meter.state("vacancy-descriptor",lineage)
        meter.event("generate-and-dedup-vacancy-vector",1024,lineage)
        tally["attempts"]+=1
        if lane=="L0":
            (j,)=lineage
            G=changed(g,[(j,1)])
        else:
            i,j,k=lineage
            G=changed(g,[(i,-1),(j,1),(k,1)])
            if min(G)<0 or deficit(g,G)!=1:
                tally["grammar_omitted"]+=1
                continue
        cursor(meter,G=G,phase="geometry-deduplication")
        if G in seen:
            tally["duplicates"]+=1
            continue
        seen.add(G)
        pre=[]
        for j,width in enumerate(G):
            meter.event("freeze-predecessor-gap",192,j)
            if width<=0:
                continue
            candidate=changed(G,[(j,-1)])
            allowed=(candidate==g if lane=="L0" else deficit(g,candidate)<=1)
            if allowed:
                pre.append((j,width,candidate))
        tally["geometries"]+=1
        yield {"lineage":lineage,"G":G,"predecessors":pre}


def ordinary_screens(rec,adj,bedges,h,res):
    T=rec["target"]
    m=len(T["edges"])
    parity=sum((len(adj[u])-1)*y for u,y in h.items())%2
    old=rec["marks"]
    paired=[]
    groups={}
    for u,v in bedges:
        groups.setdefault(abs(h[u]-h[v]),[]).append((u,v,abs(old[u]-old[v])))
    for d,owners in sorted(groups.items()):
        if len(owners)>1:
            paired.append((d,owners))
    maxpass, ends=maximum_screen(m,h,bedges,pools(T,h) if res is None else res[2])
    return {"core_collision":paired,"parity":parity,"maximum":maxpass,"extreme_hosts":ends}


def guard_search(rec,h,bedges,declared,meter,emit):
    T=rec["target"]
    m=len(T["edges"])
    counts=dict(visited=0,positive=0,core_reject=0,negative=0)
    # The register is independent of any target witness. Only its Boolean
    # feasibility permits this dependent source comparison.
    for j,slots,source_gaps in declared["predecessors"]:
        expected=marks_from(rec["mark_order"],source_gaps)
        for hole in range(gap_start(declared["G"],j),gap_start(declared["G"],j)+slots):
            cursor(meter,phase="guarded-source",predecessor=j,hole=hole,removed=None,
                   residual_labels=None,residual_weights=None,remaining=None,mask=None,
                   residual_label=None,proposed=None,allocation_phase=None)
            meter.frontier.in_progress=[]
            meter.state("numeric-guard-hole",(j,hole))
            meter.event("guarded-mark-compression",4096,(j,hole))
            old={u:y-int(y>hole) for u,y in h.items()}
            if old!=expected:
                raise ValueError("hole compression disagrees with registered predecessor geometry")
            for log in rec["singles"]:
                [z]=log["removed"]
                cursor(meter,removed=z,residual_labels=None,residual_weights=None,remaining=None,
                       mask=None,residual_label=None,proposed=None,allocation_phase=None)
                meter.frontier.in_progress=[]
                meter.state("actual-guarded-delete",(j,hole,z))
                meter.event("build-and-bind-guarded-actual-source",32768,z)
                Q=log["graph"]
                [boundary]=log["boundary"]
                r=boundary["host"]
                if (log["skeleton"]!=rec["core"] or boundary["removed"]!=z or r not in h
                    or log["restored_edges"]!=[sorted((r,z))] or delete(T,z)!=Q or identity(Q)!=log["digest"]):
                    raise ValueError("wrong named actual one-leaf log")
                counts["visited"]+=1
                res=resources(Q,old,bedges)
                w=abs(h[r]-hole)
                info={"event":"guard_cell","j":j,"hole":hole,"removed":z,"restored_weight":w}
                if res is None:
                    counts["core_reject"]+=1
                    emit_charged(meter,emit,info | {"status":"CORE_COLLISION"})
                    continue
                if {u:len(pool) for u,pool in res[2].items()}!=log["quotas"] or not 1<=w<=m:
                    raise ValueError("wrong actual guard quotas or restored receipt")
                if any((min(old[u],old[v])<hole<=max(old[u],old[v]))!=(abs(old[u]-old[v])>=w)
                       for u,v in bedges):
                    counts["negative"]+=1
                    emit_charged(meter,emit,info | {"status":"CORE_CROSSING"})
                    continue
                M, stats=solve_fiber(res,old,meter,hole,w)
                if M is None:
                    counts["negative"]+=1
                    emit_charged(meter,emit,info | {"status":"SOURCE_FIBER_NEGATIVE","allocation":stats})
                    continue
                meter.event("verify-named-guarded-source-and-lift",32768,z)
                named=assign(old,res,M)
                lift={u:y+int(y>=hole) for u,y in named.items()} | {z:hole}
                if not verify_certificate(Q,named)["valid"] or not verify_certificate(T,lift)["valid"]:
                    raise ValueError("literal D394 guarded source/lift rejected")
                counts["positive"]+=1
                emit_charged(meter,emit,info | {"status":"POSITIVE","allocation":stats,"source":named,
                                               "target":lift,"matching":M,"marks":old})
    return counts


def evaluate_geometry(rec,adj,bedges,declared,meter,emit):
    T=rec["target"]
    G=declared["G"]
    cursor(meter,phase="target-geometry",G=G)
    meter.event("construct-marked-target-and-screens",16384,declared["lineage"])
    h=marks_from(rec["mark_order"],G)
    res=resources(T,h,bedges)
    why=ordinary_screens(rec,adj,bedges,h,res)
    emit_charged(meter,emit,{"event":"geometry_enter","descriptor":declared,"marks":h,"screens":why})
    if res is None:
        emit_charged(meter,emit,{"event":"geometry_finish","status":"CORE_COLLISION",
                                "ordinary_positive":False,"guard":"DEPENDENT_EXCLUSION"})
        return "CORE_COLLISION",False
    partial=initialize_partial(rec,G,declared["lineage"],h,res,meter)
    simple=preserve_weight_hosts(partial,h,rec["attachment"],meter)
    emit_charged(meter,emit,{"event":"partial","literal":partial,"fixed_weight_host_path":simple})
    if why["parity"] or not why["maximum"]:
        if simple is not None:
            raise ValueError("constructive one-defect path contradicts exact screen")
        status="PARITY" if why["parity"] else "MAXIMUM"
        emit_charged(meter,emit,{"event":"geometry_finish","status":status,
                                "ordinary_positive":False,"guard":"DEPENDENT_EXCLUSION"})
        return status,False
    cursor(meter,phase="target-allocation")
    M, stats=solve_fiber(res,h,meter)
    if M is None:
        if simple is not None:
            raise ValueError("exact fiber denied independently initialized augmenting path")
        emit_charged(meter,emit,{"event":"geometry_finish","status":stats["status"],
                                "ordinary_positive":False,"allocation":stats,"guard":"DEPENDENT_EXCLUSION"})
        return stats["status"],False
    cursor(meter,phase="target-verify")
    meter.event("verify-ordinary-named-original", 32768)
    witness=assign(h,res,M)
    if not verify_certificate(T,witness)["valid"]:
        raise ValueError("unchanged actual target verifier rejected")
    components=repair_components(partial["matching"],M,meter)
    emit_charged(meter,emit,{"event":"ordinary_positive","target":witness,"matching":M,
                           "allocation":stats,"repair_components":components})
    cursor(meter,phase="guarded-pending",residual_labels=None,residual_weights=None,
           remaining=None,mask=None,residual_label=None,proposed=None,allocation_phase=None)
    meter.frontier.in_progress=[]
    guarded=guard_search(rec,h,bedges,declared,meter,emit)
    emit_charged(meter,emit,{"event":"geometry_finish","status":"POSITIVE","ordinary_positive":True,
                            "guard":"POSITIVE" if guarded["positive"] else "COMPLETE_NONFINDING",
                            "guarded_counts":guarded})
    return "POSITIVE",True


def l1_allowed(l0):
    return l0["status"]=="COMPLETE" and l0["positive"]==0


def comparison(rec,adj,bedges,lane,meter,emit):
    digest=sha256()
    totals=dict(attempts=0,grammar_omitted=0,duplicates=0,geometries=0,positive=0)
    disposition={}
    for desc in descriptors(rec,lane,meter,totals):
        meter.event("frozen-lineage-hash",2048,desc["lineage"])
        digest.update(pack(desc))
        status,positive=evaluate_geometry(rec,adj,bedges,desc,meter,emit)
        disposition[status]=disposition.get(status,0)+1
        totals["positive"]+=positive
        if lane=="L1" and positive:
            return {"status":"POSITIVE_STOP",**totals,"lineage_sha256":digest.hexdigest(),
                    "dispositions":disposition}
    expect=rec["counts"][lane+"_unique_geometries"]
    if (totals["geometries"]!=expect or digest.hexdigest()!=rec["lineage_sha256"][lane]
        or totals["attempts"]!=rec["counts"][lane+"_generation_attempts"]):
        raise ValueError("complete menu must match independent frozen topology grammar")
    return {"status":"COMPLETE",**totals,"lineage_sha256":digest.hexdigest(),"dispositions":disposition}


def run(rec,meter,emit):
    meter.frontier.pending={"phase":"bind"}
    adj,bedges=validate(rec,meter)
    emit_charged(meter,emit,{"event":"actual_start","source":rec["source_digest"],"gaps":rec["gaps"],
                           "marks":rec["marks"],"attachment":rec["attachment"]})
    l0=comparison(rec,adj,bedges,"L0",meter,emit)
    admitted=l1_allowed(l0)
    emit_charged(meter,emit,{"event":"L1_gate","L0":l0,"released":admitted})
    l1=comparison(rec,adj,bedges,"L1",meter,emit) if admitted else {"status":"UNVISITED"}
    emit_charged(meter,emit,{"event":"lane_finish","L1":l1})
    return {"L0":l0,"L1":l1}
