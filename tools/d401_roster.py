"""Freeze D401 topology and physical menus before any label is generated."""

from collections import defaultdict
from itertools import combinations, product
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
APP = Path.home() / "Projects" / "Lobster-Evidence-Collector-V5"
SNAP = ROOT / "evidence/validation/D400_EVO2_A7_COMPATIBILITY/STOPPED_SOURCE_SNAPSHOT/tools"
sys.path[:0] = [str(ROOT), str(APP), str(SNAP)]
import engine_graph as v5
from lcl.verify import verify_graph

SEED = 20261207401
FAMILIES = ("natural", "stratified", "branches", "empty", "caterpillar", "direct")
ORDERS = {"A": (8, 12, 16, 24), "B": (12, 24, 48, 96, 126), "C": (24, 48, 96, 128)}
MAX_ORDER = 128


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def checked(graph):
    g = original(graph)
    report = verify_graph(g)
    if not report["valid"] or not 1 <= report["n"] <= MAX_ORDER:
        raise ValueError(f"Invalid actual named lobster: {report}")
    adj = v5.adjacency(graph)
    spine = graph["spine"]
    if not spine or len(set(spine)) != len(spine) or any(a not in adj[b] for a, b in zip(spine, spine[1:])):
        raise ValueError("Invalid witnessing spine")
    bank = set(spine)
    centers = {v for u in bank for v in adj[u] if v not in bank}
    if (bank | centers | {v for u in centers for v in adj[u]}) != set(adj):
        raise ValueError("Witness leaves a vertex more than two steps from the spine")
    return {"named": report["graph_digest"], "shape": v5.shape_id(graph)}


def witnessed(graph):
    try:
        return graph, checked(graph)
    except ValueError:
        renewed = {**graph, "spine": v5.diameter(v5.adjacency(graph))}
        return renewed, checked(renewed)


def original(graph):
    return {"vertices": graph["names"], "edges": graph["edges"]}


def rename(graph, prefix):
    return {**graph, "names": [prefix + v for v in graph["names"]],
            "edges": [[prefix + v for v in e] for e in graph["edges"]],
            "spine": [prefix + v for v in graph["spine"]]}


def deletion_class(graph, omitted):
    adj = v5.adjacency(graph)
    if len(omitted) == 1:
        return "single"
    u, v = omitted
    if u in adj[v]:
        return "arm"
    return "siblings" if adj[u] == adj[v] else "separate"


def attachments(graph, prefix, rng):
    adj = v5.adjacency(graph)
    spine = graph["spine"]
    # Adding at distance two would give a new name at distance three from
    # this registered witness. Use the spine and its actual adjacent hosts.
    sites = list(dict.fromkeys(spine + [v for u in spine for v in sorted(adj[u]) if v not in spine]))
    sources = {"single": [(v,) for v in sites], "siblings": [(v,) for v in sites],
               "separate": list(combinations(sites, 2)), "arm": [(v,) for v in sites]}
    targets, vacancies = [], []
    used = set()
    for kind, menu in sources.items():
        rng.shuffle(menu)
        def score(pair):
            return (sum(v in used for v in pair), -sum(v not in spine and len(adj[v]) > 1 for v in pair))
        for slot in range(2):
            if not menu:
                vacancies.append([kind, slot])
                continue
            if slot == 0:
                selected = min(menu, key=score)
            else:
                selected = min(menu, key=lambda pair: (sum(v in used for v in pair),
                                                        -sum(v in spine for v in pair)))
            menu.remove(selected)
            used.update(selected)
            new = [f"{prefix}new-{kind}-{slot}-{i}" for i in range(1 if kind == "single" else 2)]
            hosts = {"single": selected, "siblings": selected * 2, "separate": selected,
                     "arm": (selected[0], new[0])}[kind]
            target = {"names": graph["names"] + new, "spine": spine,
                      "edges": graph["edges"] + [[u, v] for u, v in zip(hosts, new, strict=True)]}
            # A host adjacent to the old spine can support an arm only
            # if the expanded tree admits a new actual witnessing path.
            try:
                target, ids = witnessed(target)
            except ValueError:
                if kind != "arm":
                    raise
                menu.append(selected)
                menu.sort(key=lambda p: (p[0] not in spine, p))
                replacement = next((p[0] for p in menu if p[0] in spine), None)
                if replacement is None:
                    vacancies.append([kind, slot])
                    continue
                menu.remove((replacement,))
                used.add(replacement)
                hosts = (replacement, new[0])
                target = {**target, "edges": graph["edges"] + [[u, v] for u, v in zip(hosts, new, strict=True)]}
                target, ids = witnessed(target)
            if deletion_class(target, new) != kind or v5.smaller(target, new)["edges"] != graph["edges"]:
                raise ArithmeticError("Frozen physical attachment does not recover its source")
            targets.append({"kind": kind, "slot": slot, "hosts": hosts, "removed": new,
                            "graph": target, "ids": ids})
    return targets, vacancies


def moved(graph, changes):
    def edge(u, v):
        return tuple(sorted((u, v)))
    old = {edge(*e) for e in graph["edges"]}
    spent = {edge(r, x) for r, x, _ in changes}
    added = {edge(r, y) for r, _, y in changes}
    n = len(changes)
    if (len({r for r, _, _ in changes}) != n or len(spent) != n or len(added) != n
            or spent - old or added & old):
        raise ValueError("Structural edits do not commute on distinct original incidences")
    return {"names": graph["names"], "spine": graph["spine"],
            "edges": sorted((old - spent) | added)}


def edits(graph, rng):
    adj = v5.adjacency(graph)
    spine = graph["spine"]
    eligible = set(spine) | {v for u in spine for v in adj[u]}
    pendants = [(r, next(iter(adj[r])), y)
                for r in graph["names"] if len(adj[r]) == 1
                for y in sorted(eligible) if y not in (r, next(iter(adj[r])))]
    branches = [(r, x, y) for x in spine for r in sorted(adj[x])
                if r not in spine and len(adj[r]) > 1
                for y in spine if x != y]
    rng.shuffle(pendants)
    rng.shuffle(branches)
    for second_menu in (branches, pendants):
        for first in pendants:
            for second in second_menu:
                try:
                    variants = [([first], moved(graph, [first])),
                                ([second], moved(graph, [second])),
                                ([first, second], moved(graph, [first, second]))]
                    rows = []
                    for changes, candidate in variants:
                        fitted, ids = witnessed(candidate)
                        rows.append({"changes": changes, "graph": fitted, "ids": ids})
                except ValueError:
                    continue
                if moved(variants[0][1], [second]) != variants[2][1] or moved(variants[1][1], [first]) != variants[2][1]:
                    raise ArithmeticError("Named edit square did not commute")
                return rows, []
    for menu, vacancies in ((pendants, ["second", "combined"]), (branches, ["pendant", "combined"])):
        for edit in menu:
            try:
                graph_edit, ids = witnessed(moved(graph, [edit]))
            except ValueError:
                continue
            return [{"changes": [edit], "graph": graph_edit, "ids": ids}], vacancies
    return [], ["first", "second", "combined"]


def slots():
    for branch, orders in ORDERS.items():
        i = 0
        for n, family in product(orders, FAMILIES):
            for rep in range(2 if branch == "A" and family in FAMILIES[:4] else 1):
                yield branch, i, n, family, rep
                i += 1


def freeze():
    banks = defaultdict(set)
    named = set()
    jobs, draws = [], []
    for branch, slot, n, family, rep in slots():
        prefix = f"D401-{branch}{slot:02d}:"
        slot_seed = SEED + (ord(branch) - ord("A") + 1) * 100_000 + 16 * slot
        for j in range(16):
            seed = slot_seed + j
            draw = {"branch": branch, "slot": slot, "order": n, "family": family,
                    "replicate": rep, "draw": j, "seed": seed}
            draws.append(draw)
            try:
                g = rename(v5.generate(n, seed, family), prefix)
                ids = checked(g)
            except ValueError as e:
                draw.update(result="invalid", reason=str(e))
                continue
            draw.update(ids=ids)
            if ids["named"] in named or ids["shape"] in banks[branch]:
                draw.update(result="duplicate")
                continue
            draw.update(result="selected")
            named.add(ids["named"])
            banks[branch].add(ids["shape"])
            row = {**draw, "id": prefix[:-1], "graph": g}
            rng = random.Random(seed ^ 0xD401)
            if branch == "A":
                row["deletions"] = [list(d) for d in v5.deletions(g)]
            elif branch == "B":
                row["targets"], row["vacancies"] = attachments(g, prefix, rng)
            else:
                row["variants"], row["vacancies"] = edits(g, rng)
            jobs.append(row)
            break
        else:
            draws.append({**draw, "result": "vacant", "reason": "16 permitted topology draws used"})
    return {"base_seed": SEED, "jobs": jobs, "draws": draws,
            "historical_exclusion": "D401 role-prefixed names require literal named matches; no shape-only equivalence."}


if __name__ == "__main__":
    with Path(sys.argv[1]).resolve().open("xb") as out:
        out.write(canonical(freeze()) + b"\n")
