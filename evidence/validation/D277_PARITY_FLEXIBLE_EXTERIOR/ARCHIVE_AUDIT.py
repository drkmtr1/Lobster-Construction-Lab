"""Independent replay of sealed D277 arithmetic, with no LCL imports or solver."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

BASE = Path(__file__).resolve().parent
RUN = BASE / "qualification-001"
FIXED = RUN / "fixed-001"
TOTAL = Counter()
CPU, WALL = process_time(), perf_counter()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return sha256(value).hexdigest()


def read(path, expected=None, size=None):
    raw = path.read_bytes()
    TOTAL["read_bytes"] += len(raw)
    assert TOTAL["read_bytes"] < 16 * 1024**2
    if expected is not None:
        assert digest(raw) == expected, path
        TOTAL["sha256_seals"] += 1
    assert size is None or len(raw) == size, path
    return json.loads(raw)


def row_audit(rows, anchored):
    counts = Counter(h for h, _, _, _ in rows)
    f = len(rows)
    assert sorted(x for _, x, _, _ in rows) == sorted(y for _, _, y, _ in rows) == list(range(f))
    assert {(h, e) for h, _, _, e in rows} == {(h, e) for h, count in counts.items() for e in range(count)}
    for h, x, y, e in rows:
        assert all(type(v) is int for v in (x, y, e))
        k = int(h[1:])
        assert h[0] in "LH" and k > 0
        assert (y - x == 3 - k) if h[0] == "L" else (x + y == f - 1 - k)
    if anchored:
        assert {("L4", 2, 1, 0), ("L3", f - 1, f - 1, 0)} <= {tuple(r) for r in rows}
    TOTAL["raw_rows"] += f
    return counts


def restore(old, evidence, a, is_return, quota):
    rows, replacements = evidence["rows"], evidence["replacements"]
    n, remainder = divmod(len(rows) - len(old), 2)
    assert not remainder and n == a*quota
    actual = row_audit(rows, is_return)
    carried = {(h[0] + str(int(h[1:])+a), x+n, y+n-a, e)
               for h, x, y, e in old if (h,e) not in {("L3",0),("L4",0)}}
    replaced = {tuple(row) for row in replacements}
    assert len(replacements) == len(replaced) == 2
    assert {(h,e) for h, _, _, e in replaced} == {(f"L{a+3}",0),(f"L{a+4}",0)}
    assert not carried & replaced and len(carried) == evidence["ordinary_count"] == len(old)-2
    present = {tuple(row) for row in rows}
    assert carried | replaced <= present
    fresh = present - carried - replaced
    assert Counter(h for h,_,_,_ in fresh) == {f"{tag}{k}":quota for k in range(1,a+1) for tag in "LH"}
    expected = Counter({h[0]+str(int(h[1:])+a):v for h,v in Counter(r[0] for r in old).items()})
    expected.update(Counter(h for h,_,_,_ in fresh))
    assert actual == expected
    TOTAL["ordinary_carries"] += len(carried)
    TOTAL["indexed_replacements"] += len(replaced)
    TOTAL["return_stages" if is_return else "cap_stages"] += 1
    return rows


def graph(profile):
    spine = [f"s:{s}" for s in range(4)]
    roles = {v: {"kind": "spine", "section": s} for s, v in enumerate(spine)}
    edges = [list(edge) for edge in zip(spine[:-1], spine[1:], strict=True)]
    for s, section in enumerate(profile):
        for branch, quota in enumerate(section):
            center = f"b:{s}:{branch}"
            roles[center] = {"kind": "branch", "section": s, "branch": branch}
            edges.append([spine[s], center])
            for index in range(quota):
                leaf = f"l:{s}:{branch}:{index}"
                roles[leaf] = {"kind": "leaf", "section": s, "branch": branch, "leaf": index}
                edges.append([center, leaf])
    body = {"profile": profile, "spine": spine, "roles": roles, "vertices": sorted(roles),
            "edges": sorted(sorted(e) for e in edges)}
    return roles, edges, digest(canonical(body))


def reverse(label):
    kind, s, *rest = label.split(":")
    return ":".join([kind, str(3-int(s)), *rest])


def label_audit(record, data, rows, h):
    profile, ports = record["profile"], record["ports"]
    m = 2*h+2+len(rows)
    labels = {"s:0": m-h+4, "s:1": 0, "s:2": m, "s:3": h+2}
    free = [p for p in range(1,h) if p not in (3,h-4,h-1)]
    left = ("H3", f"L{h-4}")
    right = (f"H{h-1}",f"L{h}",f"L{h+1}",*(f"{tag}{k}" for k in free for tag in "LH"))
    actual = {r:f"b:{s}:{k}" for s, roles in enumerate((("L3",), left, right, (f"L{h-1}",))) for k,r in enumerate(roles)}
    assert ports == actual
    for r, name in ports.items():
        k = int(r[1:])
        labels[name] = k if r[0] == "L" else m-k
    for r,x,y,e in rows:
        name = ports[r]
        leaf = f"l:{name[2:]}:{e}"
        assert leaf not in labels and abs(h+3+x-labels[name]) == h+y
        labels[leaf] = h+3+x
    for j, (p, lmap) in enumerate(((profile,labels), (profile[::-1],{reverse(k):v for k,v in labels.items()}))):
        roles, edges, identity = graph(p)
        named = data["named"][j]
        assert len(edges) == m and set(lmap) == set(roles) and sorted(lmap.values()) == list(range(m+1))
        assert named["labels"] == lmap and named["graph_digest"] == record["digests"][j] == identity
        fold = [e if e not in (["s:0","b:0:0"], ["s:3","b:3:0"])
                else [f"s:{1 if e[0]=='s:0' else 2}",e[1]] for e in edges]
        for k, walk in enumerate((edges,fold)):
            values = [abs(lmap[u]-lmap[v]) for u,v in walk]
            evidence = named["spectra"][k]
            assert sorted(values) == list(range(1,m+1)) and values == evidence["differences"]
            assert digest(canonical([lmap,sorted(sorted(e) for e in walk)])) == evidence["digest"]
            TOTAL["original_differences" if not k else "folded_differences"] += len(values)
        TOTAL["named_labelings"] += 1


def main():
    qualified = read(RUN/"QUALIFIED.json")
    assert set(qualified) == {"fixed","interrupted","stale"}
    archives = {mode:read(RUN/(mode+"-001")/"archive.json",seal) for mode,seal in qualified.items()}
    expected = archives["fixed"]["freeze"]
    assert all(doc["mode"]==mode and doc["status"]=="PASS" and doc["freeze"]==expected
               for mode,doc in archives.items())
    freeze = read(RUN/"FREEZE.json",expected)
    records = read(RUN/"ORIGINALS.json",freeze["originals"])
    gate = read(FIXED/"admission.json")
    assert gate["member"] == {"reported_assigned":1, "pids":[gate["pid"]]}
    assert gate["freeze"] == expected and gate["originals"] == freeze["originals"]
    receipt = read(FIXED/"receipt.json",archives["fixed"]["receipt"])
    assert receipt["science_nodes"] == 0 and receipt["named_evaluations"] == 28
    seal = receipt["records"]["fixed"]
    results = read(FIXED/"fixed.json",seal["sha256"],seal["bytes"])
    assert len(records) == len(results["named"]) == 14 == receipt["fixtures"]
    assert not (RUN/"stale-001"/"admission.json").exists()
    interrupted = RUN/"interrupted-001"
    assert not (interrupted/"receipt.json").exists()
    assert read(interrupted/"unsealed.json",archives["interrupted"]["candidate"]) == {"state":"raw-only","promoted":False}
    for record, data in zip(records,results["named"],strict=True):
        case = record["case"]
        assert case == data["case"]
        raw = read(FIXED/(case+"-raw.json"),data["raw_sha256"])
        assert raw == {k:v for k,v in data.items() if k not in {"named","raw_sha256"}}
        mode = record["core"]
        incoming = raw["incoming"]
        counts = row_audit(incoming, True)
        TOTAL["incoming_rows"] += len(incoming)
        if mode == "seven":
            assert counts == {h: 1 for h in ("L1","L2","L3","L4","L5","L6","H2","H3","H4")} | {
                "L1":record["q"],"L4":record["t"]}
        elif mode == "333":
            assert counts == {h: 1 for h in ("L1","L2","L3","L4","L5","L6","H2","H3","H4")} | {
                "L4":2,"L5":3,"L6":3,"H4":3}
        else:
            assert mode == "midpoint"
            assert counts == {h: 1 for h in ("L1","L2","L3","L4","L5","L6","L7","H1","H3","H4","H5")} | {
                "L2":11,"L5":2}
        old = incoming
        returns = raw["returns"]
        assert len(returns) == {"seven":1, "333":2, "midpoint":0}[mode]
        for j, stage in enumerate(returns):
            old = restore(old,stage,4,True,j+1)
        capped = restore(old,raw["cap"],6 if mode=="midpoint" else 4,False,1)
        final = raw["final"]
        counts = row_audit(final,False)
        r = (record["profile"][0][0]-1)//2
        assert {tuple(row) for row in final} == {(h,x+r,y+r,e) for h,x,y,e in capped} | {
            ("L3",x,x,i+1) for i,x in enumerate([*range(r),*range(len(capped)+r,len(capped)+2*r)])}
        assert counts == {h:record["profile"][int(s)][int(j)] for h,(_,s,j) in
                          ((h,p.split(":")) for h,p in record["ports"].items())}
        h = (len(record["profile"][1]) + len(record["profile"][2])+3)//2
        label_audit(record,data,final,h)
        TOTAL["final_rows"] += len(final)
    adverse = results["adverse"]
    odd, even = adverse["odd_and_even_gaps"]
    row_audit(odd, True)
    row_audit(even, True)
    assert len(odd)%2 and not len(even)%2
    restore(odd,adverse["odd_transport"],4,True,1)
    assert row_audit(adverse["even_g8"],True) == {h:3 for h,_,_,_ in even}|{"L4":2}
    result = {"status":"PASS", "scope":"independent archived original/reversal, raw allocations, joins and seals",
              "checker_calls":0, "science_nodes":0, **TOTAL,
              "cpu_seconds":process_time()-CPU, "wall_seconds":perf_counter()-WALL}
    with (BASE/"ARCHIVE_AUDIT.json").open("x",encoding="utf-8",newline="\n") as out:
        print(json.dumps(result,indent=2,sort_keys=True),file=out)
    print(json.dumps(result,sort_keys=True))


if __name__ == "__main__":
    main()
