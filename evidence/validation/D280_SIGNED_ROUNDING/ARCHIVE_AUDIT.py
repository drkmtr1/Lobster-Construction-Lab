"""Independent, read-only D280 evidence verification. No solver or checker imports."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter, process_time


BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
RELEASE = BASE / "release-003"
PORTABLE = ROOT / ".venv/d269-runtime"
COUNTS = Counter()
START_CPU, START_WALL = process_time(), perf_counter()
HOSTS = ("L1", "H1", "L2", "H2", "L3", "H3", "L4", "H4")
UNIT = {
    "standard": {("L3", 10, 10), ("L4", 2, 1), ("L6", 3, 0), ("H3", 5, 2),
                 ("H1", 4, 5), ("H4", 0, 6), ("H5", 1, 4), ("L1", 6, 8),
                 ("L2", 8, 9), ("L5", 9, 7), ("L7", 7, 3)},
    "alternate": {("L1", 4, 6), ("L2", 7, 8), ("L3", 10, 10), ("L4", 2, 1),
                  ("L5", 5, 3), ("L6", 8, 5), ("L8", 9, 4), ("H1", 0, 9),
                  ("H2", 1, 7), ("H4", 6, 0), ("H5", 3, 2)},
}


def digest(raw):
    return sha256(raw).hexdigest()


def read(path, expected=None, *, parse=True):
    raw = path.read_bytes()
    COUNTS["bytes_read"] += len(raw)
    assert COUNTS["bytes_read"] <= 16 * 1024**2, path
    assert process_time() - START_CPU < 8 and perf_counter() - START_WALL < 30
    seal = digest(raw)
    if expected is not None:
        assert seal == expected["sha256"] if isinstance(expected, dict) else seal == expected, path
        if isinstance(expected, dict):
            assert len(raw) == expected["bytes"], path
        COUNTS["hash_matches"] += 1
    return (json.loads(raw) if parse else None), seal


def graph(profile):
    spine = [f"s:{i}" for i in range(4)]
    roles = {name: {"kind": "spine", "section": i} for i, name in enumerate(spine)}
    edges = [[spine[i], spine[i+1]] for i in range(3)]
    for side, quotas in enumerate(profile):
        for index, quota in enumerate(quotas):
            assert type(quota) is int and quota >= 0
            branch = f"b:{side}:{index}"
            roles[branch] = {"kind": "branch", "section": side, "branch": index}
            edges.append([spine[side], branch])
            for terminal_index in range(quota):
                leaf = f"l:{side}:{index}:{terminal_index}"
                roles[leaf] = {"kind": "leaf", "section": side, "branch": index, "leaf": terminal_index}
                edges.append([branch, leaf])
    value = dict(profile=profile, spine=spine, roles=roles, vertices=sorted(roles),
                 edges=sorted(sorted(e) for e in edges))
    return roles, edges, digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def reverse(name):
    fields = name.split(":")
    fields[1] = str(3 - int(fields[1]))
    return ":".join(fields)


def offset(role):
    return int(role[1:])


def moved(role, shift):
    return role[0] + str(offset(role) + shift)


def port_view(entry):
    x, z = (3, 2) if entry["arm"] == "standard" else (2, 1)
    assert entry["spec"] == {"kind": "exchange", "mark": [x, z]}
    assert entry["h"] == 14 and entry["matched"] is False
    b, y, d = 14 + z, 13, 13 - x
    left = set(entry["left_pairs"])
    free = set(range(1, 14)) - {x, y, d}
    assert len(left) == len(entry["left_pairs"]) and left <= free
    sides = ([f"L{x}"], [f"H{x}", f"L{d}"] + [f"{s}{k}" for k in sorted(left) for s in "LH"],
             [f"H{y}"] + [f"L{k}" for k in (14, 15, 16) if k != b]
             + [f"{s}{k}" for k in sorted(free - left) for s in "LH"], [f"L{y}"])
    assert [len(side) for side in sides] == [len(side) for side in entry["profile"]]
    assert entry["ports"] == {role: f"b:{s}:{j}" for s, side in enumerate(sides) for j, role in enumerate(side)}
    assert entry["graphs"] == [graph(entry["profile"])[2], graph(entry["profile"][::-1])[2]]
    COUNTS["frozen_graph_digests"] += 2
    return dict(zip((role for side in sides for role in side),
                    (quota for side in entry["profile"] for quota in side), strict=True)), d, b


def rows_for(arm, exterior):
    I, W = (5, 3) if arm == "standard" else (4, 2)
    shift = exterior - 1
    assert shift >= 0
    assert all(((i < I) == (w < W)) == (h[0] == "L") for h, i, w in UNIT[arm])
    old = {(h, i+shift*(i>=I), w+shift*(w>=W), 0) for h, i, w in UNIT[arm]}
    return old | {("L5", I+a, W+a, a+1) for a in range(shift)}


def restore_demand(arm, t, q):
    counts = Counter(h for h, _, _, _ in rows_for(arm, t))
    return {moved(h, 8): v for h, v in counts.items()} | {moved(h, 4): v for h, v in q.items()} | dict.fromkeys(HOSTS, 1)


def pins(width):
    return {("L3", width-1, width-1, 0), ("L4", 2, 1, 0)}


def equation(h, i, w, width):
    return w-i == 3-offset(h) if h[0] == "L" else i+w == width-1-offset(h)


def rows_checked(rows, pinned=False):
    width = len(rows)
    assert {i for _, i, _, _ in rows} == {w for _, _, w, _ in rows} == set(range(width))
    demands = Counter(h for h, _, _, _ in rows)
    assert {(h, j) for h, _, _, j in rows} == {(h,j) for h,q in demands.items() for j in range(q)}
    assert all(type(i) is type(w) is type(j) is int and equation(h, i, w, width) for h,i,w,j in rows)
    assert not pinned or pins(width) <= rows
    COUNTS["allocation_row_entries"] += width
    return demands


def cap_rows(width):
    return {("L4", 2, 1, 0), ("L3", width+7, width+7, 0), ("L1", width+3, width+5, 0),
            ("L2", width+5, width+6, 0), ("L7", width+6, width+2, 0), ("L8", width+4, width-1, 0),
            ("H1", 6, width, 0), ("H2", 1, width+4, 0), ("H3", 3, width+1, 0), ("H4", 0, width+3, 0)}


def named(entry, rows, witnesses, d, b):
    h = entry["h"]
    profile = entry["profile"]
    m = 2*h + 2 + sum(map(sum, profile))
    labels = {"s:0": m-d, "s:1": 0, "s:2": m, "s:3": b}
    labels.update({branch: offset(role) if role[0] == "L" else m-offset(role)
                   for role, branch in entry["ports"].items()})
    for role, i, w, index in rows:
        parent = entry["ports"][role]
        child = f"l:{parent[2:]}:{index}"
        assert child not in labels and abs(h+3+i - labels[parent]) == h+w
        labels[child] = h+3+i
    assert len(witnesses) == 2
    for orientation in (0, 1):
        local, edges, seal = graph(profile if orientation == 0 else profile[::-1])
        values = labels if orientation == 0 else {reverse(v): i for v, i in labels.items()}
        assert set(values) == set(local) and sorted(values.values()) == list(range(m+1))
        assert len(edges) == m and len(local) == m+1 and seal == entry["graphs"][orientation]
        actual = [abs(values[v]-values[w]) for v,w in edges]
        replacements = {("s:0", "b:0:0"): "s:1", ("s:3", "b:3:0"): "s:2"}
        folded = [abs(values[replacements.get((v,w),v)] - values[w]) for v,w in edges]
        special = [(actual[j], folded[j]) for j, e in enumerate(edges) if tuple(e) in replacements]
        assert len(special) == 2 and special[0] == special[1][::-1]
        assert sorted(actual) == sorted(folded) == list(range(1,m+1))
        assert witnesses[orientation] == {"labels": values, "actual": actual, "folded": folded, "graph": seal}
        COUNTS["named_labelings"] += 1
        COUNTS["actual_differences"] += len(actual)
        COUNTS["folded_differences"] += len(folded)


def certificate(folder, entry):
    result, _ = read(folder / (entry["key"] + ".json"))
    raw, _ = read(folder / (entry["key"] + "-raw.json"), result["raw_sha256"])
    assert raw["entry"] == entry
    assert raw["old"] == result["source"] and raw["carry"] == result["carry"] and raw["fresh"] == result["fresh"]
    old, carry, fresh, final = (set(map(tuple, a)) for a in (raw["old"], raw["carry"], raw["fresh"], result["final"]))
    assert [len(a) for a in (old,carry,fresh,final)] == [len(a) for a in (raw["old"],raw["carry"],raw["fresh"],result["final"])]
    want, d, b = port_view(entry)
    t = want["L13"]
    assert old == rows_for(entry["arm"], t)
    rows_checked(old, True)
    q = entry["q"]
    assert want == restore_demand(entry["arm"], t, q)
    total = sum(q.values())
    n, s = divmod(total, 2)
    inherited = {(h,j):(i,w) for h,i,w,j in carry}
    assert len(inherited) == len(carry) == len(old)-2
    for h,i,w,j in old - pins(len(old)):
        x,y = inherited[moved(h,4),j]
        e_i, e_w = x-i-n, y-w-n+4
        assert -1 <= e_i <= s+1 and -1 <= e_w <= s+1
        assert e_i == e_w if h[0] == "L" else e_i+e_w == s
    assert Counter(h for h,_,_,_ in fresh) == (+Counter(q)) + Counter({"L7":1,"L8":1})
    assert {(h, j) for h, i, w, j in fresh if h in {"L7", "L8"}} == {("L7", 0), ("L8", 0)}
    joined = fresh | carry
    width = len(old) + total
    assert len(joined) == width and len(fresh) == total+2 and not fresh & carry
    rows_checked(joined, True)
    ordinary = {(moved(h,4),i+4,w,j) for h,i,w,j in joined-pins(width)}
    cap = cap_rows(width)
    assert not cap & ordinary and final == cap | ordinary
    assert set(map(tuple,result["cap_replacements"])) == {r for r in cap if r[0] in {"L7","L8"}}
    assert rows_checked(final) == +Counter(want)
    named(entry, final, result["named"], d, b)
    COUNTS["ordinary_carries"] += len(carry) + len(ordinary)
    COUNTS["indexed_replacements"] += 4
    COUNTS["positive_records"] += 1
    return carry


def custody():
    qualification, _ = read(RELEASE / "QUALIFIED.json")
    assert qualification.keys() == {"fixed", "stale", "interrupted"}
    frozen, freeze = read(RELEASE / "FREEZE.json")
    roster, _ = read(RELEASE / "ORIGINALS.json", frozen["originals"])
    for path, info in frozen["source"].items():
        read(BASE / "REGISTRATION.md" if path == "registration" else ROOT / path, info, parse=False)
        COUNTS["source_bindings"] += 1
    for path, info in frozen["runtime"].items():
        candidate = Path(path)
        read(candidate if candidate.is_absolute() else PORTABLE / path, info, parse=False)
        COUNTS["runtime_bindings"] += 1
    cfg = frozen["config"]
    assert cfg["fixed_registry"] == [176, 76] and cfg["correction_radius"] == 1
    assert cfg["commit"] == 512*1024**2
    assert sum(cfg[k]["events"] for k in ("science", "science_control")) <= 192_000_000
    assert sum(cfg[k]["input_mib"] for k in ("science", "science_control")) <= 128
    assert sum(cfg[k]["output_mib"] for k in ("science", "science_control")) <= 64
    receipts = {}
    for mode in ("fixed", "stale", "interrupted", "science"):
        folder = RELEASE / (mode + "-001")
        a, _ = read(folder / "archive.json", qualification.get(mode))
        assert (a["status"],a["mode"],a["freeze"]) == ("PASS", mode, freeze)
        assert a["creation_flags"] == 0x8040C and a["job_flags"] == 0x230C
        assert a["commit_caps"] == [cfg["commit"]]*2 and all(0<v<=cfg["commit"] for v in a["peak_commit"])
        member = a["startup_members"]
        assert member["reported_assigned"] == len(member["pids"]) == a["stats"]["lifetime"] == 1
        assert a["stats"]["active"] == 0 and a["process_times"]["end"] > a["process_times"]["born"] > 0
        control = cfg["science_control" if mode == "science" else "fixed_control"]
        ticks = a["process_times"]["user"] + a["process_times"]["kernel"]
        assert ticks / 10**7 + a["supervisor_cpu"] < control["cpu_seconds"] and a["wall_seconds"] < control["wall_seconds"]
        if mode == "stale":
            assert not (folder / "admission.json").exists() and "source identity" in a["worker_output"]
        else:
            admission, _ = read(folder / "admission.json")
            assert admission == {"mode":mode, "freeze":freeze, "originals":frozen["originals"], "pid":member["pids"][0]}
            observations, _ = read(folder / "native-admission-observations.json")
            last = observations[-1]
            assert last["list"] == member and last["in_job"] is True and last["exited"] is False
            assert last["counts"]["lifetime"] == last["counts"]["active"] == 1
            assert last["ticks"]["born"] == a["process_times"]["born"]
        if mode in {"fixed", "science"}:
            rec, _ = read(folder / "receipt.json", a["receipt"])
            assert rec["freeze"] == freeze and rec["status"] == "PASS"
            assert rec["bindings"].keys() == {f.name for f in folder.glob("*.json")} - {"receipt.json", "archive.json"}
            for name, info in rec["bindings"].items():
                read(folder / name, info, parse=False)
            limits = cfg[mode]
            assert rec["named_evaluations"] <= limits["named_evaluations"] and rec["events"] <= limits["events"]
            assert rec["input_bytes"] <= limits["input_mib"]*1024**2 and rec["output_bytes"] <= limits["output_mib"]*1024**2
            receipts[mode] = rec
        else:
            assert a["receipt"] is None and not (folder / "receipt.json").exists()
            if mode == "interrupted":
                assert read(folder / "unsealed.json")[0] == {"promoted":False}
    assert receipts["fixed"]["science_nodes"] == 0
    assert read(RELEASE / "PREPARATION.json")[0]["named_evaluations"] == 0
    assert read(RELEASE / "SCIENCE_WRAPPER.json")[0]["named_evaluations"] == 0
    for version in ("001", "002"):
        failed = BASE / (f"release-{version}-failed")
        prior_freeze, prior_seal = read(failed / "FREEZE.json")
        read(failed / "ORIGINALS.json", prior_freeze["originals"])
        names = {f.name for f in (failed / "source").glob("*.py")}
        assert names == {"coverage.py", "search.py", "run.py", "model.py", "supervisor.py"}
        for name in names:
            read(failed / "source" / name, prior_freeze["source"][f"research/d280_signed_rounding/{name}"], parse=False)
            COUNTS["failed_snapshot_source_bindings"] += 1
        failure, _ = read(failed / "fixed-001/supervisor-failure.json")
        admission, _ = read(failed / "fixed-001/admission.json")
        assert failure["status"] == "FAILED" and failure["freeze"] == admission["freeze"] == prior_seal
        assert admission["mode"] == "fixed" and admission["originals"] == prior_freeze["originals"]
        assert not (failed / "fixed-001/receipt.json").exists()
        if version == "002":
            samples, _ = read(failed / "fixed-001/native-admission-observations.json")
            assert len(samples) == 10 and all(x["counts"]["active"] == x["counts"]["lifetime"] == 2 for x in samples)
            assert all(x["list"]["reported_assigned"] == len(x["list"]["pids"]) == 2 and admission["pid"] in x["list"]["pids"] for x in samples)
        COUNTS["failed_native_attempts"] += 1
    return roster, receipts, cfg


def simple_status(entry):
    q = entry["q"]
    width = 10+entry["t"] + sum(q.values())
    # The retained four highs contribute an even total-width change; the
    # removed and returning low designations have equal moment parity.
    moment = sum(v*((3-offset(k)) if k[0] == "L" else (width-1-offset(k))) for k,v in q.items())
    if not (q["L3"] and q["L4"]) or moment % 2:
        return "ANALYTICAL_ANCHOR_OR_MOMENT"
    if entry["arm"] == "standard" and q == (dict.fromkeys(HOSTS, 1) | {"H1":2,"H3":2}):
        return "SYMBOLIC_LITERAL"
    return None


def registered(roster):
    expected = {}
    for word in product((0, 1, 2), repeat=8):
        shape = (word.count(0), word.count(2))
        if shape not in {(1,0),(0,1),(0,2)}:
            continue
        for arm,t in product(UNIT, (1,2)):
            tag = f"{arm}-{t}-{sum(word)}-" + "".join(map(str, word))
            expected[tag] = (arm,t,sum(word),dict(zip(HOSTS,word,strict=True)))
    entries={e["key"]:e for e in roster["cases"]}
    assert entries.keys() == expected.keys() and len(entries) == len(roster["cases"]) == 176
    eligible = Counter()
    for key,entry in entries.items():
        arm,t,total,q = expected[key]
        assert (entry["arm"],entry["t"],entry["total"],entry["q"]) == (arm,t,total,q)
        want, _, _ = port_view(entry)
        assert want == restore_demand(arm,t,q) and len(graph(entry["profile"])[0]) <= 61
        assert entry["eligible"] is (simple_status(entry) != "ANALYTICAL_ANCHOR_OR_MOMENT")
        if entry["eligible"]:
            eligible[total] += 1
    assert eligible == {7:12,9:16,10:48}
    return entries


def carry_traces(traces, engine, dispositions, cfg, axis):
    groups = {k.rsplit("-",1)[0] for k in dispositions}
    assert groups == traces.keys() and len(groups) == engine["carry_traversals"] <= 12
    assert sum(engine["per_key"].values()) == engine["residual_nodes"]
    assert engine["per_key"].keys() <= dispositions.keys()
    assert all(0 <= v <= cfg["per_key"] for v in engine["per_key"].values())
    assert engine["carry_nodes"] <= cfg["carry"] and engine["invocations"] <= cfg["invocations"]
    assert engine["residual_nodes"] <= cfg["residual"]
    archived = {}
    for name,tr in traces.items():
        arm, t, total = name.split("-")
        old = rows_for(arm,int(t))
        total = int(total)
        width = len(old)+total
        n,s = divmod(total,2)
        need = len(old)-2
        assert tr["axis"] == axis and tr["frame"] == need and len(tr["corrections"]) % need == 0
        rows = sorted(old-pins(len(old)),key=lambda r:r[axis])
        choices = tr["corrections"]
        full, vacancies = set(), set()
        # Check previously archived carries only. No unprinted branch is visited.
        for start in range(0,len(choices),need):
            carried = set()
            for code,(h,i,w,j) in zip(choices[start:start+need],rows,strict=True):
                adjustment = ord(code)-49
                assert -1 <= adjustment <= s+1
                other = adjustment if h[0]=="L" else s-adjustment
                ei, ew = (adjustment,other) if axis==1 else (other,adjustment)
                x,y = i+n+ei,w+n-4+ew
                assert 0<=x<width and 0<=y<width and x not in {2,width-1} and y not in {1,width-1}
                assert equation(moved(h,4),x,y,width)
                carried.add((moved(h,4),x,y,j))
            I = frozenset(i for _,i,_,_ in carried)
            W = frozenset(w for _,_,w,_ in carried)
            immutable = frozenset(carried)
            assert len(I) == len(W) == len(immutable) == need and immutable not in full
            full.add(immutable)
            vacancies.add((I,W))
        assert len(vacancies) == tr["distinct_vacancies"]
        archived[name] = full
        COUNTS["archived_carries_checked"] += len(full)
        COUNTS["archived_vacancies_checked"] += len(vacancies)
    return archived


def main():
    roster, receipts, cfg = custody()
    entries = registered(roster)
    fixed = RELEASE / "fixed-001"
    science = RELEASE / "science-001"
    assert [e["key"] for e in roster["fixed"]] == ["literal-1", "literal-2", "literal-5", "literal-57"]
    for entry in roster["fixed"] + [roster["odd"]]:
        certificate(fixed, entry)
    empty = roster["zero"]
    want, d, b = port_view(empty)
    assert set(want.values()) == {0} and len(graph(empty["profile"])[0]) == 31
    zero, _ = read(fixed / "zero-skeleton.json")
    assert zero["entry"] == empty
    named(empty, set(), zero["named"], d, b)
    coverage, _ = read(science / "coverage.json")
    primary, _ = read(science / "primary-dispositions.json")
    secondary, _ = read(science / "independent-dispositions.json")
    assert coverage["status"].keys() == entries.keys()
    assert {k for k,e in entries.items() if simple_status(e) is None} == primary.keys()
    assert {k for k,v in primary.items() if v != "POSITIVE"} == secondary.keys()
    assert set(primary.values()) | set(secondary.values()) <= {"POSITIVE", "EXHAUSTED", "INCOMPLETE"}
    saved = {}
    for axis, tag, result in ((1,"primary",primary),(2,"independent",secondary)):
        traces, _ = read(science / (tag + "-carries.json"))
        saved[axis] = carry_traces(traces, receipts["science"][tag], result, cfg["engines"][axis-1], axis)
    statuses = Counter()
    witnesses = set()
    for key,entry in entries.items():
        status = simple_status(entry)
        if status is None:
            a,b = primary[key],secondary.get(key)
            assert (a,b) != ("EXHAUSTED", "POSITIVE")
            if "POSITIVE" in (a,b):
                status = "COMPUTED_POSITIVE"
                choice = certificate(science, entry)
                assert frozenset(choice) in saved[1 if a=="POSITIVE" else 2][key.rsplit("-",1)[0]]
                witnesses.add(key)
            elif a==b=="EXHAUSTED":
                status = "JOINTLY_EXHAUSTED"
                group = key.rsplit("-",1)[0]
                assert saved[1][group] == saved[2][group]
            else:
                status = "INCOMPLETE"
        assert status == coverage["status"][key]
        statuses[status] += 1
    assert witnesses == {f.name[:-9] for f in science.glob("*-raw.json")}
    assert statuses == coverage["census"] == receipts["science"]["census"]
    assert receipts["fixed"]["named_evaluations"] == 12
    assert receipts["science"]["named_evaluations"] == 2*len(witnesses)
    assert COUNTS["named_labelings"] == 12 + 2*len(witnesses)
    result = {"status":"PASS", "registry":len(entries), "eligible":76, "dispositions": statuses,
              "protected_checker_calls":0, "search_nodes":0,
              "exhaustion_limit":"Compared independent archived complete-carry sets and recorded engine statuses. Did not rerun residual traversals.",
              "historical_limit":"Verified five stored source snapshots per failed run. Did not re-execute Windows lifecycle.",
              **COUNTS, "cpu_seconds":process_time()-START_CPU,"wall_seconds":perf_counter()-START_WALL}
    out = json.dumps(result, indent=2, sort_keys=True) + "\n"
    size = len(out.encode())
    assert size < 8192
    with (BASE / "ARCHIVE_AUDIT.json").open("x", encoding="utf-8", newline="\n") as file:
        file.write(out)
    print(out, end="")


if __name__ == "__main__":
    main()
