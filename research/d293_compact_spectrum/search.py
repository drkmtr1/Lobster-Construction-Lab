"""Metered best-first and independent inverse traversals of the registered graph."""

from heapq import heappop, heappush
from time import perf_counter, process_time

from lcl.verify import verify_certificate
from research.d293_compact_spectrum.model import Tree, need


class Limit(Exception):
    pass


class Case:
    def __init__(self, meter, ceiling):
        self.meter = meter
        self.ceiling = ceiling
        self.events = 0
        self.pending = 0
        self.max_live = 0

    def charge(self, amount=1):
        # Refuse before initiating the charged operation. Leave durable evidence capacity.
        if (self.events + amount > self.ceiling
                or self.meter.events + self.pending + amount > self.meter.limits["events"] - 1_000_000):
            raise Limit("event ceiling")
        self.events += amount
        self.pending += amount
        if self.pending >= 1024:
            self.flush()
            if (process_time() - self.meter.start_cpu >= self.meter.limits["cpu_seconds"] - 30
                    or perf_counter() - self.meter.start_wall >= self.meter.limits["wall_seconds"] - 45):
                raise Limit("time reserve reached")

    def live(self, count):
        self.charge()
        if count > 100_000:
            raise Limit("live state ceiling")
        self.max_live = max(self.max_live, count)

    def flush(self):
        if self.pending:
            self.meter.charge(self.pending)
            self.pending = 0


def collect_history(records, key, case):
    output = []
    while key is not None:
        case.charge()
        state, key, move = records[key]
        output.append(dict(state=state, move=move))
    return output[::-1]


def forward(tree, case):
    seen = {}
    frontier = []
    enqueued = 0
    expanded = 0
    sources = 0

    def offer(state, parent, move):
        nonlocal enqueued
        case.charge(tree.n + 4)
        key = tree.key(state)
        if key in seen:
            return None
        case.live(2*(len(seen) + 1) + len(frontier) + len(plans) + 32)
        seen[key] = (state, parent, move)
        span = max(state)
        if span == tree.m:
            return collect_history(seen, key, case)
        heappush(frontier, (span, enqueued, key))
        enqueued += 1
        return None

    try:
        plans = tree.cuts(case.charge)
        for state in tree.sources(case.charge):
            sources += 1
            history = offer(state, None, None)
            if history is not None:
                return dict(status="POSITIVE", expanded=expanded, states=len(seen), sources=sources, history=history)
        while frontier:
            case.charge()
            _, _, key = heappop(frontier)
            state = seen[key][0]
            expanded += 1
            for candidate, move in tree.transitions(state, plans, case.charge):
                history = offer(candidate, key, move)
                if history is not None:
                    return dict(status="POSITIVE", expanded=expanded, states=len(seen), sources=sources, history=history)
    except Limit as error:
        return dict(status="INCOMPLETE", reason=str(error), expanded=expanded, states=len(seen), sources=sources)
    return dict(status="PRIMARY_EXHAUSTED", expanded=expanded, states=len(seen), sources=sources)


def descending_ordinary(tree, charge):
    assignment = [-1] * tree.n

    def visit(label, unfilled, differences):
        charge()
        if label < 0:
            yield tuple(assignment)
            return
        for v in unfilled:
            charge(1 + len(tree.adj[v]))
            new = [assignment[u] - label for u, _ in tree.adj[v] if assignment[u] >= 0]
            if len(set(new)) < len(new) or differences.intersection(new):
                continue
            assignment[v] = label
            yield from visit(label - 1, tuple(u for u in unfilled if u != v), differences.union(new))
            assignment[v] = -1

    yield from visit(tree.m, tuple(range(tree.n)), set())


def is_compact_orbit(tree, state, charge):
    charge(3*tree.n)
    for phase in (state, tuple(max(state) - x for x in state)):
        labels = {u: phase[u] for u in tree.core}
        if not tree.core_ok(labels):
            continue
        begin = tree.s + 1
        for u, leaves in sorted(zip(tree.core, tree.leaves), key=lambda item: labels[item[0]]):
            end = begin + len(leaves)
            got = sorted(phase[v] - phase[u] for v in leaves)
            if got != list(range(begin, end)):
                break
            begin = end
        else:
            return True
    return False


def inverse(tree, case):
    visited = set()
    queue = []
    ordinary = None
    expanded = 0

    def add(state):
        case.charge(tree.n + 3)
        key = tree.key(state)
        if key not in visited:
            case.live(len(visited) + len(queue) + len(plans) + 48)
            visited.add(key)
            queue.append(state)

    try:
        # Use only the actual cut menu, with no dependency on component placement.
        from itertools import combinations
        plans = [(cuts, None) for size in (1, 2) for cuts in combinations(range(tree.m), size)]
        case.charge(len(plans))
        for state in descending_ordinary(tree, case.charge):
            if ordinary is None:
                ordinary = state
            add(state)
        if ordinary is None:
            return dict(status="STOP_ORDINARY_UNVERIFIED", states=0)
        while queue:
            case.charge()
            state = queue.pop()
            expanded += 1
            if is_compact_orbit(tree, state, case.charge):
                return dict(status="CONTRADICTION", states=len(visited), expanded=expanded, ordinary=ordinary)
            for candidate, _ in tree.transitions(state, plans, case.charge, independent=True):
                add(candidate)
    except Limit as error:
        return dict(status="INCOMPLETE", reason=str(error), states=len(visited), expanded=expanded, ordinary=ordinary)
    return dict(status="EXCLUDED", states=len(visited), expanded=expanded, ordinary=ordinary)


def check_final(row, state, meter):
    labels = dict(zip(row["graph"]["vertices"], state))
    reverse = {row["reverse_map"][v]: label for v, label in labels.items()}
    for graph, assignment, seal in ((row["graph"], labels, row["digest"]),
                                    (row["reversed"], reverse, row["reverse_digest"])):
        meter.named += 1
        need(meter.named <= meter.limits["named_evaluations"], "protected checker ceiling")
        meter.charge(1 + len(state) + len(graph["edges"]))
        checked = verify_certificate(graph, assignment, seal)
        need(checked["valid"], f"protected named certificate: {checked}")


def run_science(roster, folder, meter):
    rows = []
    adverse_used = False
    for row in roster:
        tree = Tree(row["graph"])
        need(tree.n == row["order"] <= 12 and tree.cap == row["cap"], "registered science order and cap")
        case = Case(meter, 12_000_000)
        result = forward(tree, case)
        case.flush()
        result.update(case=row["case"], digest=row["digest"], events=case.events, max_live=case.max_live)
        if result["status"] == "POSITIVE":
            final = result["history"][-1]["state"]
            check_final(row, final, meter)
        elif result["status"] == "PRIMARY_EXHAUSTED":
            need(not adverse_used, "sole authorized adverse traversal")
            adverse_used = True
            adverse = Case(meter, 32_000_000)
            corroboration = inverse(tree, adverse)
            adverse.flush()
            corroboration.update(events=adverse.events, max_live=adverse.max_live)
            result["corroboration"] = corroboration
            result["status"] = corroboration["status"]
            if corroboration.get("ordinary") is not None:
                check_final(row, corroboration["ordinary"], meter)
        meter.write(folder/f"{row['case']}.json", result)
        rows.append(dict(case=row["case"], status=result["status"]))
        if result["status"] != "POSITIVE":
            break
    dispositions = rows + [dict(case=row["case"], status="UNVISITED_AFTER_STOP") for row in roster[len(rows):]]
    meter.write(folder/"RAW_DISPOSITIONS.json", dispositions)
    return dict(visited=len(rows), adverse_starts=int(adverse_used), dispositions=dispositions)
