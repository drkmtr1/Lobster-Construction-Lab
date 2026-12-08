"""D425 geometry-local D424 recurrence with one/two-name D355 cells."""
from collections import Counter
from itertools import combinations_with_replacement, permutations
import sys

from d423_engine import charged_verify, difference_rows, make_test_tape
from d424_engine import Cap, Meter as PriorMeter, inventory, prepare, source_receipt
from d425_inputs import base_graph, require
from lcl.verify import verify_certificate


GEOMETRY_OPS = 10_000_000
GEOMETRY_STATES = 2_000_000


class Meter(PriorMeter):
    def __init__(self, stop=None, limit=GEOMETRY_OPS, states=GEOMETRY_STATES):
        super().__init__(stop, limit)
        self.states = states

    def state(self):
        if self.events["memo_states"] >= self.states:
            raise Cap("memo states")
        self.events["memo_states"] += 1


def allocate(group, prepared, orientation, meter, cuts=None, order=None, reverse=False):
    """Select an exact class word for one fixed component and optional D355 cell."""
    classes, fixed_edges, _ = prepared
    sign, fixed, part = orientation
    a, s, pool = (group[k] for k in ("a", "s", "pool"))
    n = len(fixed) + len(pool)
    target_max = n + len(cuts) - 1 if cuts is not None else 0
    meter.tick(16 * (n + 2) ** 2)
    meter.events["queries"] += 1
    occupied = sum(1 << (t - a) for t in part.values())
    targets = 0
    local = None
    if cuts is not None:
        shift = [x + sum(p <= x for p in cuts) for x in range(n)]
        local = {v: shift[x] for v, x in fixed.items()}
        local.update({v: c + i for i, (v, c) in enumerate(zip(order, cuts))})
        targets = inventory(fixed_edges, local, target_max)
        if targets is None:
            return None
    quotas = tuple(len(names) for _, names, _ in classes)
    offsets = []
    shift_bits = 0
    for quota in quotas:
        offsets.append(shift_bits)
        shift_bits += quota.bit_length()
    original_quota = sum(q << off for q, off in zip(quotas, offsets))
    quota_masks = [(1 << q.bit_length()) - 1 for q in quotas]
    direction = reversed(range(len(classes))) if reverse else range(len(classes))
    indices = tuple(direction)
    options = []
    for w in pool:
        layer = []
        for cidx in indices:
            u, _, neighbors = classes[cidx]
            t = fixed[u] + (w if fixed[u] < a else -w)
            if not a <= t < a + s or occupied & (1 << (t - a)):
                continue
            flags = 0
            if local is not None:
                for v in neighbors:
                    d = abs(shift[t] - local[v])
                    if not 1 <= d <= target_max or (flags | targets) & (1 << d):
                        break
                    flags |= 1 << d
                else:
                    layer.append((cidx, t, 1 << (t - a), flags))
                continue
            layer.append((cidx, t, 1 << (t - a), 0))
        options.append(layer)
    dead = set()
    word = []

    def visit(idx, positions, weights, quota):
        meter.tick(8)
        if idx == len(pool):
            return True
        key = quota | (positions << shift_bits) | (weights << (shift_bits + s))
        if key in dead:
            return False
        meter.state()
        for cidx, t, xbit, wbits in options[idx]:
            meter.tick(12)
            off = offsets[cidx]
            if not ((quota >> off) & quota_masks[cidx]) or (positions & xbit) or (weights & wbits):
                continue
            word.append((cidx, t))
            if visit(idx + 1, positions | xbit, weights | wbits, quota - (1 << off)):
                return True
            word.pop()
        # Bound a potential resize plus simultaneously retained Python integers.
        if 6 * sys.getsizeof(dead) + 128 * (len(dead) + 1) > 256 * 2**20:
            raise Cap("memo storage")
        dead.add(key)
        return False

    if not visit(0, occupied, targets, original_quota):
        return None
    meter.tick(10 * n)
    labels = fixed.copy()
    allocated = []
    used = Counter()
    for w, (cidx, t) in zip(pool, word):
        u, names, _ = classes[cidx]
        v = names[used[cidx]]
        used[cidx] += 1
        labels[v] = t
        allocated.append((w, v, u, t))
    return dict(labels=labels, orientation=sign, word=[i for i, _ in word], allocated=allocated)


def cells(row):
    k = len(row["deleted"])
    require(k in (1, 2), "D425 actual deletion arity")
    return ((cuts, order) for cuts in combinations_with_replacement(range(len(row["Q"]["vertices"])+1),k)
            for order in permutations(row["deleted"]))


def embed(labels, cuts, order):
    holes = {v: c+j for j, (v,c) in enumerate(zip(order,cuts))}
    return {v: t+sum(c<=t for c in cuts) for v,t in labels.items()} | holes


def target_receipt(row, source, cuts, order, meter):
    labelmap = source["labels"]
    target = embed(labelmap,cuts,order)
    charged_verify(row["original"],target,meter)
    meter.tick(30 * len(target)**2)
    old = sorted((abs(labelmap[u]-labelmap[v]),abs(target[u]-target[v]),u,v) for u,v in row["Q"]["edges"])
    inversions = [x[0] for x,y in zip(old,old[1:]) if x[1]>y[1]]
    proper = []
    if len(order)==2:
        for gone in row["deleted"]:
            keep = set(target)-{gone}
            q = base_graph(keep,[e for e in row["original"]["edges"] if gone not in e])
            compressed = {v: target[v]-(target[v]>target[gone]) for v in keep}
            check = verify_certificate(q, compressed)
            proper.append(dict(deleted=gone,valid=check["valid"],errors=check["errors"]))
    return dict(source=labelmap,target=target,cuts=cuts,hole_names=order,
                old_owners=old,actual_differences=difference_rows(row["original"],target),inversions=inversions,
                restored_weights=sorted(abs(target[u]-target[v]) for u,v in row["restored"]),proper=proper,
                checker="PASS")


def run_geometry(row, group, meter, freeze, prior=None):
    rec = dict(group=group["digest"], source="UNENTERED", I="UNENTERED", J="UNENTERED", D="UNENTERED",
               I_positive=None,J_positive=None,D_positive=None,bank_sha=None,baseline=None)
    tape, deltas = {}, {}
    stage, cursor = "source", None
    bank = []
    before = meter.count
    try:
        meter.tick(30*len(row["Q"]["vertices"])**2)
        if group.get("independent") is not None:
            require(group["moment"]["necessary"],"An exact quota construction violates the necessary moment")
            rec["independent"] = group["independent"]["mechanism"]
        if prior is not None:
            # This predecessor used the very same literal frame and exact
            # source bank domain. Bind witnesses; never replay its traversal.
            p,b,link = (prior[k] for k in ("result","bank","locator"))
            rec["baseline"] = link
            rec["source"] = p["source"]
            require(not rec.get("independent") or bool(b),
                    "D424 reuse conflicts with independent geometry theorem")
            if row["route"]=="D":
                rec["D"],rec["D_positive"] = p["D"],p["D_positive"]
            else:
                rec["I"],rec["I_positive"] = p["I"],p["I_positive"]
                rec["J"] = "INHERITED_I" if p["I_positive"] else p["J"]
                rec["J_positive"] = p["J_positive"] if not p["I_positive"] else None
            rec["bank_sha"] = freeze(b)
        elif not group["moment"]["necessary"]:
            rec["source"] = "MOMENT_UNSAT"
            if row["route"]=="D":
                rec["D"] = "MOMENT_UNSAT"
            else:
                rec["I"] = rec["J"] = "SOURCE_UNSAT"
        else:
            prepared = prepare(row,group,meter)
            orientation, = prepared[2]
            modes = (False,) if row["route"]=="D" else (False,True)
            for reverse in modes:
                source = allocate(group,prepared,orientation,meter,reverse=reverse)
                if source is None:
                    require(not bank and "independent" not in rec,"Exact search disagrees with independent source")
                    break
                if all(x["labels"]!=source["labels"] for x in bank):
                    bank.append(source_receipt(row,group,prepared,source,meter))
            rec["bank_sha"] = freeze(bank)
            rec["source"] = "SAT" if bank else "UNSAT"
            if row["route"]=="D":
                rec["D"] = "POSITIVE" if bank else "EXHAUSTED"
                rec["D_positive"] = bank[0] if bank else None
            elif not bank:
                rec["I"] = rec["J"] = "SOURCE_UNSAT"
            else:
                stage = "I"
                tape["I"],deltas["I"] = [],[]
                for idx,source in enumerate(bank):
                    for cuts,order in cells(row):
                        before = meter.count
                        cursor = dict(bank_index=idx,cuts=cuts,order=order,entered=False)
                        meter.tick(15*len(row["original"]["vertices"]))
                        cursor["entered"] = True
                        meter.events["I_checks"] += 1
                        target = embed(source["labels"],cuts,order)
                        pass_ = inventory(row["original"]["edges"],target,len(target)-1) is not None
                        if pass_:
                            rec["I_positive"] = target_receipt(row,source,cuts,order,meter) | dict(bank_index=idx)
                        tape["I"].append("+" if pass_ else "-")
                        deltas["I"].append(meter.count-before)
                        if pass_:
                            break
                    if rec["I_positive"]:
                        break
                rec["I"] = "POSITIVE" if rec["I_positive"] else "EXHAUSTED"
                if rec["I_positive"]:
                    rec["J"] = "INHERITED_I"
                else:
                    stage = "J"
                    tape["J"],deltas["J"] = [],[]
                    for cuts,order in cells(row):
                        before = meter.count
                        cursor = dict(cuts=cuts,order=order,entered=False)
                        meter.tick(12)
                        cursor["entered"] = True
                        meter.events["J_cuts"] += 1
                        source = allocate(group,prepared,orientation,meter,cuts,order)
                        if source is not None:
                            released = source_receipt(row,group,prepared,source,meter)
                            require(all(b["labels"]!=source["labels"] for b in bank),"Matched bank exhaustion contradicts J")
                            rec["J_positive"] = target_receipt(row,source,cuts,order,meter) | dict(released=released)
                        tape["J"].append("+" if source is not None else "-")
                        deltas["J"].append(meter.count-before)
                        if source is not None:
                            break
                    rec["J"] = "POSITIVE" if rec["J_positive"] else "EXHAUSTED"
    except Cap as exc:
        rec[stage] = "INCOMPLETE"
        if stage=="source" and bank:
            rec["bank_sha"] = freeze(bank)
        rec["cap"] = dict(stage=stage,reason=str(exc),cursor=cursor,unsealed_ops=meter.count-before)
    rec["tapes"] = {lane:make_test_tape(tape[lane],deltas[lane]) for lane in tape}
    rec["ops"] = meter.count
    rec["counts"] = dict(meter.events)
    return rec
