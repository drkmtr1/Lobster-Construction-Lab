"""Executed disjoint sanity, adverse and stop controls."""
from lcl.verify import verify_certificate
from research.d311_global_release import admission
from research.d314_mirror import audit, cohort, model, search


def exercise(operands,meter,folder):
    cases={row["id"]:row for row in operands["rows"]}
    budget=model.Budget(meter)
    facts={}
    controls=0

    def check(ok,reason):
        nonlocal controls
        meter.charge(3)
        if not ok:
            raise ValueError("fixed control "+reason)
        facts[reason]=True
        controls+=1

    for row in cases.values():
        cohort.inspect(row,meter.charge)
    solo=cases["Fsingle"]
    check(verify_certificate(solo["original"],{"s":0},solo["original_digest"])["valid"],"singleton")
    meter.named+=1
    controls+=len(cases)

    for key in ("Fstar","Fzero","Fperfect","Fedge"):
        found=search.execute(cases[key],meter)
        check(found["A"]["status"]=="PROVISIONAL_POSITIVE" and found["B"]["status"]=="INCLUDED_BY_A",
              key+" exact sweep band and literal reversal")

    both=cases["Ftwo"]
    pair=model.from_matching(both,[("u","v")],budget)
    for c in (0,1):
        F=model.frame(pair,(0,),{"u":1,"v":1},(c,),budget)
        h=model.inverse(F,[],budget)
        check(h==[1],"mixed phase gap corner "+str(c))
        positive=search.candidate(both,pair,F,h,"A",0,search.new_report(),budget)
        check(positive is not None,"literal double star corner "+str(c))
        audit.certificate(both,positive,budget)

    odd=cases["Fpair"]
    pair=model.from_matching(odd,[("p","q")],budget)
    F=model.frame(pair,(0,),{"p":1,"q":1},(0,),budget)
    h=model.inverse(F,[],budget)
    geom=model.positions(F,h,budget)
    check((0,3) in geom["tokens"] and h==[1],"odd terminal extra even isolate")
    positive=search.candidate(odd,pair,F,h,"A",0,search.new_report(),budget)
    check(positive is not None,"odd literal spectrum and quotas")
    audit.certificate(odd,positive,budget)

    row=cases["Fmirror"]
    state=model.from_matching(row,[("a","p"),("q","b")],budget)
    F=model.frame(state,(0,1),{"a":1,"p":0,"q":1,"b":0},(1,0),budget)
    low,high=model.positions(F,(0,1),budget),model.positions(F,(1,0),budget)
    check(low["fixed"]==[3] and high["fixed"]==[2],"plus-two component shift with phase-one connector")
    K=state["K"]
    changes={v:model.emitted(idx,K)-model.emitted(low["indices"][v],K) for v,idx in high["indices"].items()}
    check(set(changes.values())=={0,2} and changes["q"]==changes["b"]==2 and
          {v for v,d in changes.items() if d}=={"q","b","leaf:q:1"},"both-direction exchange identity")
    check(low["tokens"]==[(0,3),(0,4),(1,2)] and high["tokens"]!=low["tokens"],"changed isolated positions")
    check(model.inverse(F,[1],budget) is None and model.inverse(F,[3],budget)==[0,1] and
          model.inverse(F,[2],budget)==[1,0],"exact tree integration and impossible capacity")
    positive=search.candidate(row,state,F,[0,1],"A",2,search.new_report(),budget)
    check(positive is not None,"component exchange fixed original")
    audit.certificate(row,positive,budget)

    wrong=cases["Fstar"]
    meter.charge(600)
    check(not verify_certificate(wrong["original"],positive["labels"],wrong["original_digest"])["valid"],"reject different original")
    meter.named+=1

    row=cases["Fnon"]
    matches=[(v,row["pools"][v][0]) for v in row["core"]]
    state=model.from_matching(row,matches,budget)
    F=model.frame(state,(3,0,1,2),{"v0":1,"v1":0,"v2":0,"v3":0},(0,0,0,0),budget)
    positive=search.candidate(row,state,F,[0,0,1,0],"B",None,search.new_report(),budget)
    check(positive is not None and positive["connector_halfweights"]==[1,2,4],"fixed nonsweep repeated-rank-gap repair")
    check(not audit.certificate(row,positive,budget)["sweep"],"independent local nonsweep allocation")
    geometry=model.positions(F,[0,0,1,0],budget)
    adverse=dict(F,same=F["same"]|{"v3":(),"v0":("leaf:v0:2",)})
    check(model.allocate(adverse,geometry,budget) is None,"reject wrong physical residual quota")

    scans=search.new_report()
    data=[(state,({"v0":1,"v1":0,"v2":0,"v3":0},),tuple(model.sweep_orders(state,budget)))]
    from_b=search.search_b(row,data,scans,budget)
    check(from_b is not None and scans["order_uses"]>0,"actual B order scheduler on fixed operand")
    check(verify_certificate(row["original"],from_b["labels"],row["original_digest"])["valid"],
          "actual B scheduler fixed original")
    meter.named+=1

    for method in ("A","B"):
        bad={"structures":0,"checked_allocations":0}
        try:
            audit.complete_negative(cases["Fstar"],method,budget,bad)
        except ValueError as error:
            check(str(error)=="independent exact menu found a missing positive" and
                  bad["checked_allocations"]>0,"direct "+method+" negative audit detects positive")
        else:
            raise ValueError("adverse exact negative audit accepted a false negative")

    partial=search.execute(row,meter,limits={"trials":0})
    check(partial["status"]=="INCOMPLETE" and partial["A"]["status"]=="INCOMPLETE" and
          partial["B"]["status"]=="UNVISITED" and partial["interrupted"]["cap"]=="trials",
          "shared inner cap leaves B unvisited")
    check("unstable input" in admission.controls(folder/"publication-controls",meter),
          "original closed-file admission regression and nonreplacement")
    check(controls<=53,"fixed control group rail before native adverse fixtures")
    return dict(controls=controls,checks=facts,science_starts=0,other_native_controls=2)
