"""Executed disjoint fixed controls and independently exhaustive binary oracles."""
from itertools import product

from research.d311_global_release import admission
from research.d320_direct_classes import binary, cohort, model, search


def independent_rows(rows, label_check=True, weight_check=True):
    accepted = []
    for choices in product(*(range(len(options)) for options in rows)):
        picks = [row[i] for row,i in zip(rows,choices,strict=True)]
        if label_check and len({p[0] for p in picks})!=len(picks):
            continue
        if weight_check and len({p[1] for p in picks})!=len(picks):
            continue
        accepted.append(choices)
    return accepted


def reverse_sources(row,charge):
    data=cohort.sources(row,charge)
    named=[tuple(s["classes"]) for s in data["sources"]]
    model.need(data["edges"]==[["a","u"],["b","v"],["u","v"]]
               and named==[(2,1,1),(1,2,1)],"distinct physical D293 P4 ownership")
    return data


def exercise(bundle,meter,folder):
    rows = {r["id"]:r for r in bundle["rows"]}
    checks = []
    budget = model.Budget(meter,"A")
    charge = budget.charge

    def check(ok,msg):
        charge(5)
        model.need(ok,msg)
        checks.append(msg)

    def refused(action,reason):
        try:
            action()
        except ValueError as err:
            check(reason in str(err),"expected refusal: "+reason)
        else:
            raise ValueError("adverse accepted: "+reason)

    def op(row,mapping):
        edges = cohort.named_edges(row)
        vals = [mapping[frozenset(edge)] for edge in edges]
        return dict(id=row["id"],edges=[list(e) for e in edges],
                    sources=[dict(direction=0,classes=vals)])

    def edgevals(row,labels):
        return [abs(labels[u]-labels[v]) for u,v in cohort.named_edges(row)]

    def direct_modes(row,wanted,literal=False):
        from itertools import permutations
        edges = cohort.named_edges(row)
        nodes = row["original"]["vertices"]
        for values in permutations(range(len(nodes))):
            charge(2+5*len(nodes))
            z = dict(zip(nodes,values,strict=True))
            diffs = [abs(z[u]-z[v]) for u,v in edges]
            if sorted(diffs)!=list(range(1,len(nodes))):
                continue
            if (diffs if literal else [cohort.fold(d,len(nodes)) for d in diffs])==wanted:
                return z
        return None

    a,b,c = (rows[k] for k in ("FA","FB","FC"))
    literal_a = {frozenset(e):d for e,d in zip(("uv","ua","vb","vc"),(1,2,3,4),strict=True)}
    aa = op(a,{e:cohort.fold(d,5) for e,d in literal_a.items()})
    check(direct_modes(a,[literal_a[frozenset(e)] for e in aa["edges"]],True) is None
          and direct_modes(a,aa["sources"][0]["classes"]) is not None,
          "Control A forced-literal impossibility and exact circular possibility")
    witness_a = dict(u=4,v=0,a=2,b=3,c=1)
    tree_a = model.Tree(a,charge)
    ca = aa["sources"][0]["classes"]
    check(edgevals(a,witness_a)==[2,3,1,4],"Control A literal supplied differences")
    search.certify(a,tree_a,ca,witness_a,budget)
    check(search.execute(a,aa,"A",meter)["status"]=="PROVISIONAL_POSITIVE","Control A through admitted solver")

    op_b = op(b,{frozenset(e):d for e,d in zip(("uv","ua","vb"),(1,2,1),strict=True)})
    bt = op(b,{frozenset(e):d for e,d in zip(("uv","ua","vb"),(2,1,1),strict=True)})
    cb = op_b["sources"][0]["classes"]
    after_b = search.execute(b,op_b,"A",meter)
    check(after_b["status"]=="PROVISIONAL_PRIMARY_NONFINDING" and
          after_b["counts"]["trials"]==8 and direct_modes(b,cb) is None,
          "Control B complete signed failure matches literal permutation oracle")
    both=reverse_sources(b,charge)
    failed_b=search.execute(b,both,"A",meter)
    check(failed_b["status"]=="PROVISIONAL_PRIMARY_NONFINDING" and
          failed_b["counts"]["maps"]==2 and failed_b["counts"]["trials"]==16,
          "both distinct D293 P4 assignments have exact class failure")
    tree_b = model.Tree(b,charge)
    search.certify(b,tree_b,bt["sources"][0]["classes"],dict(u=0,v=2,a=3,b=1),budget)
    check(search.execute(b,bt,"A",meter)["counts"]["trials"]<=4,
          "self-complementary core sign is canonical")
    trial_b = search.execute(b,op_b,"B",meter)
    check(trial_b["status"]=="PROVISIONAL_POSITIVE" and
          trial_b["witness"]["active"]["identity"]["swap"] is not None,"Control B single-trade rescue")

    table = [
        ([], True),
        ([[]], False),
        ([[(3,2)]], True),
        ([[(3,2),(4,2)],[(1,1)]], True),
        ([[(3,2)],[(3,1)]], False),
        ([[(3,2)],[(1,2)]], False),
        ([[(3,2),(4,3)],[(2,2),(3,3)],[(4,4)]], False),
        ([[(2,1),(3,2)],[(2,2),(4,3)]], True),
    ]
    for entries,expected in table:
        charge(120)
        truth = independent_rows(entries)
        got = binary.residual(5,entries,charge)
        check(bool(truth)==expected and (got is not None)==expected
              and (got is None or tuple(got) in truth),"binary model agrees with literal choice oracle")
    charge(240)
    check(bool(independent_rows(table[6][0],False,True)) and
          bool(independent_rows(table[6][0],True,False)),"both resource constraints independently matter")
    f = binary.Formula(1,charge)
    f.add(0,0)
    f.add(1,1)
    check(f.decide() is None,"contradictory unit clauses")

    tc = model.Tree(c,charge)
    kc = op(c,{frozenset(e):k for e,k in zip(("uv","vw","ua","wb"),(1,1,2,2),strict=True)})["sources"][0]["classes"]
    check(search.geometry(tc,kc,0,(1,-1),charge)[1]=="core_label_collision"
          and search.geometry(tc,kc,0,(1,1),charge)[1]=="core_weight_collision",
          "distinct named core collisions and repeat-weight rejection")
    _,weights = search.geometry(tree_b,bt["sources"][0]["classes"],0,(1,),charge)[0]
    check(weights=={2},"even-order self-complementary weight")
    for val in ([0,1,2],[True,2,1],[1,1,1]):
        refused(lambda:model.exact_classes(4,val),"circular class")
    refused(lambda:search.certify(a,tree_a,ca,witness_a|{"a":4},budget),
            "departed its supplied circular class")
    refused(lambda:cohort.verify_named(a|{"original_digest":"0"*64},witness_a,charge,meter),
            "unchanged original/reversal checker")
    refused(lambda:cohort.verify_named(a|{"reverse_digest":"0"*64},witness_a,charge,meter),
            "unchanged original/reversal checker")
    for key,edge_map in (("Fsingle",{}),("Fedge",{frozenset("xy"):1})):
        row = rows[key]
        check(search.execute(row,op(row,edge_map),"A",meter)["status"]=="PROVISIONAL_POSITIVE",
              "exact elementary boundary "+key)

    class StopTrial(model.Budget):
        def charge(self,n=1,key=None):
            if key=="trials":
                raise model.Capped("fixed prospective trial refusal")
            super().charge(n,key)
    stopped = search.execute(a,aa,"A",meter,StopTrial)
    check(stopped["status"]=="INCOMPLETE" and stopped["counts"]["trials"]==0
          and stopped["stopped"]["location"]["stage"]=="core placement",
          "cap preserves exact unattempted trial and authority")
    check("unstable input" in admission.controls(folder/"publication-controls",meter),
          "closed-file atomic publication and nonreplacement")
    return dict(checks=checks,fixture_invocations=18,science_starts=0)
