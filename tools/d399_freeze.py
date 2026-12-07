"""Freeze D399 with the installed V5 generator. Audits topology only."""

from collections import Counter, deque
from hashlib import sha1, sha256
from itertools import product, zip_longest
import json
from pathlib import Path
import sys
from time import perf_counter, process_time
from types import ModuleType


ROOT = Path(__file__).resolve().parent.parent
APP = Path(r"C:\Users\Will\Projects\Lobster-Evidence-Collector-V5")
CAPSULE = ROOT / "evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY"
ACCEPTANCE = "03d137b81c89a04735aa950c5575e649129254f7"
BASE = 20261207399
ORDERS = (12, 24, 48, 96)
FAMILIES = ("natural", "stratified", "branches", "empty", "direct", "caterpillar")
ENGINE_SHA = "08ffb2a8fd5c4c888105c3b4a63cfd684460b94be7b9733e97160308a2fb5a92"
TOPOLOGY_BLOB = "c6d41384605b436ebc5cf5f6d32c7f6daaed2a2d"
ORIGINAL_CHECKER_BLOB = "d008f35f0843e1a5c770db3e7f42ed7d987360d7"


def require(check, message):
    if not check:
        raise ValueError(message)


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def identity(body):
    return dict(bytes=len(body), sha256=sha256(body).hexdigest(),
                git_blob=sha1(f"blob {len(body)}\0".encode("ascii") + body).hexdigest())


def exact_module(path, name, *, git_blob=None, digest=None):
    body = path.read_bytes()
    info = identity(body)
    require(git_blob is None or info["git_blob"] == git_blob, f"Git identity drift at {path.name}")
    require(digest is None or info["sha256"] == digest, f"SHA-256 drift at {path.name}")
    module = ModuleType(name)
    module.__file__ = str(path)
    exec(compile(body, str(path), "exec"), module.__dict__)
    return module, info


def checker_graph(graph, profile=None):
    value = {"vertices": graph["names"], "edges": graph["edges"], "spine": graph["spine"]}
    if profile is not None:
        value["profile"] = profile
        roles = {v: dict(kind="spine", section=i) for i, v in enumerate(graph["spine"])}
        for i, section in enumerate(profile):
            for j, quota in enumerate(section):
                roles[f"b:{i}:{j}"] = dict(kind="branch", section=i, branch=j)
                for k in range(quota):
                    roles[f"l:{i}:{j}:{k}"] = dict(kind="leaf", section=i, branch=j, leaf=k)
        value["roles"] = roles
    return value


def ordered_diameter(adjacent):
    # The installed smaller-tree helper uses breadth-first endpoint tie breaks
    # in preserved actual edge order when all vertices of the old spine disappear.
    def path_from(start):
        prior = {start: None}
        queue = deque([start])
        while queue:
            endpoint = queue.popleft()
            for u in adjacent[endpoint]:
                if u not in prior:
                    prior[u] = endpoint
                    queue.append(u)
        path = []
        while endpoint is not None:
            path.append(endpoint)
            endpoint = prior[endpoint]
        return path

    return path_from(path_from(next(iter(adjacent)))[0])[::-1]


def source_graph(graph, gone, helpers):
    source = {
        "names": [v for v in graph["names"] if v not in gone],
        "edges": [edge for edge in graph["edges"] if gone.isdisjoint(edge)],
        "spine": [v for v in graph["spine"] if v not in gone],
    }
    if not source["spine"]:
        source["spine"] = ordered_diameter(helpers.tree({k:v for k,v in source.items() if k != "spine"}))
    return source


def deletion_logs(graph, adjoining, engine, helpers, checker):
    old = list(engine.deletions(graph))
    groups = [[], [], []]
    for removed in old:
        key = 0 if len(removed) == 1 else 1 if all(len(adjoining[v]) == 1 for v in removed) else 2
        groups[key].append(removed)
    installed = [row for pack in zip_longest(*groups) for row in pack if row is not None]
    independent = helpers.registered_order(adjoining)
    require(installed == [d for d, _ in independent], "D355 deletion ordering differs")
    for i, (removed, kind) in enumerate(independent[:8]):
        gone = set(removed)
        source = source_graph(graph, gone, helpers)
        require(source == engine.smaller(graph, removed), "Installed induced source differs")
        source_adj = helpers.tree(source)
        check = checker.verify_graph(checker_graph(source))
        require(check["valid"], f"Unchanged checker rejected smaller tree {check['errors']}")
        named = helpers.named_id(source)
        shape = helpers.shape_id(source_adj)
        require(named == engine.named_id(source) and shape == engine.shape_id(source), "Source identities differ")
        restored = [edge for edge in graph["edges"] if not gone.isdisjoint(edge)]
        boundary = sorted([u, v] for edge in restored for u, v in [edge if edge[0] not in gone else edge[::-1]]
                          if u not in gone)
        k = len(removed)
        require(len(restored) == k and len(boundary) == (2 if kind == "two-leaf" else 1),
                "Actual new edges outside named D355 scope")
        yield dict(ordinal=i, kind=kind, removed=removed, source=source, restored_edges=restored,
                   boundary=boundary, actual_source_named_id=named, actual_source_shape_id=shape,
                   independent_source_graph_digest=check["graph_digest"])


def main():
    t0, cpu0 = perf_counter(), process_time()
    runtime = APP / "windows-runtime/python.exe"
    require(Path(sys.executable).resolve() == runtime.resolve() and sys.version_info[:3] == (3, 12, 10),
            "Use the bundled V5 CPython runtime")
    engine, engine_id = exact_module(APP / "engine_graph.py", "installed_engine_graph", digest=ENGINE_SHA)
    h, helper_id = exact_module(ROOT / "tools/d397_freeze.py", "independent_topology", git_blob=TOPOLOGY_BLOB)
    checker, checker_id = exact_module(ROOT / "lcl/verify.py", "unchanged_lcl_verify", git_blob=ORIGINAL_CHECKER_BLOB)
    slots, jobs, named = [], [], []
    seen_names, seen_shapes = set(), set()
    for i, (n, family, replicate) in enumerate(product(ORDERS, FAMILIES, range(2))):
        attempts = []
        seen_here = set()
        selected = fallback = None
        for j in range(16):
            seed = BASE + 16 * i + j
            try:
                graph = engine.generate(n, seed, family=family)
            except ValueError as exc:
                attempts.append(dict(draw=j, seed=seed, disposition="generator_rejected", reason=str(exc)))
                continue
            require(len(graph["names"]) == n and graph["meta"]["family"] == family, "Wrong order/family")
            adjacent = h.tree(graph)
            identifier, shape = h.named_id(graph), h.shape_id(adjacent)
            require((identifier, shape) == (engine.named_id(graph), engine.shape_id(graph)), "V5 identity differs")
            info = dict(draw=j, seed=seed, named_id=identifier, shape_id=shape, profile=graph["meta"]["profile"])
            attempts.append(info)
            if identifier in seen_names or identifier in seen_here:
                info["disposition"] = "duplicate_named"
                info["reason"] = "prior_accepted_slot" if identifier in seen_names else "earlier_draw_in_this_slot"
            elif shape in seen_shapes:
                info["disposition"] = "duplicate_shape"
                info["reason"] = "prefer_distinct_shapes"
                if fallback is None:
                    fallback = (graph, adjacent, info)
            else:
                selected = (graph, adjacent, info)
                info["disposition"] = "selected_distinct_shape"
                break
            seen_here.add(identifier)
        if selected is None and fallback is not None:
            selected = fallback
            selected[2]["disposition"] = "selected_shape_duplicate_fallback"
            selected[2]["reason"] = "earliest_unseen_named_draw_and_no_new_shape_within_slot"
        slot = dict(slot_index=i, order=n, family=family, replicate=replicate, attempts=attempts, selected=None)
        slots.append(slot)
        if selected is None:
            slot["vacancy_reason"] = "no_valid_unseen_named_identity_in_16_draws"
            continue
        graph, adjacent, info = selected
        identifier, shape = info["named_id"], info["shape_id"]
        profile = graph["meta"]["profile"]
        check = checker.verify_graph(checker_graph(graph, profile))
        require(check["valid"] and check["n"] == n, f"Original profile checker rejected {check['errors']}")
        require(identifier not in seen_names, "Acceptance duplicated an existing named identity")
        seen_names.add(identifier)
        seen_shapes.add(shape)
        ordinal = len(named)
        job = f"{ordinal:05d}-single"
        cohort = "holdout" if int(shape[-8:], 16) % 100 < 25 else "development"
        logs = list(deletion_logs(graph, adjacent, engine, h, checker))
        slot["selected"] = dict(job=job, ordinal=ordinal, draw=info["draw"], seed=info["seed"],
                                id=identifier, shape_id=shape, cohort=cohort)
        jobs.append(dict(job=job, slot_index=i, ordinal=ordinal, family=family, replicate=replicate,
                         seed=info["seed"], order=n, cohort=cohort, stratum=f"{n}/{family}",
                         original=dict(graph=graph, id=identifier, shape_id=shape),
                         exact_frozen_graph_sha256=sha256(encode(graph)).hexdigest(),
                         independent_original_graph_digest=check["graph_digest"], deletion_logs=logs,
                         structural_features=dict(profile=profile, spine_length=len(graph["spine"]),
                             branch_counts=graph["meta"]["branch_counts"],
                             direct_leaves=graph["meta"]["direct_leaves"],
                             empty_sections=graph["meta"]["empty_sections"],
                             max_quota=max((q for section in profile for q in section), default=0),
                             degrees=dict(Counter(map(len, adjacent.values()))))))
        named.append(graph)
    named_body = encode(named) + b"\n"
    record = dict(schema=1, investigation="D399", accepted_checkpoint=ACCEPTANCE,
                  base_seed=BASE, orders=ORDERS, families=FAMILIES, replicates=[0, 1],
                  seed_rule="base + 16*slot_index + draw_index",
                  order_rule="order-major, family-major, replicate last",
                  selection_rule="first unseen named identity and unseen shape; else after 16 draws earliest valid unseen named identity",
                  history_scope="fresh packet seeds only; no archived seeds or data consulted",
                  holdout_rule="last eight hexadecimal digits of intrinsic shape digest modulo 100 below 25",
                  input_identity=dict(generator=engine_id, topology_helper=helper_id, checker=checker_id,
                                      python=sys.version, bundled_python=identity(runtime.read_bytes())),
                  counts=dict(slots=len(slots), attempted=sum(len(s["attempts"]) for s in slots),
                              originals=len(jobs), shapes=len(seen_shapes), vacant=len(slots)-len(jobs),
                              cohorts=dict(Counter(j["cohort"] for j in jobs)),
                              deletion_kinds=dict(Counter(l["kind"] for j in jobs for l in j["deletion_logs"])),
                              dispositions=dict(Counter(a["disposition"] for s in slots for a in s["attempts"]))),
                  named_input=identity(named_body), slots=slots, jobs=jobs)
    roster = encode(record) + b"\n"
    require(not (CAPSULE / "NAMED.json").exists() and not (CAPSULE / "ROSTER.json").exists(),
            "Freeze requires new immutable output paths")
    for name, content in (("NAMED.json", named_body), ("ROSTER.json", roster)):
        with (CAPSULE / name).open("xb") as sink:
            sink.write(content)
    print(json.dumps(dict(counts=record["counts"], named=identity(named_body), roster=identity(roster),
                          support_wall_s=perf_counter()-t0, support_cpu_s=process_time()-cpu0), sort_keys=True))


if __name__ == "__main__":
    main()
