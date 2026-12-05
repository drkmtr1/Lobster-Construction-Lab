"""Independently audit sealed D366 evidence without replaying the scientific beam."""

import hashlib
import json
from collections import Counter
from math import comb, gcd
from pathlib import Path
from struct import Struct
import sys
import time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_certificate, verify_graph


CASES = {
    "M1": [[1, 1, 0, 0, 0], [2, 0, 0]],
    "M2": [[1, 1, 1, 0, 0, 0, 0, 0, 0], [3, 0, 0, 0, 0, 0, 0]],
    "M3": [[1, 2, 0, 0, 0, 0, 0], [2, 1, 0, 0, 0, 0, 0]],
    "M4": [[1, 1, 0, 0, 0], [2, 0, 0], [1, 1, 0, 0, 0], [2, 0, 0]],
    "U1": [[1, 2], [1]],
    "U2": [[1, 1], [], [2], [0, 1]],
    "U3": [[2, 1, 1], [1, 3], [0], [2]],
    "U4": [[1, 1, 1]],
}
CUTS = {"M1": [6], "M2": [11], "M3": [11], "M4": [20, 6]}
BRIDGE = {"M1": [4], "M2": [14], "M3": [9], "M4": [4, 4]}
RECORD = Struct("<H5B4iB")
MIB = 1 << 20
GIB = 1 << 30
ARM_LIMITS = {"candidates": 500_000, "edges": 20_000_000, "expansions": 64,
              "cpu": 150, "wall": 225, "raw": 32 * MIB}
ORIGINAL_LIMITS = {"candidates": 2_000_000, "edges": 80_000_000, "expansions": 256,
                   "cpu": 600, "wall": 900, "raw": 128 * MIB,
                   "read": 512 * MIB, "write": 512 * MIB}
AGGREGATE_LIMITS = {"candidates": 16_000_000, "edges": 640_000_000, "expansions": 2048,
                    "cpu": 4800, "wall": 7200, "raw": GIB, "read": 4 * GIB, "write": 4 * GIB}
COUNT_KEYS = ("candidates", "edges", "expansions", "raw")


def require(predicate, explanation):
    if not predicate:
        raise ValueError(explanation)


def data(path):
    with path.open("rb") as f:
        return json.load(f)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def literal_graph(case):
    """Reconstruct the issued names and incidence order without the worker builder."""
    profile = CASES[case]
    spine = [f"s:{section}" for section in range(len(profile))]
    vertices, roles = [], {}
    edges = [[spine[i - 1], spine[i]] for i in range(1, len(spine))]
    for section, quotas in enumerate(profile):
        p = spine[section]
        vertices.append(p)
        roles[p] = {"kind": "spine", "section": section}
        for port, quota in enumerate(quotas):
            b = f"b:{section}:{port}"
            vertices.append(b)
            edges.append([p, b])
            roles[b] = {"kind": "branch", "section": section, "branch": port}
            for leaf in range(quota):
                v = f"l:{section}:{port}:{leaf}"
                vertices.append(v)
                edges.append([b, v])
                roles[v] = {"kind": "leaf", "section": section, "branch": port, "leaf": leaf}
    return {"schema_version": 1, "profile": profile, "vertices": vertices,
            "roles": roles, "edges": edges, "spine": spine}


class Original:
    def __init__(self, case, row):
        self.case = case
        self.graph = literal_graph(case)
        self.cuts = CUTS.get(case, [])
        require(row["graph"] == self.graph, f"{case}: frozen literal graph or order drift")
        require(row["entry"] == ("D365" if self.cuts else "BRACKET"), f"{case}: frozen start kind")
        checked = verify_graph(self.graph)
        self.digest = checked["graph_digest"]
        self.names = tuple(sorted(self.graph["vertices"]))
        self.n = len(self.names)
        require(checked["valid"] and row["graph_digest"] == self.digest
                and row["order"] == self.n <= 28, f"{case}: graph digest/order mismatch")
        index = {name: i for i, name in enumerate(self.names)}
        self.edges = tuple(tuple(index[v] for v in edge) for edge in self.graph["edges"])
        self.m = len(self.edges)
        self.K = self.n * self.m // 2
        self.incident = [0] * self.n
        self.adj = [[] for _ in self.names]
        for k, (u, v) in enumerate(self.edges):
            self.incident[u] |= 1 << k
            self.incident[v] |= 1 << k
            self.adj[u].append(v)
            self.adj[v].append(u)
        self.leaves = tuple(v for v, ns in enumerate(self.adj) if len(ns) == 1)
        self.leaf_index = {v: i for i, v in enumerate(self.leaves)}

    def metrics(self, labels):
        require(len(labels) == self.n and all(type(x) is int for x in labels)
                and sorted(labels) == list(range(self.n)), f"{self.case}: invalid retained bijection")
        w = [abs(labels[u] - labels[v]) for u, v in self.edges]
        # Sum hinge differences against the ideal spectrum, without the engine recurrence.
        hist = Counter(w)
        lam = [sum(k - j for j in w if j < k) - (k * (k - 1) // 2)
               for k in range(self.n)]
        return {"weights": w, "histogram": [hist[j] for j in range(self.n)],
                "S": sum(w), "lambda": lam, "P": sum(map(abs, lam)),
                "B": sum(abs(lam[k]) for k in self.cuts),
                "kappa": self.m - len(hist)}

    def compare_fields(self, obj, metrics):
        for key, value in metrics.items():
            require(obj[key] == value, f"{self.case}: inexact retained {key}")

    def flat_labels(self):
        available = list(range(1, self.n))
        labels = {self.graph["spine"][0]: 0}
        banks = []
        for i, spine in enumerate(self.graph["spine"]):
            raw = [name for name in self.names if name != spine
                   and self.graph["roles"][name]["section"] == i]
            choices = available[-len(raw):] if raw else []
            if i % 2:
                choices = available[:len(raw)]
                del available[:len(raw)]
            elif raw:
                del available[-len(raw):]
            labels.update(zip(raw, choices if i % 2 else reversed(choices), strict=True))
            banks.append(choices)
            if i + 1 < len(self.graph["spine"]):
                labels[self.graph["spine"][i + 1]] = available.pop(0 if i % 2 else -1)
        require(not available, f"{self.case}: flattening did not exhaust labels")
        return labels, banks

    def matched_entry(self):
        labels, banks = self.flat_labels()
        logs = []
        spine = self.graph["spine"]
        for i in range(0, len(spine), 2):
            a, b = (labels[v] for v in spine[i:i + 2])
            profile = self.graph["profile"]
            centers = [[(j, q) for j, q in enumerate(profile[s]) if q] for s in (i, i + 1)]
            q = sum(k for _, k in centers[0])
            require(q == sum(k for _, k in centers[1]), f"{self.case}: mismatched paired demand")
            if self.case == "M2":
                offsets, terminal = [[7, 11, 12], [10]], [1, 2, 5]
            else:
                M = q * max(map(len, centers)) + 1
                terminal = list(range(1, q + 1))
                offsets = [[M + q * k - sum(j * t for j, (_, t) in enumerate(block))
                            for k in range(len(block))] for block in centers]
            logs.append({"sections": [i, i + 1], "a": a, "b": b, "cut": b - a,
                         "terminal_indices": terminal, "center_offsets": offsets})
            for side, (base, other) in enumerate(((b, a), (a, b))):
                s = i + side
                used = {base + t for t in terminal}
                slots = []
                for (j, quota), off in zip(centers[side], offsets[side], strict=True):
                    labels[f"b:{s}:{j}"] = base + off
                    require(base + off not in used, f"{self.case}: colliding bank slots")
                    used.add(base + off)
                    slots.extend(f"l:{s}:{j}:{k}" for k in range(quota))
                if self.case == "M2" and side == 0:
                    slots[0], slots[1] = slots[1], slots[0]
                require(used <= set(banks[s]), f"{self.case}: bank geometry")
                directs = [f"b:{s}:{j}" for j, quota in enumerate(profile[s]) if not quota]
                labels.update(zip(sorted(directs), sorted(set(banks[s]) - used), strict=True))
                labels.update(zip(slots, (other + t for t in terminal), strict=True))
        return [labels[u] for u in self.names], logs

    def extrema(self):
        color = {0: 0}
        queue = [0]
        for u in queue:
            for v in self.adj[u]:
                if v not in color:
                    color[v] = 1 - color[u]
                    queue.append(v)
        groups = [[u for u in range(self.n) if color[u] == c] for c in (0, 1)]
        degrees = list(map(len, self.adj))

        def ranks(orders):
            return [orders.index(u) for u in range(self.n)]

        low = ranks(sorted(groups[0], key=lambda u: (degrees[u], u))
                    + sorted(groups[1], key=lambda u: (-degrees[u], u)))
        high = ranks(sorted(groups[0], key=lambda u: (-degrees[u], u))
                     + sorted(groups[1], key=lambda u: (degrees[u], u)))
        g = gcd(*(degrees[u] - degrees[group[0]] for group in groups for u in group))
        return groups, low, high, g

    def moved(self, labels, kind, vertices):
        self.check_move(labels, kind, vertices, "C", canonical=False)
        touched = list(labels)
        if kind == 0:
            a, b = vertices
            touched[a], touched[b] = labels[b], labels[a]
        elif kind == 3:
            a, b, c, d = vertices
            touched[a], touched[b], touched[c], touched[d] = labels[b], labels[a], labels[d], labels[c]
        else:
            a, b, c = vertices
            values = (labels[c], labels[a], labels[b]) if kind == 1 else (labels[b], labels[c], labels[a])
            for u, x in zip(vertices, values, strict=True):
                touched[u] = x
        return touched

    def check_move(self, labels, kind, vertices, lane, canonical=True):
        n = self.n
        require(kind in (0, 1, 2, 3) and len(vertices) == (2, 3, 3, 4)[kind]
                and len(set(vertices)) == len(vertices) and all(0 <= x < n for x in vertices),
                f"{self.case}/{lane}: invalid receipt move")
        if lane == "L":
            require(kind != 3 and all(x in self.leaf_index for x in vertices),
                    f"{self.case}/{lane}: forbidden non-pendant move")
        if kind == 3:
            p, q, r, s = (labels[v] for v in vertices)
            require(q == p + 1 and r >= p + 2 and s == r + 1,
                    f"{self.case}/{lane}: invalid paired rank swap")
        elif canonical:
            require(tuple(sorted(vertices)) == tuple(vertices),
                    f"{self.case}/{lane}: noncanonical move order")

    def delta(self, labels, kind, vertices):
        moved = self.moved(labels, kind, vertices)
        affected = [[i, abs(labels[u] - labels[v]), abs(moved[u] - moved[v])]
                    for i, (u, v) in enumerate(self.edges) if u in vertices or v in vertices]
        delta_lam = [sum(max(0, k - new) - max(0, k - old)
                         for _, old, new in affected) for k in range(self.n)]
        differences = {"affected": affected, "changes": [[v, moved[v]] for v in sorted(vertices)],
                       "delta_s": sum(new - old for _, old, new in affected),
                       "delta_lambda": delta_lam}
        return moved, differences


def score(lane, K, node):
    if lane == "ENTRY":
        return (abs(node["S"] - K),)
    if lane == "C-B":
        return node["B"], node["P"]
    return node["P"], node["B"]


def checked_count(original, lane):
    n = len(original.leaves) if lane == "L" else original.n
    return comb(n, 2) + 2 * comb(n, 3) + (comb(n - 2, 2) if lane != "L" else 0)


def move_rank(original, lane, labels, kind, vertices):
    """Closed-form zero-based receipt position, without generating any move list."""
    if lane == "L":
        n = len(original.leaves)
        v = tuple(original.leaf_index[x] for x in vertices)
    else:
        n, v = original.n, vertices
    if kind == 3:
        lo, hi = labels[v[0]], labels[v[2]]
        return comb(n, 2) + 2 * comb(n, 3) + lo * (n - 3) - lo * (lo - 1) // 2 + hi - lo - 2
    rank, minimum = 0, 0
    for remaining, x in zip(range(len(v), 0, -1), v, strict=True):
        rank += comb(n - minimum, remaining) - comb(n - x, remaining)
        minimum = x + 1
    return rank if kind == 0 else comb(n, 2) + 2 * rank + kind - 1


class Lane:
    def __init__(self, original, row, seed):
        self.graph = original
        self.lane = row["lane"]
        self.row = row
        self.status = row["result"]["status"]
        self.seed = seed
        self.before = {}
        self.expanded = []
        self.menus = {}
        self.retained_moves = {}
        self.contrasts = {}
        self.roots = []
        self.bracket = None
        self.bracket_high = None
        self.bracket_steps = 0
        self.bracket_edges = 0
        self.bracket_first_hit = None
        self.matched = None
        self.labels_seen = set()

    def add_bracket(self, row):
        require(self.lane == "ENTRY" and self.bracket is None, "invalid bracket record")
        groups, low, high, g = self.graph.extrema()
        lo = self.graph.metrics(low)["S"]
        hi = self.graph.metrics(high)["S"]
        require(row["banks"] == [[self.graph.names[v] for v in group] for group in groups]
                and row["low"] == low and row["high"] == high and row["degree_gcd"] == g
                and row["low_S"] == lo <= self.graph.K <= hi == row["high_S"],
                f"{self.graph.case}: bracket identities or totals")
        residues = (lo % g, self.graph.K % g) if g else (lo, self.graph.K)
        require(residues == (row["base_residue"], row["target_residue"]), "bracket residue")
        self.bracket = low
        self.bracket_high = high
        if lo == self.graph.K:
            self.bracket_first_hit = 0

    def step_bracket(self, row):
        require(self.bracket is not None and self.bracket_first_hit is None,
                "bracket step lacks parent or continues beyond first hit")
        require(self.bracket_steps + 1 == row["ordinal"], "bracket ordinal")
        # Check only the recorded stable-sort step.
        target = self.bracket_high
        rank = next((r for r in range(self.graph.n)
                     if self.bracket[target.index(r)] != r), None)
        require(rank is not None, "bracket steps beyond upper endpoint")
        a = target.index(rank)
        b = self.bracket.index(self.bracket[a] - 1)
        kind, *vs = row["move"]
        require(kind == 0 and vs == sorted((a, b)), "noncanonical bracket move")
        result, difference = self.graph.delta(self.bracket, kind, vs)
        old = self.graph.metrics(self.bracket)["S"]
        new = old + difference["delta_s"]
        require(row["affected"] == difference["affected"] and row["old_S"] == old
                and row["new_S"] == new and new >= old
                and row["hit"] == (new == self.graph.K)
                and row["target_crossed"] == (old < self.graph.K < new), "bracket step arithmetic")
        self.bracket = result
        self.bracket_steps += 1
        self.bracket_edges += len(difference["affected"])
        if row["hit"]:
            self.bracket_first_hit = self.bracket_steps

    def add_matched(self, row):
        require(self.lane == "MATCHED_SETUP" and self.matched is None, "invalid matched seed")
        labels, logs = self.graph.matched_entry()
        metrics = self.graph.metrics(labels)
        require(row["labels"] == labels and row["cuts"] == self.graph.cuts
                and row["named_bank_log"] == logs and row["S"] == metrics["S"] == self.graph.K
                and [metrics["lambda"][k] for k in self.graph.cuts] == BRIDGE[self.graph.case],
                f"{self.graph.case}: matched seed, total, physical bank log or signed bridge")
        self.graph.compare_fields(row, {k: metrics[k] for k in ("S", "P", "B", "kappa", "lambda")})
        self.matched = labels

    def verify_child(self, row):
        parent = self.before.get(row["parent"])
        require(parent is not None and row["depth"] == parent["depth"] + 1,
                "retained path does not originate in its named parent")
        kind, *vs = row["move"]
        self.graph.check_move(parent["labels"], kind, vs, self.lane)
        actual, delta = self.graph.delta(parent["labels"], kind, vs)
        require(actual == row["labels"] and row["difference"] == delta,
                f"{self.graph.case}/{self.lane}: literal changed edge union, map or delta")
        require(delta["delta_s"] == row["S"] - parent["S"]
                and delta["delta_lambda"] == [a - b for a, b in zip(row["lambda"], parent["lambda"])],
                "endpoint totals do not match literal move")
        return parent

    def add_retained(self, row):
        ident, depth = row["id"], row["depth"]
        require(ident == len(self.before) and 0 <= depth <= 8, "illegal retained id or depth")
        key = tuple(row["labels"])
        require(key not in self.labels_seen, "duplicate retained literal map")
        self.labels_seen.add(key)
        self.graph.compare_fields(row, self.graph.metrics(row["labels"]))
        if row["parent"] is None:
            require(depth == 0 and row["move"] is None and row["difference"] is None, "invalid root")
            self.roots.append(row["labels"])
        else:
            parent = self.verify_child(row)
            key = row["parent"], tuple(row["move"])
            require(key not in self.retained_moves, "duplicate retained move")
            self.retained_moves[key] = row
            if self.lane != "ENTRY":
                require(row["S"] == parent["S"] == self.graph.K and
                        score(self.lane, self.graph.K, row) <= score(self.lane, self.graph.K, parent),
                        "inadmissible retained repair transition")
        self.before[ident] = row

    def add_contrast(self, row):
        require(self.lane not in ("ENTRY", "MATCHED_SETUP") and row["flag"] not in self.contrasts,
                "unexpected or duplicate contrast")
        self.graph.compare_fields(row, self.graph.metrics(row["labels"]))
        self.verify_child(row)
        self.contrasts[row["flag"]] = row

    def event(self, row):
        kind = row["event"]
        if kind == "retained":
            self.add_retained(row)
        elif kind == "contrast":
            self.add_contrast(row)
        elif kind == "expanded":
            require(row["id"] in self.before and row["id"] not in self.expanded
                    and row["depth"] == self.before[row["id"]]["depth"] < 8, "invalid expanded id/depth")
            self.expanded.append(row["id"])
        elif kind == "expanded_menu":
            ident = row["id"]
            require(ident in self.expanded and ident not in self.menus
                    and row["depth"] == self.before[ident]["depth"], "invalid expanded menu notice")
            self.menus[ident] = row
        elif kind == "degree_bracket":
            self.add_bracket(row)
        elif kind == "bracket_step":
            self.step_bracket(row)
        elif kind == "independent_matched_seed":
            self.add_matched(row)
        else:
            raise ValueError(f"{self.graph.case}/{self.lane}: unknown event {kind}")

    def check_roots_and_terminal(self):
        g, result = self.graph, self.row["result"]
        if self.lane == "MATCHED_SETUP":
            require(self.matched is not None or self.status == "INCOMPLETE", "absent matched seed")
            if self.matched is not None:
                metrics = g.metrics(self.matched)
                require(result["labels"] == self.matched and result["fixed_cuts"] == g.cuts
                        and result["status"] == "BALANCED_INDEPENDENT_ENTRY"
                        and result["B"] == metrics["B"] and result["P"] == metrics["P"],
                        "matched summary differs from retained event")
            return self.matched
        if self.lane == "ENTRY" and self.roots:
            _, low, high, _ = g.extrema()
            flat, _ = g.flat_labels()
            expected = []
            for lab in (low, high, [flat[v] for v in g.names]):
                if lab not in expected:
                    expected.append(lab)
            require(self.bracket == self.bracket_high and self.bracket_first_hit is None
                    and self.roots == expected[:len(self.roots)], "wrong or early entry-beam roots")
        elif self.lane != "ENTRY":
            require(self.seed is not None and (self.roots == [self.seed]
                    or (not self.roots and self.status == "INCOMPLETE")), "repair root drift")
        if self.status == "INCOMPLETE":
            return None
        require(self.status in ({"ENTRY_HIT", "NO_BALANCED_ENTRY_WITHIN_BEAM"} if self.lane == "ENTRY"
                                else {"ZERO", "BOUNDED_NO_ZERO"}), "bad sealed lane status")
        if result.get("via") == "bracket":
            require(self.lane == "ENTRY" and self.status == "ENTRY_HIT" and not self.before
                    and result["labels"] == self.bracket and result["ordinal"] == self.bracket_first_hit
                    and result["bracket_suffix_unvisited"] == (self.bracket != self.bracket_high),
                    "bracket's first exact hit differs from final summary")
            return self.bracket
        if self.lane == "ENTRY":
            require(result["via"] == "entry_beam" and result["bracket_complete"]
                    and len(self.roots) > 0 and self.bracket == self.bracket_high, "entry beam provenance")
        best = self.before.get(result["best_id"])
        require(best is not None and result["labels"] == best["labels"]
                and result["expansions"] == len(self.expanded) and result["retained"] == len(self.before)
                and result["proposals"] == self.row["candidate_records"], "wrong summary path/count")
        fields = g.metrics(best["labels"])
        g.compare_fields(result, fields)
        if self.status == "ZERO":
            labels = dict(zip(g.names, best["labels"], strict=True))
            certificate = verify_certificate(g.graph, labels, g.digest)
            require(certificate["valid"] and result["unchanged_checker"] == certificate
                    and fields["P"] == fields["kappa"] == 0 and fields["S"] == g.K,
                    "unchanged checker or recorded zero failed independent verification")
        elif self.status == "ENTRY_HIT":
            require(fields["S"] == g.K, "nonbalanced entry hit")
            return best["labels"]
        else:
            require(result["terminal_reason"] in {"declared_depth", "empty_next_beam"},
                    "nonfinding missing bounded stop reason")
        return None

    def metadata_disposition(self, parent, metrics, disposition):
        s, p, b, k = (metrics[name] for name in ("S", "P", "B", "kappa"))
        K, m = self.graph.K, self.graph.m
        require(0 <= s <= m*m and 0 <= p <= m**3 and 0 <= b <= p
                and 0 <= k <= m and disposition in range(5), "out-of-range receipt score")
        child_score = score(self.lane, K, metrics)
        past = score(self.lane, K, parent)
        if self.lane != "ENTRY" and s != K:
            expected = 0
        elif self.lane != "ENTRY" and child_score > past:
            expected = 1
        elif s == K and (self.lane == "ENTRY" or p == 0):
            expected = 4
        else:
            expected = None
        require((expected is None and disposition in (2, 3)) or disposition == expected,
                "receipt disposition conflicts with recorded scores")
        return child_score, past

    def check_binary(self, path):
        g = self.graph
        require(path.stat().st_size % RECORD.size == 0, "partial raw candidate record")
        position = {ident: i for i, ident in enumerate(self.expanded)}
        count, edge_count = 0, 0
        parent_counts, observed = Counter(), {}
        used_moves, first_flags = set(), set()
        prev_pos, hit = -1, None
        total_possible = checked_count(g, self.lane)
        wanted = set(self.retained_moves)
        with path.open("rb") as f:
            # A bounded block is only for decoding, never a retained state map bank.
            while block := f.read(RECORD.size * 4096):
                for ident, kind, a, b, c, d, S, P, B, kappa, status in RECORD.iter_unpack(block):
                    require(hit is None and ident in position and position[ident] >= prev_pos,
                            "receipt for unexpanded parent, or receipt follows terminal hit")
                    prev_pos = position[ident]
                    arity = (2, 3, 3, 4)[kind] if kind in range(4) else 0
                    vs = (a, b, c, d)[:arity]
                    require(arity > 0 and all(x == 255 for x in (a, b, c, d)[arity:]),
                            "receipt padding or kind")
                    parent = self.before[ident]
                    g.check_move(parent["labels"], kind, vs, self.lane)
                    require(move_rank(g, self.lane, parent["labels"], kind, vs) == parent_counts[ident],
                            f"{g.case}/{self.lane}: missed or out-of-order candidate receipt")
                    parent_counts[ident] += 1
                    count += 1
                    bits = 0
                    for u in vs:
                        bits |= g.incident[u]
                    edge_count += bits.bit_count()
                    recorded = {"S": S, "P": P, "B": B, "kappa": kappa}
                    child_score, past = self.metadata_disposition(parent, recorded, status)
                    key = ident, (kind, *vs)
                    if key in wanted:
                        child = self.retained_moves[key]
                        require(status in (3, 4) and all(child[k] == val for k, val in recorded.items()),
                                "retained transition differs from its raw receipt")
                        used_moves.add(key)
                    if status == 4:
                        hit = key
                        continue
                    counters = observed.setdefault(ident, Counter())
                    counters["balanced_receipts"] += S == g.K
                    counters["score_admissible_receipts"] += status not in (0, 1)
                    counters["novel_considered_receipts"] += status == 3
                    counters["strict_receipts"] += status == 3 and child_score < past
                    if self.lane not in ("ENTRY", "MATCHED_SETUP") and S == g.K:
                        for flag, should_record in (
                            ("strict_p", P < parent["P"]), ("strict_b", B < parent["B"]),
                            ("b_down_p_up", B < parent["B"] and P > parent["P"]),
                            ("strict_nonleaf", child_score < past and any(u not in g.leaves for u in vs)),
                            ("strict_paired", child_score < past and kind == 3),
                        ):
                            if should_record and flag not in first_flags:
                                row = self.contrasts.get(flag)
                                require((row is not None and (row["parent"], tuple(row["move"])) == key
                                         and all(row[k] == value for k, value in recorded.items())
                                         and row["disposition"] == status)
                                        or (row is None and self.status == "INCOMPLETE"),
                                        "missing or non-first retained contrast at recorded score")
                                first_flags.add(flag)
        require(count == self.row["candidate_records"] and used_moves == wanted,
                "candidate count or absent receipt for retained move")
        require(set(self.contrasts) <= first_flags, "contrast missing from raw receipts")
        for ident, menu in self.menus.items():
            require(parent_counts[ident] == total_possible, "false full-menu receipt")
            require(all(menu[k] == observed.get(ident, Counter())[k] for k in
                        ("balanced_receipts", "score_admissible_receipts",
                         "novel_considered_receipts", "strict_receipts")), "expanded menu accounting")
        require(set(self.expanded[:-1]) <= set(self.menus), "earlier expanded parents lack full-menu receipt")
        if hit is not None and self.status != "INCOMPLETE":
            require(hit in used_moves and self.row["result"]["terminal_reason"] == "exact_candidate"
                    and self.row["result"]["best_id"] == self.retained_moves[hit]["id"], "hit lacks terminal binding")
        elif self.status != "INCOMPLETE":
            require(set(self.expanded) == set(self.menus), "completed arm lacks last full-menu receipt")
        return count, edge_count, dict(parent_counts)

    def run(self, path):
        events_path = path / f"{self.lane}.jsonl"
        raw_path = path / f"{self.lane}.bin"
        with events_path.open("rt", encoding="utf-8") as events:
            for line in events:
                self.event(json.loads(line))
        depth_counts = Counter(self.before[i]["depth"] for i in self.expanded)
        require(max(depth_counts.values(), default=0) <= 8 and len(self.before) <= 67,
                "retained state or beam width cap violated")
        selected = self.check_roots_and_terminal()
        count, edges, parent_counts = self.check_binary(raw_path)
        sizes = raw_path.stat().st_size + events_path.stat().st_size
        tallies = self.row["counts"]
        require(all(0 <= tallies[k] <= v for k, v in ARM_LIMITS.items())
                and tallies["peak_commit"] <= GIB
                and self.row["invalid"] is False, f"{self.graph.case}/{self.lane}: observed arm limit or invalidation")
        roots = len(self.roots) + int(self.matched is not None)
        candidates = count + roots + self.bracket_steps + 2 * int(self.bracket is not None)
        edges += self.graph.m * (roots + 2 * int(self.bracket is not None)
                                 + int(self.status == "ZERO")) + self.bracket_edges
        if self.status == "INCOMPLETE":
            require(candidates <= tallies["candidates"] and edges <= tallies["edges"]
                    and sizes <= tallies["raw"] and len(self.expanded) <= tallies["expansions"],
                    f"{self.graph.case}/{self.lane}: retained prefix exceeds charges")
        else:
            require((candidates, edges, sizes, len(self.expanded)) == tuple(tallies[k] for k in
                        ("candidates", "edges", "raw", "expansions")),
                    f"{self.graph.case}/{self.lane}: exact proposal/edge/byte/expansion reconciliation failed")
        result = self.row["result"]
        return selected, {
            "status": self.status, "retained_maps": len(self.before) + int(self.matched is not None),
            "contrast_maps": len(self.contrasts), "bracket_steps": self.bracket_steps,
            "candidate_rows": count, "expanded": len(self.expanded), "complete_menus": len(self.menus),
            "last_parent_rows": parent_counts.get(self.expanded[-1], 0) if self.expanded else 0,
            "raw_sha256": sha(raw_path), "events_sha256": sha(events_path),
            "best": {k: result[k] for k in ("S", "P", "B", "kappa", "depth", "via", "terminal_reason", "ordinal")
                     if k in result},
        }


def audit_case(original, path, release_sha, freeze_sha):
    start, summary, seal = (data(path / name) for name in ("START.json", "SUMMARY.json", "SEAL.json"))
    case = original.case
    require(start["case"] == summary["case"] == seal["case"] == case and
            summary["graph_digest"] == start["graph"] == original.digest
            and start["release"] == release_sha and start["source_freeze"] == freeze_sha
            and sha(path / "SUMMARY.json") == seal["summary_sha256"], f"{case}: sealed scope or release drift")
    require(summary["status"] in ("PROVISIONAL", "INCOMPLETE")
            and seal["observed_excess"] is False, f"{case}: invalid or overshot attempt")
    require(summary["native_launch"] == start["native"], f"{case}: inconsistent native launch")
    native = [start["native"], summary["native_preseal"], seal["native_post_summary"]]
    for a, b in zip(native, native[1:]):
        require(all(a[k] <= b[k] for k in ("read", "write", "cpu", "wall", "peak_commit")),
                f"{case}: nonmonotone native totals")
    require(all(s["memory_limit"] == GIB and s["active_process_limit"] == 1
                and 0 < s["peak_commit"] <= GIB for s in native), f"{case}: native JOB cap absent")
    totals = {k: sum(row["counts"][k] for row in summary["arms"]) for k in COUNT_KEYS}
    require(totals == summary["account"], f"{case}: original accumulator disagrees with lanes")
    totals.update(read=native[-1]["read"], write=native[-1]["write"], cpu=native[-1]["cpu"],
                  wall=summary["elapsed_after_setup_s"])
    require(all(0 <= totals[k] <= lim for k, lim in ORIGINAL_LIMITS.items()), f"{case}: original limit")
    require(sum(f.stat().st_size for f in path.iterdir()) <= ORIGINAL_LIMITS["raw"],
            f"{case}: raw plus seal metadata exceeds packet original output cap")
    results = {}
    seed = None
    expected = ["MATCHED_SETUP" if original.cuts else "ENTRY", "L", "C", "C-B"]
    for i, row in enumerate(summary["arms"]):
        lane = row["lane"]
        require(lane == expected[i] and (i == 0 or seed is not None), f"{case}: unissued arm order or seed")
        selected, audited = Lane(original, row, seed).run(path)
        if i == 0:
            seed = selected
        results[lane] = audited
    if summary["status"] == "PROVISIONAL":
        require(len(results) == (4 if seed is not None else 1), f"{case}: silent missing lane")
    require(sum(row["counts"]["cpu"] for row in summary["arms"]) <= totals["cpu"] + 1e-8
            and sum(row["counts"]["wall"] for row in summary["arms"]) <= totals["wall"] + 1e-8
            and sum(row["counts"]["native_read"] for row in summary["arms"]) <= totals["read"]
            and sum(row["counts"]["native_write"] for row in summary["arms"]) <= totals["write"],
            f"{case}: arm observations exceed original native scope")
    return {"status": summary["status"], "arms": results, "unvisited": [l for l in expected if l not in results],
            "native_peak_commit": native[-1]["peak_commit"], "totals": totals,
            "summary_sha256": seal["summary_sha256"], "seal_sha256": sha(path / "SEAL.json")}


def controller_receipts(path, release_sha, results):
    used = {k: 0 for k in AGGREGATE_LIMITS}
    with path.open("rt", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    launched = [c for c, result in results.items() if result["status"] != "UNVISITED"]
    require(launched == list(CASES)[:len(launched)] and len(rows) == 2 * len(launched),
            "unbound controller receipt or missing booked/sealed pair")
    process_wall = 0.0
    for i, case in enumerate(launched):
        booked, sealed = rows[2*i:2*i+2]
        result = results[case]
        require(booked["event"] == "booked" and sealed["event"] == "sealed"
                and booked["case"] == sealed["case"] == case
                and booked["envelope"] == "INITIAL" and booked["release"] == release_sha
                and sealed["worker_exit"] == 0 and sealed["observed_excess"] is False
                and sealed["status"] == result["status"] and sealed["actual"] == result["totals"]
                and sealed["process_wall"] >= result["totals"]["wall"],
                f"{case}: controller receipts disagree with drained original")
        for k in used:
            used[k] += result["totals"][k]
        require(all(abs(sealed["used"][k] - v) < 1e-8 for k, v in used.items()),
                f"{case}: controller aggregate differs from independent sum")
        process_wall += sealed["process_wall"]
    return {"sha256": sha(path), "booked_sealed_pairs": len(launched),
            "summed_process_wall_s": process_wall}


def audit(root):
    roster = data(HERE / "FROZEN_ROSTER.json")
    freeze_sha, release_sha = (sha(HERE / f) for f in ("SOURCE_FREEZE.json", "RELEASE.json"))
    release = data(HERE / "RELEASE.json")
    frozen = data(HERE / "SOURCE_FREEZE.json")
    require(frozen["sources"]["lcl/verify.py"] == sha(ROOT / "lcl" / "verify.py")
            and release["source_freeze"] == freeze_sha and release["cases"] == list(CASES), "release source scope")
    require([r["case"] for r in roster["entries"]] == list(CASES), "roster scope")
    require(all((p.name in CASES and p.is_dir())
                or (p.name == "CONTROLLER.jsonl" and p.is_file()) for p in root.iterdir()),
            "unexpected original run path")
    results, total = {}, {k: 0 for k in AGGREGATE_LIMITS}
    for row in roster["entries"]:
        case = row["case"]
        original = Original(case, row)
        path = root / case
        result = audit_case(original, path, release_sha, freeze_sha) if path.is_dir() else {"status": "UNVISITED"}
        results[case] = result
        if "totals" in result:
            for k in total:
                total[k] += result["totals"][k]
    require(all(total[k] <= lim for k, lim in AGGREGATE_LIMITS.items()), "adapter aggregate limit")
    return {
        "status": "PASS_RETAINED_ONLY", "scientific_evidence": "PROVISIONAL",
        "release_sha256": release_sha, "freeze_sha256": freeze_sha,
        "roster_sha256": sha(HERE / "FROZEN_ROSTER.json"), "unchanged_checker_sha256": sha(ROOT / "lcl" / "verify.py"),
        "cases": results, "observed_aggregate": total,
        "controller": controller_receipts(root / "CONTROLLER.jsonl", release_sha, results),
        "not_replayed": ["unretained candidate weight scores", "beam deduplication and top-eight selection",
                         "arbitrary unregistered search", "independent optimality or exhaustion certification"],
    }


def main(argv):
    require(len(argv) == 2, "usage: audit366.py RUNS_ROOT EXCLUSIVE_REPORT.json")
    runs, output = map(Path, argv)
    require(runs.is_dir() and not output.exists(), "run root missing or output path already occupied")
    started, cpu_started = time.perf_counter(), time.process_time()
    try:
        result = audit(runs)
    except (ValueError, AssertionError, OSError, KeyError, TypeError, IndexError) as exc:
        result = {"status": "AUDIT_FAILED", "exception_type": type(exc).__name__, "detail": str(exc)}
    result["support_wall_s"] = time.perf_counter() - started
    result["support_cpu_s"] = time.process_time() - cpu_started
    with output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")
    print(result["status"], output)
    return int(result["status"] == "AUDIT_FAILED")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
