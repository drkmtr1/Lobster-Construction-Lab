"""Label-free registration of actual D283 residuals and their D284 bank logs."""

from collections import Counter

from research.d283_affine_attachments import model as prior


named = prior.named
require = prior.require
EXHAUSTED_LAYOUTS = {
    "one": ("1",),
    "even": ("2", "1,1"),
    "odd": ("1", "3", "1,2"),
}


def _edge_set(edges):
    return {frozenset(edge) for edge in edges}


def _archive_sources(originals, certificates):
    sources = {}
    for family in originals["classes"]:
        ref_key = family["rep"]["key"]
        for template, mapping in family["members"]:
            key = template["key"]
            require(key not in sources, "unique D282 archived member")
            certificate = certificates[key]
            require([[row["digest"] for row in certificate[stage]]
                     for stage in ("base", "expanded")] == template["digests"],
                    "D282 certificate bound to its actual archived member")
            sources[key] = (template | {"leaf_at_edge": prior.leaf_edges(template)},
                            certificate, ref_key, mapping)
    require(len(sources) == 75 and sources.keys() == certificates.keys(),
            "exact D282 archived source set")
    return sources


def _old_member(position, member, sources, charge):
    ref = position["representative"]
    template = member["template"]
    key = template["key"]
    source, certificate, family_key, mapping = sources[key]
    require(source == template and family_key == ref["key"] and mapping == member["map"],
            "D283 member retains its D282 named source and map")
    program = prior.input_program(source, certificate, charge)
    require(program == member["program"], "exact D283 archived program")
    emap = prior.map_program(ref, template, mapping, position["program"], program, charge)
    require(emap == member["emap"] and mapping[position["host"]] == member["host"],
            "archived edge map and actual host agree")
    host = template["names"][member["host"]]
    require(host.startswith("s:"), "reference candidates are actual physical spine hosts")
    normalized = prior.normalize(template, program, charge)
    return {"template": template, "map": mapping, "emap": emap, "host": host,
            "normalized": normalized["widths"], "source_ref": family_key}


def _named_target(old, position, member, chamber, charge):
    template = old["template"]
    targets = [row for row in member["named"] if row["chamber"] == chamber]
    require(len(targets) == 1, "unique original D283 chamber within member")
    target = targets[0]
    section = int(old["host"].split(":")[1])
    operation = position["operation"]
    rebuilt = prior.build_named(template, section, operation, target["end"], chamber, charge)
    require(target == rebuilt, "exact inherited D283 original names and frozen graphs")
    key = f"{template['key']}:{operation}:{target['end']}:{target['host']}:{chamber}"
    graphs = [named.original(target[stage]) for stage in ("base", "plus")]
    for graph, stage in zip(graphs, ("base", "plus"), strict=True):
        reverse = named.original(target[stage][::-1])
        count = len(graph["spine"])
        reflected = {name: named.rename(name, count) for name in graph["vertices"]}
        require(set(reflected.values()) == set(reverse["vertices"])
                and _edge_set([reflected[v] for v in edge] for edge in graph["edges"])
                == _edge_set(reverse["edges"]), "literal original graph reversal")
        charge(len(graph["vertices"]) + len(graph["edges"]))
    return key, target, graphs


def _old_group_slots(ref, old, target):
    template = old["template"]
    mapping = old["map"]
    inverse = {member_slot: ref_slot for ref_slot, member_slot in enumerate(mapping)}
    by_parent = dict(named.groups(template["base"]))
    result = []
    for parent, slots, active in template["groups"]:
        require(active, "selected D283 programs mark all inherited groups")
        parent_name = template["names"][parent]
        inherited = [target["old_map"][leaf] for leaf in by_parent[parent_name]]
        cursor = 0
        records = []
        for slot in slots:
            width = template["widths"][slot]
            retained = old["normalized"][slot]
            records.append({"slot": inverse[slot], "names": inherited[cursor:cursor + width],
                            "r_width": retained})
            require(0 <= retained <= width, "exact nonnegative retracted slot width")
            cursor += width
        require(cursor == len(inherited), "exact retained slot and sibling identities")
        result.append((inverse[parent], target["old_map"][parent_name],
                       sorted(records, key=lambda record: record["slot"])))
    require({parent for parent, _, _ in result} == {p for p, _, _ in ref["groups"]},
            "mapped actual inherited parent set")
    return sorted(result)


def _bank(parent, keep, base_groups, plus_groups):
    base = base_groups[parent]
    plus = plus_groups[parent]
    require(len(set(keep)) == len(keep) and set(keep) <= set(base) <= set(plus),
            "dormant log selects actual same-parent names")
    removed = [name for name in base if name not in keep]
    growth = [name for name in plus if name not in base]
    require(bool(removed) and len(growth) == 2, "positive bank and exact original two-leaf rise")
    return [removed, growth]


def _member_variant(ref, old, operation, key, target, graphs, variant, charge):
    template = old["template"]
    objects = {("old", v, 0): target["old_map"][template["names"][old["map"][v]]]
               for v in range(ref["structural"])}
    host_key = ("old", old["map"].index(template["names"].index(old["host"])), 0)
    require(objects[host_key] == target["host"], "retained actual attachment host")
    if operation == "B":
        objects[("new_spine", 0, 0)] = target["frontier"]
    center_key = ("new_center", 0, 0)
    center = target["center"]
    objects[center_key] = center
    base_groups, plus_groups = [dict(named.groups(graph["profile"])) for graph in graphs]
    banks = {}
    slot_logs = []
    for parent, name, slots in _old_group_slots(ref, old, target):
        all_leaves = [leaf for row in slots for leaf in row["names"]]
        r_leaves = [leaf for row in slots for leaf in row["names"][:row["r_width"]]]
        require(set(all_leaves) == set(base_groups[name]), "same-parent source slot partition")
        keep = (r_leaves if variant == "R" else
                (r_leaves or all_leaves)[:len(all_leaves) % 2])
        for index, leaf in enumerate(keep):
            objects[("old_leaf", parent, index)] = leaf
        banks[("old", parent, 0)] = _bank(name, keep, base_groups, plus_groups)
        slot_logs.append({"parent": name, "slots": slots, "retained": keep})

    chamber = target["chamber"]
    new_leaves = base_groups[center]
    require(len(new_leaves) == prior.BASE[chamber], "archived new center baseline quota")
    leave = new_leaves[:len(new_leaves) % 2]
    for index, leaf in enumerate(leave):
        objects[("new_leaf", 0, index)] = leaf
    if chamber == "one":
        require(plus_groups[center] == leave, "unit new chamber has no dormant bank")
    else:
        banks[center_key] = _bank(center, leave, base_groups, plus_groups)

    core_names = set(objects.values())
    require(len(core_names) == len(objects) and set(graphs[0]["spine"]) <= core_names,
            "distinct actual core names retain every spine vertex")
    core_edges = {edge for edge in _edge_set(graphs[0]["edges"]) if edge <= core_names}
    require(len(core_edges) == len(core_names) - 1, "exact tree after pendant retraction")
    for stage, graph in enumerate(graphs):
        growth_names = [leaf for removed, added in banks.values()
                        for leaf in (removed + added if stage else removed)]
        growth_edges = {frozenset((objects[parent], leaf)) for parent, (removed, added) in banks.items()
                        for leaf in (removed + added if stage else removed)}
        require(len(growth_names) == len(set(growth_names))
                and not core_names.intersection(growth_names)
                and core_names.union(growth_names) == set(graph["vertices"])
                and core_edges.union(growth_edges) == _edge_set(graph["edges"]),
                "frozen bank log reconstructs all actual names and incidences")
        charge(len(graph["vertices"]) + len(graph["edges"]))
    return {"key": key, "base": target["base"], "plus": target["plus"],
            "digests": target["digests"], "objects": objects, "banks": banks,
            "core_edges": core_edges, "actual_spine": graphs[0]["spine"],
            "host": target["host"], "frontier": target["frontier"], "center": center,
            "old_source": {"key": template["key"], "family": old["source_ref"],
                           "map": old["map"], "emap": old["emap"], "slots": slot_logs}}


def _bind_variant(members, charge):
    first = members[0]
    roles = list(first["objects"])
    bank_roles = list(first["banks"])
    names = [first["objects"][role] for role in roles]
    indices = {name: index for index, name in enumerate(names)}
    spine = [indices[name] for name in first["actual_spine"]]
    hosts = [indices[first["objects"][role]] for role in bank_roles]
    edges = sorted(sorted(indices[name] for name in edge) for edge in first["core_edges"])
    qbase = [len(first["banks"][role][0]) for role in bank_roles]
    records = []
    for member in members:
        require(member["objects"].keys() == first["objects"].keys()
                and member["banks"].keys() == first["banks"].keys(),
                "candidate uses exact core and parent identities across original members")
        retained = [member["objects"][role] for role in roles]
        bank_leaves = [member["banks"][role] for role in bank_roles]
        require([len(row[0]) for row in bank_leaves] == qbase
                and _edge_set([retained[v] for v in edge] for edge in edges) == member["core_edges"],
                "verified retained graph and actual bank quota transfer")
        local = {name: index for index, name in enumerate(retained)}
        require(local[member["host"]] == indices[first["host"]]
                and local[member["frontier"]] == indices[first["frontier"]]
                and local[member["center"]] == indices[first["center"]],
                "the actual connector and center roles survive each map")
        records.append({"key": member["key"], "base": member["base"], "plus": member["plus"],
                        "digests": member["digests"], "retained": retained, "bank_leaves": bank_leaves,
                        "spine": [local[name] for name in member["actual_spine"]],
                        "source": member["old_source"]})
        charge(len(retained) + len(edges) + len(bank_leaves))
    return {"names": names, "edges": edges, "spine": spine, "hosts": hosts, "qbase": qbase,
            "members": records, "reference": first["key"], "attachment_host": indices[first["host"]],
            "frontier": indices[first["frontier"]], "center": indices[first["center"]]}


def registry(originals, dispositions, d282_originals, d282_certificates, charge):
    """Freeze both allowed substrates for all and only the exhausted incumbent chambers."""
    sources = _archive_sources(d282_originals, d282_certificates)
    positions = {row["id"]: row for row in originals["positions"]}
    require(len(positions) == len(originals["positions"]) == 53 and positions.keys() == dispositions.keys(),
            "complete incumbent position registry")
    cases = []
    names = set()
    representative_counts = Counter()
    named_counts = Counter()
    for position_id, position in sorted(positions.items()):
        archived = dispositions[position_id]
        require(set(archived["chambers"]) == set(prior.CHAMBERS), "complete D283 chamber outcomes")
        exhausted = [chamber for chamber in prior.CHAMBERS
                     if archived["chambers"][chamber]["status"] == "JOINTLY_EXHAUSTED"]
        if not exhausted:
            continue
        ref = position["representative"]
        source, cert, _, _ = sources[ref["key"]]
        require(source == ref and prior.input_program(source, cert, charge) == position["program"],
                "exact incumbent representative binding")
        members = [(raw, _old_member(position, raw, sources, charge)) for raw in position["members"]]
        operation = position["operation"]
        for chamber in exhausted:
            for layout in EXHAUSTED_LAYOUTS[chamber]:
                require(all(archived["layouts"][layout][engine]["status"][chamber] == "EXHAUSTED"
                            for engine in ("primary", "independent")),
                        "both incumbent engines exhausted every applicable layout")
            targets = sorted([(*_named_target(old, position, raw, chamber, charge), old)
                              for raw, old in members], key=lambda item: item[0])
            keys = [item[0] for item in targets]
            require(keys == archived["chambers"][chamber]["members"]
                    and len(set(keys)) == len(keys) and not names.intersection(keys),
                    "exact exhausted names and no duplicate registered target")
            names.update(keys)
            variants = {variant: _bind_variant([
                _member_variant(ref, old, operation, key, target, graphs, variant, charge)
                for key, target, graphs, old in targets], charge) for variant in ("P", "R")}
            cases.append({"id": f"{position_id};{chamber}", "chamber": chamber,
                          "operation": operation, "variants": variants})
            representative_counts[operation, chamber] += 1
            named_counts[operation, chamber] += len(keys)
    require(representative_counts == {("A", "one"):13, ("A", "even"):12, ("A", "odd"):13,
                                      ("B", "one"):3, ("B", "even"):3}
            and named_counts == {("A", "one"):46, ("A", "even"):42, ("A", "odd"):46,
                                 ("B", "one"):8, ("B", "even"):8}
            and len(cases) == 44 and len(names) == 150, "exact D284 named residual registry")
    return {"cases": cases}
