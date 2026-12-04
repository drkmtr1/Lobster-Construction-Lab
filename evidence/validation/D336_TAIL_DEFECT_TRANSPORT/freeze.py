"""Freeze the prescribed original roster first, then materialize two exact seeds."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import HERE, ROOT, checker, digest, load, require, save, seed


def graph(names, edges):
    return {"vertices": names, "edges": [list(pair) for pair in edges]}


def bouquet(k):
    centers, leaves = [f"b:{j}" for j in range(k)], [f"l:{j}" for j in range(k)]
    return graph(["z", *centers, *leaves], [("z", u) for u in centers]+list(zip(centers, leaves, strict=True)))


def profile_graph(profile):
    ns = [f"p{i}" for i in range(len(profile))]
    es = list(zip(ns, ns[1:]))
    for i, section in enumerate(profile):
        for j, q in enumerate(section):
            center = f"{'b' if q else 'd'}:{i}:{j}"
            ns.append(center)
            es.append((f"p{i}", center))
            for k in range(q):
                leaf = f"l:{i}:{j}:{k}"
                ns.append(leaf)
                es.append((center, leaf))
    return graph(ns, es)


def section_reverse(name, n):
    if name.startswith("p"):
        return f"p{n-1-int(name[1:])}"
    kind, i, *local = name.split(":")
    return ":".join((kind, str(n-1-int(i)), *local))


def original_row(key, g, backward, mapping, ref, validate):
    fwd, rev = validate.verify_graph(g), validate.verify_graph(backward)
    require(fwd["valid"] and rev["valid"], f"INVALID_ORIGINAL {key}")
    require(set(mapping) == set(g["vertices"]) and set(mapping.values()) == set(backward["vertices"])
            and len(mapping) == len(backward["vertices"]), f"INVALID_REVERSAL {key}")
    require({tuple(sorted((mapping[x], mapping[y]))) for x, y in g["edges"]} ==
            {tuple(sorted(e)) for e in backward["edges"]}, f"REVERSAL_INCIDENCE {key}")
    return {"id": key, "original": g, "reverse": backward, "reversal": mapping, "source": ref,
            "digest": fwd["graph_digest"], "reverse_digest": rev["graph_digest"], "order": fwd["n"]}


def roster():
    v = checker()
    u3row = load(ROOT/"evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/ORIGINALS.json")["rows"][0]
    require(u3row["id"] == "S1", "STALE_U3")
    u5row = next(row for row in load(ROOT/"evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/ORIGINALS.json")["rows"]
                 if row["id"] == "U5")
    u4 = bouquet(4)
    cs = graph(["p0","p1","p2","p3","p4","v","L0","L4","Lv"],
               [("p0","p1"),("p1","p2"),("p2","p3"),("p3","p4"),("p2","v"),("p0","L0"),("p4","L4"),("v","Lv")])
    cmap = {**{f"p{i}":f"p{4-i}" for i in range(5)}, "v":"v","L0":"L4","L4":"L0","Lv":"Lv"}
    result = [
        original_row("U3", u3row["original"], u3row["reverse"], u3row["reversal_map"], "D332 S1", v),
        original_row("U4", u4, u4, {x: x for x in u4["vertices"]}, "D336 prescribed four-arm bouquet", v),
        original_row("U5", u5row["original"], u5row["reverse"], u5row["reversal_map"], "D331 U5", v),
        original_row("C", cs, cs, cmap, "D321 Control C", v),
    ]
    profiles = [[[1],[2],[],[1,0]], [[2],[0],[1],[0]], [[1,1],[],[2]], [[0],[1,2],[0]]]
    for j, profile in enumerate(profiles, 5):
        g, reverse = profile_graph(profile), profile_graph(profile[::-1])
        mapping = {name: section_reverse(name, len(profile)) for name in g["vertices"]}
        item = original_row(f"P{j}", g, reverse, mapping, f"D336 physical profile {j}", v)
        item["sections"] = profile
        result.append(item)
    require(tuple(x["order"] for x in result) == (7,9,11,9,12,11,10,10), "INCORRECT_REGISTERED_ORDERS")
    return result


def main():
    originals = HERE/"ORIGINALS.json"
    if sys.argv[1:] == ["graphs"]:
        save(originals, {"schema":1, "rows":roster()})
    elif sys.argv[1:] == ["seeds"]:
        require(load(originals) == {"schema":1, "rows":roster()}, "ORIGINAL_FREEZE_MISMATCH")
        rows = [{"id":row["id"], "digest":row["digest"],
                 "directions":[seed(row["original"], orient) for orient in (False,True)]}
                for row in load(originals)["rows"]]
        save(HERE/"SEEDS.json", {"originals_sha256":digest(originals), "rows":rows})
    else:
        raise ValueError("expected graph freeze or subsequent seed freeze")


if __name__ == "__main__":
    main()
