"""Named-original registration. This module never labels research originals."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUOTAS = {
    "Q7": (1,0,0,0,1,2,2,1),
    "Q8a": (1,0,1,0,1,2,2,1),
    "Q8b": (1,0,0,0,1,3,2,1),
    "Q9": (1,0,1,0,1,3,2,1),
}
GRAPH_REVIEW = {
    "A-Q7": "5b64794cd1cafb6bcb83067893ed6158c263d10cbae5d7ca5f4f3621d587df1c",
    "A-Q8a": "6db5be741966fafea529c35a8149ce1a85875d0f3ccc210a133ca07b4a6f32f4",
    "A-Q8b": "91ec8a81f56a0985be72c5cbea9097990492b4a0503ed8fdcf5d41c73f57bbf0",
    "A-Q9": "3405bcffe4a1419dbea0ac93990e95fe053d02ac21dcdb5164061c2b1840b867",
    "B-Q7": "6b3c1cedb263a825d1a7408bf03bc90a37b54cc98d2e3298d00e2904ed5bd1ac",
    "B-Q8a": "d7a092e9734697bfffc9a1d96f24a43ad0b768113ea962860b2018ea8b106f0f",
    "B-Q8b": "9ece3f82aba0241c494099237cb4523f63b1db127989d31ab14bc8a1b07f04ad",
    "B-Q9": "45c377583b1ba6f9b8822b01f973faaaf8cc3fc33fe7a46a3d8c7ba42baee12a",
    "C-Q10a": "a2d0ee5139641eb102dd26313a5897bb95e554d64c257e1fd5d02b6bfa08a450",
    "C-Q10b": "eb2f607f0a033e9f54de0c1752eb34bce97bdef13cb5383624d6a34238f58866",
}


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sorted_edges(edges):
    return sorted(sorted(edge) for edge in edges)


def original(case, spine, attachments, quotas):
    core_edges = sorted_edges([*zip(spine, spine[1:]), *attachments.items()])
    leaves = {u: [f"l:{u}:{i}" for i in range(q)] for u, q in quotas.items()}
    edges = sorted_edges([*core_edges, *((u, x) for u, xs in leaves.items() for x in xs)])
    vertices = sorted(set(quotas).union(*leaves.values()))
    physical = {"case": case, "spine": spine, "core_edges": core_edges, "edges": edges, "quotas": quotas}
    graph = {"schema_version": 1, "vertices": vertices, "edges": edges, "spine": spine}
    return {"physical": physical, "digest": hashlib.sha256(encoded(physical)).hexdigest(),
            "graph": graph, "leaves": leaves,
            "independent_graph_sha256": hashlib.sha256(encoded({"vertices": vertices, "edges": edges}) + b"\n").hexdigest()}


def records():
    for family, attach in (("A", ("p2","p2","p2")), ("B", ("p1","p2","p3"))):
        spine = [f"p{i}" for i in range(5)]
        attachments = dict(zip(("b1","b2","b3"), attach, strict=True))
        for name, quotas in QUOTAS.items():
            yield original(f"{family}-{name}", spine, attachments,
                           dict(zip([*spine, *attachments], quotas, strict=True)))
    for name, quotas in (("C-Q10a",(2,2,2,2,2)), ("C-Q10b",(2,1,2,2,3))):
        spine = [f"p{i}" for i in range(4)]
        yield original(name, spine, {"b1":"p1"}, dict(zip([*spine,"b1"], quotas, strict=True)))


def freeze():
    frozen = list(records())
    assert all(record["independent_graph_sha256"] == GRAPH_REVIEW[record["physical"]["case"]] for record in frozen)
    from support366 import Native
    job = Native()
    start = job.sample()
    with (HERE/"FROZEN_ROSTER.json").open("xb") as stream:
        stream.write(encoded(frozen) + b"\n")
    print(json.dumps({"scope":"ten topologies only","start":start,"end":job.sample()},sort_keys=True))


if __name__ == "__main__":
    import sys
    assert sys.argv[1:] == ["freeze-roster"]
    sys.path.insert(0, str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")))
    freeze()
