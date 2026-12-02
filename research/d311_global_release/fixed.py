"""Disjoint mathematical and interruption fixtures for executed native admission."""
from lcl.verify import verify_certificate
from research.d311_global_release import admission, cohort, discover, oracle, primary, regression


def exercise(rows,meter,folder):
    tests = []
    def require(name,ok):
        if not ok:
            raise ValueError("failed fixed control: "+name)
        tests.append(name)
    require("regression preserves actual outside endpoint rows",
            regression.outside_rows(primary.Budget(meter,discover.AUDIT))==10)
    require("regression rejects altered unchanged-core shift",
            regression.wrong_shift_rejected(primary.Budget(meter,discover.AUDIT)))
    require("old race exact reproduction and atomic publication nonreplacement",
            "unstable input" in admission.controls(folder/"publication-controls",meter))
    results = []
    for item in rows["inputs"]:
        row,stream,_ = cohort.get(rows,item["key"])
        result = discover.execute(row,stream,item,meter)
        require("independent optimum agreement "+item["key"],result["status"]=="complete")
        results.append(result)
    short,path,collision,zero,negative = results
    require("global inclusion and no outside rows",short["all"]["feasible"] and short["all"]["minimum"]==0)
    require("bounded defect rescue of fixed D310 failure",
            any(w["gap"]==5 and w["pair"]==(0,5) and w["outside_changed"]==1
                for w in path["primary"]["endpoint_witnesses"]) and
            path["all"]["minimum"]==path["endpoint"]["minimum"]==1)
    require("old pendant collision excluded from unaffected core-gap screen",
            not collision["primary"]["forbidden"] & (1<<2))
    require("zero host quota",bool(zero["all"]["feasible"]))
    require("fixed global negative, with actual invalid core differences",
            negative["all"]["feasible"]==0 and negative["primary"]["forbidden"] & (1<<4))
    actual,_,_ = cohort.get(rows,"F1")
    witnessed = short["primary"]["endpoint_witnesses"][0]["labels"]
    meter.charge(100)
    meter.named += 1
    require("wrong original rejected",
            not verify_certificate(actual["original"],witnessed,actual["reverse_digest"])["valid"])
    budget = primary.Budget(meter,discover.PRIMARY)
    require("collective Hall obstruction",
            primary.allocate((5,7,8),{1,2,4},{"a":6,"b":12},{"a":2,"b":1},{},budget)[0] is None and
            oracle.partition((5,7,8),{1,2,4},{"a":6,"b":12},{"a":2,"b":1},{},budget) is None)
    require("quota alone obstructs",
            primary.allocate((2,4),{1,3},{"a":1,"b":5},{"a":1,"b":1},{},budget)[0] is None and
            oracle.partition((2,4),{1,3},{"a":1,"b":5},{"a":1,"b":1},{},budget) is None)
    require("empty equal palettes",
            primary.allocate((),set(),{"a":0,"b":1},{"a":0,"b":0},{},budget)==(0,[]))
    parallel = primary.delta([(2,1,"b")],[(2,1,"a")],budget)
    require("color-distinct parallel options",
            len(parallel)==1 and parallel[0]["kind"]=="cycle" and
            parallel[0]["displacement"]=={"a":-1,"b":1})
    balanced = primary.delta([(1,6,"c"),(2,3,"a"),(4,4,"b")],
                             [(1,4,"a"),(2,6,"b"),(4,3,"c")],budget)
    require("zero net color-displacement cycle",
            len(balanced)==1 and balanced[0]["kind"]=="cycle" and not balanced[0]["displacement"])
    row,stream,item = cohort.get(rows,"F2")
    cut = discover.execute(row,stream,item,meter,second=discover.AUDIT | {"gaps":0})
    require("capped independent minimum preserves audited incumbents",
            cut["status"]=="INCOMPLETE" and cut["phase"]=="audit" and cut["cap"]=="gaps" and
            cut["primary"]["endpoint_witnesses"] and cut["audit_result"]["witness_checks"] and
            "all" not in cut and "endpoint" not in cut)
    refusal = discover.execute(row,stream,item,meter,first=discover.PRIMARY | {"pairs":0})
    require("primary first pair cap with exact identity",
            refusal["status"]=="INCOMPLETE" and refusal["phase"]=="primary" and
            refusal["interrupted"]["gap"]==0 and len(refusal["interrupted"]["pair"])==2)
    return {"groups":tests,"summary":[{k:x[k] for k in ("key","status","all","endpoint","primary_counts","audit_counts")}
                                     for x in results],"fixed_rescue":next(w for w in path["primary"]["endpoint_witnesses"]
                                                                            if w["gap"]==5 and w["pair"]==(0,5)),
            "partial_audit":{k:cut[k] for k in ("status","cap","phase","interrupted","audit_result")} }
