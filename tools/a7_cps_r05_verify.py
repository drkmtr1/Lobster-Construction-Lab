"""Verify only the immutable R05 portable certificates, using no producer code."""
import argparse
from collections import Counter
import hashlib
from itertools import accumulate, product
import json
from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lcl.model import graph_digest
from lcl.verify import verify_certificate, verify_graph


EXPECTED = "93317bf275ff60b7251d7b2312685fdc638a8b8e80dc67e38f75523328d2033d"
RUN = "b83105ec-5c9a-4296-ba24-6935af393923"
NAME = "A7-CPS-R05-Mathematical-Evidence-Review.zip"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return sha(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def edges(rows):
    return {tuple(sorted(e)) for e in rows}


def validate_core(core):
    require(verify_graph(core)["valid"], "Invalid retained marked core")
    degree = Counter(v for row in core["edges"] for v in row)
    interior = {v for v in core["vertices"] if degree[v] > 1}
    subdeg = Counter(v for e in core["edges"] if set(e) <= interior for v in e)
    require(max(subdeg.values(), default=0) <= 2, "Noncaterpillar marked core")
    return "branched" if max(degree.values(), default=0) > 2 else "path"


class Layout:
    def __init__(self, core, spec):
        self.core, self.spec = core, spec
        self.slots = spec["slots"]
        self.n = len(self.slots)
        self.core_slots = {s["host"]: i for i, s in enumerate(self.slots) if s["kind"] == "core"}
        require(set(self.core_slots) == set(core["vertices"])
                and len(self.core_slots) == sum(s["kind"] == "core" for s in self.slots), "Core slot identity")
        require(all(s["kind"] in ("core", "leaf") and s["host"] in self.core_slots for s in self.slots),
                "Bad slot kind or host")
        self.leaves = set(range(self.n)) - set(self.core_slots.values())
        expected = [(self.core_slots[u], self.core_slots[v]) for u, v in core["edges"]]
        expected += [(j, self.core_slots[self.slots[j]["host"]]) for j in self.leaves]
        owners = spec["edges"]
        require(len(owners) == len(expected) and all(type(a) is type(b) is int and 0 <= a < b < self.n
                for a, b in owners) and edges(owners) == edges(expected), "Wrong actual edge-block ownership")
        self.rows = [(a, b, next(iter({a, b} & self.leaves), None)) for a, b in owners]

    def check(self, widths, *, direction=False):
        require(len(widths) == self.n and all(type(w) is int and w >= 0 for w in widths)
                and all(widths[j] == int(not direction) for j in self.core_slots.values()), "Invalid slot widths")
        start = tuple(accumulate(widths, initial=0))
        lengths = [widths[j] if j is not None else int(not direction) for _, _, j in self.rows]
        boundaries = tuple(accumulate(lengths, initial=0))
        require(all(start[b]-start[a+1] == want for (a, b, _), want in zip(self.rows, boundaries)),
                "Prefix-width and edge-block sums disagree")
        quota = dict.fromkeys(self.core["vertices"], 0)
        for j in self.leaves:
            quota[self.slots[j]["host"]] += widths[j]
        if not direction:
            self.materialize(widths, start)
        return quota

    def materialize(self, widths, starts):
        label = {v: starts[j] for v, j in self.core_slots.items()}
        actual = [tuple(e) for e in self.core["edges"]]
        for j in sorted(self.leaves):
            for offset in range(widths[j]):
                name = f"@{j}:{offset}"
                require(name not in label, "Synthetic verification name collision")
                label[name] = starts[j]+offset
                actual.append((self.slots[j]["host"],name))
        graph = dict(vertices=list(label), edges=actual)
        require(verify_certificate(graph, label, graph_digest(graph))["valid"], "Named baseline palettes")
        degree = Counter(v for e in actual for v in e)
        require({v for v in label if degree[v] > 1} == set(self.core_slots), "Marked core changed")
        require(edges(e for e in actual if set(e) <= self.core_slots.keys()) == edges(self.core["edges"]),
                "Actual named core edges changed")


def unit(n, j):
    return [int(i == j) for i in range(n)]


def plus(base, vectors, coefficients):
    require(len(coefficients) == len(vectors) and all(type(i) is int and i >= 0 for i in coefficients),
            "Invalid baseline coefficients")
    return [w+sum(c*v[j] for c,v in zip(coefficients,vectors,strict=True)) for j,w in enumerate(base)]


def projection(core, support, counts):
    return dict.fromkeys(core["vertices"], 0) | dict(zip(support, counts, strict=True))


def verify(archive):
    raw = archive.read_bytes()
    require(sha(raw) == EXPECTED, "Wrong package identity")
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) == 7 and all("/" not in n and "\\" not in n and ":" not in n
                and n not in (".","..") for n in names), "Unsafe archive inventory")
        manifest = json.loads(z.read("manifest.json"))
        require(set(names) == {"manifest.json", *manifest} and len(manifest) == 6 and z.testzip() is None,
                "Wrong or corrupt package inventory")
        for n, identity in manifest.items():
            b = z.read(n)
            require(identity == dict(sha256=sha(b),bytes=len(b)), f"Member identity mismatch: {n}")
        data = json.loads(z.read("certificates.json"))
    require(data["run_id"] == RUN and data["producer_release"] == "0.8.0", "Wrong producer provenance")
    layouts, cores, types, info = {}, {}, {}, {}
    counts = Counter()
    for key, r in data["templates"].items():
        t, core = r["template"], r["core"]
        h = r["core_sha256"]
        require(canonical(t) == key and canonical(core) == h, "Bound template or core identity mismatch")
        types[h] = validate_core(core)
        cores[h] = core
        model = Layout(core,t)
        base = model.check(t["base"])
        directions = [model.check(d,direction=True) for d in t["directions"]]
        require(base == t["domain"]["base_quota"] and directions == t["domain"]["quota_directions"]
                and all(sum(q.values()) > 0 for q in directions), "Quota projection mismatch")
        axes = {u:min(d[u] for d in directions if d[u] == sum(d.values()))
                for u in core["vertices"] if any(d[u] == sum(d.values()) for d in directions)}
        recorded = t["domain"]["axis_generators"]
        require({u:a["step"] for u,a in recorded.items()} == axes
                and t["domain"]["free_axes"] == len(axes)
                and all(directions[a["direction"]][u] == sum(directions[a["direction"]].values()) == a["step"]
                        for u,a in recorded.items()), "Invalid pure-axis pointer")
        counts["template_baselines"] += 1
        counts["homogeneous_directions"] += len(directions)
        layouts[key] = (model,base,directions,axes)
        info[key] = dict(job=r["job"],core_sha256=h)
    domains=[]
    keys=set()
    for claim in data["claims"]:
        support=claim["support"]
        require(len(set(support)) == len(support)
                and (claim["job"],frozenset(support)) not in keys, "Duplicate physical support")
        keys.add((claim["job"],frozenset(support)))
        cells=claim.get("cells",[])
        ids=sorted({c["template_sha256"] for c in cells} if cells else {claim["template_sha256"]})
        core_hash=info[ids[0]]["core_sha256"]
        core=cores[core_hash]
        require(set(support)<=set(core["vertices"])
                and all(info[k] == dict(job=claim["job"],core_sha256=core_hash) for k in ids),
                "Cross-job or changed physical core")
        units={}
        if claim["method"] == "parity-cells":
            require(claim["reported"] and len(cells)==2**len(support), "Incorrect parity domain declaration")
            seen=set()
            for c in cells:
                bits=tuple(c["parity"])
                require(len(bits)==len(support) and all(type(b) is int for b in bits) and bits not in seen,
                        "Invalid parity cell identity")
                seen.add(bits)
                model,_,_,_=layouts[c["template_sha256"]]
                t=model.spec
                w=plus(t["base"],t["directions"],c["baseline_coefficients"])
                require(w==c["baseline_widths"] and model.check(w)==projection(core,support,[2-b for b in bits]),
                        "Wrong materialized parity baseline")
                require(set(c["plus_two_pumps"])==set(support),"Missing pure +2 axis")
                for u,p in c["plus_two_pumps"].items():
                    k,a=p["direction"],p["multiplier"]
                    require(type(k) is int and 0<=k<len(t["directions"]) and type(a) is int and a>0,
                            "Invalid +2 direction pointer")
                    require(model.check([a*x for x in t["directions"][k]],direction=True)==projection(core,[u],[2]),
                            "Not a pure +2 direction")
                counts["parity_cells"]+=1
            require(seen==set(product((0,1),repeat=len(support))), "Incomplete parity domain")
        else:
            require(claim["method"]=="unit-slots" and not claim["reported"], "Unexpected domain method")
            model=layouts[ids[0]][0]
            require(model.check(claim["baseline_widths"])==projection(core,support,[1]*len(support)),
                    "Wrong support baseline")
            require(set(claim["unit_slots"])==set(support),"Wrong unit axis support")
            for u,j in claim["unit_slots"].items():
                require(j in model.leaves and model.check(unit(model.n,j),direction=True)==projection(core,[u],[1]),
                        "Invalid explicit unit slot")
            counts["additional_unit_baselines"]+=1
        # Establish a concrete literal zero slot at each supported name where the
        # one-template proof has a minimal all-ones baseline.
        if len(ids)==1:
            model=layouts[ids[0]][0]
            for j in sorted(model.leaves):
                u=model.slots[j]["host"]
                if u in support and all((a<j<b)==any(leaf==j for _,_,leaf in model.rows[:i])
                                        for i,(a,b,_) in enumerate(model.rows)):
                    units.setdefault(u,j)
        counts[types[core_hash]+"_domains"]+=1
        domains.append(dict(job=claim["job"],core_sha256=core_hash,core_kind=types[core_hash],
                            positive_hosts=support,all_other_marked_quotas=0,method=claim["method"],
                            parity_cells=len(cells),template_sha256s=ids,independent_unit_slots=units))
    selector=data["job12_compact_selector"]
    xyz=data["job12_xyz_hosts"]
    boxes=[]
    for row in selector:
        tid=row["template_sha256"]
        _,b,_,a=layouts[tid]
        require(info[tid]["job"]==12 and b==dict.fromkeys(b,0)|dict(zip(xyz,row["base"],strict=True))
                and [a[u] for u in xyz]==row["steps"],"Unbound complementary template box")
        boxes.append((row["base"],row["steps"]))
    require(boxes==[([1,1,1],[1,1,2]),([2,1,2],[1,1,2]),([1,1,2],[2,1,1])], "Unexpected Job 12 selector")
    require((len(layouts),len(domains),counts["parity_cells"],counts["branched_domains"],counts["path_domains"],
             counts["additional_unit_baselines"])==(21,20,216,9,11,1),"Retained scope counts")
    return dict(archive_sha256=EXPECTED,archive_bytes=len(raw),manifest=manifest,producer_run=RUN,producer_release="v0.8.0",
                producer_release_field=data["producer_release"],producer_scope=data["scope"],
                producer_reported_part_identities=data["parts"],counts=dict(counts),
                cores=cores,domains=domains,job12_roles=xyz,job12_retained_selector=selector)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    result=verify(args.archive)
    if args.out:
        with args.out.open("x",encoding="utf-8",newline="\n") as f:
            json.dump(result,f,ensure_ascii=False,indent=2,sort_keys=True)
            f.write("\n")
    print(json.dumps(result["counts"],sort_keys=True))
