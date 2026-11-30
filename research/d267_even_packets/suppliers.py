"""Proof recipes and historical donor crosswalk, with no row allocation search."""

from itertools import product
from pathlib import Path

from . import construct as m


ARCHIVE = Path("evidence/runs/d235-growth-marked-pair-kernel-002")
INVENTORY_SHA = "519a4c9da3947a7d22df52d1bcffbc10a9d2f6cad8b996e0cceb59a54caefbf8"
RECORDS = (
    (0,0),(1,0),(2,0),(3,5),(4,0),(5,1),(6,0),(7,1),(8,1),(9,1),(10,6),(11,5),
    (12,0),(13,6),(14,9),(16,0),(17,1),(18,2),(21,5),(22,5),(23,6),(25,1),(26,7),(27,4),
)
D235 = (
    ("L2","LL",3,4), ("L2","LL",5,6), ("L1","UU",1,-1), ("L2","UU",-1,-2),
    ("L7","UU",-2,2), ("L8","UU",5,10), ("L3","UU",4,4), ("L3","UU",6,6),
    ("H1","LU",11,9), ("H3","LU",0,0), ("H3","LU",1,1), ("H3","LU",7,7),
    ("H3","LU",8,8), ("H2","LU",4,3), ("H2","LU",6,5), ("H2","UL",2,3),
    ("H4","UL",3,2), ("H3","UL",0,0),
)

D = (0, m.excursion("L3", "H2"))
DP = (0, m.DPRIME)
E = (0, m.excursion("L3", "H4", descending=True))
J = (1, m.excursion("L2", "H1"))
JP = (1, m.excursion("L1", "H2"))
TP = (0, (("H1","LU",2,0), ("H1","UL",0,2), ("L2","LL",0,1), ("L2","UU",2,1),
          ("H4","LU",1,2), ("H4","UL",1,0)))


def operation(host):
    return 3-int(host[1:]), m.loop(host)


B, S = operation("H3"), operation("L3")
H1, H2, H4 = map(operation, ("H1", "H2", "H4"))
L1, L2, L4 = map(operation, ("L1", "L2", "L4"))
NL, NH, T = ((0, block) for block in (m.NL, m.NH, m.T))
C = (DP,E,TP)
WIDE_RECIPES = {
    "AAAC": (S,), "AAAE": (S,B), "AAAF": (S,B,B), "AABC": (D,), "AABE": (D,B),
    "AABF": (D,B,B), "AACC": (D,H2), "AACE": (D,H2,B), "AACF": (D,H2,B,B),
    "ABBC": (S,NL), "ABBE": (S,B,NL), "ABBF": (S,B,B,NL),
    "ABCC": (D,NH), "ABCE": (D,NH,B), "ABCF": (D,NH,B,B),
    "ACCE": (DP,E,L2,H4), "ACCF": (DP,E,L2,H4,B),
    "BBBC": (S,T), "BBBE": (S,T,B), "BBBF": (S,T,B,B),
    "BBCC": (D,T), "BBCE": (D,T,B), "BBCF": (D,T,B,B),
    "BCCE": C, "BCCF": (*C,B), "BCEE": (*C,H2), "BEEE": (*C,H2,L4),
    "CCEE": (DP,E,J,H1,H4,L4), "CDEE": (DP,E,JP,L1,H4,L4), "CEEE": (DP,E,J,H1,H4,L4,H2),
}


def steps(rows, recipe, charge):
    for state, block in recipe:
        cuts = m.marks(rows, charge)
        m.require(state in cuts, "proved operation must bind to a genuine mark")
        rows = m.splice(rows, cuts[state], block, charge)
    return rows


def required(demands):
    return {3-int(h[1:]) for h, q in zip(m.HOSTS, demands, strict=True) if q == 6}


def parity(rows, charge, priority=(0,1)):
    cuts = m.marks(rows, charge)
    state = next((s for s in priority if s in cuts), None)
    m.require(state is not None, "genuine parity block input state")
    initial = m.quotas(rows)
    result = m.splice(rows, cuts[state], m.PARITY[state], charge)
    m.check(result, charge, tuple(q+1 for q in initial))
    m.require(cuts.keys() <= m.marks(result, charge).keys(), "all old growth states persist")
    return result, state, cuts[state]


def needs(before, after, cuts):
    return all(q >= p and (q == p or 3-int(h[1:]) in cuts) and (q != 6 or 3-int(h[1:]) in cuts)
               for h, p, q in zip(m.HOSTS, before, after, strict=True))


def extend(rows, demands, charge):
    old = m.quotas(rows)
    cuts = m.marks(rows, charge)
    m.require(needs(old, demands, cuts), "exact signed growth availability")
    changes = tuple(spec for h, p, q in zip(m.HOSTS, old, demands, strict=True)
                    for spec in [operation(h)]*((q-p)//2))
    rows = steps(rows, changes, charge)
    m.check(rows, charge, demands)
    return rows


def recipe_document():
    return {"adjacent": m.registry()[0], "wide": m.registry()[1],
            "corner_wide": WIDE_RECIPES, "archive_records": RECORDS}


def archive_row(host, a, x, b, y):
    m.require(all(type(tag) is int and tag in (0,1) for tag in (a,b)), "actual archive lane tags")
    return host, "LU"[a]+"LU"[b], x, y


def crosswalk(meter):
    charge = meter.charge
    adjacent, wide = map(set, m.registry())
    result = {}

    def enter(rows, provenance):
        demands = m.check(rows, charge)
        label = m.key(demands)
        cuts = m.marks(rows, charge)
        m.require(required(demands) <= cuts.keys(), "actual mark for each clamped six")
        m.require(label in adjacent | wide, "registered packet key")
        result.setdefault(label, {"n": m.width(rows), "rows": rows, "demands": demands,
                                  "marks": cuts, "source": provenance})

    for rows in m.adjacent_seeds(charge).values():
        enter(rows, {"kind": "literal-adjacent"})
    for label, recipe in WIDE_RECIPES.items():
        rows = steps(m.corner(charge), recipe, charge)
        m.require(m.key(m.quotas(rows)) == label, "exact wide corner recipe")
        enter(rows, {"kind": "corner-composition", "recipe": label})
    variants = ((), (E,), (J,), (E,J))
    for variant, recipe in enumerate(variants):
        seed = steps(D235, recipe, charge)
        lifted, state, c = parity(seed, charge)
        old = m.quotas(lifted)
        cuts = m.marks(lifted, charge)
        options = [(p,) if 3-int(h[1:]) not in cuts else tuple(range(p,7,2))
                   for h, p in zip(m.HOSTS, old, strict=True)]
        for ds in product(*options):
            charge()
            label = m.key(ds)
            if label in wide and label not in result and needs(old, ds, cuts):
                enter(extend(lifted, ds, charge),
                      {"kind": "literal-D235-splice", "variant": variant, "parity": [state,c]})
    inventory, inventory_hash, _ = meter.read(ARCHIVE/"RAW_SHA256_INVENTORY.json", INVENTORY_SHA)
    bindings = {entry["path"]: entry for entry in inventory["records"]}
    m.require(len(bindings) == inventory["files"], "unique archived records")
    for key_index, placement in RECORDS:
        path = f"raw/records/key-{key_index:03d}-placement-{placement:03d}-primary.json"
        digest = bindings[path]["sha256"]
        entry, _, size = meter.read(ARCHIVE/path, digest)
        m.require(size == bindings[path]["bytes"] and entry["status"] == "WITNESS_PENDING_AUDIT"
                  and entry["key_index"] == key_index and entry["placement_index"] == placement,
                  "exact archived placement binding")
        audit_path = path.replace("-primary.json","-audit.json")
        old_audit, audit_hash, audit_size = meter.read(ARCHIVE/audit_path, bindings[audit_path]["sha256"])
        m.require(audit_size == bindings[audit_path]["bytes"] and old_audit["status"] == "VERIFIED_POSITIVE"
                  and all(old_audit[k] == entry[k] for k in ("key_index", "placement_index", "placement")),
                  "exact retained positive disposition")
        rows = tuple(archive_row(*row) for row in entry["rows"])
        demand = tuple(entry["placement"][i][j] for j in range(4) for i in range(2))
        m.check(rows, charge, demand)
        lifted, state, c = parity(rows, charge)
        label = m.key(m.quotas(lifted))
        if label in wide:
            enter(lifted, {"kind": "D235-archived-parity", "path": str(ARCHIVE/path),
                           "sha256": digest, "bytes": size, "inventory_sha256": inventory_hash,
                           "audit_sha256": audit_hash, "parity": [state,c]})
    return result, sorted((adjacent | wide) - result.keys())
