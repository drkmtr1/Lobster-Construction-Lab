"""Complete prescribed core integration followed by linear exact residual completion."""
from itertools import product

from research.d320_direct_classes import binary, cohort, model


def geometry(tree,classes,anchor,bits,charge):
    charge(4+tree.n+len(tree.core)+8*len(tree.tour))
    coords = [None]*tree.n
    coords[tree.root] = anchor
    for u,v,e in tree.tour:
        coords[v] = (coords[u]+bits[tree.bit[e]]*classes[e])%tree.n
    if len({coords[u] for u in tree.core})!=len(tree.core):
        return None,"core_label_collision"
    charge(5*len(tree.core_edges))
    weights = {abs(coords[u]-coords[v]) for u,v,e in tree.tour}
    if len(weights)!=len(tree.core_edges):
        return None,"core_weight_collision"
    return (coords,weights),None


def residual_rows(tree,classes,coords,weights,charge):
    charge(5+len(tree.core)+10*len(tree.leaves))
    occupied = {coords[u] for u in tree.core}
    rows = []
    for leaf,host,e in tree.leaves:
        h,k = coords[host],classes[e]
        lo,hi = (h+k)%tree.n,(h-k)%tree.n
        options = (lo,) if lo==hi else (lo,hi)
        rows.append([(v,abs(v-h)) for v in options
                     if v not in occupied and abs(v-h) not in weights])
    return rows


def certify(row,tree,classes,labels,budget):
    budget.charge(18*tree.n)
    model.exact_classes(tree.n,classes)
    for (u,v),k in zip(tree.edges,classes,strict=True):
        d = abs(labels[u]-labels[v])
        model.need(cohort.fold(d,tree.n)==k,"literal original edge departed its supplied circular class")
    return cohort.verify_named(row,labels,budget.charge,budget.meter)


def execute(row,operand,predicate,meter,make_budget=model.Budget):
    budget = make_budget(meter,predicate)
    tree = model.Tree(row,budget.charge)
    model.need(operand["id"]==row["id"] and tuple(map(tuple,operand["edges"]))==tree.edges,
               "actual named class edge order")
    stats = dict(core_label_collision=0,core_weight_collision=0,empty_options=0,
                 residual_unsat=0,residual_sat=0,trade_pairs=0,equal_class_pairs=0,
                 duplicate_trade=0,duplicate_base=0)
    complete = []
    active = None
    witness = None
    status = "PROVISIONAL_PRIMARY_NONFINDING"
    stop = None
    try:
        for classes,identity in model.maps(operand,predicate,budget,stats):
            budget.where = dict(identity=identity,stage="map admission")
            budget.charge(8*tree.n,"maps")
            model.exact_classes(tree.n,classes)
            active = dict(identity=identity,classes=classes,completed_placements=0)
            if tree.n<=2:
                labels = dict(zip(tree.names,range(tree.n),strict=True))
                outcome = certify(row,tree,classes,labels,budget)
                witness = dict(active=active,elementary=True,audit=outcome)
                break
            choices = [(1,) if 2*classes[e]==tree.n else (1,-1) for e in tree.core_edges]
            for anchor in range(tree.n):
                for bits in product(*choices):
                    budget.where = dict(identity=identity,anchor=anchor,signs=bits,stage="core placement")
                    budget.charge(2+len(bits),"trials")
                    budget.charge(1,"generated")
                    budget.charge(1,"expanded")
                    place,rejection = geometry(tree,classes,anchor,bits,budget.charge)
                    if rejection is not None:
                        stats[rejection] += 1
                        active["completed_placements"] += 1
                        continue
                    coords,weights = place
                    budget.where["stage"] = "binary candidates"
                    rows = residual_rows(tree,classes,coords,weights,budget.charge)
                    if any(not opts for opts in rows):
                        stats["empty_options"] += 1
                        active["completed_placements"] += 1
                        continue
                    budget.where["stage"] = "binary formula and SCC"
                    selected = binary.residual(tree.n,rows,budget.charge)
                    if selected is None:
                        stats["residual_unsat"] += 1
                        active["completed_placements"] += 1
                        continue
                    budget.where["stage"] = "literal witness audit"
                    budget.charge(8*tree.n)
                    core = {tree.names[u]:coords[u] for u in tree.core}
                    items = []
                    for (u,host,e),options,j in zip(tree.leaves,rows,selected,strict=True):
                        coords[u],d = options[j]
                        items.append(dict(leaf=tree.names[u],host=tree.names[host],
                                          edge_position=e,label=coords[u],difference=d,options=options))
                    labels = dict(zip(tree.names,coords,strict=True))
                    outcome = certify(row,tree,classes,labels,budget)
                    stats["residual_sat"] += 1
                    active["completed_placements"] += 1
                    witness = dict(active=active,anchor=anchor,signs=bits,core=core,
                                   core_differences=sorted(weights),leaves=items,audit=outcome)
                    break
                if witness is not None:
                    break
            if witness is not None:
                break
            complete.append(active)
            active = None
    except model.Capped as err:
        status = "INCOMPLETE"
        stop = dict(reason=str(err),location=budget.where.copy())
    if witness is not None:
        status = "PROVISIONAL_POSITIVE"
    return dict(id=row["id"],predicate=predicate,status=status,completed=complete,
                active=active,stopped=stop,witness=witness,stats=stats,**budget.marks())
