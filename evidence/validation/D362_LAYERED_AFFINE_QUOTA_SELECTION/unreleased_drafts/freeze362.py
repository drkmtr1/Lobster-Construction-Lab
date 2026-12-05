"""Freeze named D362 parameter witnesses without taking a candidate layout."""

import hashlib
import json


def _profile_graph(profile):
    spine = [f"s:{i}" for i in range(len(profile))]
    names = list(spine)
    edges = [list(edge) for edge in zip(spine, spine[1:])]
    for i, section in enumerate(profile):
        for j, quota in enumerate(section):
            parent = f"b:{i}:{j}"
            names.append(parent)
            edges.append([spine[i], parent])
            for k in range(quota):
                leaf = f"l:{i}:{j}:{k}"
                names.append(leaf)
                edges.append([parent, leaf])
    return names, edges


def _edge_set(edges):
    return {tuple(sorted(edge)) for edge in edges}


def _named_digest(names, edges):
    payload = {"vertices": sorted(names), "edges": sorted(_edge_set(edges))}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _transport(name, section_count):
    kind, section, *tail = name.split(":")
    return ":".join([kind, str(section_count - 1 - int(section)), *tail])


def _parameters(host_count):
    yield [0] * host_count
    for j in range(host_count):
        yield [int(i == j) for i in range(host_count)]
    yield [1] * host_count


def verification(case):
    """Return named graph rows indexed by chamber, then zero/unit/ones."""
    profile = case["profile"]
    names, edges = _profile_graph(profile)
    if set(names) != set(case["nodes"]) or _edge_set(edges) != _edge_set(case["edges"]):
        raise ValueError("minimum-support original does not match profile")
    reversed_names, reversed_edges = _profile_graph(profile[::-1])
    if (set(reversed_names) != set(case["reversed_nodes"])
            or _edge_set(reversed_edges) != _edge_set(case["reversed_edges"])):
        raise ValueError("minimum-support reversal does not match profile")
    if case["reversal"] != {name: _transport(name, len(profile)) for name in names}:
        raise ValueError("minimum-support reversal map does not match profile")
    hosts = set(case["hosts"])
    rows = []
    for chamber in case["chambers"]:
        if set(chamber) != hosts or len(chamber) != len(hosts):
            raise ValueError("quota chamber must order the actual positive support")
        controls = []
        for lambdas in _parameters(len(chamber)):
            expanded = [list(section) for section in profile]
            for index, host in enumerate(chamber):
                extra = sum(lambdas[index:])
                fields = host.split(":")
                section = int(fields[1])
                if fields[0] == "s":
                    expanded[section].extend([0] * extra)
                elif fields[0] == "b":
                    expanded[section][int(fields[2])] += extra
                else:
                    raise ValueError("unsupported profile host name")
            orig, orig_edges = _profile_graph(expanded)
            rev, rev_edges = _profile_graph(expanded[::-1])
            transport = {name: _transport(name, len(profile)) for name in orig}
            if not (set(names) <= set(orig) and _edge_set(edges) <= _edge_set(orig)
                    and set(transport.values()) == set(rev)
                    and _edge_set((transport[u], transport[v]) for u, v in orig_edges)
                    == _edge_set(rev_edges)):
                raise ValueError("profile expansion changed incidence or reversal")
            if len(orig) > 20:
                raise ValueError("D362 literal verification order exceeds 20")
            controls.append({
                "parameters": lambdas,
                "nodes": orig,
                "edges": orig_edges,
                "reversed_nodes": rev,
                "reversed_edges": rev_edges,
                "reversal": transport,
                "original_digest": _named_digest(orig, orig_edges),
                "reversal_digest": _named_digest(rev, rev_edges),
            })
        rows.append(controls)
    return rows
