"""Graph-only roster transport from D317 and disjoint fixtures."""
from pathlib import Path

from research.d310_core_edge_split.cohort import graph
from research.d314_mirror.cohort import named, with_reverse
from research.d316_residual.cohort import inspect

PRIOR = Path("evidence/validation/D317_EVEN_FOREST_SUPPLY/ORIGINALS.json")
PRIOR_SHA = "2c6be7a6a9a75e89735735591078d3613c8b5afb6d270641bfc39a89b7eecb80"
IDS = ("H1","H3","H5","H6")


def roster(meter):
    source,digest,_ = meter.read(PRIOR,PRIOR_SHA)
    rows = source["rows"]
    if tuple(row["id"] for row in rows) != IDS or source["disposition"] != "UNVISITED / NOT RELEASED":
        raise ValueError("exact untouched D317 roster")
    for row in rows:
        inspect(row,meter.charge)
        if len(row["core_edges"]) > 10:
            raise ValueError("registered core bound")
    return dict(rows=rows,source=PRIOR.as_posix(),source_sha256=digest)


def fixtures():
    single = with_reverse("Fsingle",graph(["s"],[]),[],[],{},[])
    edge = with_reverse("Fedge",graph(["a","b"],[("a","b")]),[],[],{},[])
    four = named("Ffour",("p","q"),(("p","q"),),(1,1),("p","q"))
    even = named("Feven",("p","q"),(("p","q"),),(2,2),("p","q"))
    claw = with_reverse("Fclaw",graph(["u","z","h","b1","v1","b2","v2"],
                        [("h","u"),("u","z"),("h","b1"),("b1","v1"),("h","b2"),("b2","v2")]),
                        ["b1","b2","h","u"],[["b1","h"],["b2","h"],["h","u"]],
                        {"b1":["v1"],"b2":["v2"],"h":[],"u":["z"]},["b1","h","b2"])
    nonalpha = named("Fnonalpha",("h","p1","p2","p3"),
                     (("h","p1"),("h","p2"),("h","p3")),(4,2,2,2),("p1","h","p2"))
    return dict(rows=[single,edge,four,even,claw,nonalpha])
