"""Disposable literal oracles for the D427 fixed and adaptive engines."""

import argparse
from collections import Counter, deque
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d427_engine as engine
import d427_fixed as fixed


def graph(edges, names):
    return dict(vertices=sorted(names), edges=sorted(sorted(e) for e in edges))


def adjacency(g):
    adjacent = {v: set() for v in g["vertices"]}
    for u, v in g["edges"]:
        adjacent[u].add(v)
        adjacent[v].add(u)
    return adjacent


def fixture(name, edges, hosts):
    u, v = hosts
    edges = [tuple(e.split("-")) for e in edges.split()]
    names = {n for e in edges for n in e}
    T = graph(edges, names)
    link = adjacency(T)
    w = "w:disposable"
    pools = {p: sorted(x for x in link[p] if len(link[x]) == 1) for p in hosts}
    removed = set(pools[u] + pools[v])
    link_map = {x: (w if x in hosts else x) for x in names}
    q_edges = [tuple(link_map[x] for x in e) for e in edges if set(e) != set(hosts)]
    q_names = set(link_map.values())
    Q = graph(q_edges, q_names)
    B = graph([e for e in q_edges if set(e).isdisjoint(removed)], q_names - removed)
    small = adjacency(B)
    components = []
    for root in sorted(small[w]):
        seen = {w, root}
        open_names = deque([root])
        while open_names:
            for x in small[open_names.popleft()] - seen:
                seen.add(x)
                open_names.append(x)
        host = next(p for p in hosts if root in link[p])
        components.append(dict(root=root, host=host, vertices=sorted(seen - {w})))
    return dict(key="disposable:" + name, original=T, Q=Q, B=B, hosts=list(hosts), w=w, pools=pools,
                contraction_map=link_map, components=components, historical=[],
                target_digest="disposable-original:" + name, log_digest="disposable-log:" + name)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def graceful(g, f):
    n = len(g["vertices"])
    return (set(f) == set(g["vertices"]) and sorted(f.values()) == list(range(n)) and
            sorted(abs(f[u] - f[v]) for u, v in g["edges"]) == list(range(1, n)))


def literal_maps(g):
    return [f for word in permutations(range(len(g["vertices"])))
            if graceful(g, f := dict(zip(g["vertices"], word)))]


def literal_j(row, g, target):
    u, v = row["hosts"]
    root = row["w"]
    c = target[v] - target[u]
    if c <= 0:
        return None
    for branch in row["components"]:
        names = set(branch["vertices"])
        signed = set()
        for a, z in row["B"]["edges"]:
            if z in names and a in names:
                old, new = g[z] - g[a], target[z] - target[a]
            elif {a, z} == {branch["root"], root}:
                old = g[branch["root"]] - g[root]
                new = target[branch["root"]] - target[branch["host"]]
            else:
                continue
            if abs(new) != abs(old) + (abs(old) >= c):
                return None
            signed.add((old > 0) == (new > 0))
        if len(signed) != 1:
            return None

    vacancies = set(range(len(row["Q"]["vertices"]))) - set(g.values())
    source = g.copy()
    for host, leaves in row["pools"].items():
        for leaf in leaves:
            new = abs(target[leaf] - target[host])
            old = new - (new > c)
            candidates = {x for x in vacancies if abs(x - g[root]) == old}
            if len(candidates) != 1:
                return None
            source[leaf] = candidates.pop()
            vacancies.remove(source[leaf])
    return source if graceful(row["Q"], source) else None


def literal_frames(row, g, targets):
    names = sorted(x for leaves in row["pools"].values() for x in leaves)
    labels = sorted(set(range(len(row["Q"]["vertices"]))) - set(g.values()))
    canonical = g | dict(zip(names, labels, strict=True))
    out = {}
    count = 0
    for target in targets:
        u, v = row["hosts"]
        c, A = target[v] - target[u], target[u]
        if c <= 0:
            continue
        allocation = literal_j(row, g, target)
        count += 1
        if allocation:
            out.setdefault((c, A), [False, False])
            out[c, A][1] = True
            out[c, A][0] |= allocation == canonical
    return out, count


def available(lane, value):
    return value == "POSITIVE" or (lane == "J" and value == "INHERITED_F")


def check_witness(row, g, witness, lane):
    target = witness["target"]
    require(graceful(row["original"], target) and graceful(row["Q"], witness["source"]),
            "Disposable named source or target spectrum failed")
    require(literal_j(row, g, target) == witness["source"], "Literal restored incidence or owner changed")
    allocation = {x["leaf"]: x for x in witness["allocation"]}
    for host, names in row["pools"].items():
        for x in names:
            r = allocation[x]
            require(r["host"] == host and r["source_label"] == witness["source"][x] and
                    r["target_label"] == target[x] and r["target_weight"] == abs(target[x] - target[host]),
                    "Wrong named residual payment")
    if lane == "F":
        names = sorted(allocation)
        require([witness["source"][x] for x in names] == sorted(witness["source"][x] for x in names),
                "F changed an actual canonical old pendant owner")


def check_fixed(rows, account):
    counts = Counter()
    examples = {}
    for row in rows:
        Q, T, B = (row[k] for k in ("Q", "original", "B"))
        sources = literal_maps(Q)
        targets = literal_maps(T)
        counts["direct_permutation_assignments"] += factorial_orders(Q, T)
        expected = {tuple(f[v] for v in B["vertices"]) for f in sources}
        for word in permutations(range(len(Q["vertices"])), len(B["vertices"])):
            g = dict(zip(B["vertices"], word))
            model = fixed.prepare(row, g, account.charge)
            ready = model["status"] == "READY"
            counts["T1_backbone_assignments"] += 1
            require(ready == (tuple(word) in expected), "T1 does not match the literal quotient oracle")
            if not ready:
                counts["T1_" + model["status"]] += 1
                continue
            counts["T1_positive"] += 1
            oracle, comparisons = literal_frames(row, g, targets)
            counts["literal_graceful_target_relations"] += comparisons
            present = set()
            for c in range(1, len(T["vertices"])):
                cut = fixed.cut_context(model, c, account.charge)
                require(len(cut["anchors"]) <= 2 and (c != model["m"] or cut["anchors"] == (0,)),
                        "Maximum anchor envelope or top cut changed")
                for A in cut["anchors"]:
                    pair = (c, A)
                    present.add(pair)
                    result = fixed.solve_frame(cut, A, account.charge)
                    flags = [available(lane, result[lane]) for lane in ("F", "J")]
                    require(flags == oracle.get(pair, [False, False]), "Fixed or released frame disagrees with named target oracle")
                    counts["fixed_frames"] += 1
                    if result["J"] == "INHERITED_F":
                        require(result["F_positive"] and not result["J_positive"], "Inherited J repeated a positive")
                    for lane in ("F", "J"):
                        if witness := result[lane + "_positive"]:
                            check_witness(row, g, witness, lane)
                    if flags[1] and not flags[0]:
                        examples.setdefault("strict_FJ", dict(role=row["key"], g=g, c=c, A=A,
                                                              source=result["J_positive"]["source"],
                                                              target=result["J_positive"]["target"]))
                        counts["strict_FJ"] += 1
                    if flags[1] and 0 < g[row["w"]] < model["b"]:
                        examples.setdefault("nonextreme_root", dict(role=row["key"], g=g, c=c, A=A))
            require(set(oracle) <= present, "Exact fixed anchors omitted a literal solution")
    require({"strict_FJ", "nonextreme_root"} <= examples.keys(), "Discriminating fixed examples were absent")
    return dict(counts=dict(counts), examples=examples)


def factorial_orders(*graphs):
    total = 0
    for g in graphs:
        q = 1
        for i in range(1, len(g["vertices"]) + 1):
            q *= i
        total += q
    return total


def check_r226(account):
    controls = [
        ({2, 4}, {1, 3}, 1, 5, 1, "QUOTA_PROJECTION"),
        ({2, 4}, {1, 3}, 1, 5, 0, "POSITIVE"),
        ({2, 4}, {1, 3}, 1, 5, 2, "POSITIVE"),
        ({1}, {1}, 0, 2, 1, "POSITIVE"),
        ({2}, {2}, 0, 1, 1, "POSITIVE"),
        (set(), set(), 0, 1, 0, "POSITIVE"),
        ({3, 5}, {2, 6}, 1, 6, 1, "NO_SLOT_OR_DIFFERENCE"),
    ]
    states = []
    for labels, weights, lo, hi, quota, expected in controls:
        direct = any(sum(h == lo for h in owner) == quota and
                     sorted(abs(x - h) for x, h in zip(sorted(labels), owner)) == sorted(weights)
                     for owner in product((lo, hi), repeat=len(labels)))
        result = fixed.r226(labels, weights, lo, hi, quota, account.charge)
        require(result["status"] == expected and (result["assign"] is not None) == direct,
                "R226 parity, forced, midpoint or empty boundary disagrees with literal allocation")
        if direct:
            actual = {x: abs(x - (lo, hi)[k]) for x, (k, d) in result["assign"].items()}
            require(set(actual) == labels and set(actual.values()) == weights and
                    sum(k == 0 for k, d in result["assign"].values()) == quota, "R226 emitted wrong quota")
        states.append(result["status"])
    return states


class PauseAfterSource:
    sealed = False

    def exists(self):
        return self.sealed


def check_engine(row, other, split_top_two, account):
    S = engine.source_bank(other, account.child(100_000_000, 2_000_000))
    require(len(S["bank"]) == 2 and all(any(f.items() >= m["g"].items() for f in literal_maps(other["Q"]))
                                      for m in S["bank"]), "S supplied incorrect source-only maps")
    A = engine.adaptive(other, account.child(150_000_000, 3_000_000), [], [])
    require(A["status"] == "POSITIVE" and A["witness"]["g"], "A did not supply a witness on a nontrivial backbone")
    check_witness(other, A["witness"]["g"], A["witness"], "J")

    top = fixed.prepare(row, {row["w"]: 0}, account.charge)
    bad_distance = fixed.prepare(row, {row["w"]: 1}, account.charge)
    require(bad_distance["status"] == "RESIDUAL_DISTANCE" and bad_distance["residual_distances"] == (1, 1),
            "A duplicate residual quotient distance was accepted")
    split_g = {split_top_two["w"]: 0, "a": 2, "x": 5, "y": 4, "z": 3, "b": 1}
    split = fixed.prepare(split_top_two, split_g, account.charge)
    split_cut = fixed.cut_context(split, 2, account.charge)
    require(split_cut["top_two"] == {"F": False, "J": False} and split_cut["anchors"],
            "Joined quotient top owners were incorrectly kept adjacent after an actual split")
    cut = fixed.cut_context(top, 2, account.charge)
    progress = {}
    denied = account.child(1_000_000, 0)
    try:
        fixed.solve_frame(cut, 0, denied.charge, progress=progress)
    except engine.Cap as stop:
        require(str(stop) == "cumulative state visits" and progress["states"] == denied.states == 0 and
                progress["cursor"]["action"] == "orientation_state" and not progress["cursor"]["entered"],
                "State precharge moved the entered cursor")
    else:
        raise AssertionError("Fixed state cap was ignored")

    interrupted = {}

    def midframe(work, states=0):
        cursor = interrupted.get("cursor") or {}
        if cursor.get("lane") == "J":
            raise engine.Cap("disposable pendant interruption")
        account.charge(work, states)

    try:
        fixed.solve_frame(cut, 0, midframe, progress=interrupted)
    except engine.Cap:
        require(interrupted["placements"] == 1 and interrupted["states"] == 1 and
                interrupted["cursor"]["lane"] == "J" and interrupted["cursor"]["entered"] and
                interrupted["F_positive"] is None and interrupted["J_positive"] is None,
                "Mid-frame interruption erased or fabricated a placement")
    else:
        raise AssertionError("Fixed frame failed to expose interruption")

    bounded = engine.adaptive(row, account.child(144 * len(row["original"]["vertices"]) ** 2 + 36, 3000), [], [])
    require(bounded["status"] == "INCOMPLETE" and bounded["counts"]["configurations"] == 1 and
            bounded["states"] == 0 and bounded["cursor"]["depth"] == 0, "A denied entry erased or mislabeled active configuration")
    known_g = {row["w"]: 0}
    known = [{"g": known_g, "digest": engine.identity(known_g)}]
    sealed_frames = []
    completed, positive = engine.fixed_bank(row, known, account, lambda name, frame: sealed_frames.append((name, frame)))
    require(positive and len(sealed_frames) == completed[0]["registered"] == completed[0]["entered"],
            "Completed disposable F/J frames did not seal immediately")
    cut_record = interrupted | dict(F="INCOMPLETE", J="INCOMPLETE", cap="disposable pendant interruption")
    interrupted_records = [entry | dict(result=cut_record) if (entry["c"], entry["A"]) == (2, 0) else entry
                           for entry in completed[0]["records"]]
    withheld = [completed[0] | dict(status="INCOMPLETE", records=interrupted_records)]
    undecided = engine.adaptive(row, account.child(100_000_000, 500_000), known, withheld)
    require(undecided["status"] == "POSITIVE" and (undecided["witness"]["c"], undecided["witness"]["A"]) == (2, 0) and
            any((c, A) == (2, 0) for _, c, A in undecided["entered_undecided_S"]) and
            undecided["witness"] is not None, "A censored a genuinely unvisited S frame")
    decided = engine.adaptive(row, account.child(100_000_000, 500_000), known, completed)
    require(decided["status"] == "EXHAUSTED_EXCLUDING_S" and not decided["entered_undecided_S"],
            "A repeated an already decided S geometry scope")
    pause = PauseAfterSource()
    sealed = []

    def seal(state):
        sealed.append(state)
        pause.sealed = True

    role = engine.Meter(450_000_000, 7_000_000, pause=pause, parent=account)
    stopped = engine.execute(row, role, seal)
    require(len(sealed) == 1 and sealed[0]["bank"] and stopped["S"] == sealed[0] and
            all(x["status"] == "INCOMPLETE" and not x["records"] for x in stopped["FJ"]) and
            stopped["A"]["status"] == "INCOMPLETE", "Role pause did not seal the correct source-only boundary")

    def history_guard(r, lane, geometry=None, frame=None):
        if geometry is not None:
            raise ValueError("disposable exact historical geometry")
        return dict(pre=True)

    with patch.object(engine, "assert_no_historical_overlap", side_effect=history_guard):
        for method in (engine.source_bank, lambda row, meter: engine.adaptive(row, meter, [], [])):
            try:
                method(row, account.child(10_000_000, 100_000))
            except ValueError as error:
                require(str(error) == "disposable exact historical geometry", "Wrong post-generation overlap reason")
            else:
                raise AssertionError("An exact old geometry passed the post-generation gate")

    false = row | dict(pools={row["hosts"][0]: row["pools"][row["hosts"][1]],
                              row["hosts"][1]: row["pools"][row["hosts"][0]]})
    try:
        fixed.prepare(false, {row["w"]: 0}, account.charge)
    except ValueError as error:
        require("ownership" in str(error), "Wrong altered-topology rejection")
    else:
        raise AssertionError("Altered physical pools were accepted")
    return dict(S=len(S["bank"]), A=A["witness"], fixed_denied=progress["cursor"],
                fixed_interrupted=interrupted["cursor"], A_denied=bounded["cursor"],
                native_pause_simulated=True, historical_postselection_rejected=True,
                wrong_original_pool_rejected=True, duplicate_residual_distance_rejected=True,
                separated_top_two_rejected=True, undecided_fixed_A_entries=undecided["entered_undecided_S"],
                decided_A_scope_excluded=True)


def controls():
    start, cpu = time.monotonic(), time.process_time()
    account = engine.Meter(2_000_000_000, 50_000_000)
    rows = [fixture("double-star", "a-u u-v v-b", ("u", "v")),
            fixture("terminal", "a-u u-v v-x x-b", ("u", "v")),
            fixture("internal", "a-x x-u u-v v-y y-b", ("u", "v")),
            fixture("branch", "a-u u-v u-x x-b v-y y-c", ("u", "v"))]
    exact = check_fixed(rows, account)
    quota = check_r226(account)
    split = fixture("split-top-two", "a-x x-u u-v v-y y-z z-b", ("u", "v"))
    execution = check_engine(rows[0], rows[1], split, account)
    _root = Path(__file__).resolve().parents[1]
    binding = {}
    for rel in ("tools/d427_controls.py", "tools/d427_fixed.py", "tools/d427_engine.py", "tools/d427_inputs.py", "lcl/verify.py"):
        binding[rel] = sha256((_root / rel).read_bytes()).hexdigest()
    return dict(status="PASS", scope="Disposable literal graphs only; no scientific roles or predecessor traversal",
                bindings=binding, executable=sys.executable, runtime=sys.version,
                fixed=exact, R226=quota, integration=execution, support=account.report() |
                dict(cpu_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - start))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    argument = parser.parse_args()
    result = controls()
    data = (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    with argument.out.open("xb") as f:
        f.write(data)
    print(f"PASS {argument.out} {sha256(data).hexdigest()}")
