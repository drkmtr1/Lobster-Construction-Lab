"""Fixed, disjoint proofs-to-code fixtures for affected D316 paths."""
from copy import deepcopy

from lcl.verify import verify_certificate
from research.d311_global_release import admission
from research.d314_mirror import model as mirror
from research.d315_independent import audit as physical
from research.d315_independent import geometry
from research.d315_independent.search import frame_descriptor
from research.d316_residual import audit, cohort, model, pairing, search


def exercise(frozen,meter,folder):
    checks = []
    rows = {row["id"]:row for row in frozen["rows"]}

    def check(ok,name):
        meter.charge(7)
        if not ok:
            raise ValueError(name)
        checks.append(name)

    for row in rows.values():
        cohort.inspect(row,meter.charge)
    row = rows["Fsingle"]
    check(verify_certificate(row["original"],{"s":0},row["original_digest"])["valid"],"singleton")
    meter.named += 1

    positives = {}
    for name in ("Fedge","Fperfect","Fodd","Fstar"):
        result = search.execute(rows[name],meter)
        hits = [f[region] for f in result["frames"] for region in ("L","W")
                if f[region]["status"] == "PROVISIONAL_POSITIVE"]
        check(bool(hits),"exact original and reversal on "+name)
        positives[name] = hits[0]
    check(positives["Fperfect"]["unit_receipt"]["M"] == 0,"even perfect equality")
    check(positives["Fodd"]["unit_receipt"]["M"] in (0,1),"odd perfect one spare even")
    check(pairing.moment([],[],[],1) == (0,0,0,0),"empty residual")
    check(pairing.moment([0,1],[0,1],[0,3],7) == (2,0,2,2),"fixed moment but duplicate ranks")
    check(pairing.region_for(1,0,2,1) is None and pairing.region_for(-2,0,2,-2) is None
          and pairing.region_for(4,0,2,4) is None,"odd, negative and excessive slack")
    check(pairing.region_for(8,0,8,8) == "L" and pairing.region_for(10,0,10,10) == "W","exact region boundary")
    check(pairing.folded_positions(5) == [0,4,1,3,2] and
          pairing.folded_partition(tuple(range(5)),{2,3}) == (3,0,1,4,2),"folded tile inverse order")
    budget = model.Budget(meter)
    budget.where = {"fixture":"exact pairs"}
    report = search.fresh()
    check(list(pairing.exact_pairs([0,1],[0,1],[0,3],7,2,1,budget,report)) == []
          and report["folded_rank_failures"] == 1,"exact-moment rank collision rejected")
    report = search.fresh()
    check(list(pairing.exact_pairs([0,1],[0,1],[0,2],7,0,0,budget,report)) == [([0,1],[0,2],0)],
          "zero slack forces increasing assignment")
    check(list(pairing.exact_pairs([0,1],[0,1],[1],7,2,0,budget,search.fresh())) == [],
          "prospective inversion limit")
    check(list(pairing.exact_pairs([0,2],[0,1],[1,2],7,5,1,budget,search.fresh())) == [([1,0],[1,2],1)],
          "positive slack one-inversion assignment")

    for name in ("Fperfect","Fodd","Freflect"):
        row = rows[name]
        budget = model.Budget(meter)
        state,mask,frames = search.seed_frames(row,budget)
        audit.validate_frames(row,mask,[f[3] for f in frames],budget)
        for _,_,F,desc in frames:
            data = physical.frame_data(row,desc,budget)
            direct = {tuple(map(tuple,(B,C,turn,corners)))
                      for B,C,turn,corners in audit.direct_geometry(data,budget)}
            ours = set()
            for region in ("L","W"):
                for B,turn,corners,receipt in pairing.placements(F,state["s"],region,budget,search.fresh()):
                    C = [s-x for s,x in zip(geometry.reflected_starts(F,desc["S"],turn),B,strict=True)]
                    ours.add(tuple(map(tuple,(B,C,turn,corners))))
            check(ours == direct and bool(ours),"complete residual set equals direct literal geometry on "+name)

    row = rows["Fmixed"]
    budget = model.Budget(meter)
    state,_ = geometry.matching(row,budget)
    F = mirror.frame(state,(0,1,2),{"u":2,"v":1,"w":0},(0,0,0),budget)
    desc = frame_descriptor(F)
    data = physical.frame_data(row,desc,budget)
    check(data[4] == [2,1,0],"different non-unit widths alongside a residual unit")
    direct = {tuple(map(tuple,(B,C,turn,corners))) for B,C,turn,corners in audit.direct_geometry(data,budget)}
    ours = set()
    for region in ("L","W"):
        for B,turn,corners,receipt in pairing.placements(F,state["s"],region,budget,search.fresh()):
            C = [s-x for s,x in zip(geometry.reflected_starts(F,desc["S"],turn),B,strict=True)]
            ours.add(tuple(map(tuple,(B,C,turn,corners))))
    check(ours == direct and bool(ours),"exact mixed-width residual/direct geometry agreement")
    B,C,turn,corners = [0,1,3],[0,3,5],[0,0,0],[0,0,0]
    geo = physical.literal_geometry(row,data,corners,turn,B,C,budget)
    labels = geo["fixed"].copy()
    for phase in (0,1):
        budget.charge(100)
        unused = sorted(x for x in geo["free"] if x%2 == phase)
        names = [leaf for host,leaf in geo["same"] if labels[host]%2 == phase]
        labels.update(zip(names,unused,strict=True))
    budget.charge(600)
    c = 11
    indices = {v:(c-x)//2 if x%2 else x//2 for v,x in labels.items()}
    edges = [e for e in row["original"]["edges"] if (labels[e[0]]-labels[e[1]])%2]
    deg = {v:sum(v in e for e in edges) for v in labels}
    cost = sum((indices[v]-indices[w])**2 for v,w in edges)
    correction = sum((deg[v]-1)*pairing.phi(indices[v],c) for v in labels)
    check(sorted(labels.values()) == list(range(12)) and
          sorted(abs(labels[v]-labels[w]) for v,w in edges) == list(range(1,12,2)) and
          cost == correction == 22,"literal whole moment with nonzero degree corrections")

    row = rows["Fodd"]
    cert = positives["Fodd"]["raw_positive"]
    invalid = deepcopy(cert)
    invalid["allocation"][0]["host"] = "x"
    budget = model.Budget(meter)
    _,_,frames = search.seed_frames(row,budget)
    try:
        physical.certify(row,frames[0][3],invalid,budget)
    except ValueError as error:
        check("actual isolate host receipts" in str(error),"bad actual host refused")
    else:
        raise ValueError("wrong host accepted")
    check(not verify_certificate(rows["Fstar"]["original"],cert["labels"],rows["Fstar"]["original_digest"])["valid"],
          "wrong literal original refused")
    meter.named += 1
    wrong_labels = dict.fromkeys(cert["labels"],0)
    check(not verify_certificate(row["original"],wrong_labels,row["original_digest"])["valid"],
          "invalid labeling refused on the same frozen original and digest")
    meter.named += 1

    class Refusal(model.Budget):
        def charge(self,n=1,key=None):
            if self.phase == "L" and key == "trials":
                raise model.Capped("L_fixed_refusal",True)
            super().charge(n,key)

    stopped = search.execute(rows["Freflect"],meter,Refusal)
    L,W = (stopped["frames"][0][region] for region in ("L","W"))
    check(L["status"] == "INCOMPLETE" and L["where"]["stage"] == "corner" and W["status"] == "UNVISITED",
          "typed cap retains active corner and unvisited W")
    check("unstable input" in admission.controls(folder/"publication-controls",meter),
          "closed-file atomic nonreplacement and unstable payload refusal")
    return dict(controls=len(checks)+len(rows),checks=checks,science_starts=0)
