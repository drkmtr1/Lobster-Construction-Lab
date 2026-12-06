"""Exact structural phase lane and independently anchored D355 source lane."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product

from frontier385 import pack
from cleancut389 import adjacency, anchored_order, independent_sweep, lobster, graph_of
from lcl.verify import verify_certificate

CASES = tuple("ABCDEFGH")
LANES = ("P", "G")


def identity(row):
    return sha256(pack(row)).hexdigest()


def palette(graph, f, cut):
    assert sorted(f.values()) == list(range(len(f))) and set(f) == set(graph["vertices"])
    all_weights = sorted(abs(f[u] - f[v]) for u, v in graph["edges"])
    assert all_weights == list(range(1, len(f)))
    lows = [[], []]
    for u, v in graph["edges"]:
        if (f[u] < cut) == (f[v] < cut):
            d = abs(f[u] - f[v])
            lows[1 - d % 2].append(d)
    a, b = map(len, lows)
    assert sorted(lows[0]) == list(range(1, 2 * a, 2))
    assert sorted(lows[1]) == list(range(2, 2 * b + 1, 2))
    return a, b


def offset(value, cut):
    return cut - 1 - value if value < cut else value - cut


def bank(value, cut):
    return int(value >= cut)


def induced(graph, names):
    return graph_of(names, ((u, v) for u, v in graph["edges"] if u in names and v in names))


def split(f, cut, lower, upper):
    assert lower != upper and lower not in f and upper not in f
    return {**{v: x + 2 * (x >= cut) for v, x in f.items()}, lower: cut, upper: cut + 1}


def phase_type(x, side_x, y, side_y):
    """Return geometric endpoints in increasing eta or delta and crossing bits by direction."""
    if (side_x ^ (x % 2)) != (side_y ^ (y % 2)):
        return None
    if side_x != side_y:
        eta, delta = -(x + y + 1) // 2, (y - x - 1) // 2
        return (eta, delta), (eta + 1, delta), (1, 1), (0, 0)
    eta, delta = -(x + y) // 2, (y - x - 2) // 2
    return (eta, delta), (eta, delta + 1), (1, 0), (0, 1)


def euler(start, edges):
    """Use distinct edge indices, including parallel types. Return path or exact failure category."""
    if not edges:
        return [], None
    incident = defaultdict(list)
    for i, (u, v) in enumerate(edges):
        incident[u].append((i, v))
        incident[v].append((i, u))
    reached = {start}
    pending = [start]
    while pending:
        u = pending.pop()
        for _, v in incident[u]:
            if v not in reached:
                reached.add(v)
                pending.append(v)
    if len(reached) != len(incident):
        return None, "disconnected"
    odd = {u for u, rows in incident.items() if len(rows) % 2}
    if odd and (len(odd) != 2 or start not in odd):
        return None, "endpoint-parity"
    stack = [(start, None)]
    used = set()
    out = []
    while stack:
        u = stack[-1][0]
        if incident[u]:
            i, v = incident[u].pop()
            if i not in used:
                used.add(i)
                stack.append((v, (i, u, v)))
        else:
            here, step = stack.pop()
            if step is not None:
                out.append(step)
    assert len(used) == len(edges)
    return list(reversed(out)), None


def certify(rec, removed, source, target, cuts, history=None):
    graph = rec["target"]
    Q = induced(graph, set(graph["vertices"]) - set(removed))
    actual_log = next(x for x in rec["logs"] if x["removed"] == sorted(removed))
    if not verify_certificate(Q, source)["valid"] or not verify_certificate(graph, target)["valid"]:
        raise ValueError("independent original-bound verification denied")
    slots = [c+i for i, c in enumerate(cuts)]
    assert sorted(target[v] for v in removed) == slots
    assert all(target[v] == x + sum(x >= c for c in cuts) for v, x in source.items())
    return {"removed": sorted(removed), "kind": actual_log["kind"], "source_graph": Q,
            "source_identity": identity(Q), "source": source, "target": target, "cuts": cuts,
            "ordered_gap_names": sorted(removed, key=target.__getitem__), "history": history}


class Phases:
    def __init__(self, rec, meter, emit):
        self.rec, self.meter, self.emit = rec, meter, emit
        self.graph = rec["target"]
        self.adj = adjacency(self.graph["vertices"], self.graph["edges"])
        self.parents = {v: u for u, vv in rec["directs"].items() for v in vv}
        self.parents.update({v: row["center"] for row in rec["branches"] for v in row["leaves"]})
        self.counts = Counter()
        self.examples = set()
        self.kernel_scope = None

    def record(self, reason, row):
        self.counts[reason] += 1
        key = (self.kernel_scope, reason)
        if key not in self.examples:
            self.examples.add(key)
            self.emit({"event": "mechanism", "lane": "P", "kind": self.kernel_scope,
                       "reason": reason, **row})

    def selector(self):
        host_order = sorted(self.rec["directs"])
        ranges = [tuple(range(len(self.rec["directs"][u])+1)) for u in host_order]
        full = tuple(r[-1] for r in ranges)
        branches = self.rec["branches"]
        drafts = (1 << len(branches))
        for r in ranges:
            drafts *= len(r)
        self.meter.events("P_menu_precharge", drafts+1, 256 * (drafts+1))
        descriptors = [(0, full)] + [(mask, counts) for mask in range(1 << len(branches))
                                     for counts in product(*ranges) if (mask, counts) != (0, full)]
        for mask, counts in descriptors:
            fixed = (mask, counts) == (0, full)
            if not fixed and self.kernel_scope == "fixed":
                self.emit({"event":"kernel_block","lane":"P","kind":"fixed","status":"EXHAUSTED"})
            self.kernel_scope = "fixed" if fixed else "adaptive"
            self.meter.frontier.pending = {"kernel_scope": self.kernel_scope, "kernel": [mask, counts]}
            self.meter.state("P_kernel", [mask, counts])
            self.meter.ops(1024)
            included = set(self.rec["spine"])
            included.update(row["center"] for i, row in enumerate(branches) if mask & (1 << i))
            for u, n in zip(host_order, counts):
                included.update(self.rec["directs"][u][:n])
            outside = set(self.graph["vertices"]) - included
            if len(outside) < 2 or len(outside) % 2:
                self.counts["kernel-outside-parity-or-size"] += 1
                continue
            assert len(outside) <= 8
            arms = [(r["host"], r["center"], r["leaves"][0]) for r in branches
                    if r["center"] not in included]
            leaves = sorted(outside - {v for _, c, z in arms for v in (c, z)})
            assert len(leaves) % 2 == 0 and all(v in self.parents for v in leaves)
            initial_graph = induced(self.graph, included)
            for rev in (False, True):
                self.meter.state("P_seed", [mask, counts, rev])
                self.meter.ops(4096)
                names = self.rec["spine"][::-1] if rev else self.rec["spine"]
                f, cut, _ = independent_sweep(self.adj, included, names)
                assert palette(initial_graph, f, cut) == (0, 0)
                seed = {"kernel": sorted(included), "mask": mask, "direct_counts": dict(zip(host_order, counts)),
                        "fixed": fixed, "reverse": rev, "labels": f, "cut": cut}
                self.meter.frontier.pending = {"kernel_scope": self.kernel_scope, "seed": [mask, counts, rev]}
                self.first_leaf_context = None
                self.born_signatures = {}
                arm_edges = [((-offset(f[u], cut), 0), (1-offset(f[u], cut), 0)) for u, _, _ in arms]
                _, failure = euler((0, 0), arm_edges)
                if failure:
                    self.record("arm-"+failure, {"seed": seed, "arm_edges": arm_edges})
                    continue
                result = self.arms(f, cut, 0, arms, leaves, seed, [])
                if result is not None:
                    self.emit({"event":"kernel_block","lane":"P","kind":self.kernel_scope,"status":"POSITIVE"})
                    return result
        self.emit({"event":"kernel_block","lane":"P","kind":self.kernel_scope,"status":"EXHAUSTED"})
        return None

    def arms(self, f, cut, b, arms, leaves, seed, history):
        self.meter.frontier.in_progress = history
        self.meter.state("P_arm_prefix", [len(history), b])
        self.meter.ops(1024)
        if not arms:
            self.counts["arm-trails"] += 1
            return self.leaf_stage(f, cut, b, leaves, seed, history)
        for i, (u, center, leaf) in enumerate(arms):
            self.meter.event("P_arm_trial", 512, [u, center, leaf])
            x = offset(f[u], cut)
            if x not in (2*b, 2*b+1):
                continue
            crossing = x == 2*b
            center_bank = bank(f[u], cut) ^ crossing
            lower, upper = (center, leaf) if center_bank == 0 else (leaf, center)
            final = split(f, cut, lower, upper)
            step = {"type": "arm", "host": u, "ordered": [lower, upper], "cut": cut,
                    "a": 0, "b": b, "born_center": center, "born_bank": center_bank}
            now = history + [step]
            if len(arms) == 1 and not leaves:
                return self.witness([lower, upper], f, final, cut, seed, now)
            result = self.arms(final, cut+1, b+int(not crossing), arms[:i]+arms[i+1:], leaves, seed, now)
            if result is not None:
                return result
        return None

    def observe_leaf_arrival(self, context, signature):
        self.meter.event("P_born_state_receipt", 4096)
        seed_id = identity(context["seed"])
        raw = pack(signature)
        sig_id = sha256(raw).hexdigest()
        if raw not in self.born_signatures:
            self.born_signatures[raw] = len(self.born_signatures)
            self.emit({"event":"born_signature","lane":"P","seed_id":seed_id,"signature_id":sig_id,
                       "signature_index":self.born_signatures[raw],
                       "kind":self.kernel_scope,**context})
        self.counts["leaf-arrivals"] += 1
        arrival = self.counts["leaf-arrivals"]
        self.emit({"event":"leaf_arrival","lane":"P","seed_id":seed_id,"signature_id":sig_id,
                   "signature_index":self.born_signatures[raw],"arrival":arrival,
                   "arm_order":[step["born_center"] for step in context["arm_history"]]})
        return arrival

    def leaf_stage(self, f, cut, b, leaves, seed, history):
        assert leaves
        self.meter.state("P_leaf_stage", [len(history), b])
        self.meter.ops(2048)
        hosts = {v: self.parents[v] for v in leaves}
        x = {u: offset(f[u], cut) for u in set(hosts.values())}
        side = {u: bank(f[u], cut) for u in x}
        chi = {v: side[u] ^ (x[u] % 2) for v, u in hosts.items()}
        context = {"seed": seed, "arm_history": history, "leaf_seed_labels": f,
                   "leaf_seed_cut": cut, "b": b, "host_offsets": x, "host_banks": side,
                   "leaf_hosts": hosts}
        signature = (x, side, b)
        arrival = self.observe_leaf_arrival(context, signature)
        if self.first_leaf_context is None:
            self.first_leaf_context = signature, context
        elif signature != self.first_leaf_context[0]:
            self.record("distinct-born-state", {"first":self.first_leaf_context[1], "second":context})
        if sum(chi.values()) % 2:
            self.record("host-type-parity", context)
            self.emit({"event":"leaf_outcome","lane":"P","arrival":arrival,"status":"HOST_TYPE_PARITY"})
            return None
        start = (-b, b)

        def pair(remaining, rows):
            self.meter.frontier.in_progress = rows
            self.meter.state("P_pair_prefix", [len(remaining), len(rows)])
            self.meter.ops(384)
            if not remaining:
                self.meter.event("P_euler_support", 4096)
                edges = [(row[2][0], row[2][1]) for row in rows]
                trail, failure = euler(start, edges)
                if failure:
                    self.record("leaf-"+failure, {**context, "edges": edges,
                                "ordered_roles": [[u, v] for u, v, _ in rows]})
                    return None
                return self.lift_trail(f, cut, b, rows, trail, seed, history)
            first = remaining[0]
            for i in range(1, len(remaining)):
                self.meter.event("P_leaf_pair_choice", 144, i)
                second = remaining[i]
                if chi[first] != chi[second]:
                    continue
                leftover = remaining[1:i] + remaining[i+1:]
                for rev in (False, True):
                    self.meter.event("P_receipt_roles", 288, rev)
                    odd, even = (second, first) if rev else (first, second)
                    u, v = hosts[odd], hosts[even]
                    phase = phase_type(x[u], side[u], x[v], side[v])
                    assert phase is not None
                    found = pair(leftover, rows+[(odd, even, phase)])
                    if found is not None:
                        return found
            return None

        witness = pair(leaves, [])
        self.emit({"event":"leaf_outcome","lane":"P","arrival":arrival,
                   "status":"POSITIVE" if witness else "EXHAUSTED"})
        return witness

    def lift_trail(self, f, cut, b, rows, trail, seed, history):
        a = 0
        for i, (row, phase, next_phase) in enumerate(trail):
            self.meter.event("P_literal_renewal", 4096, row)
            odd, even, (first, second, forward, reverse) = rows[row]
            crossing = forward if phase == first else reverse
            u, v = self.parents[odd], self.parents[even]
            odd_bank = bank(f[u], cut) ^ crossing[0]
            assert bank(f[v], cut) ^ crossing[1] == 1-odd_bank
            assert (offset(f[u], cut)+1+crossing[0], offset(f[v], cut)+1+crossing[1]) == (2*a+1, 2*b+2)
            lower, upper = (odd, even) if odd_bank == 0 else (even, odd)
            final = split(f, cut, lower, upper)
            history = history + [{"type": "leaves", "ordered": [lower, upper], "roles": [odd, even],
                                  "cut": cut, "phase": phase, "next_phase": next_phase, "a": a, "b": b}]
            if i == len(trail)-1:
                return self.witness([lower, upper], f, final, cut, seed, history)
            f, cut, a, b = final, cut+1, a+1-crossing[0], b+1-crossing[1]
        raise ValueError("nonempty actual leaf stage requires a nonempty trail")

    def witness(self, removed, f, out, cut, seed, history):
        self.meter.event("P_verify_named_source_target", 32000, removed)
        proof = certify(self.rec, removed, f, out, [cut, cut], {"seed": seed, "steps": history})
        self.emit({"event": "witness", "lane": "P", "certificate": proof})
        return proof


def run_p(rec, meter, emit):
    meter.event("P_case_setup", 8192)
    lane = Phases(rec, meter, emit)
    witness = lane.selector()
    return {"statistics": dict(lane.counts), "witness": (identity(witness) if witness else None)}


def ordered_cuts(b, count):
    if count == 1:
        return ((i,) for i in range(b+2))
    return ((i, j) for i in range(b+2) for j in range(i, b+2))


def displacement(b, weighted_edges, cuts):
    bits = 0
    for d, lo, hi in weighted_edges:
        new = d + sum(lo < c <= hi for c in cuts)
        bit = 1 << new
        if bits & bit:
            return None
        bits |= bit
    return ((1 << (b+len(cuts)+1))-2) ^ bits


def gap_test(f, removed, touching, weighted_edges, meter):
    b = len(f)-1
    cut_count = len(removed)
    count = b+2 if cut_count == 1 else (b+2)*(b+3)//2
    cuts_iter = ordered_cuts(b, cut_count)
    for i in range(count):
        meter.event("G_cut_proposal", 256+96*b, i)
        cuts = next(cuts_iter)
        missing = displacement(b, weighted_edges, cuts)
        if missing is None:
            continue
        holes = [c+i for i, c in enumerate(cuts)]
        for rev in range(cut_count):
            meter.event("G_gap_assignment", 640, rev)
            restored = dict(zip(reversed(removed) if rev else removed, holes))
            def rank(v):
                if v in restored:
                    return restored[v]
                x = f[v]
                return x + sum(x >= c for c in cuts)
            actual = 0
            for u, v in touching:
                actual |= 1 << abs(rank(u)-rank(v))
            if actual == missing:
                return cuts, {v: rank(v) for v in (*f, *removed)}
    return None


def run_g(rec, meter, emit):
    meter.event("G_setup", 8192)
    target = rec["target"]
    logs = rec["logs"]
    assert len(logs) <= 104
    completed = 0
    for i in range(len(logs)):
        meter.state("G_log", i)
        meter.ops(4096)
        deleted = logs[i]
        removed = deleted["removed"]
        Q = induced(target, set(target["vertices"]) - set(removed))
        assert len(Q["vertices"]) >= 2 and lobster(Q)
        ns = Q["vertices"]
        b = len(ns)-1
        idx = {v: i for i, v in enumerate(ns)}
        edges = [tuple(idx[v] for v in e) for e in Q["edges"]]
        adj = adjacency(range(len(ns)), edges)
        touching = [e for e in target["edges"] if any(v in removed for v in e)]
        ranks = [-1] * len(ns)
        by_weight = [None] * b
        emit({"event": "log_visit", "lane": "G", "index": i, **deleted})
        meter.frontier.pending = {"log": i, "removed": removed}

        def dfs(depth, free, used, order):
            if depth == len(order):
                meter.event("G_graceful_source", 1024)
                f = dict(zip(ns, ranks, strict=True))
                ws = [(d, min(ranks[u], ranks[v]), max(ranks[u], ranks[v]))
                      for d, (u, v) in enumerate(by_weight, 1)]
                result = gap_test(f, removed, touching, ws, meter)
                if result is not None:
                    cuts, out = result
                    meter.event("G_verify_named_source_target", 32000, removed)
                    return certify(rec, removed, f, out, list(cuts))
                return None
            v, u = order[depth]
            choices = free
            while choices:
                meter.state("G_rank", depth)
                meter.ops(384)
                bit = choices & -choices
                choices ^= bit
                x = bit.bit_length()-1
                d = abs(x-ranks[u])
                flag = 1 << d
                if used & flag:
                    continue
                ranks[v] = x
                by_weight[d-1] = (u, v)
                meter.frontier.in_progress.append([ns[v],x])
                found = dfs(depth+1, free ^ bit, used | flag, order)
                if found is not None:
                    return found
                meter.frontier.in_progress.pop()
                ranks[v] = -1
            return None

        for u, v in edges:
            meter.frontier.pending = {"log":i,"removed":removed,"anchor":[ns[u],ns[v]]}
            meter.frontier.in_progress = []
            meter.state("G_anchor", (u, v))
            meter.ops(1024+128*len(ns)**2)
            order = anchored_order(adj, u, v)
            ranks[u], ranks[v] = 0, b
            by_weight[b-1] = (u, v)
            found = dfs(0, ((1 << b)-1) ^ 1, 1 << b, order)
            if found is not None:
                emit({"event": "witness", "lane": "G", "certificate": found})
                return {"witness": identity(found), "completed_logs": completed, "positive_log": i,
                        "unvisited_logs": len(logs)-i-1}
            ranks[u], ranks[v] = -1, -1
        completed += 1
        emit({"event": "log_complete", "lane": "G", "index": i})
    return {"witness": None, "completed_logs": completed, "unvisited_logs": 0}
