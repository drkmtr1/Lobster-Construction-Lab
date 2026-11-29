"""Isolated known-behavior D242 validation. This module never discovers scientific keys."""
import os
from time import sleep

from lcl.verify import verify_certificate

from . import independent, originals, physical, retained, search
from .evidence import Budget, Evidence, Limit, Local
from .model import Problem


def rejects(call, reason=None):
    try:
        call()
    except (ValueError, FileExistsError, Limit) as error:
        if reason is not None and str(error) != reason:
            raise
        return True
    raise AssertionError("adverse control accepted")


def run(evidence,budget):
    report = {}
    for g in range(6,10):
        key = (g,0,0,0,0,0)
        rows = retained.unit_core(g)
        independent.verify("core",key,(),(g-1,3),rows,budget.charge)
        _,cut,grown = retained.core((g,0,0,0,1,0))
        independent.verify("core",(g,0,0,0,1,0),(),cut,grown,budget.charge)
    report["four_seed_cores_and_four_local_growth_controls"] = True
    raw = retained.unit_core(6)
    verify = lambda rows: independent.verify("core",(6,0,0,0,0,0),(),(5,3),rows,budget.charge)
    report["wrong_cut"] = rejects(lambda:independent.verify("core",(6,0,0,0,0,0),(),(4,2),raw,budget.charge))
    report["repeated_input"] = rejects(lambda:verify(((raw[0][0],raw[1][1],raw[0][2]),)+raw[1:]))
    report["repeated_weight"] = rejects(lambda:verify(((raw[0][0],raw[0][1],raw[1][2]),)+raw[1:]))
    report["wrong_quota"] = rejects(lambda:verify(((raw[1][0],raw[0][1],raw[0][2]),)+raw[1:]))
    independent.verify("retained_x",(0,0,0,0),(),(),retained.parse(retained.RETAINED_X),budget.charge)
    independent.verify("cap",(1,0,0,0),(),(),retained.parse(retained.TRIPLE_H3),budget.charge)
    positive = retained.parse(retained.UNIT_CAP)
    independent.verify("cap",(0,0,0,0),(),(),positive,budget.charge)
    report["retained_and_registered_n5_nonreturn_caps"] = True

    a,b = ("L",3),("H",1)
    x,y = ("C",0),("C",1)
    demands = {a:1,b:1}
    inventories = {x:0,y:1}
    for wanted, rows in ((True,((a,x,x),(a,x,y),(b,y,y))),
                         (False,((a,x,x),(b,x,y)))):
        problem = Problem(demands,tuple(inventories),tuple(inventories),rows)
        choice = {k:tuple(row for row in rows if row[0]==k) for k in demands}
        spec=(demands,inventories,inventories,choice,())
        if ((search.solve(problem,budget.charge) is not None) != wanted
                or (independent.exhaust(spec,budget.charge) is not None) != wanted):
            raise AssertionError("toy exact allocation disagreement")
    report["toy_positive_and_exhaustive_negative"] = True

    cut = (5,3)
    rows = physical.lift(physical.grow_right(raw,6,cut,4,budget.charge),positive,budget.charge)
    rows = physical.grow_left(physical.lift_again(rows,positive,budget.charge),4,budget.charge)
    sections = originals.SMOKE_PROFILE
    first = originals.original(sections)
    reverse = originals.original(sections[::-1])
    frozen = originals.identity(first),originals.identity(reverse)
    labels,assign = physical.labels_for(sections,rows,0,budget.charge)
    report["h14_outside_registry"] = physical.independently_audit(
        sections,labels,assign,budget.check,budget.charge,rows,frozen)
    altered = dict(first,edges=first["edges"][:-1])
    budget.check()
    report["altered_original"] = not verify_certificate(altered,labels,expected_graph_digest=frozen[0])["valid"]
    budget.check()
    report["false_checker_witness"] = not verify_certificate(first,dict(labels,**{"s:0":labels["s:1"]}),
                                                              expected_graph_digest=frozen[0])["valid"]
    budget.check()
    report["incorrect_reversal"] = not verify_certificate(reverse,labels,expected_graph_digest=frozen[1])["valid"]
    if not all(report.values()):
        raise AssertionError("qualification control failed")
    special = dict(labels,**{"b:0:0":4})
    report["wrong_special_role"] = rejects(lambda:physical.independently_audit(
        sections,special,assign,budget.check,budget.charge))
    # Move a complete pair to a wrong side while leaving the declared target unchanged.
    wrong = dict(assign)
    wrong["b:1:0"], wrong["b:2:0"] = wrong["b:2:0"], wrong["b:1:0"]
    wrong_labels = dict(labels)
    wrong_labels["b:1:0"], wrong_labels["b:2:0"] = labels["b:2:0"], labels["b:1:0"]
    report["wrong_physical_side"] = rejects(lambda:physical.independently_audit(
        sections,wrong_labels,wrong,budget.check,budget.charge), "wrong physical side or role inventory")
    small = Budget(True)
    local = Local(small,2)
    local.charge(2)
    report["counter_refuses_next_event"] = rejects(lambda:local.charge(1))
    if small.total!=2 or local.count!=2:
        raise AssertionError("counter changed after refusal")
    evidence.write("fixture-immutable.json",{"intact":True})
    report["collision_refusal"] = rejects(lambda:evidence.write("fixture-immutable.json",{"intact":False}))
    report["occupied_output_refusal"] = rejects(lambda:Evidence(evidence.path,1))
    evidence.write("fixtures.json",report)


def interrupt(evidence):
    target = evidence.path/"interrupt.json.tmp"
    with target.open("xb") as stream:
        stream.write(b"d242 controlled interrupted publication\n")
        stream.flush()
        os.fsync(stream.fileno())
        sleep(30)
