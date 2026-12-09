"""Bounded D431 multicolor scaffold activation on literal frozen originals."""
from collections import Counter

import d428_kernel as affine
import d431_faces as faces
from d427_engine import Cap, Meter
from d430_engine import digest, edge, encode, finish, require, same_graph


def check_face(row, charge):
    face, target = row["face"], row["target"]
    colors = row["retained_colors"]
    directions = target["directions"]
    charge(256 * (len(target["graph"]["vertices"]) + 1), 1)
    require(len(target["graph"]["vertices"]) <= 39 and len(target["core"]) <= 10 and
            len(target["core"]) + sum(target["baseline"].values()) <= 15,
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
    degree = Counter(v for pair in expected["edges"] for v in pair)
    require(set(target["core"]) == {v for v, d in degree.items() if d > 1}, "Unit-point actual promoted core differs from frozen marked scope")
    require(all(v in target["core"] and target["baseline"][v] == 0 for v in row.get("promoted", ())),
            "Promoted host must retain literal constant singleton and zero pendant base quota")
    return face


def run_cell(row, total, fixture=None):
    """Search all prefix extensions that fit the finite depth/cell envelope."""
    fixture = fixture or {}
    depth_ops = fixture.get("depth_ops", 600_000_000)
    depth_states = fixture.get("depth_states", 10_000_000)
    # Preserve final checker and bounded serialization headroom within the cell.
    work = total.child(min(total.op_limit, 3_000_000_000), min(total.state_limit, 50_000_000))
    finish_meter = total.child(10_000_000, 50_000)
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
                entry = {k: program[k] for k in ("tokens", "vertex_order", "edge_order", "host_gaps", "colored_order")}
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
