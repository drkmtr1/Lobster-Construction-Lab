"""Known literal endpoint receipt at which an outside-host self-exclusion must fail."""
from research.d311_global_release import cohort, oracle


def outside_rows(budget, gap=5):
    bundle = cohort.fixtures()
    row,stream,item = cohort.get(bundle,"F2")
    labels = {"leaf:x1:1":1,"x1":4,"u":0,"v":5,"x2":3,"leaf:x2:1":2}
    receipt = dict(gap=gap,pair=(0,5),core={k:labels[k] for k in row["core"]},
                   fixed=[2,4,5], R=(1,2), D=[1,3], rows=[(1,3,"x1"),(2,1,"x2")],
                   retained=1,blocked=1,outside_changed=1,additional=0,labels=labels,
                   reverse={row["reverse_map"][v]:5-x for v,x in labels.items()},
                   M0=[(2,1,"x2")],defect=1,displacement={"x1":1,"x2":0,"u":0,"v":0},
                   components=[dict(kind="path",ends=[(0,1),(1,3)],edges=[(1,1,3,"x1")],
                                    displacement={"x1":1})])
    return oracle.audit_witness(row,stream,item,receipt,budget)

def wrong_shift_rejected(budget):
    try:
        outside_rows(budget,3)
    except ValueError as exc:
        return str(exc) == "audit prescribed geometry"
    return False
