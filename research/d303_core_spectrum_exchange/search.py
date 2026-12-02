"""Deterministic shared-budget candidate order and exact named endpoint receipts."""

from lcl.verify import verify_certificate
from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.allocator import allocate
from research.d303_core_spectrum_exchange.model import CaseCap, Core, Count


def endpoint(core, h, weights, allocation, meter, charge):
    goal = core.goal
    names = core.names
    labels = dict(zip(names, h, strict=True))
    slots = [iter(goal["pools"][v]) for v in names]
    row = goal["row"]
    used_labels = set(h)
    used_weights = set(weights)
    receipts = []
    for x, d, v in allocation:
        charge()
        need(type(v) is int and 0 <= v < len(slots) and type(x) is int and type(d) is int
             and 1 <= x <= core.m and 1 <= d <= core.m and x not in used_labels and d not in used_weights
             and d == abs(x - h[v]), "exact residual label, weight and physical host")
        leaf = next(slots[v], None)
        need(leaf is not None,"literal host quota")
        labels[leaf] = x
        used_labels.add(x)
        used_weights.add(d)
        receipts.append(dict(label=x, difference=d, host=names[v], leaf=leaf))
    charge(core.m + core.n)
    need(all(next(it, None) is None for it in slots) and len(used_labels) == core.m + 1
         and len(used_weights) == core.m, "complete original inventories and exact named pools")
    complemented = {row["reverse_map"][v]: core.m - x for v, x in labels.items()}
    for graph, f, seal in ((row["graph"], labels, row["digest"]),
                           (row["reversed"], complemented, row["reverse_digest"])):
        need(meter.named < meter.limits["named_evaluations"], "protected checker allowance")
        charge(1 + len(f) + len(graph["edges"]))
        meter.named += 1
        need(verify_certificate(graph, f, seal)["valid"], "protected checker literal original/reversal")
    return dict(case=row["case"], original_digest=row["digest"], reverse_digest=row["reverse_digest"],
                labels=labels, reversed_complement=complemented, allocation=receipts)


def reconstruct(case, seed_rows, meter, bounds):
    count = Count(meter, bounds)
    core = Core(case, count)
    inventory = {str(k): {src: dict(proposed=0, done=False, outcomes={}) for src in seed_rows}
                 for k in range(3)}
    seed_weights = {src: core.magnitudes(h, count) for src, h in seed_rows.items()}
    result = None
    seen = set()
    sample = {}
    reason = "candidate menu returned"
    try:
        for k in range(3):
            streams = [(src, iter(core.proposals(src, tuple(h), k, count))) for src, h in seed_rows.items()]
            while streams and result is None:
                rest = []
                for src, stream in streams:
                    count()
                    stats = inventory[str(k)][src]
                    item = next(stream, None)
                    if item is None:
                        stats["done"] = True
                        continue
                    rest.append((src, stream))
                    _, h, root, cuts, eps, signed, frame, bad = item
                    stats["proposed"] += 1
                    offsets = (0,)
                    g = h if not k else None
                    if bad:
                        why = "parity"
                    else:
                        count(1, "generated")
                        if k:
                            g, offsets = core.checked_edit(h, frame, cuts, eps, signed, seed_weights[src], count)
                        count(1, "expanded")
                        why, w = core.check(g, root, count)
                        need(why != "parity", "spectral parity screen agrees with direct parity")
                        if why == "retained":
                            if g in seen:
                                why = "duplicate"
                            else:
                                seen.add(g)
                                arc = allocate(core, g, w, root, count)
                                why = "no colored allocation" if arc is None else "supplied"
                                if arc is not None:
                                    result = endpoint(core, g, w, arc, meter, count)
                                    members = (tuple(range(core.n)),) if not k else frame[1]
                                    result.update(source=src, root=core.names[root], seed=list(h), core=list(g),
                                                  old_weights=list(seed_weights[src]), weights=list(w),
                                                  cuts=list(cuts), signed=list(signed),
                                                  components=[dict(names=[core.names[u] for u in group],
                                                                   epsilon=e, offset=b)
                                                              for group, e, b in zip(members, eps, offsets, strict=True)])
                    stats["outcomes"][why] = stats["outcomes"].get(why, 0) + 1
                    sample.setdefault(f"{k}:{src}:{why}",
                                      dict(cuts=list(cuts), signed=list(signed), eps=list(eps),
                                           placement=None if g is None else list(g)))
                    if result is not None:
                        reason = "literal original supplied"
                        break
                streams = rest
            if result is not None:
                break
    except CaseCap as error:
        reason = str(error)
    return dict(case=core.goal["row"]["case"], status="PROVISIONAL_SUPPLIED" if result else "INCOMPLETE",
                reason=reason, strata=inventory, counters=count.record(), retained_distinct=len(seen),
                certificate=result, first_examples=sample)
