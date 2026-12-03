"""One admitted H or F predicate with sealed local cutoff scope."""
from research.d319_edge_sign import audit, free, model, signs


def execute(record,predicate,meter,budget_type=model.Budget):
    key = record["row"]["id"]
    if not record["science"] or (predicate=="F" and not record["F"]):
        raise ValueError("unreleased exact predicate")
    budget = budget_type(meter,predicate)
    result = dict(id=key,frame=record["frame"],predicate=predicate,status="STARTED",
                  lane_collisions=0,internal_collisions=0,short_overflow=0,pair_rejections=0,
                  strict_even_geometries=0,odd_rejections=0,difference_rejections=0)
    try:
        budget.where = dict(stage="source identity",id=key,frame=record["frame"])
        result["source_audit"] = audit.check_source(record,budget.charge)
        if predicate=="H" and signs.extreme_exclusion(record):
            raise ValueError("fixed-class symbolic exclusion should not have started")
        take = signs.exact_h if predicate=="H" else free.exact_f
        hit = take(record,budget,result)
        if hit is None:
            result["status"] = "PROVISIONAL_PRIMARY_NONFINDING"
        else:
            result["raw_positive"] = hit
            budget.where = dict(stage="independent named witness audit",actual=hit["indices"])
            result["audit"] = audit.certify(record,hit,predicate,budget)
            result["status"] = "PROVISIONAL_POSITIVE"
    except model.Capped as cap:
        result.update(status="INCOMPLETE",interrupted=dict(cap=str(cap),where=budget.where.copy(),**budget.marks()))
    return result | budget.marks()
