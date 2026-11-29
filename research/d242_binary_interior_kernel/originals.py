"""Frozen original profile and graph rules, independent of numerical allocation."""
from hashlib import sha256
import json


def physical_keys():
    for h in range(10, 14):
        for ell in range(2, 2*h-5, 2):
            j = 2*h-3-ell
            for a in range(ell+1):
                for b in range(j+1):
                    yield h, ell, a, b


def profile(key):
    h, ell, a, b = key
    j = 2*h-3-ell
    if not (h in (10,11,12,13) and ell >= 2 and j >= 3 and ell % 2 == 0
            and 0 <= a <= ell and 0 <= b <= j):
        raise ValueError("wrong physical representative")
    return [[1], [3]*a+[1]*(ell-a), [3]*b+[1]*(j-b), [1]]


SMOKE_PROFILE = [[5], [1, 1], [1]*23, [5]]


def original(sections):
    spine = [f"s:{s}" for s in range(len(sections))]
    edges = [[f"s:{s}", f"s:{s+1}"] for s in range(len(sections)-1)]
    roles = {s:{"kind":"spine", "section":i} for i,s in enumerate(spine)}
    for s, section in enumerate(sections):
        for idx, quota in enumerate(section):
            branch = f"b:{s}:{idx}"
            roles[branch] = {"kind":"branch", "section":s, "branch":idx}
            edges.append([spine[s], branch])
            for t in range(quota):
                leaf = f"l:{s}:{idx}:{t}"
                roles[leaf] = {"kind":"leaf", "section":s, "branch":idx, "leaf":t}
                edges.append([branch, leaf])
    return {"profile":sections, "spine":spine, "roles":roles, "edges":edges, "vertices":list(roles)}


def reverse(name):
    parts = name.split(":")
    parts[1] = str(3-int(parts[1]))
    return ":".join(parts)


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def identity(original):
    body = {name: original[name] for name in ("profile", "spine", "roles")}
    body["edges"] = sorted(sorted(edge) for edge in original["edges"])
    body["vertices"] = sorted(original["vertices"])
    return sha256(canonical(body)).hexdigest()
