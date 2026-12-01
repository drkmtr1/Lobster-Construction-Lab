"""Check D281 frozen originals, rank blocks, archived masks and native receipts."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
import json
from math import factorial
from pathlib import Path
from time import perf_counter, process_time


EVIDENCE = Path(__file__).resolve().parent
ROOT = EVIDENCE.parents[2]
RELEASE = EVIDENCE / "release-002"
STATS = Counter()
CPU, WALL = process_time(), perf_counter()


def digest(payload):
    return sha256(payload).hexdigest()


def read(path, seal=None, parse=True):
    data = path.read_bytes()
    STATS["bytes_read"] += len(data)
    assert STATS["bytes_read"] <= 16 * 1024**2 and process_time()-CPU < 10 and perf_counter()-WALL < 30
    actual = digest(data)
    if seal is not None:
        if isinstance(seal, dict):
            assert len(data) == seal["bytes"], path
            seal = seal["sha256"]
        assert actual == seal, path
        STATS["verified_sha256_seals"] += 1
    return (json.loads(data) if parse else None), actual


def graph(profile):
    spine = [f"s:{s}" for s in range(len(profile))]
    edges = list(zip(spine, spine[1:]))
    roles = {v: {"kind":"spine", "section":i} for i,v in enumerate(spine)}
    for s, quotas in enumerate(profile):
        for j, q in enumerate(quotas):
            assert type(q) is int and q >= 0
            base = f"b:{s}:{j}"
            roles[base] = {"kind":"branch", "section":s, "branch":j}
            edges.append((spine[s], base))
            for k in range(q):
                leaf = f"l:{s}:{j}:{k}"
                roles[leaf] = {"kind":"leaf", "section":s, "branch":j, "leaf":k}
                edges.append((base, leaf))
    payload = dict(spine=spine, profile=profile, roles=roles, vertices=sorted(roles),
                   edges=sorted(sorted(e) for e in edges))
    seal = digest(json.dumps(payload,sort_keys=True,separators=(",", ":"),allow_nan=False).encode())
    return roles, edges, seal


def groups(profile):
    result = []
    for s, quotas in enumerate(profile):
        plain = [f"b:{s}:{i}" for i,q in enumerate(quotas) if q == 0]
        if plain:
            result.append([f"s:{s}",plain])
        result.extend([f"b:{s}:{i}",[f"l:{s}:{i}:{k}" for k in range(q)]]
                      for i,q in enumerate(quotas) if q > 0)
    return result


def target(profile, declared, mask):
    expanded = [r.copy() for r in profile]
    for index,(parent,_) in enumerate(declared):
        tag,s,*position = parent.split(":")
        if mask & (1 << index):
            if tag == "s":
                expanded[int(s)] += [0, 0]
            else:
                expanded[int(s)][int(position[0])] += 2
    return expanded


def profiles():
    """Place each quota population, then choose distinct sections for zero groups."""
    for s in range(1,6):
        for p in range(1,4):
            for twos in range(p+1):
                ones = p-twos
                if s+2*ones+3*twos > 8:
                    continue
                for loc1 in combinations_with_replacement(range(s),ones):
                    for loc2 in combinations_with_replacement(range(s),twos):
                        for d in range(min(s,2)+1):
                            for sites in combinations(range(s),d):
                                for sizes in product((1,2),repeat=d):
                                    if s+2*ones+3*twos+sum(sizes) <= 8:
                                        zero = dict(zip(sites,sizes,strict=True))
                                        yield tuple((1,)*loc1.count(j)+(2,)*loc2.count(j)+(0,)*zero.get(j,0)
                                                    for j in range(s))


def is_caterpillar(roles, edges):
    degree = Counter(x for e in edges for x in e)
    nonleaves = {v for v,r in roles.items() if degree[v] >= 2}
    induced = Counter(x for a,b in edges if a in nonleaves and b in nonleaves for x in (a,b))
    return len(nonleaves) <= 1 or (max(induced.values()) <= 2 and sum(induced.values()) == 2*(len(nonleaves)-1))


def entry_check(e):
    p = e["profile"]
    roles,edges,_ = graph(p)
    gs = groups(p)
    assert e["groups"] == gs and e["graph_orders"] == len(roles)
    assert e["caterpillar"] is is_caterpillar(roles,edges)
    assert e["star_obstruction"] is (p == [[1,1,1]])
    assert len(e["targets"]) == 1 << len(gs)
    for mask,seals in enumerate(e["targets"]):
        expanded = target(p,gs,mask)
        assert seals == [graph(expanded)[2],graph(expanded[::-1])[2]], (e["key"],mask)
        assert sum(len(row) + sum(row) + 1 for row in expanded) == len(roles)+2*mask.bit_count()
        STATS["frozen_target_and_reversal_digests"] += 2


def reverse_name(name, length):
    tag, s, *suffix = name.split(":")
    return ":".join([tag, str(length-1-int(s)), *suffix])


def spectra(profile, pair, seals, initial):
    oriented = [initial,{reverse_name(v,len(profile)):q for v,q in initial.items()}]
    assert len(pair) == len(seals) == 2
    for p,witness,seal,labels in zip((profile,profile[::-1]),pair,seals,oriented,strict=True):
        roles,edges,actual_seal = graph(p)
        assert actual_seal == seal == witness["digest"] and labels == witness["labels"]
        assert roles.keys() == labels.keys() and all(type(q) is int for q in labels.values())
        assert set(labels.values()) == set(range(len(roles)))
        diffs = [abs(labels[u]-labels[v]) for u,v in edges]
        assert set(diffs) == set(range(1,len(roles))) and diffs == witness["differences"]
        STATS["named_labelings"] += 1
        STATS["endpoint_differences"] += len(diffs)


def check_witness(e,row,pure):
    mask = row["mask"]
    p,gs = e["profile"],e["groups"]
    assert 0 <= mask < len(e["targets"])
    expanded = target(p,gs,mask)
    old = row["base"][0]["labels"]
    roles,edges,_ = graph(p)
    spectra(p,row["base"],e["targets"][0],old)
    checks = {}
    parent_of = {leaf:parent for parent,tokens in gs for leaf in tokens}
    for leaf,parent in parent_of.items():
        d = abs(old[leaf]-old[parent])
        p0 = old[leaf]
        inside = {i for i,(a,b) in enumerate(edges) if min(old[a],old[b]) < p0 < max(old[a],old[b])}
        larger = {i for i,(a,b) in enumerate(edges) if abs(old[a]-old[b])>d}
        checks[leaf] = [int(i in inside)-int(i in larger) for i in range(len(edges))]
    assert checks == row["columns"]
    STATS["sibling_columns"] += len(checks)
    STATS["column_entries"] += len(checks)*len(edges)
    widths, blocks = row["widths"], row["blocks"]
    assert widths.keys() <= parent_of.keys() and all(type(g) is int and g in (1,2) for g in widths.values())
    assert blocks.keys() == parent_of.keys()
    enlarged_groups = dict(groups(expanded))
    support = 0
    for index,(parent,tokens) in enumerate(gs):
        cost = sum(widths.get(t,0) for t in tokens)
        assert cost == 2*bool(mask & (1 << index))
        new_names = enlarged_groups[parent]
        assert new_names[:len(tokens)] == tokens
        remainder = new_names[len(tokens):]
        by_names = [new for t in tokens for new in blocks[t][1:]]
        assert by_names == remainder
        for t in tokens:
            assert len(blocks[t]) == 1+widths.get(t,0) and blocks[t][0] == t
        zero = any(not any(checks[t]) for t in tokens)
        opposites = len(tokens)==2 and not any(a+b for a,b in zip(*(checks[t] for t in tokens),strict=True))
        if zero or opposites:
            support |= 1 << index
    if pure:
        assert support == mask
    elif e["key"] == "M-run":
        assert widths == {"l:1:0:0":2,"l:2:0:0":2} and mask == 6 and not mask & support
    if e["key"] == "paired-star":
        assert widths == {"l:0:0:0":1, "l:0:0:1":1}
    if e["key"] == "opposite-siblings":
        assert sorted(widths.values()) == [1,1,2]
    assert not any(sum(g*checks[t][i] for t,g in widths.items()) for i in range(len(edges)))
    old_vertices = sorted(roles,key=old.get)
    all_vertices = [node for v in old_vertices for node in blocks.get(v,[v])]
    current = dict(zip(all_vertices,range(len(all_vertices)),strict=True))
    assert all_vertices == list(dict.fromkeys(all_vertices))
    actual_edges = {frozenset(e) for e in edges}
    new_edges = {frozenset((parent_of[t],s)) for t,block in blocks.items() for s in block[1:]}
    assert len(new_edges)==sum(widths.values()) and not new_edges & actual_edges
    assert {frozenset(e) for e in graph(expanded)[1]} == actual_edges | new_edges
    spectra(expanded,row["expanded"],e["targets"][mask],current)

    # A rank witness also has the correct interval at every individual old edge.
    next_weight = 1
    for u,v in sorted(edges,key=lambda e:abs(old[e[1]]-old[e[0]])):
        u_block,v_block = blocks.get(u,[u]),blocks.get(v,[v])
        assert len(u_block)==1 or len(v_block)==1
        values = sorted(abs(current[a]-current[b]) for a,b in product(u_block,v_block))
        assert values == list(range(next_weight,next_weight+len(values)))
        next_weight += len(values)
        STATS["rank_edge_blocks"] += 1
    STATS["witnesses"] += 1
    STATS["distinct_extra_sibling_names_checked"] += sum(widths.values())


def qualify():
    freeze, seal = read(RELEASE/"FREEZE.json")
    original, _ = read(RELEASE/"ORIGINALS.json",freeze["originals"])
    expected,_ = read(RELEASE/"QUALIFIED.json")
    assert expected.keys() == {"fixed","stale","interrupted"}
    for k,info in freeze["source"].items():
        p=EVIDENCE/"REGISTRATION.md" if k=="registration" else ROOT/k
        read(p,info,False)
        STATS["source_bindings"] += 1
    for k,info in freeze["runtime"].items():
        p = Path(k)
        read(p if p.is_absolute() else ROOT/".venv/d269-runtime"/p,info,False)
        STATS["runtime_bindings"] += 1
    cfg = freeze["config"]
    assert cfg["fixed_registry"] == [324,1776] and cfg["maximum_seed_order"] == 8 and cfg["commit"] == 2**29
    phase = ("fixed_control","fixed","interrupted","stale")
    caps = {item:sum(cfg[role][item] for role in phase) for item in ("events","input_mib","output_mib","named_evaluations")}
    assert list(caps.values()) == [1_850_000,46.55,14,64]
    limits = cfg["science"],cfg["science_control"]
    assert [sum(d[key] for d in limits) for key in ("events","input_mib","output_mib","named_evaluations")] == [498_000_000,114,58,7200]
    receipts = {}
    for mode in ("fixed","interrupted","stale","science"):
        folder = RELEASE/(mode+"-001")
        archive,_ = read(folder/"archive.json",expected.get(mode))
        assert (archive["status"],archive["mode"],archive["freeze"]) == ("PASS",mode,seal)
        assert archive["creation_flags"] == 0x8040C and archive["job_flags"] == 0x230C
        assert archive["commit_caps"] == [cfg["commit"]]*2 and all(0<v<=cfg["commit"] for v in archive["peak_commit"])
        assert archive["stats"]["active"] == 0 and archive["stats"]["lifetime"] == 1
        times = archive["process_times"]
        assert times["end"] > times["born"] > 0
        cap = cfg["science_control" if mode=="science" else "fixed_control"]
        assert (times["user"]+times["kernel"])/1e7+archive["supervisor_cpu"] < cap["cpu_seconds"]
        assert archive["wall_seconds"] < cap["wall_seconds"]
        startup = archive["startup_members"]
        assert startup["reported_assigned"] == len(startup["pids"]) == 1
        if mode == "stale":
            assert not (folder/"admission.json").exists() and "source identity" in archive["worker_output"]
        else:
            admission,_ = read(folder/"admission.json")
            assert admission == dict(pid=startup["pids"][0],mode=mode,freeze=seal,originals=freeze["originals"])
            obs,_ = read(folder/"native-admission-observations.json")
            saved = obs[-1]
            assert saved["list"] == startup and saved["ticks"]["born"] == times["born"]
            assert saved["counts"]["active"] == saved["counts"]["lifetime"] == 1
            assert saved["in_job"] is True and saved["exited"] is False
        if mode in {"fixed","science"}:
            rec,_ = read(folder/"receipt.json",archive["receipt"])
            assert rec["freeze"] == seal and rec["status"] == "PASS"
            assert rec["bindings"].keys() == {p.name for p in folder.glob("*.json")} - {"archive.json","receipt.json"}
            for name,info in rec["bindings"].items():
                read(folder/name,info,False)
            receipts[mode] = rec
        else:
            assert archive["receipt"] is None and not (folder/"receipt.json").exists()
            if mode=="interrupted":
                assert read(folder/"unsealed.json")[0]=={"promoted":False}
    prior = EVIDENCE/"release-001-failed"
    prior_freeze,prior_seal = read(prior/"FREEZE.json")
    read(prior/"ORIGINALS.json",prior_freeze["originals"])
    assert prior_freeze["originals"] == freeze["originals"]
    for key in ("registration","model.py","search.py","coverage.py","run.py"):
        p = prior/"source"/("registration.md" if key=="registration" else key)
        info = prior_freeze["source"][key if key=="registration" else f"research/d281_sibling_inflation/{key}"]
        read(p,info,False)
        STATS["failed_source_snapshots"] += 1
    failure,_ = read(prior/"fixed-001/supervisor-failure.json")
    assert failure["status"] == "FAILED" and failure["freeze"] == prior_seal
    assert "same-seed selected support" in failure["worker_output"] and not (prior/"fixed-001/receipt.json").exists()
    assert receipts["fixed"]["science_nodes"] == 0 and receipts["fixed"]["named_evaluations"] == 24
    for mode, cap, receipt in (("preparation","fixed_control",read(RELEASE/"PREPARATION.json")[0]),
                               ("wrapper","science_control",read(RELEASE/"SCIENCE_WRAPPER.json")[0]),
                               *( (m,m,r) for m,r in receipts.items())):
        c=cfg[cap]
        assert 0<=receipt["events"]<=c["events"] and 0<=receipt["named_evaluations"]<=c["named_evaluations"], mode
        assert 0<=receipt["input_bytes"]<=c["input_mib"]*2**20 and 0<=receipt["output_bytes"]<=c["output_mib"]*2**20, mode
        assert 0<=receipt["cpu_seconds"]<=c["cpu_seconds"] and 0<=receipt["wall_seconds"]<=c["wall_seconds"], mode
    return original,receipts,cfg


def main():
    orig,receipts,cfg = qualify()
    cases,fixed = orig["cases"],orig["fixed"]
    expected = list(profiles())
    actual = [tuple(tuple(sec) for sec in e["profile"]) for e in cases]
    assert len(actual)==len(set(actual))==len(expected)==len(set(expected))==324 and set(actual)==set(expected)
    assert [e["key"] for e in cases] == [f"seed-{i:03d}" for i in range(324)]
    size = Counter(e["graph_orders"] for e in cases)
    assert size == dict(zip(range(3,9),(1,4,12,32,82,193),strict=True))
    assert Counter(map(len,actual)) == dict(zip(range(1,6),(17,71,111,90,35),strict=True))
    assert sum(all(len(tokens)==1 for _,tokens in e["groups"]) for e in cases)==159
    assert sum(map(lambda e:len(e["targets"]),cases))==1776
    assert sum(v*sum(factorial(n)//factorial(j) for j in range(n+1)) for n,v in size.items())==22_343_205
    assert sum(v*factorial(n) for n,v in size.items())==8_219_622
    for e in [*cases,*fixed.values()]:
        entry_check(e)
    fixed_cert,_ = read(RELEASE/"fixed-001/FIXED_CERTIFICATES.json")
    assert fixed_cert.keys()==fixed.keys() and len(fixed)==6
    for key,e in fixed.items():
        assert e["key"]==key
        check_witness(e,fixed_cert[key],False)

    receipt = receipts["science"]
    table,_ = read(RELEASE/"science-001/MASKS.json")
    witnesses,_ = read(RELEASE/"science-001/WITNESSES.json")
    assert table.keys()==witnesses.keys()=={e["key"] for e in cases}
    census, seed_routes = Counter(), Counter()
    visits = Counter()
    exhaustive_permutations = 0
    for e in cases:
        key = e["key"]
        report, archive = table[key], witnesses[key]
        p,i = report["primary"],report["independent"]
        n1,n2 = report["graceful_counts_scanned"]
        cap = len(e["targets"])-1
        maxima = report["maxima"]
        assert [rec["mask"] for rec in archive]==maxima==sorted(set(maxima))
        assert all(0<=value<=cap for value in maxima)
        assert all(a & b != a for a,b in product(maxima,maxima) if a != b)
        expected_max = [cap^(1<<bit) for bit in range(len(e["groups"]))] if e["star_obstruction"] else [cap]
        def supported(mask):
            return any(mask & supplied == mask for supplied in maxima)
        complete_support = all(supported(mask) for mask in expected_max)
        assert e["caterpillar"] is (p=="SYMBOLIC_CATERPILLAR")
        if e["caterpillar"]:
            assert i is None and n1==n2==0 and maxima==[cap]
        else:
            assert p in {"FULL_BOUND_WITNESSED","EXHAUSTED","INCOMPLETE"}
            visits["primary_visits"] += 1
            visits["primary_masks"] += cap+1
            if p=="FULL_BOUND_WITNESSED":
                assert i is None and n2==0 and complete_support
            else:
                assert i in {"FULL_BOUND_WITNESSED","EXHAUSTED","INCOMPLETE"}
                visits["independent_visits"] += 1
                visits["independent_masks"] += cap+1
                if i=="EXHAUSTED":
                    exhaustive_permutations += factorial(e["graph_orders"])
        jointly = p==i=="EXHAUSTED"
        if jointly:
            assert 0<n1==n2<=factorial(e["graph_orders"])
        assert report["exact"] is (complete_support or jointly)
        seed_routes[p,i] += 1
        assert len(report["masks"])==cap+1
        for mask,status in enumerate(report["masks"]):
            exact = ("SUPPORTED" if supported(mask) else "ANALYTICAL_STAR" if e["star_obstruction"] and mask==cap
                     else "JOINTLY_EXHAUSTED" if jointly else "INCOMPLETE")
            assert status == exact, (key,mask)
            census[status] += 1
        for rec in archive:
            check_witness(e,rec,True)
    for tag,limit in zip(("primary","independent"),cfg["engines"],strict=True):
        r=receipt[tag]
        assert r["visits"]==visits[tag+"_visits"]<=324 and r["mask_checks"]==visits[tag+"_masks"]<=1776
        assert 0<r["nodes"]<=limit["total"]
    assert exhaustive_permutations<=receipt["independent"]["nodes"]
    if all(r["independent"] in (None,"EXHAUSTED") for r in table.values()):
        assert exhaustive_permutations==receipt["independent"]["nodes"]
    assert census==receipt["census"] and sum(census.values())==1776
    assert receipt["archived"]==STATS["witnesses"]-6
    assert receipt["named_evaluations"]+receipts["fixed"]["named_evaluations"]==STATS["named_labelings"]
    result = {"status":"PASS","seeds":324,"masks":1776,"census":census,
              "seed_route_counts":{" / ".join(str(x) for x in k):v for k,v in seed_routes.items()},
              "recorded_primary_nodes":receipt["primary"]["nodes"],
              "recorded_corroboration_nodes":receipt["independent"]["nodes"],
              "reconciled_full_permutation_totals":exhaustive_permutations,
              "limitation":"Checked archived outcomes, totals and equal counts for dual exhaustions. Neither traversal nor native execution was replayed.",
              "protected_checker_calls":0,"discovery_nodes":0,**STATS,
              "cpu_seconds":process_time()-CPU,"wall_seconds":perf_counter()-WALL}
    serialized = json.dumps(result,indent=2,sort_keys=True)+"\n"
    assert len(serialized.encode()) < 8192
    with (EVIDENCE/"ARCHIVE_AUDIT.json").open("x",encoding="utf-8",newline="\n") as out:
        out.write(serialized)
    print(serialized,end="")


if __name__=="__main__":
    main()
