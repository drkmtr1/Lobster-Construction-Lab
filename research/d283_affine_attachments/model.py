"""Frozen, actual named attachments and exact reconstruction."""
from collections import Counter
from itertools import accumulate
from math import factorial

from research.d281_sibling_inflation import model as named
from research.d282_weighted_blocks import model as old

require = old.require
CHAMBERS = ("one", "even", "odd")
BASE = {"one": 1, "even": 2, "odd": 3}
LAYOUTS = ((1,), (2,), (3,), (1, 1), (1, 2))


def slope_vector(size, slots, steps):
    return [dict(zip(slots, steps, strict=True)).get(i, 0) for i in range(size)]


def input_program(t, certificate, charge):
    order = certificate["order"]
    require(sorted(order) == list(range(len(t["widths"]))), "actual archived old order")
    edge_order = certificate["edge_order"]
    require(sorted(edge_order) == list(range(len(t["edges"]))), "actual archived old edge order")
    directions = certificate["directions"]
    old.width_change(t, directions)
    vectors = [slope_vector(len(order), (a, b), (x, y)) for a, x, b, y in directions]
    require(equations(t, order, edge_order, t["widths"]), "archived base tiling")
    for vector in vectors:
        charge(len(order))
        require(equations(t, order, edge_order, vector, constant=0), "archived independent slope")
    return {"order": order, "edge_order": edge_order, "vectors": vectors}


def equations(template, order, edge_order, widths, constant=1):
    before = [0, *accumulate(widths[v] for v in order)]
    pos = {v: i for i, v in enumerate(order)}
    cursor = constant
    for e in edge_order:
        a, b = sorted(pos[v] for v in template["edges"][e])
        if before[b] - before[a + 1] + constant != cursor:
            return False
        leaf = template["leaf_at_edge"][e]
        cursor += widths[leaf] if leaf is not None else constant
    return True


def leaf_edges(t):
    leaf = {v for _, group, _ in t["groups"] for v in group}
    return [next((v for v in (a, b) if v in leaf), None) for a, b in t["edges"]]


def normalize(t, program, charge):
    """Contract the largest primitive step in each disjoint actual group."""
    widths = t["widths"].copy()
    stats = Counter()
    for vector in program["vectors"]:
        use = [i for i, v in enumerate(vector) if v]
        steps = [vector[i] if len(use) > 1 else 1 for i in use]
        k = min(widths[i] // step for i, step in zip(use, steps, strict=True))
        require(k > 0, "positive primitive retraction")
        stats["paired" if len(use) == 2 else "single"] += 1
        for i, step in zip(use, steps, strict=True):
            widths[i] -= k * step
    require(equations(t, program["order"], program["edge_order"], widths), "empty formal edge equations")
    vertices = [v for v in program["order"] if widths[v]]
    edges = [e for e in program["edge_order"]
             if t["leaf_at_edge"][e] is None or widths[t["leaf_at_edge"][e]]]
    require(equations(t, vertices, edges, widths), "exact zero deletion of both palettes")
    charge(len(widths) + len(t["edges"]) + len(program["vectors"]))
    return {"widths": widths, "kept_vertices": vertices, "kept_edges": edges,
            "paired": stats["paired"], "single": stats["single"],
            "emptied": widths.count(0), "core_order": sum(widths)}


def shift_section(name, delta):
    parts = name.split(":")
    parts[1] = str(int(parts[1]) + delta)
    return ":".join(parts)


def build_named(t, section, operation, end, chamber, charge):
    old_s = len(t["base"])
    prepend = operation == "B" and end == "left"
    shift = int(prepend)
    require(0 <= section < old_s and (operation == "A" or
            (end == "left" and section == 0) or (end == "right" and section == old_s - 1)),
            "exact actual physical host")
    q = BASE[chamber]
    base = [r.copy() for r in t["base"]]
    source_names = named.original(t["base"])["vertices"]
    if operation == "A":
        new_section = section
    elif prepend:
        base.insert(0, [])
        new_section = 0
    else:
        base.append([])
        new_section = old_s
    branch = len(base[new_section])
    center = f"b:{new_section}:{branch}"
    base[new_section].append(q)
    plus_specs = [(shift_section(t["names"][p], shift), 2) for p, _, flag in t["groups"] if flag]
    if chamber != "one":
        plus_specs.append((center, 2))
    plus = old.expanded_profile(base, plus_specs)
    old_map = {v: shift_section(v, shift) for v in source_names}
    raw_edges = {frozenset(e) for e in named.original(base)["edges"]}
    require(all(frozenset(old_map[v] for v in e) in raw_edges
                for e in named.original(t["base"])["edges"]), "all actual old incidences survive")
    host = f"s:{section+shift}"
    root = host if operation == "A" else f"s:{new_section}"
    delta = {frozenset((root, center)), *(frozenset((center, f"l:{new_section}:{branch}:{i}"))
                                           for i in range(q))}
    if operation == "B":
        delta.add(frozenset((host, root)))
    require(raw_edges == delta | {frozenset(old_map[v] for v in e)
                                  for e in named.original(t["base"])["edges"]}, "exact new incidence set")
    digests = [[named.identity(named.original(p)) for p in (profile, profile[::-1])]
               for profile in (base, plus)]
    require(len(named.original(plus)["vertices"]) <= 31, "registered expanded order")
    charge(10 * (len(source_names) + sum(map(len, base))))
    return {"base": base, "plus": plus, "digests": digests, "old_map": old_map,
            "host": host, "frontier": root, "center": center, "shift": shift,
            "end": end, "chamber": chamber}


def add_slots(t, program, operation, host, layout):
    n = len(t["widths"])
    frontier = n if operation == "B" else host
    center = n + (operation == "B")
    terminals = list(range(center + 1, center + 1 + len(layout)))
    edges = t["edges"].copy()
    leaf_at_edge = t["leaf_at_edge"].copy()
    if operation == "B":
        edges.append([host, frontier])
        leaf_at_edge.append(None)
    edges.extend([[frontier, center], *[[center, v] for v in terminals]])
    leaf_at_edge.extend([None, *terminals])
    widths = t["widths"] + [1] * (center + 1 - n) + list(layout)
    return {"old": t, "old_order": program["order"], "old_edge_order": program["edge_order"],
            "vectors": [v + [0] * (len(widths) - n) for v in program["vectors"]],
            "operation": operation, "host": host, "center": center, "frontier": frontier,
            "edges": edges, "leaf_at_edge": leaf_at_edge, "widths": widths, "terminals": terminals}


def extreme_order(x):
    old_order = x["old_order"]
    host = x["host"]
    left = host == old_order[0]
    require(left or host == old_order[-1], "actual host is extreme")
    c, s, q = x["center"], x["frontier"], x["terminals"]
    if x["operation"] == "A":
        return [*q, *old_order, c] if left else [c, *old_order, *q]
    return [c, *old_order, s, *q] if left else [*q, s, *old_order, c]


def lift_layout(layout, direction, q):
    deficit = q - sum(layout)
    require(deficit >= 0 and deficit % 2 == 0 and (not deficit or direction is not None),
            "exact trained chamber baseline")
    if not deficit:
        return list(layout)
    return [w + deficit // 2 * d for w, d in zip(layout, direction, strict=True)]


def labels(x, order, widths, target, profile):
    starts = old.starts_for(order, widths)
    t = x["old"]
    graph = named.original(profile)
    require(target["host"] == target["old_map"][t["names"][x["host"]]]
            and target["center"].startswith("b:")
            and [target["frontier"], target["center"]] in graph["edges"],
            "exact actual new center parent")
    realized = {target["old_map"][t["names"][v]]: starts[v] for v in range(t["structural"])}
    if x["operation"] == "B":
        realized[target["frontier"]] = starts[x["frontier"]]
    realized[target["center"]] = starts[x["center"]]
    groups = dict(named.groups(profile))
    for parent, leaves, _ in t["groups"]:
        actual = shift_section(t["names"][parent], target["shift"])
        old_group = dict(named.groups(t["base"]))[t["names"][parent]]
        keep = [target["old_map"][v] for v in old_group]
        require(set(keep).issubset(groups[actual]), "actual inherited leaves remain at their parent")
        fresh = [v for v in groups[actual] if v not in keep]
        i = j = 0
        for slot in leaves:
            count = t["widths"][slot]
            added = widths[slot] - count
            require(added >= 0, "old included leaves cannot be deleted")
            for offset, leaf in enumerate(keep[i:i+count] + fresh[j:j+added]):
                realized[leaf] = starts[slot] + offset
            i += count
            j += added
        require(i == len(keep) and j == len(fresh), "exact old named group partition")
    i = 0
    new_leaves = groups[target["center"]]
    for slot in x["terminals"]:
        for offset, leaf in enumerate(new_leaves[i:i+widths[slot]]):
            require(leaf not in realized, "fresh leaf has its own identity")
            realized[leaf] = starts[slot] + offset
        i += widths[slot]
    require(i == len(new_leaves), "exact new sibling count")
    return realized


def receipt(t, program, operation, host, target, layout, order, edge_order, direction, meter):
    x = add_slots(t, program, operation, host, lift_layout(layout, direction, BASE[target["chamber"]]))
    widths = x["widths"]
    vectors = x["vectors"].copy()
    if direction is not None:
        require(sum(direction) == 2 and target["chamber"] != "one", "exact new independent direction")
        vectors.append(slope_vector(len(widths), x["terminals"], direction))
    n = len(program["order"])
    j = len(program["edge_order"])
    require([v for v in order if v < n] == program["order"] and sorted(order) == list(range(len(widths))),
            "same relative old vertex order")
    require([e for e in edge_order if e < j] == program["edge_order"]
            and sorted(edge_order) == list(range(len(x["edges"]))), "same relative old edge order")
    require(equations(x, order, edge_order, widths), "joint baseline tiling")
    expanded = widths.copy()
    for v in vectors:
        updated = [a+b for a, b in zip(widths, v, strict=True)]
        require(equations(x, order, edge_order, updated), "exact independent literal slope")
        expanded = [a+b for a, b in zip(expanded, v, strict=True)]
        meter.charge(len(v) + len(edge_order))
    require(equations(x, order, edge_order, expanded), "combined exact slope")
    return {"vertex_order":order,"edge_order":edge_order,"widths":widths,"vectors":vectors,
            "base":named.exact_pair(target["base"], labels(x,order,widths,target,target["base"]),
                                    target["digests"][0],meter),
            "expanded":named.exact_pair(target["plus"], labels(x,order,expanded,target,target["plus"]),
                                        target["digests"][1],meter)}


def map_program(rep, member, mapping, ref, source, charge):
    old.check_map(rep, member, mapping, charge)
    edge_dict = {frozenset(e): i for i, e in enumerate(member["edges"])}
    emap = [edge_dict[frozenset(mapping[v] for v in e)] for e in rep["edges"]]
    require(source["order"] == [mapping[v] for v in ref["order"]]
            and source["edge_order"] == [emap[e] for e in ref["edge_order"]],
            "exact archived orders under actual map")
    vectors = {tuple(v[j] for j in mapping) for v in source["vectors"]}
    require(vectors == {tuple(v) for v in ref["vectors"]}, "exact old growth directions under actual map")
    return emap


def registry(source, dispositions, certificates, charge):
    positions = {}
    contraction = {}
    members = set()
    class_count = 0
    occurrences = Counter()
    for row in source["classes"]:
        rep = row["rep"] | {"leaf_at_edge": leaf_edges(row["rep"])}
        ref = input_program(rep, certificates[rep["key"]], charge)
        item = dispositions[rep["key"]]
        require(item["status"] == "SUPPLIED"
                and item["members"] == [t["key"] for t,_ in row["members"]],
                "exact archived class disposition")
        all_marked = all(mark for _,_,mark in rep["groups"])
        class_count += all_marked
        for raw, mapping in row["members"]:
            t = raw | {"leaf_at_edge": leaf_edges(raw)}
            key = t["key"]
            program = input_program(t, certificates[key], charge)
            emap = map_program(rep, t, mapping, ref, program, charge)
            contraction[key] = normalize(t, program, charge)
            if not all_marked:
                continue
            require(all(mark for _,_,mark in t["groups"]), "complete actual member growth mask")
            members.add(key)
            s = len(t["base"])
            menus = [("A", section, "here") for section in range(s)]
            menus += [("B", s-1, "right")] + ([("B",0,"left")] if s>1 else [])
            for operation, section, end in menus:
                actual_host = t["names"].index(f"s:{section}")
                rep_host = mapping.index(actual_host)
                actual = {"template":t,"program":program,"map":mapping,"emap":emap,"host":actual_host,
                          "named":[build_named(t,section,operation,end,c,charge) for c in CHAMBERS]}
                main_key = f"{rep['key']}:{operation}:{rep_host}"
                block = positions.setdefault(main_key,{
                    "id":main_key,"representative":rep,"program":ref,"operation":operation,
                    "host":rep_host,"extreme":rep_host in (ref["order"][0],ref["order"][-1]),"members":[]})
                block["members"].append(actual)
                occurrences[operation] += 1
    ordered = [positions[key] for key in sorted(positions)]
    extreme = Counter(x["operation"] for x in ordered if x["extreme"])
    nonextreme = Counter(x["operation"] for x in ordered if not x["extreme"])
    require(class_count == 8 and len(members) == 39 and occurrences == {"A":107,"B":75}
            and extreme == {"A":15,"B":12} and nonextreme == {"A":13,"B":13}, "exact physical registration")
    require(len(contraction) == 75 and sum(a["paired"] for a in contraction.values()) == 145
            and sum(a["single"] for a in contraction.values()) == 55
            and sum(a["emptied"] for a in contraction.values()) == 200
            and max(a["core_order"] for a in contraction.values()) == 9, "exact arithmetic retraction crosswalk")
    bounds = []
    for entry in ordered:
        if entry["extreme"]:
            continue
        k = len(entry["program"]["order"])
        for layout in LAYOUTS:
            r = 1 + (entry["operation"] == "B") + len(layout)
            products = [factorial(k+j)//factorial(k) for j in range(r+1)]
            bounds.append((products[-1],sum(products)))
    require(len(bounds) == 130 and sum(a for a,b in bounds) == 893_484
            and sum(b for a,b in bounds) == 959_956 and max(bounds) == (43_680,46_606),
            "exact interleaving bounds")
    return {"positions":ordered,"contraction":contraction,"bounds":bounds,
            "census":{"named_members":39,"named_positions":dict(occurrences),
                      "symbolic_positions":dict(extreme),"nonextreme_positions":dict(nonextreme),
                      "named_chambers":546,"equivalent_chambers":159}}
