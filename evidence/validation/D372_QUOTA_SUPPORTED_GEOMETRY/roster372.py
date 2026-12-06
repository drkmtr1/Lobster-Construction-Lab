"""Literal D372 original freeze. This module does not produce a labeling."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATA = {
    "C1": (5, {"b1": "p1", "b3": "p3"}, ((1,1,0,1,1,3,1), (2,1,0,1,1,2,1))),
    "C2": (5, {"b1": "p1", "b2a": "p2", "b2b": "p2"},
           ((1,2,0,0,1,1,1,2), (1,1,0,0,2,1,2,1))),
    "C3": (7, {"b1": "p1", "b3": "p3", "b5": "p5"},
           ((1,1,0,1,0,1,1,1,1,1), (2,0,0,1,0,0,1,1,2,1))),
}
REVIEWED = {
    "C1-A": "f45c886c56a8739ee76c50b75cecdda25aee3b7a999a565f97eb5eaf70d91473",
    "C1-B": "8bdbcb0312497fab93caa7c49a3d6f4273fda7a71210ed8a7077e2564661dc83",
    "C2-A": "5fecee8e3145a286d071c1c754fffb407f6c42f43d50d73349ca234971de440b",
    "C2-B": "dc225209e72168c50205e450bfddb7827e7b20ad53a4150e0339c820e1b0d0fa",
    "C3-A": "dde5df31c56a2a23ce9da1e59dd6e1c9b33e69030481828d69d5f1e4251ba044",
    "C3-B": "111df5b7acc40436afb6e80939faa905a764d8bafdbb8f6fafdfb610b7d6522c",
}


def encoded(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def edges_sorted(edges):
    return sorted(tuple(sorted(e)) for e in edges)


def original(case, spine, attachments, quotas):
    core_edges = edges_sorted([*zip(spine, spine[1:]), *attachments.items()])
    leaves = {u: [f"l:{u}:{i}" for i in range(q)] for u, q in quotas.items()}
    edges = edges_sorted([*core_edges, *((u, x) for u, xs in leaves.items() for x in xs)])
    physical = {"case": case, "spine": spine, "core_edges": core_edges, "edges": edges, "quotas": quotas}
    return {"physical": physical, "digest": hashlib.sha256(encoded(physical)).hexdigest(),
            "graph": {"schema_version": 1, "vertices": sorted(set(quotas).union(*leaves.values())),
                      "edges": edges, "spine": spine}, "leaves": leaves}


def records():
    result = []
    for family, (length, attachments, vectors) in DATA.items():
        spine = [f"p{i}" for i in range(length)]
        for tag, vector in zip(("A", "B"), vectors, strict=True):
            case = f"{family}-{tag}"
            record = original(case, spine, attachments, dict(zip(spine + list(attachments), vector, strict=True)))
            assert sum(vector) == 8 and record["digest"] == REVIEWED[case]
            result.append(record)
    return result


if __name__ == "__main__":
    assert sys.argv[1:] == ["freeze-roster"]
    with (HERE/"FROZEN_ROSTER.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(records(), stream, sort_keys=True, indent=2)
        stream.write("\n")
