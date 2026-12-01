"""Independent audit of names, graph spectra, dormant slots and publication receipts."""

from collections import Counter
from hashlib import sha256
import json
import re


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_binding(receipt, raw_bytes):
    """Match the complete supplied archive payload to its literal receipt."""
    require(type(receipt) is dict and type(receipt.get("bindings")) is dict,
            "malformed receipt bindings")
    objects = receipt["bindings"]
    require(objects and type(raw_bytes) is dict and objects.keys() == raw_bytes.keys(),
            "receipt file roster mismatch")
    for name, binding in objects.items():
        require(type(name) is str and name not in {"", ".", ".."}
                and not any(c in name for c in "/\\:\0")
                and type(binding) is dict and binding.keys() == {"sha256", "bytes"}
                and type(binding["bytes"]) is int and binding["bytes"] >= 0
                and type(binding["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", binding["sha256"]),
                "malformed receipt file identity")
        raw = raw_bytes[name]
        require(type(raw) is bytes and len(raw) == binding["bytes"], "receipt byte length mismatch")
        require(sha256(raw).hexdigest() == binding["sha256"], "receipt SHA-256 mismatch")
    return {"files": len(objects), "bytes": sum(len(raw) for raw in raw_bytes.values())}


def graph(profile):
    require(type(profile) is list and bool(profile) and all(type(s) is list for s in profile),
            "exact nonempty profile format")
    spine = [f"s:{i}" for i in range(len(profile))]
    roles = {v: {"kind":"spine", "section":i} for i, v in enumerate(spine)}
    edges = list(zip(spine, spine[1:]))
    parents = {}
    for i, section in enumerate(profile):
        for j, demand in enumerate(section):
            require(type(demand) is int and demand >= 0, "exact original branch quota")
            branch = f"b:{i}:{j}"
            roles[branch] = {"kind":"branch", "section":i, "branch":j}
            parents[branch] = spine[i]
            edges.append((spine[i], branch))
            for k in range(demand):
                leaf = f"l:{i}:{j}:{k}"
                roles[leaf] = {"kind":"leaf", "section":i, "branch":j, "leaf":k}
                parents[leaf] = branch
                edges.append((branch, leaf))
    body = {"profile":profile, "spine":spine, "roles":roles, "vertices":sorted(roles),
            "edges":sorted(sorted(e) for e in edges)}
    payload = json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return roles, edges, parents, sha256(payload).hexdigest()


def reverse(name, length):
    tag, section, *local = name.split(":")
    return ":".join([tag, str(length-1-int(section)), *local])


def spectra(profile, labels, hashes, archive, meter, events, label_kind):
    for side in (0, 1):
        oriented = profile if side == 0 else profile[::-1]
        coords = labels if side == 0 else {reverse(v, len(profile)): val for v,val in labels.items()}
        roles, edges, _, digest = graph(oriented)
        order = len(roles)
        meter.charge(6 * order)
        require(coords.keys() == roles.keys() and all(type(x) is int for x in coords.values())
                and set(coords.values()) == set(range(order)), "actual named vertex bijection")
        diffs = [abs(coords[a]-coords[b]) for a,b in edges]
        require(sorted(diffs) == list(range(1, order)), "actual original-edge difference bijection")
        if hashes is not None:
            require(hashes[side] == digest, "exact caller-retained graph identity")
        if archive is not None:
            require(archive[side] == {"labels":coords, "differences":diffs, "digest":digest},
                    "independently recreated archive certificate")
        events[label_kind+"_labelings"] += 1
        events[label_kind+"_endpoint_differences"] += len(diffs)


def _core(variant, meter):
    names, edges, spine = (variant[k] for k in ("names", "edges", "spine"))
    n = len(names)
    require(n >= 1 and all(type(x) is str for x in names) and len(set(names)) == n,
            "exact distinct core names")
    require(len(edges) == n-1 and all(len(e) == 2 and e[0] != e[1]
            and all(type(v) is int and 0 <= v < n for v in e) for e in edges),
            "exact indexed core edges")
    indexed = {frozenset(e) for e in edges}
    require(len(indexed) == len(edges) and spine and len(set(spine)) == len(spine)
            and all(type(v) is int and 0 <= v < n for v in spine)
            and all(frozenset(e) in indexed for e in zip(spine, spine[1:])), "exact core spine path")
    hosts, qbase = variant["hosts"], variant["qbase"]
    require(len(hosts) == len(qbase) == len(set(hosts))
            and all(type(v) is int and 0 <= v < n for v in hosts)
            and all(type(q) is int and q > 0 for q in qbase), "exact active parents and base quotas")
    meter.charge(5 * n + len(hosts))
    return n, indexed


def _member(variant, row, core_edges, meter, totals):
    names = row["retained"]
    base, plus = row["base"], row["plus"]
    base_vertices, base_edges, base_parents, _ = graph(base)
    plus_vertices, plus_edges, plus_parents, _ = graph(plus)
    require(len(names) == len(variant["names"]) == len(set(names)) and set(names) <= base_vertices.keys(),
            "exact actual retained core name bijection")
    spine = row["spine"]
    require(len(spine) == len(base) and len(set(spine)) == len(spine)
            and all(type(v) is int and 0 <= v < len(names) for v in spine)
            and [names[v] for v in spine] == [f"s:{i}" for i in range(len(base))]
            and all(frozenset(e) in core_edges for e in zip(spine, spine[1:])),
            "actual retained member spine names, sections and path incidences")
    base_edges = {frozenset(e) for e in base_edges}
    plus_edges = {frozenset(e) for e in plus_edges}
    expected_edges = {frozenset(names[i] for i in e) for e in core_edges}
    old_leaves, fresh_leaves = set(), set()
    bank_groups = []
    require(len(row["bank_leaves"]) == len(variant["hosts"]), "one named bank per indexed parent")
    for index, (old, fresh) in enumerate(row["bank_leaves"]):
        parent = names[variant["hosts"][index]]
        require(len(old) == variant["qbase"][index] and len(set(old)) == len(old) and len(fresh) == 2
                and len(set(fresh)) == 2 and not old_leaves.intersection(old)
                and not fresh_leaves.intersection(fresh), "exact sibling names at each bank")
        require(all(base_parents.get(v) == parent for v in old)
                and all(plus_parents.get(v) == parent for v in fresh), "actual bank parent incidence")
        old_leaves.update(old)
        fresh_leaves.update(fresh)
        expected_edges.update(frozenset((parent, v)) for v in old)
        bank_groups.append((parent, old, fresh))
    require(set(names).isdisjoint(old_leaves) and set(names) | old_leaves == base_vertices.keys()
            and set(old_leaves).isdisjoint(fresh_leaves) and base_vertices.keys().isdisjoint(fresh_leaves)
            and base_vertices.keys() | fresh_leaves == plus_vertices.keys(), "exact named vertex decompositions")
    plus_added_edges = {frozenset((parent, v)) for parent, _, fresh in bank_groups for v in fresh}
    require(base_edges == expected_edges and plus_edges == expected_edges | plus_added_edges,
            "exact indexed core and bank incidences")
    for j, p in enumerate((base, plus)):
        require(row["digests"][j] == [graph(p)[-1], graph(p[::-1])[-1]], "exact frozen bank graph seal")
    totals["frozen_graph_seals"] += 4
    totals["core_member_edges"] += len(core_edges)
    totals["core_member_slots"] += len(names)
    meter.charge(7 * (len(base_edges) + len(plus_edges)))
    return bank_groups


def _witness(variant, witness, n, meter):
    require(type(witness) is dict and witness.keys() == {"labels", "banks", "vertex", "edge"},
            "exact dormant witness schema")
    labels, banks, vgaps, egaps = (witness[k] for k in ("labels", "banks", "vertex", "edge"))
    require(type(labels) is list and len(labels) == n and all(type(v) is int for v in labels)
            and sorted(labels) == list(range(n)), "exact dormant-core label permutation")
    require(type(banks) is list and len(banks) == len(variant["hosts"]), "exact active bank count")
    require(len(vgaps) == len(egaps) == n+1 and not egaps[n], "exact vertex and edge gap domains")
    count = sum(len(bank) for bank in banks)
    require(all(type(bank) is list and len(bank) in (1, 2) and all(type(p) is int and 0 <= p <= n for p in bank)
                for bank in banks), "legal dormant bank gap selections")
    for partition in (vgaps, egaps):
        require(all(type(line) is list for line in partition), "literal gap orders")
        ids = [v for gap in partition for v in gap]
        require(all(type(v) is int for v in ids) and sorted(ids) == list(range(count)),
                "one slot instance in each complete gap order")
    vgap = {v: p for p, line in enumerate(vgaps) for v in line}
    require([vgap[i] for i in range(count)] == [gap for bank in banks for gap in bank],
            "literal bank gaps and vertex order agree")
    position = {v: i for i, v in enumerate(v for line in vgaps for v in line)}
    old = [abs(labels[u] - labels[v]) for u,v in variant["edges"]]
    require(sorted(old) == list(range(1, n)), "dormant-core difference permutation")
    widths, slopes, owners = [], [], []
    for j, (bank, q) in enumerate(zip(banks, variant["qbase"], strict=True)):
        require(q % len(bank) == 0, "exact uniform bank division")
        if len(bank) == 2:
            first = len(widths)
            h = labels[variant["hosts"][j]]
            require(bank[0] <= bank[1] and (bank[0] <= h) == (bank[1] <= h)
                    and position[first] < position[first+1], "canonical same-side sibling slot order")
        widths.extend([q // len(bank)] * len(bank))
        slopes.extend([2 // len(bank)] * len(bank))
        owners.extend([j] * len(bank))
    meter.charge(12 * (n + count))
    return widths, slopes, owners


def _positions(variant, witness, widths, owners, meter, totals):
    labels, vertex_gaps, edge_gaps = (witness[k] for k in ("labels", "vertex", "edge"))
    n = len(labels)
    core_positions, vertex_starts, differences, edge_starts = {}, {}, {}, {}
    p, d = 0, 1
    for i in range(n+1):
        for slot in vertex_gaps[i]:
            vertex_starts[slot] = p
            p += widths[slot]
        if i < n:
            core_positions[i] = p
            p += 1
        for slot in edge_gaps[i]:
            edge_starts[slot] = d
            d += widths[slot]
        if i < n-1:
            differences[i+1] = d
            d += 1
    require(p == d == n+sum(widths), "two exact augmented palette lengths")
    named_core = [core_positions[val] for val in labels]
    for u, v in variant["edges"]:
        require(abs(named_core[u]-named_core[v]) == differences[abs(labels[u]-labels[v])],
                "actual carried core difference equals its ordered gap rank")
    gap_by_id = [gap for bank in witness["banks"] for gap in bank]
    for slot, group in enumerate(owners):
        host = variant["hosts"][group]
        left = gap_by_id[slot] <= labels[host]
        x, lo = named_core[host], vertex_starts[slot]
        smallest = x-lo-widths[slot]+1 if left else lo-x
        require(edge_starts[slot] == smallest and (widths[slot] == 0 or smallest > 0),
                "literal bank interval starts, including empty blocks")
    total = len(variant["edges"]) + len(widths)
    totals["rank_interval_checks"] += total
    meter.charge(6 * (n + total))
    return named_core, vertex_starts


def _grown(profile, bank_groups, instances):
    out = [section.copy() for section in profile]
    for j in instances:
        p, _, fresh = bank_groups[j]
        kind, s, *b = p.split(":")
        if kind == "s":
            out[int(s)].extend([0]*len(fresh))
        else:
            out[int(s)][int(b[0])] += len(fresh)
    return out


def _named(member, bank_groups, witness, widths, base_width, locations, grown, meter, stats):
    old_x, starts = locations
    result = dict(zip(member["retained"], old_x, strict=True))
    slot = 0
    for j, ((_, old, extra), group) in enumerate(zip(bank_groups, witness["banks"], strict=True)):
        inherited, incoming = 0, 0
        for _ in group:
            q, extra_count = base_width[slot], widths[slot]-base_width[slot]
            names = old[inherited:inherited+q] + extra[incoming:incoming+extra_count]
            require(extra_count >= 0 and len(names) == widths[slot] and not set(names) & result.keys(),
                    "old names remain in their slot before appending fresh siblings")
            result.update((name, starts[slot]+i) for i, name in enumerate(names))
            inherited += q
            incoming += extra_count
            slot += 1
        require(inherited == len(old) and incoming == (len(extra) if j in grown else 0),
                "complete actual named bank partition")
        stats["retained_slot_names"] += inherited
        stats["fresh_slot_names"] += incoming
    meter.charge(4 * len(result))
    return result


def _attempts(case, result, totals):
    """Reconcile archived attempt scope and limits without replaying either traversal."""
    tries = result["attempts"]
    supplied = case["symbolic"]
    if supplied is not None:
        require(not tries and result["status"] == "SUPPLIED" and result["source"] == "SYMBOLIC_SWEEP"
                and result["witness"] == supplied["witness"] and result["variant"] == supplied["variant"],
                "exact retained symbolic disposition")
        return
    require("P" in tries and tries.keys() <= {"P", "R"}, "exact science variant menu")
    selected = None
    complete = True
    for tag in ("P", "R"):
        if tag not in tries:
            continue
        entry = tries[tag]
        require(selected is None and "primary" in entry and entry.keys() <= {"primary", "independent"},
                "no science after supplied chamber and exact engine names")
        require(("independent" in entry) == (entry["primary"]["status"] != "SUPPLIED"),
                "every unsupplied primary attempt has independent coverage")
        for name, bank_limit in (("primary",500_000),("independent",1_000_000)):
            if name not in entry:
                continue
            e = entry[name]
            status = e["status"]
            require(status in {"SUPPLIED", "EXHAUSTED", "INCOMPLETE"}, "exact archived engine status")
            count = e["counts"]
            require(count.keys() == {"core", "bank"} and all(type(value) is int and value >= 0 for value in count.values())
                    and count["core"] <= 2_000_000 and count["bank"] <= bank_limit,
                    "exact per-variant charged counters")
            totals[name+"_visits"] += 1
            totals[name+"_core"] += count["core"]
            totals[name+"_bank"] += count["bank"]
            if status == "SUPPLIED":
                require(e.get("witness") is not None and
                        (name != "independent" or entry["primary"]["status"] != "EXHAUSTED"),
                        "no independent positive against exact primary exhaustion")
                selected = (tag, e["witness"])
            else:
                require(e.get("witness") is None, "no positive artifact in unsupplied attempt")
            complete &= (status == "EXHAUSTED")
    if selected is not None:
        require(result["status"] == "SUPPLIED" and result["source"] == "SCIENCE"
                and selected == (result["variant"], result["witness"]), "exact scientific witness provenance")
    else:
        require(tries.keys() == {"P", "R"}
                and result["status"] == ("JOINTLY_EXHAUSTED" if complete else "INCOMPLETE"),
                "exact independently exhausted or incomplete disposition")


def verify(roster, dispositions, certificates, meter):
    """Verify exact source/target correspondence and positives without either engine."""
    rows = roster["cases"]
    cases = {r["id"]: r for r in rows}
    require(len(cases) == len(rows) and cases.keys() == dispositions.keys(), "complete audit case roster")
    totals, census, seen = Counter(), Counter(), set()
    for case in rows:
        key, variants = case["id"], case["variants"]
        result = dispositions[key]
        expect = {}
        for tag, variant in variants.items():
            n, edges = _core(variant, meter)
            member_rows = variant["members"]
            groups = {m["key"]: _member(variant, m, edges, meter, totals) for m in member_rows}
            require(len(groups) == len(member_rows), "unique actual member keys within each variant")
            require(member_rows, "exact nonempty original-member variant")
            reference = variant.get("reference", member_rows[0]["key"])
            selected = [m for m in member_rows if m["key"] == reference]
            require(len(selected) == 1 and selected[0]["retained"] == variant["names"]
                    and selected[0]["spine"] == variant["spine"], "exact recorded reference core and spine")
            expect[tag] = n, groups
            totals["variant_records"] += 1
        require(all(set(result["members"]) == g.keys() and len(result["members"]) == len(g)
                    for _, g in expect.values()), "exact disposition member registry under every retained variant")
        status = result["status"]
        require(status in {"SUPPLIED", "JOINTLY_EXHAUSTED", "INCOMPLETE"},
                "exact case disposition field")
        census[status] += 1
        if "symbolic" in case or "attempts" in result:
            _attempts(case, result, totals)
        if "witness" not in result or result["witness"] is None:
            require(result.get("variant") is None and status != "SUPPLIED", "no missing positive witness")
            continue
        require(status == "SUPPLIED" and result.get("variant") in expect, "exact supplied variant disposition")
        tag, w = result["variant"], result["witness"]
        variant = variants[tag]
        n, by_member = expect[tag]
        require(set(result["members"]) == by_member.keys() and len(result["members"]) == len(by_member)
                and seen.isdisjoint(by_member), "exact actual supplied member identities")
        seen.update(by_member)
        base, steps, owners = _witness(variant, w, n, meter)
        _positions(variant, w, [0]*len(base), owners, meter, totals)
        origin = _positions(variant, w, base, owners, meter, totals)
        positive = [a+b for a,b in zip(base, steps, strict=True)]
        combo = _positions(variant, w, positive, owners, meter, totals)
        all_groups = set(owners)
        singles = []
        for i in sorted(all_groups):
            single = [a+b*(j == i) for a,b,j in zip(base, steps, owners, strict=True)]
            singles.append((i, single, _positions(variant, w, single, owners, meter, totals)))
        totals["independent_directions"] += len(singles)
        for m in variant["members"]:
            member_key = m["key"]
            g = by_member[member_key]
            record = certificates.get(member_key)
            require(type(record) is dict and record.keys() == {"base", "expanded"},
                    "exact named certificate record")
            require(m["plus"] == _grown(m["base"], g, sorted(all_groups)), "exact combined named group growth")
            profiles = ((m["base"], base, origin, set(), "base", 0),
                        (m["plus"], positive, combo, all_groups, "expanded", 1))
            for p, sizes, starts, grown, field, seal in profiles:
                labels = _named(m, g, w, sizes, base, starts, grown, meter, totals)
                spectra(p, labels, m["digests"][seal], record[field], meter, totals, "archived")
            for j, one, starts in singles:
                p = _grown(m["base"], g, [j])
                labels = _named(m, g, w, one, base, starts, {j}, meter, totals)
                spectra(p, labels, None, None, meter, totals, "isolated")
            totals["named_certificates"] += 1
    require(seen == certificates.keys(), "complete independent named certificate partition")
    for engine, bank_limit in (("primary",12_000_000),("independent",24_000_000)):
        require(totals[engine+"_visits"] <= 88 and totals[engine+"_core"] <= 24_000_000
                and totals[engine+"_bank"] <= bank_limit, "exact aggregate archived engine limits")
    return {"cases": len(rows), "dispositions": dict(census), **totals}
