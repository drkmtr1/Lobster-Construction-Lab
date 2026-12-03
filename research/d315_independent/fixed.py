"""Disjoint executed proofs-to-code fixtures and lifecycle controls."""
from copy import deepcopy
from itertools import product
from lcl.verify import verify_certificate
from research.d311_global_release import admission
from research.d314_mirror import model as mirror
from research.d315_independent import audit, cohort, geometry as geom, search


def exercise(frozen,meter,folder):
    rows={row["id"]:row for row in frozen["rows"]}
    checks=[]
    g=geom.Budget(meter)
    g.switch("C")
    def check(ok,name):
        meter.charge(5)
        if not ok:
            raise ValueError(name)
        checks.append(name)
    def reject(action,phrase):
        try:
            action()
        except ValueError as error:
            check(phrase in str(error),"expected rejection: "+phrase)
        else:
            raise ValueError("adverse path accepted: "+phrase)
    for row in rows.values():
        cohort.inspect(row,meter.charge)
    check(verify_certificate(rows["Fsingle"]["original"],{"s":0},rows["Fsingle"]["original_digest"])["valid"],"singleton")
    meter.named+=1

    for key in ("Fedge","Fperfect","Fodd"):
        found=search.execute(rows[key],meter)
        check(found["C"]["status"]=="PROVISIONAL_POSITIVE","common-order fixed "+key)
    odd=search.execute(rows["Fodd"],meter)
    check(odd["T"]["status"]=="PROVISIONAL_POSITIVE" and
          odd["T"]["raw_positive"]["B"]==[1] and odd["T"]["raw_positive"]["max_even_owner"]=="isolate",
          "odd nonterminal even isolate and maximum")

    star=rows["Fstar"]
    result=search.execute(star,meter)
    check(result["C"]["status"]=="AUDITED_PROVISIONAL_REGISTERED_NONFINDING" and
          result["T"]["status"]=="PROVISIONAL_POSITIVE" and result["T"]["same_frame_rescue"],
          "complete fixed C-negative and exact T rescue")
    state,_=geom.matching(star,g)
    F=mirror.frame(state,(0,1,2),{"u0":0,"u1":0,"u2":0},(0,0,0),g)
    S=geom.sum_starts(F)
    turn=(0,1,0)
    B=[0,1,3]
    X=geom.reflected_starts(F,S,turn)
    positive=search.candidate(star,F,S,turn,B,None,"T",0,search.fresh(),g)
    check(positive is not None and positive["max_even_owner"]=="connector",
          "nonterminal slot and actual extreme connector")
    frame=search.frame_descriptor(F)
    audit.certify(star,frame,positive,g)
    direct=[]
    for points in product(range(4),repeat=3):
        g.charge(7,"trials")
        try:
            L=audit.literal_geometry(star,audit.frame_data(star,frame,g),F["corners"],turn,list(points),
                                     [x-b for x,b in zip(X,points,strict=True)],g)
        except ValueError as error:
            if str(error) not in ("literal bounds","literal lane overlap"):
                raise
            continue
        if L["signed"]==positive["signed"]:
            direct.append(list(points))
    inverse=geom.inverse(F,X,positive["signed"],g)
    p=inverse["potentials"]
    lo,hi=inverse["anchor"]
    check(direct==[[a+x for x in p] for a in range(lo,hi+1)],"inverse versus independently enumerated literal starts")
    check(geom.inverse(F,S,[-2,1],g)["status"]=="EMPTY_ANCHOR","valid-range signed ownership with empty anchor")
    check(geom.inverse(F,S,[1,1],g)["status"]=="INVALID_WEIGHTS","invalid duplicate absolute ownership")
    check(geom.inverse(F,S,[True,2],g)["status"]=="INVALID_WEIGHTS","reject boolean ownership")

    altered=deepcopy(positive)
    altered["allocation"][0]["host"]="u0"
    reject(lambda:audit.certify(star,frame,altered,g),"actual isolate host receipts")
    wrong=rows["Fodd"]
    check(not verify_certificate(wrong["original"],positive["labels"],wrong["original_digest"])["valid"],
          "unchanged checker rejects wrong original")
    meter.named+=1

    strict=rows["Fstrict"]
    pairs=[("u1","v1"),("u2","leaf:u2:1"),("u3","leaf:u3:1"),("u4","v4")]
    state=mirror.from_matching(strict,pairs,g)
    counts={"u1":0,"v1":1,"u2":1,"u3":0,"u4":0,"v4":1}
    F=mirror.frame(state,(0,1,2,3),counts,(0,0,0,0),g)
    S=geom.sum_starts(F)
    P=geom.geometry(F,S,[0,3,2,4],(0,0,0,0),g)
    check(S==[0,4,7,10] and P["C"]==[0,1,5,6] and
          geom.common(F,[0,3,2,4],(0,0,0,0)) is None,
          "Director exact discordant independent geometry")
    val=audit.literal_geometry(strict,audit.frame_data(strict,search.frame_descriptor(F),g),(0,0,0,0),
                               (0,0,0,0),[0,3,2,4],P["C"],g)
    check(sorted(val["odds"])==list(range(1,14,2)) and mirror.allocate(F,P,g) is None,
          "strict odd spectrum with impossible isolate allocation")
    reject(lambda:geom.geometry(F,S,[0,2,2,4],(0,0,0,0),g),"overlapping lane blocks")
    reject(lambda:geom.geometry(F,S,[0,99,2,4],(0,0,0,0),g),"out-of-range block")
    reflect=rows["Freflect"]
    state,_=geom.matching(reflect,g)
    first=mirror.frame(state,(0,),{"u":2},(0,),g)
    second=mirror.frame(state,(0,),{"u":2},(1,),g)
    a=geom.geometry(first,[0],[0],(0,),g)
    b=geom.geometry(second,[3],[3],(1,),g)
    def diffs(P):
        labels={v:mirror.emitted(ix,3) for v,ix in P["indices"].items()}
        return [abs(labels[v]-labels[w]) for v,w in reflect["original"]["edges"] if v in labels and w in labels]
    check(diffs(a)==diffs(b) and len(diffs(b))==3,"both corners and pointwise named interval reflection")
    capped=search.execute(star,meter,overrides={"trials":0})
    check(capped["C"]["status"]=="INCOMPLETE" and capped["T"]["status"]=="UNVISITED","shared trial cap preserves unvisited scope")
    check("unstable input" in admission.controls(folder/"publication-controls",meter),
          "closed-file atomic refusal and historical reproducer")
    return dict(controls=len(checks)+len(rows),checks=checks,science_starts=0)
