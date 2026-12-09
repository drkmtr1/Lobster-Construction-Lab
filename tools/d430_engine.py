"""Bounded fixed-face extension with actual named original verification."""
from collections import Counter
from hashlib import sha256
import json

import d428_kernel as affine
import d430_faces as faces
from d427_engine import Cap, Meter
from lcl.verify import verify_certificate


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(value):
    return sha256(encode(value)).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def edge(u, v):
    return tuple(sorted((u, v)))


def same_graph(a, b):
    a_edges = {edge(u, v) for u, v in a["edges"]}
    b_edges = {edge(u, v) for u, v in b["edges"]}
    return (len(a["vertices"]) == len(b["vertices"]) and set(a["vertices"]) == set(b["vertices"])
            and len(a["edges"]) == len(b["edges"]) == len(a_edges) and a_edges == b_edges)


def check_face(row, charge):
    face, target = row["face"], row["target"]
    colors = row["retained_colors"]
    directions = target["directions"]
    charge(256 * (len(target["graph"]["vertices"]) + 1), 1)
    require(len(target["graph"]["vertices"]) <= 45 and len(target["core"]) <= 9 and
            len(target["core"]) + sum(target["baseline"].values()) <= 16,
            "Frozen cell exceeds the issued physical-order envelope")
    require(face["core"] == target["core"] and face["baseline"] == target["baseline"], "Frozen face changes structural names or constant quotas")
    require(face["directions"] == [directions[i] for i in colors], "Retained width coordinates do not map to the physical target directions")
    check = affine.check_affine(face["graph"], face["core"], face["host_of"], face["object_order"],
                                face["edge_order"], face["widths"], face["baseline"], face["directions"], charge)
    require(check["valid"], "Frozen face has invalid literal coefficient equations")
    require(all(any(width) for width in face["widths"].values()), "Frozen face includes identically empty objects")
    incoming = dict(face["host_of"])
    additions = row["additions"]
    allocated = list(colors)
    for item in additions:
        color = item["color"]
        allocated.append(color)
        actual = {h: len(names) for h, names in item["names"].items()}
        require(actual == item["demand"] == {h: n for h, n in directions[color].items() if n}, "Incorrect exact layer multiplicity")
        for host, names in item["names"].items():
            for name in names:
                require(name not in incoming and name not in target["core"], "Repeated or structural target token")
                incoming[name] = host
    require(sorted(allocated) == list(range(len(directions))) and len(additions) <= 5, "Colors do not exhaust the target dimensions")
    require(target["host_of"] == incoming, "Face and additions changed a physical ownership")
    core_edges = [edge(u, v) for u, v in face["graph"]["edges"] if u not in face["host_of"] and v not in face["host_of"]]
    expected = dict(vertices=sorted(set(face["core"]) | set(incoming)), edges=sorted(core_edges + [edge(x, h) for x, h in incoming.items()]))
    require(same_graph(expected, target["graph"]), "Face and added tokens are not the frozen original target")
    return face


def materialize(row, cert, charge):
    target = row["target"]
    dims = len(target["directions"])
    boundary = [0] * dims
    unit = [1] * dims
    mixed = [2 if i % 2 == 0 else 0 for i in range(dims)]
    output = []
    core = set(target["core"])
    tree_edges = [edge(u, v) for u, v in target["graph"]["edges"] if u in core and v in core]
    for value in (boundary, unit, mixed):
        actual = affine.materialize(cert, value, charge)
        n = len(actual["graph"]["vertices"])
        charge(156 * (n + 1) ** 2, 1)
        labels = actual["labels"]
        require(set(labels) == set(actual["graph"]["vertices"]), "Materialization dropped an actual graph name")
        placed = [x for names in actual["slot_names"].values() for x in names]
        require(len(placed) == len(set(placed)) and set(placed).isdisjoint(core) and set(labels) == core | set(placed),
                "Materialization changed a marked structural name or reused leaf names")
        physical = []
        counts = Counter()
        for slot, names in actual["slot_names"].items():
            h = target["host_of"][slot]
            size = sum(a * b for a, b in zip(cert["widths"][slot], (1, *value)))
            require(len(names) == size and (not names or names[0] == slot), "Named starting slot and width differ")
            physical.extend(edge(h, x) for x in names)
            counts[h] += size
        expected = dict(vertices=sorted(labels), edges=sorted(tree_edges + physical))
        require(same_graph(expected, actual["graph"]), "Materialization moved an actual named leaf")
        require(all(counts[h] == target["baseline"][h] + sum(t * d.get(h, 0) for t, d in zip(value, target["directions"]))
                    for h in core), "Materialization did not consume exact target quotas")
        if value == unit:
            require(same_graph(expected, target["graph"]), "Logical unit check must use actual frozen original")
            expected = target["graph"]
        require(verify_certificate(expected, labels)["valid"], "Unchanged original-target checker rejected a physical palette")
        output.append(dict(parameters=value, graph=expected, labels=labels, owners=counts))
    return output


def finish(row, face, mapping, program, charge):
    target = row["target"]
    cols = [0] + [1 + mapping.index(i) for i in range(len(mapping))]
    size = len(face["object_order"])
    charge(256 * (size + 1) ** 2, 1)
    cert = dict(face, widths={name: [width[i] for i in cols] for name, width in face["widths"].items()},
                directions=target["directions"], baseline=target["baseline"])
    require(same_graph(cert["graph"], target["graph"]) and cert["host_of"] == target["host_of"], "Candidate changed original or owner")
    row_check = affine.check_affine(target["graph"], cert["core"], target["host_of"], cert["object_order"],
                                    cert["edge_order"], cert["widths"], target["baseline"], target["directions"], charge)
    require(row_check["valid"], "Exact extension failed full vector equations")
    old_order = set(row["face"]["object_order"])
    old_edges = set(map(tuple, row["face"]["edge_order"]))
    require([v for v in cert["object_order"] if v in old_order] == row["face"]["object_order"] and
            [list(e) for e in cert["edge_order"] if tuple(e) in old_edges] == [list(e) for e in row["face"]["edge_order"]],
            "Candidate changed either inherited order")
    old_cols = [0] + [i + 1 for i in row["retained_colors"]]
    require(all([cert["widths"][v][i] for i in old_cols] == row["face"]["widths"][v] for v in old_order),
            "Candidate changed an inherited width vector")
    return dict(certificate=cert, program=program, rows=row_check, materializations=materialize(row, cert, charge))


def run_cell(row, total, fixture=None):
    """Search all prefix extensions that fit the finite depth/cell envelope."""
    fixture = fixture or {}
    depth_ops = fixture.get("depth_ops", 150_000_000)
    depth_states = fixture.get("depth_states", 3_000_000)
    # Preserve final checker and bounded serialization headroom within the cell.
    work = total.child(min(total.op_limit, 596_000_000), min(total.state_limit, 11_990_000))
    finish_meter = total.child(3_000_000, 5_000)
    counts, scope = Counter(), []
    last_depth = None
    found = None

    def observe(depth, progress, trail):
        meter, exposure = meters[depth], scope[depth]
        candidate = dict(traversal=progress.copy(), path=trail, counts=meter.report())
        if len(exposure["sampled_prefixes"]) < 3:
            exposure["sampled_prefixes"].append(candidate)
        exposure["events"].update(progress.get("counts", {}))
        for reason, receipt in progress.get("adverse", {}).items():
            exposure["adverse"].setdefault(reason, dict(prefix=trail, receipt=receipt))
        exposure["last_prefix"] = candidate

    def trial(face, depth, trace):
        nonlocal last_depth
        last_depth = depth
        if depth == len(items):
            try:
                return finish(row, face, row["retained_colors"] + [i["color"] for i in items], trace, finish_meter.charge)
            except Cap as exc:
                exc.depth = depth
                raise
        meter = meters[depth]
        item = items[depth]
        info = scope[depth]
        cursor = {}
        path = [p["ordinal"] for p in trace]
        info["opened_prefixes"] += 1
        charge = meter.charge
        try:
            charge(256, 1)
            compiled = faces.prepare(face, charge)
            menu = faces.extensions(compiled, item["demand"], charge, cap_type=Cap, progress=cursor,
                                    implementation_limit=fixture.get("program_cap"), token_names=item["names"])
            for ordinal, program in enumerate(menu):
                charge(192 + 32 * len(program["tokens"]), 1)
                counts["programs"] += 1
                info["valid_prefixes"] += 1
                entry = {k: program[k] for k in ("tokens", "vertex_order", "edge_order", "host_gaps")}
                entry.update(ordinal=ordinal, color=item["color"])
                if len(info["representative_programs"]) < 2:
                    info["representative_programs"].append(dict(prefix=path, **entry))
                completed = trial(program["certificate"], depth + 1, [*trace, entry])
                if completed:
                    return completed
            if cursor.get("status") == "INCOMPLETE":
                last_depth = depth
                raise Cap(cursor.get("reason", "selector incomplete"))
            require(cursor.get("status") == "EXHAUSTED", "Selector returned without an explicit scope disposition")
            info["exhausted_prefixes"] += 1
            return None
        except Cap as exc:
            if not hasattr(exc, "depth"):
                exc.depth = depth
            raise
        finally:
            observe(depth, cursor, path)

    items = row["additions"]
    meters = [work.child(depth_ops, depth_states) for _ in items]
    for item in items:
        scope.append(dict(color=item["color"], opened_prefixes=0, exhausted_prefixes=0, valid_prefixes=0,
                          sampled_prefixes=[], representative_programs=[], events=Counter(), adverse={}))

    status, reason = "EXHAUSTED", None
    try:
        face = check_face(row, work.charge)
        found = trial(face, 0, [])
        status = "POSITIVE" if found is not None else "EXHAUSTED"
    except Cap as exc:
        last_depth = getattr(exc, "depth", None)
        reason = str(exc)
        status = "INCOMPLETE"

    # A cooperative stop only pauses search callbacks. Bounded final evidence is
    # already reserved and can be written after receipt validation.
    old_pause, total.pause = total.pause, None
    try:
        total.charge(200_000, 1)
    finally:
        total.pause = old_pause
    return dict(key=row["key"], branch=row["branch"], mode=row["mode"], status=status, reason=reason,
                depth=last_depth, witness=found, counts=counts, depth_scopes=[item | meter.report() for item, meter in zip(scope, meters)],
                local_work=work.report(), final_checks=finish_meter.report(), **total.report())
