"""Exact connected assignment traversal and provisional adaptive-menu ledger."""
from research.d320_direct_classes.cohort import need, verify_named
from research.d325_separator_ownership.cohort import adjacency, bounds
from research.d325_separator_ownership.search import Budget, Capped, anchor_plan

from .model import MODES, membership


PREDICATES = ("E", *MODES, "W")
RAILS = {"W1": (10_000_000, 45_000_000_000), "W2": (10_000_000, 45_000_000_000),
         "W3": (109_000_000, 96_000_000_000), "W4": (109_000_000, 96_000_000_000)}
FRAME_CAP = 40_000_000


def witness(row, labels, budget):
    return verify_named(row, labels.copy(), budget.charge, budget.meter)


class Traversal:
    def __init__(self, row, budget):
        self.row = row
        self.adj = adjacency(row["original"])
        self.m = len(self.adj) - 1
        self.budget = budget
        self.values = {}
        self.cursor = {}
        self.roots = {root: {
            "positives": {}, "contrasts": {},
            "scans": {branch["first"]: {mode: {"tested": 0, "failure": 0} for mode in MODES}
                      for branch in branches}
        } for root, branches in row["roots"].items()}
        self.dp = dict(setup=0, state=0, transition=0, membership_calls=0, skipped_root_placements=0)

    def where(self, stage, **data):
        self.cursor = {"stage": stage, **data}

    def mark(self, kind, count, coordinate=()):
        self.cursor.update(dp_operation=kind, dp_position=coordinate)
        self.budget.charge(60 + 18 * count)
        self.dp[kind] += count

    def weave(self, root, labels, chosen, modes):
        realized = {root: 0}
        data = []
        for picks, mode in zip(chosen, modes, strict=True):
            reference, proof, pool = picks[mode]
            need(set(proof["transport"]) == set(reference) == set(pool), "exact branch weave")
            realized.update({v: labels[u] for v, u in proof["transport"].items()})
            data.append({"first": picks["first"], "mode": mode, "ordered_source_names": pool,
                         "labels": [labels[v] for v in pool], **proof})
        order = sorted(set(realized) - {root}, key=realized.__getitem__)
        self.budget.charge(90 * len(realized) ** 2)
        need(all(realized[v] == rank for rank, v in enumerate(order, start=1)),
             "literal bijective named rank weave")
        return {"branches": data, "positive_rank_order": order,
                "literal": witness(self.row, realized, self.budget)}

    def evaluate(self, root, labels, ordinal):
        facts = self.roots[root]
        positives = facts["positives"]
        if all(p in positives for p in PREDICATES):
            self.dp["skipped_root_placements"] += 1
            return
        self.where("candidate", root=root, ordinal=ordinal)
        if "E" not in positives:
            positives["E"] = {"ordinal": ordinal, "original": witness(self.row, labels, self.budget)}

        choices = []
        for branch in self.row["roots"][root]:
            self.budget.charge(90 * len(branch["parents"]) ** 2)
            pool = sorted(branch["parents"], key=labels.__getitem__)
            choices.append({"first": branch["first"]})
            for mode in MODES:
                self.where("membership", root=root, ordinal=ordinal, branch=branch["first"], mode=mode)
                self.budget.charge(50)
                self.dp["membership_calls"] += 1
                reference = branch["orders"][mode]
                found = membership(reference, pool, self.adj, self.mark)
                scans = facts["scans"][branch["first"]][mode]
                scans["tested"] += 1
                if found is None:
                    scans["failure"] += 1
                else:
                    choices[-1][mode] = reference, found, pool

        pure = {mode for mode in MODES if all(mode in picks for picks in choices)}
        adaptive = all(any(mode in picks for mode in MODES) for picks in choices)
        available = pure | ({"W"} if adaptive else set())
        contrast = facts["contrasts"]
        flags = {}
        if adaptive and not pure:
            flags["mixed_only_on_placement"] = "W"
        if "F" in pure and "C" not in pure:
            flags["F_without_C_on_placement"] = "F"
        if "C" in pure and "F" not in pure:
            flags["C_without_F_on_placement"] = "C"
        flags = {key: mode for key, mode in flags.items() if key not in contrast}
        pending = available - positives.keys()
        if not (pending or flags):
            return
        self.where("capture", root=root, ordinal=ordinal, predicates=sorted(pending))
        original = witness(self.row, labels, self.budget)
        branch_modes = {picks["first"]: [mode for mode in MODES if mode in picks] for picks in choices}
        items = {}
        for predicate in sorted(pending | set(flags.values())):
            modes = ([next(mode for mode in MODES if mode in picks) for picks in choices]
                     if predicate == "W" else [predicate] * len(choices))
            self.where("weave", root=root, ordinal=ordinal, predicate=predicate)
            items[predicate] = {"original": original, "ordinal": ordinal, "membership": branch_modes,
                                "weave": self.weave(root, labels, choices, modes)}
        positives.update({p: items[p] for p in pending})
        contrast.update({key: items[mode] for key, mode in flags.items()})

    def complete(self):
        b = self.budget
        b.counts["graceful"] += 1
        ordinal = b.counts["graceful"]
        for root, value in self.values.items():
            if value in (0, self.m) and root in self.roots:
                self.where("root", root=root, ordinal=ordinal)
                b.charge(90 * len(self.values))
                labels = self.values if value == 0 else {v: self.m - x for v, x in self.values.items()}
                self.evaluate(root, labels, ordinal)
        return all(all(p in facts["positives"] for p in PREDICATES) for facts in self.roots.values())

    def extend(self, plan, level, unused, diff):
        if level == len(plan):
            return self.complete()
        vertex, parent = plan[level]
        choices = unused
        while choices:
            bit = choices & -choices
            value = bit.bit_length() - 1
            self.where("assignment", vertex=vertex, next_label=value, depth=level)
            self.budget.attempt(final=level + 1 == len(plan))
            choices -= bit
            weight = 1 << abs(value - self.values[parent])
            if diff & weight:
                continue
            self.values[vertex] = value
            if self.extend(plan, level + 1, unused ^ bit, diff | weight):
                return True
            del self.values[vertex]
        return False

    def execute(self):
        status = "PROVISIONAL_COMPLETED"
        anchor_index = None
        try:
            for anchor_index, edge in enumerate(sorted(tuple(sorted(e)) for e in self.row["original"]["edges"])):
                self.values = {}
                self.where("anchor", edge=edge)
                self.budget.attempt(anchor=True)
                self.budget.charge(36 * len(self.adj) ** 2)
                self.values.update({edge[0]: 0, edge[1]: self.m})
                if self.extend(anchor_plan(self.adj, edge), 0, ((1 << self.m) - 2), 1 << self.m):
                    status = "PROVISIONAL_SATURATED"
                    break
        except Capped as exc:
            status = "INCOMPLETE"
            self.cursor.update(reason=str(exc), anchor_index=anchor_index, assigned=self.values.copy(),
                               counts=self.budget.counts.copy(), dp=self.dp.copy())
        else:
            self.cursor = None
        counts = self.budget.counts
        bound = bounds(len(self.adj))
        need(counts["anchors"] <= bound["anchors"] and counts["frames"] <= bound["full"]
             and counts["generated"] == counts["expanded"] <= bound["states"],
             "exact attempted-assignment model bounds")
        for facts in self.roots.values():
            facts["dispositions"] = {p: "PROVISIONAL_POSITIVE" if p in facts["positives"] else
                                     "INCOMPLETE" if status == "INCOMPLETE" else
                                     "PROVISIONAL_PRIMARY_NONFINDING" for p in PREDICATES}
        return {"id": self.row["id"], "status": status, "counts": counts, "cursor": self.cursor,
                "bound": bound, "last_anchor_index": anchor_index, "roots": self.roots, "dp": self.dp,
                "union": {p: any(p in facts["positives"] for facts in self.roots.values())
                          for p in PREDICATES}}


def science(row, meter):
    states, events = RAILS[row["id"]]
    return Traversal(row, Budget(meter, states, events, 1720, 2280, FRAME_CAP)).execute()
