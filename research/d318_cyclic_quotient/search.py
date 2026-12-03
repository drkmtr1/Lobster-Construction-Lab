"""Bounded I/R comparison, preserving map and frame scopes."""
from research.d318_cyclic_quotient import audit, cyclic, model, source


def fresh():
    return dict(status="UNVISITED",short_overflow=0,occupancy_rejections=0,paired_rejections=0,
                deduplicated=0,excluded_I=0,odd_failures=0,even_geometries=0)


def run_menu(row,op,g,i,menu,report,budget):
    budget.switch(menu,i)
    report["status"] = "STARTED"
    try:
        for geometry in cyclic.draw(row,op,g,menu,report,budget):
            if "first_even" not in report:
                report["first_even"] = geometry
                budget.switch("audit")
                budget.where = dict(stage="first even audit",frame=i,menu=menu)
                report["even_audit"] = audit.certify_geometry(row,op,g,geometry,menu,budget)
                budget.switch(menu,i)
            budget.where = dict(stage="literal odd test",frame=i,menu=menu,
                                maps=[(mp["sign"],mp["shift"]) for mp in geometry["maps"]])
            cross,labels = cyclic.odd_receipt(row,op,g,geometry,budget)
            if sorted(t[3] for t in cross) != list(range(len(row["original"]["vertices"])//2)):
                report["odd_failures"] += 1
                continue
            budget.charge(28*len(labels))
            witness = dict(geometry=geometry,labels=labels,cross=cross,
                           reversal={row["reverse_map"][v]:len(labels)-1-a for v,a in labels.items()})
            report["raw_positive"] = witness
            budget.switch("audit")
            budget.where = dict(stage="full witness audit",frame=i,menu=menu)
            report["audit"] = audit.certify_geometry(row,op,g,geometry,menu,budget,witness)
            report["status"] = "PROVISIONAL_POSITIVE"
            return True
        report["status"] = "PROVISIONAL_PRIMARY_NONFINDING"
        return True
    except model.Capped as cap:
        report.update(status="INCOMPLETE",interrupted=budget.refusal(cap))
        return cap.local and budget.phase==menu


def execute(row,meter,budget_type=model.Budget):
    budget = budget_type(meter)
    result = dict(id=row["id"],maps=[],frames=[])
    try:
        state,mask,vectors = source.select(row,budget)
        result["mask"] = mask
        for vector in vectors:
            budget.add_map()
            result["maps"].append(dict(operand=source.quotient(row,state,vector,budget),
                                       Q={"status":"UNVISITED"},frame_indices=[]))
        audit.verify_sources(row,mask,[r["operand"] for r in result["maps"]],budget)
        live = True
        for j,role in enumerate(result["maps"]):
            if not live:
                break
            op = role["operand"]
            budget.switch("Q",j)
            solutions,status,live = source.supply(op,budget)
            role["Q"] = status | dict(sources=len(solutions),unavailable_slots=2-len(solutions),
                                      source_candidates=solutions)
            budget.switch("audit")
            for g in solutions:
                budget.where = dict(stage="ordinary quotient audit",map=j,labels=g)
                source_receipt = audit.certify_source(op,g,budget)
                budget.add_frame()
                role["frame_indices"].append(len(result["frames"]))
                result["frames"].append(dict(map=j,g=g,quotient_audit=source_receipt,
                                             I=fresh(),R=fresh()))
        if not live:
            return result | budget.trace()
    except model.Capped as cap:
        result["setup_incomplete"] = budget.refusal(cap)
        return result | budget.trace()
    for i,frame in enumerate(result["frames"]):
        op = result["maps"][frame["map"]]["operand"]
        if not run_menu(row,op,frame["g"],i,"I",frame["I"],budget):
            break
        if not run_menu(row,op,frame["g"],i,"R",frame["R"],budget):
            break
    return result | budget.trace()
