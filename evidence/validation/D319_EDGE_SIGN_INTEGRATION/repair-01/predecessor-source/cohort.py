"""Historical source-only transport and disjoint D319 controls."""
from pathlib import Path

from research.d310_core_edge_split.cohort import graph
from research.d314_mirror.cohort import named, with_reverse
from research.d316_residual.cohort import inspect

PRIOR = Path("evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY")
GRAPH_SHA = "313ce24d097155380b24dff7a13156d80795741b02ce764f708cf5e21db0d9f1"
FRAMES = {"H1":0,"H3":2,"H5":0,"H6":3}
HASHES = {
    "H1":"37679136fc30fc9d792331f1c1bb80b89c348d1286ce3cc9f2739ea6dc27d03a",
    "H3":"967fb769d077b6a35514f02d86f6c4839e9001f2247e787b5705e8f452d4da15",
    "H5":"a38afba14bbe4139752fc6767c3ebb34fa066b2da492d546ba7fe330e85df485",
    "H6":"6bc481f2d93f18b1ba6930460cd72b9852379645f949e841e9a474f08cc34633",
}
NONFINDING = "PROVISIONAL_PRIMARY_NONFINDING"


def roster(meter):
    raw,digest,_ = meter.read(PRIOR/"ORIGINALS.json",GRAPH_SHA)
    rows = raw["rows"]
    if [r["id"] for r in rows] != list(FRAMES):
        raise ValueError("exact published D318 named original cohort")
    records = []
    for row in rows:
        key = row["id"]
        inspect(row,meter.charge)
        if len(row["original"]["vertices"]) > (19 if key=="H6" else 17):
            raise ValueError("actual D319 order cap")
        path = PRIOR/"science-001"/("science-"+key)/"RESULT.json"
        evidence,seal,_ = meter.read(path,HASHES[key])
        frame = evidence["frames"][FRAMES[key]]
        op = evidence["maps"][frame["map"]]["operand"]
        status = {p:frame[p]["status"] for p in ("I","R")}
        if evidence["id"] != key or status != dict(I=NONFINDING,R=NONFINDING):
            raise ValueError("exact historical selected predicates not found")
        g = frame["g"]
        phases = op["phase"]
        psi = op["psi"]
        base = {v:g[psi[v]] for v in row["original"]["vertices"]}
        classes = [[u,v,phases[u],abs(base[u]-base[v])] for u,v in row["original"]["edges"]
                   if phases[u]==phases[v]]
        inclusion = None
        if key in ("H5","H6"):
            sibling = {"H5":1,"H6":2}[key]
            prior = evidence["frames"][sibling]
            if prior["I"]["status"]!="PROVISIONAL_POSITIVE" or evidence["maps"][prior["map"]]["operand"]["phase"]!=phases:
                raise ValueError("prior provisional F inclusion not in the same actual phases")
            inclusion = dict(frame=sibling,menu="I",status=prior["I"]["status"])
        records.append(dict(row=row,frame=FRAMES[key],map_index=frame["map"],operand=op,
                            g=g,base=base,classes=classes,prior_status=status,source_path=path.as_posix(),
                            source_sha256=seal,prior_F_inclusion=inclusion,
                            science=(key!="H6"),F=(key in ("H1","H3"))))
    return dict(records=records,original_source_sha256=digest)


def fixtures():
    # The Director's exact strict H graph and two separate small path controls.
    core = ("a","h")
    leaves = ("b","d","u","v","j","k","e","f")
    edges = [("a","h"),*(("a",x) for x in leaves[:4]),*(("h",x) for x in leaves[4:])]
    strict = with_reverse("Fstrict",graph((*core,*leaves),edges),list(core),[["a","h"]],
                          {"a":list(leaves[:4]),"h":list(leaves[4:])},list(core))
    even = named("Ffour",("p","q"),(("p","q"),),(1,1),("p","q"))
    odd = named("Fodd",("p","q"),(("p","q"),),(1,2),("p","q"))
    edge = with_reverse("Fedge",graph(["a","b"],[("a","b")]),[],[],{},[])
    single = with_reverse("Fsingle",graph(["s"],[]),[],[],{},[])
    return dict(rows=[strict,even,odd,edge,single])
