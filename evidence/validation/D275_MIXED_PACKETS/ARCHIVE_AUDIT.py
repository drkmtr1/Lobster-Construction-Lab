"""Independent archived evidence audit using only standard-library arithmetic."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

HERE = Path(__file__).resolve().parent
SCIENCE = HERE / "science-001"
HOSTS = tuple(t + str(k) for k in range(1, 5) for t in "LH")
TOTAL = Counter()
START_CPU, START_WALL = process_time(), perf_counter()


def require(test, reason):
    if not test:
        raise ValueError(reason)


def read(p, seal=None):
    size = p.stat().st_size
    TOTAL["reads"] += 1
    TOTAL["input_bytes"] += size
    require(TOTAL["input_bytes"] <= 12 * 1024**2, "archive audit input reserve")
    require(process_time() - START_CPU <= 10, "archive audit CPU reserve")
    raw = p.read_bytes()
    sha = sha256(raw).hexdigest()
    require(len(raw) == size, f"stable length {p.name}")
    if seal is not None:
        require(size == seal["bytes"] and sha == seal["sha256"], f"sealed bytes {p.name}")
        TOTAL["checked_seals"] += 1
    return json.loads(raw), sha


def profile_graph(profile):
    spine = [f"s:{s}" for s in range(4)]
    roles = {v: {"kind": "spine", "section": s} for s, v in enumerate(spine)}
    edges = [[spine[s], spine[s+1]] for s in range(3)]
    for s, side in enumerate(profile):
        for b, quota in enumerate(side):
            branch = f"b:{s}:{b}"
            roles[branch] = {"kind": "branch", "section": s, "branch": b}
            edges.append([spine[s], branch])
            for i in range(quota):
                leaf = f"l:{s}:{b}:{i}"
                roles[leaf] = {"kind": "leaf", "section": s, "branch": b, "leaf": i}
                edges.append([branch, leaf])
    basis = {"profile": profile, "spine": spine, "roles": roles,
             "vertices": sorted(roles), "edges": sorted(sorted(e) for e in edges)}
    digest = sha256(json.dumps(basis, separators=(",", ":"), sort_keys=True).encode()).hexdigest()
    return roles, edges, digest


def reflected_masks(width):
    return (
        {("L", x) for x in (*range(width), width+2) if x != 2} |
        {("U", x) for x in range(-2, width-2)},
        {("L", y) for y in (*range(width-4), width-3) if y != 1} |
        {("U", y) for y in range(-2, width+2)},
    )


def prefix(width, shift, c, alphabet):
    if not 3 <= c <= width-4:
        return None
    high, low = ("L", "U") if shift >= 0 else ("U", "L")
    scheduled = {(high, y) for y in range(c, c+abs(shift))}
    outstanding = {(low, y) for y in range(c-abs(shift), c)}
    old = {p for p in alphabet if p[1] < c}
    if scheduled <= alphabet and outstanding <= old:
        return old - outstanding | scheduled
    return None


def full(rows, context):
    f = len(rows)
    require(sorted(i for _, i, _, _ in rows) == sorted(w for _, _, w, _ in rows) == list(range(f)),
            f"{context} raw full palettes")
    counts = Counter()
    for role, i, w, index in rows:
        k = int(role[1:])
        require(type(i) is type(w) is type(index) is int, f"{context} exact integers")
        require(w-i == 3-k if role[0] == "L" else i+w == f-1-k, f"{context} raw full row")
        counts[role] += 1
    for role, q in counts.items():
        require(sorted(j for h, _, _, j in rows if h == role) == list(range(q)), f"{context} indices")
    return counts


def carries(old, new, inherited, width, context):
    present = {tuple(r) for r in new}
    reserved = {("L3", 0), ("L4", 0)}
    count = 0
    for role, i, w, index in old:
        target = role[0]+str(int(role[1:])+4)
        if (role, index) in reserved:
            same = [row for row in inherited if (row[0], row[3]) == (target, index)]
            require(len(same) == 1 and tuple(same[0]) in present, f"{context} same-parent replacement")
            TOTAL["replacement_identities"] += 1
        else:
            require((target, i+width, w+width-4, index) in present, f"{context} ordinary carry")
            count += 1
    require(len(inherited) == 2, f"{context} exactly two replacements")
    TOTAL["ordinary_carries"] += count


def section_reversal(labels):
    result = {}
    for name, label in labels.items():
        pieces = name.split(":")
        pieces[1] = str(3-int(pieces[1]))
        result[":".join(pieces)] = label
    return result


def certificate(entry, cert):
    key, n, q = entry["id"], entry["n"], entry["quota"]
    rows, marks = cert["reflected"], cert["marks"]
    ins, outs = reflected_masks(n)
    require(len(rows) == 2*n and {(t[0], x) for _, t, x, _ in rows} == ins
            and {(t[1], y) for _, t, _, y in rows} == outs, f"{key} reflected palettes")
    host_counts = Counter(h for h, *_ in rows) + Counter({"L3": 1, "L4": 1})
    require(host_counts == Counter(dict(zip(HOSTS, q))) + Counter({"L7": 1, "L8": 1}), f"{key} reflected counts")
    old, returned, final = (cert[field] for field in ("incoming", "returned", "final"))
    require(len(old) == 11 and len(returned) == 11+2*n and len(final) == len(returned)+8, f"{key} stage widths")
    reference = len(returned)-4
    decoded = set()
    for h, tags, x, y in rows:
        d = int(h[1:])-3
        require((tags[0] != tags[1]) == h.startswith("H"), f"{key} reflected tags")
        require(y-x == (d if tags[1] == "U" else -d), f"{key} reflected signed equation")
        i, w = ((reference-u if t == "U" else u) for t, u in zip(tags, (x, y)))
        decoded.add((h, i, w))
    decoded |= {("L3", len(returned)-1, len(returned)-1), ("L4", 2, 1)}
    prior = {(role[0]+str(int(role[1:])+4), i+n, w+n-4)
             for role, i, w, j in old if (role, j) not in {("L3", 0), ("L4", 0)}}
    require(len(decoded) == 2*n+2 and not decoded & prior, f"{key} exact incoming complement")
    require(decoded | prior == {tuple(x[:3]) for x in returned}, f"{key} decoded actual packet")
    for r in (old, returned):
        full(r, key)
        require(["L3", len(r)-1, len(r)-1, 0] in r and ["L4", 2, 1, 0] in r, f"{key} named outgoing anchors")
    carries(old, returned, cert["return_replacements"], n, key)
    carries(returned, final, cert["cap_replacements"], 4, key)
    final_counts = full(final, key)
    all_marks = {}
    for s in (-1, 0, 1, 2):
        for c in range(3, n-3):
            usable = prefix(n, s, c, outs)
            if usable is not None and {(t[1], y) for _, t, x, y in rows if x < c} == usable:
                all_marks[str(s)] = c
                break
    require(marks == all_marks, f"{key} actual available marks")
    if entry["mark"] is not None:
        s = str(3-int(entry["mark"][1:]))
        require(s in marks and marks[s] in entry["cuts"], f"{key} mandatory mark")
        TOTAL["required_marks"] += 1
    h = 14
    x, y = 2, 12
    ports = {"L2": "b:0:0", "L12": "b:3:0", "H2": "b:1:0", "L10": "b:1:1"}
    free = [k for k in range(1, 14) if k not in (2, 10, 12)]
    right = ["H12", "L15", "L16"] + [t+str(k) for k in free for t in "LH"]
    ports.update({r: f"b:2:{j}" for j, r in enumerate(right)})
    require(entry["packet_ports"] == {r: ports[r[0]+str(int(r[1:])+4)] for r in HOSTS}, f"{key} frozen physical ports")
    profile = entry["profile"]
    counts = {role: profile[int(port.split(":")[1])][int(port.split(":")[2])]
              for role, port in ports.items()}
    require(final_counts == counts, f"{key} final actual quotas")
    labels, m = cert["labelings"][0]["labels"], len(final)+30
    require([labels[f"s:{k}"] for k in range(4)] == [m-10, 0, m, 14], f"{key} actual spine")
    for role, port in ports.items():
        k = int(role[1:])
        require(labels[port] == (k if role[0] == "L" else m-k), f"{key} actual role label")
    for role, i, w, j in final:
        parent = ports[role]
        name = f"l:{parent[2:]}:{j}"
        require(labels[name] == h+3+i and abs(labels[name]-labels[parent]) == h+w, f"{key} exact named edge index")
    for reverse, record in enumerate(cert["labelings"]):
        expected = profile[::-1] if reverse else profile
        named, incidences, digest = profile_graph(expected)
        alloc = record["labels"]
        target = list(range(1, m+1))
        require(record["graph"] == entry["graphs"][reverse] == digest, f"{key} independent frozen graph digest")
        require(set(alloc) == set(named) and sorted(alloc.values()) == list(range(m+1)), f"{key} exact named vertex bijection")
        if reverse:
            require(alloc == section_reversal(labels), f"{key} literal reversal")
        detached = {"b:0:0": "s:1", "b:3:0": "s:2"}
        actual = [abs(alloc[a]-alloc[b]) for a, b in incidences]
        folded = [abs(alloc[detached.get(b, a)]-alloc[b]) for a, b in incidences]
        require(sorted(actual) == sorted(folded) == target
                and record["actual"] == actual and record["folded"] == folded, f"{key} exact endpoint spectra")
        swaps = sorted((a, b) for a, b in zip(actual, folded) if a != b)
        require(swaps == [(x, m-y), (m-y, x)], f"{key} exterior exchange")
        TOTAL["named_allocations"] += 1
        TOTAL["original_differences"] += m
        TOTAL["folded_differences"] += m
    TOTAL["positive_certificates"] += 1
    TOTAL["reflected_rows"] += len(rows)
    TOTAL["final_rows"] += len(final)
    TOTAL["actual_marks"] += len(marks)


def main():
    roster, digest = read(HERE/"ORIGINALS.json")
    freeze, freeze_digest = read(HERE/"FREEZE.json")
    require(freeze["originals"] == digest, "bound originals")
    fixed_receipt, fixed_digest = read(HERE/"fixed-001"/"receipt.json")
    fixed_archive, _ = read(HERE/"fixed-001"/"archive.json")
    require(fixed_archive["receipt"] == fixed_digest and fixed_archive["freeze"] == freeze_digest, "fixed archive binding")
    for k, seal in fixed_receipt["records"].items():
        obj, _ = read(HERE/"fixed-001"/(k+".json"), seal)
        if k == "dense":
            certificate(roster["fixed"][0], obj)
    receipt, receipt_hash = read(SCIENCE/"receipt.json")
    archive, _ = read(SCIENCE/"archive.json")
    require(receipt["freeze"] == archive["freeze"] == freeze_digest and archive["receipt"] == receipt_hash, "science archive binding")
    require(archive["exit"] == 0 and receipt["status"] == archive["status"] == "PASS", "closed science phase")
    nodes, visits, states, matrix = Counter(), Counter(), Counter(), Counter()
    require(set(receipt["records"]) == {case["id"] for case in roster["cases"]} and len(roster["cases"]) == 234,
            "complete frozen slice")
    for e in roster["cases"]:
        key = e["id"]
        r, _ = read(SCIENCE/"cases"/(key+".json"), receipt["records"][key])
        require(r["id"] == key, f"case identity {key}")
        ins, outs = reflected_masks(e["n"])
        require(tuple(set(map(tuple, p)) for p in e["masks"]) == (ins, outs), f"{key} frozen masks")
        if e["mark"] is not None:
            s = 3-int(e["mark"][1:])
            expected_cuts = [c for c in range(3, e["n"]-3) if prefix(e["n"], s, c, outs) is not None]
            require(e["cuts"] == expected_cuts, f"{key} frozen geometry cuts")
        state = r["status"]
        states[state] += 1
        matrix[(e["class"], e["mark"] is not None, state)] += 1
        nodes.update(r["nodes"])
        visits.update(k for k, v in r["nodes"].items() if v > 0)
        if "certificate" in r:
            require(state in {"SYMBOLIC_SUPPLIED", "SCIENTIFIC_POSITIVE"}, f"{key} archived positive disposition")
            raw, _ = read(SCIENCE/"cases"/(key+"-raw.json"), r["raw"])
            require(raw["rows"] == r["certificate"]["reflected"], f"{key} raw-to-certificate identity")
            certificate(e, r["certificate"])
        elif state == "ABSENT_CANONICAL_CUT":
            require(e["mark"] is not None and not e["cuts"] and not any(r["nodes"].values()), f"{key} exact geometric absence")
        else:
            require(state == "CANONICAL_EXHAUSTED_BOTH" and all(v > 0 for v in r["nodes"].values()),
                    f"{key} restricted negative has both recorded traversals")
    require(dict(nodes) == receipt["nodes"] and dict(visits) == receipt["visits"], "disjoint scientific nodes and visits")
    require(TOTAL["named_allocations"] == receipt["named_evaluations"]+fixed_receipt["named_evaluations"],
            "archive audits match recorded protected invocation count")
    result = {"schema": "lcl.d275.archive-audit.v1", "status": "PASS", "counts": dict(TOTAL),
              "states": dict(states), "nodes": dict(nodes), "visits": dict(visits), "science_receipt_sha256": receipt_hash,
              "matrix": [{"type": t, "marked": b, "status": k, "count": v} for (t, b, k), v in sorted(matrix.items())],
              "objective": "Archived arithmetic, no project checker or solver invoked",
              "process_cpu_seconds": process_time()-START_CPU, "elapsed_wall_seconds": perf_counter()-START_WALL}
    require(result["process_cpu_seconds"] <= 10, "archive audit final CPU reserve")
    with (HERE/"ARCHIVE_AUDIT.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
