"""One-color D432 renewals on verified structural parents."""

import d431_faces
from d427_engine import Cap
from d430_engine import edge, finish, require, same_graph


def growth_row(pair, face, key, kind):
    activation = pair["activation"]
    original = pair["target"]
    names = activation[f"{kind}_names"]
    demand = activation[f"demand_{kind}"]
    require({host: len(items) for host, items in names.items()} == demand,
            "Frozen growth names do not match physical demands")
    incoming = {name: host for host, items in names.items() for name in items}
    require(len(incoming) == sum(demand.values()) and
            not set(incoming).intersection(face["graph"]["vertices"]),
            "Frozen growth names are not fresh")
    directions = [*face["directions"], demand]
    require(same_graph(original["graph"], face["graph"]) and original["host_of"] == face["host_of"] and
            original["baseline"] == face["baseline"] and original["directions"] == face["directions"],
            "G parent disagrees with the frozen caller-retained original")
    graph = dict(vertices=sorted([*original["graph"]["vertices"], *incoming]),
                 edges=sorted([*(edge(*e) for e in original["graph"]["edges"]),
                               *(edge(v, h) for v, h in incoming.items())]))
    require(len(graph["vertices"]) <= 49 and len(directions) <= 6,
            "Growth graph exceeds the issued unit-order or dimension limit")
    target = dict(original, graph=graph, host_of=original["host_of"] | incoming,
                  directions=directions, width_domain=activation["width_domain"])
    target = {k: target[k] for k in ("graph", "core", "host_of", "directions", "baseline", "width_domain")}
    return dict(key=key, face=face, target=target, retained_colors=list(range(len(directions) - 1)),
                additions=[dict(color=len(directions) - 1, names=names, demand=demand)])


def derive_mixed(row, pure, charge):
    """Substitute x1 -> x1+z and refine its physical pendant slots."""
    face, target = row["face"], row["target"]
    source = pure["certificate"]
    core = set(source["core"])
    incoming = {x: h for x, h in target["host_of"].items() if x not in face["host_of"]}
    pure_new = {x: h for x, h in source["host_of"].items() if x not in face["host_of"]}
    require(len(pure_new) == 1 and pure_new.items() <= incoming.items(),
            "The mixed names must preserve the verified pure token")
    new = {h: iter(sorted(x for x, owner in incoming.items() if owner == h and x not in pure_new))
           for h in set(incoming.values())}
    n = len(source["object_order"])
    charge(128 * (n + 1) ** 2, 1)
    positions = {name: i for i, name in enumerate(source["object_order"])}
    widths = dict(source["widths"])
    added = {}
    order = []
    for name in source["object_order"]:
        order.append(name)
        multiplicity = widths[name][1]
        if multiplicity:
            require(name not in core, "A structural name has a growth coordinate")
            host = source["host_of"][name]
            copies = [next(new[host]) for _ in range(multiplicity)]
            added[edge(name, host)] = [edge(copy, host) for copy in
                                      (copies if positions[name] > positions[host] else reversed(copies))]
            order.extend(copies)
            for copy in copies:
                widths[copy] = [0] * (len(widths[name]) - 1) + [1]
    require(all(next(names, None) is None for names in new.values()),
            "Substitution failed to account for every new physical token")
    spectral = []
    for ends in source["edge_order"]:
        ends = edge(*ends)
        if ends not in added:
            spectral.append(ends)
            continue
        leaf, host = (ends if ends[0] not in core else ends[::-1])
        if positions[leaf] < positions[host]:
            spectral.extend(added[ends])
            spectral.append(ends)
        else:
            spectral.append(ends)
            spectral.extend(added[ends])
    certificate = dict(source, graph=target["graph"], host_of=target["host_of"],
                       directions=target["directions"], widths=widths, object_order=order, edge_order=spectral)
    return finish(row, certificate, list(range(len(target["directions"]))),
                  [dict(method="pure-to-mixed-substitution", copied=added_to_wire(added))], charge)


def added_to_wire(added):
    return [{"old_edge": e, "new_edges": added[e]} for e in sorted(added)]


def run_growth(row, meter, fixture=None):
    fixture = fixture or {}
    search = meter.child(fixture.get("ops", 600_000_000), fixture.get("states", 10_000_000))
    check = meter.child(40_000_000, 500_000)
    scope = {}
    witness = None
    reason = None
    status = "EXHAUSTED"
    try:
        if "pure_witness" in row:
            check.charge(1000, 1)
            witness = derive_mixed(row, row["pure_witness"], check.charge)
            status = "DERIVED"
        else:
            item = row["additions"][0]
            compiled = d431_faces.prepare(row["face"], search.charge)
            programs = d431_faces.extensions(compiled, item["demand"], search.charge,
                                            cap_type=Cap, progress=scope, token_names=item["names"])
            with_program = next(programs, None)
            programs.close()
            if with_program is not None:
                trace = {k: v for k, v in with_program.items() if k != "certificate"}
                witness = finish(row, with_program["certificate"], list(range(len(row["retained_colors"]) + 1)),
                                 [trace], check.charge)
                status = "POSITIVE"
            elif scope.get("status") == "INCOMPLETE":
                status, reason = "INCOMPLETE", scope["reason"]
            else:
                require(scope.get("status") == "EXHAUSTED", "Selector ended without exact scope")
    except Cap as exc:
        status, reason = "INCOMPLETE", str(exc)
    for sample in (witness or {}).get("materializations", ()):
        require(len(sample["graph"]["vertices"]) <= 98, "Named verification order exceeds scope")
    meter.pause = None
    meter.charge(200_000, 1)
    return dict(key=row["key"], branch=row["branch"], mode=row["mode"], status=status, reason=reason,
                scope=scope, witness=witness, **meter.report())
