"""Fixed reviewed D364 qualification controls, with frozen actual operands."""

from itertools import combinations

from compare364 import evaluate as literal
from fiber import require, verifier
from kernel364 import Algebra, certificate, evaluate


def binary_control(charge):
    alg=Algebra(3,0,0,charge)
    options=[(2,2,1),(4,4,2),(8,8,1),(2,4,1)]

    def gamma(r):
        out={}
        for indices in combinations(range(len(options)),r):
            x=d=0
            grade=1
            for i in indices:
                lx,ld,g=options[i]
                if x&lx or d&ld:
                    break
                x|=lx
                d|=ld
                grade<<=g.bit_length()-1
            else:
                alg.xor(out,(x,d),grade,0)
        return out

    single,pair,triple=gamma(1),gamma(2),gamma(3)
    product={}
    alg.accumulate(single,pair,product,len(single)+len(pair)+len(triple))
    require(product==triple=={(14,14):2},"D364_BINARY_MULTIPLICITY")
    square={}
    alg.accumulate(single,single,square,len(single)+len(pair)+len(triple)+len(product))
    require(not square,"D364_ORDINARY_POWER_CANCELLATION")
    require(alg.pool(3,2)=={(6,6):1},"D364_ELEMENTARY_POOL")
    require(not alg.pool(2,2),"D364_DUPLICATE_DIFFERENCE")
    return {"status":"PASS","binary_grade":1,"ordinary_power_zero":True}


def verify_graphs(case, check):
    for which in ("original","reversal"):
        info=check.verify_graph(case[which])
        require(info["valid"] and info["graph_digest"]==case[which+"_sha256"],"D364_FIXTURE_ID")
    mapper=case["reversal_map"]
    edges, rev = case["original"]["edges"], case["reversal"]["edges"]
    require(set(mapper)==set(case["original"]["vertices"]) and
            set(mapper.values())==set(case["reversal"]["vertices"]) and
            {tuple(sorted((mapper[u],mapper[v]))) for u,v in edges}==
            {tuple(sorted(pair)) for pair in rev},"D364_FIXTURE_REVERSAL")


def run(spec,charge):
    control=spec["control"]
    if control=="binary":
        return binary_control(charge)
    case=spec["case"]
    check=verifier()
    verify_graphs(case,check)
    if control=="wrong_group":
        left,right=case["groups"][:2]
        wrong={**case,"groups":[{**left,"centers":sorted(left["centers"]+right["centers"])}]}
        try:
            literal(wrong,tuple(spec["pin"]),charge)
        except ValueError as exc:
            require("forbids merging actual parents or different quotas" in str(exc),
                    "D364_WRONG_GROUP_WRONG_REASON")
        else:
            raise ValueError("D364_WRONG_GROUP_ACCEPTED")
        return {"status":"PASS","wrong_group_rejected":True}

    require(control=="physical","D364_UNREGISTERED_FIXTURE")
    receipts=[]
    for item in spec["checks"]:
        pin=tuple(item["pin"])
        resultmask=evaluate(case,pin,charge)
        fibers={}

        def retain_counts(row):
            ordinal, outcome, coords, counts=row
            charge(0,96+16*len(coords),len(fibers)+1)
            if outcome=="F":
                fibers[ordinal]=(coords,counts)

        other=literal(case,pin,charge,retain_counts)
        charge(1,160+16*len(case["original"]["vertices"]),0)
        require(resultmask==item["mask"] and bool(item.get("invalid"))==other["invalid"],
                "D364_FIXTURE_PRIMARY")
        if not other["invalid"]:
            require(tuple(item["counts"])==other["counts"] and resultmask==other["mask"],
                    "D364_FIXTURE_COMPARATOR")
        else:
            require(not other["admissible"] and not other["positive_total"],"D364_INVALID_PIN")
        kept=None
        conditioned=None
        if other["positive_total"]:
            if other["mask"]:
                if sum(other["counts"])%2:
                    keep=other["first"]["odd"]
                    coords,counts=fibers[keep["ordinal"]]
                    require(sum(counts)%2==1,"D364_UNGRADED_CENTER_CONDITION")
                    mode="ungraded"
                else:
                    degree=max(other["aggregate_grade_witnesses"])
                    keep=other["aggregate_grade_witnesses"][degree]
                    coords,counts=fibers[keep["ordinal"]]
                    require(other["counts"][degree]%2==1 and counts[degree]%2==1,
                            "D364_GRADED_CENTER_CONDITION")
                    mode="graded"
                require(tuple(keep["h"][u] for u in case["core"])==coords and tuple(keep["counts"])==counts,
                        "D364_LITERAL_CORE_BEFORE_PENDANT_EXTRACTION")
                conditioned={"mode":mode,"h":keep["h"],"complete_counts":counts}
            else:
                keep=other["first"]["positive"]
            kept=certificate(case,keep,check)
            require(next(u for u,x in kept["labels"].items() if x==0) in case["core"],
                    "D364_ZERO_AT_ACTUAL_CORE")
            wrong=dict(kept["reversal_labels"])
            name=next(iter(wrong))
            wrong[name]=next(x for u,x in wrong.items() if u!=name)
            require(not check.verify_certificate(case["reversal"],wrong,case["reversal_sha256"])["valid"],
                    "D364_CORRUPTED_CERTIFICATE_ACCEPTED")
        receipts.append({"pin":pin,"mask":resultmask,"counts":other["counts"],
                         "flags":other["flags"],"placements":other["placements"],
                         "conditioned":conditioned,"kept":kept})
    return {"status":"PASS","pins":receipts}
