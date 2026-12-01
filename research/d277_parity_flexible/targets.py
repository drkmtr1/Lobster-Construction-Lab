"""Known D277 fixed targets. This module does not import numerical suppliers."""

from research.d242_binary_interior_kernel.originals import identity, original

KEYS = ((3, 2), (5, 2), (7, 2), (9, 2), (3, 4), (5, 4), (7, 4), (9, 4), (11, 4), (13, 4))


def profile_record(case, height, contents, **details):
    # Bind the D241 roles to literal original ports before any rows are built.
    left = ("H3", f"L{height-4}")
    right = (f"H{height-1}", f"L{height}", f"L{height+1}", *(
        f"{kind}{k}" for k in range(1, height)
        if k not in {3, height-4, height-1} for kind in "LH"))
    flanks = ("L3", f"L{height-1}")
    ports = {role: f"b:{s}:{j}" for s, roles in enumerate(((flanks[0],), left, right, (flanks[1],)))
             for j, role in enumerate(roles)}
    assert set(contents) <= ports.keys()
    profile = [[contents.get(role, 1) for role in roles]
               for roles in ((flanks[0],), left, right, (flanks[1],))]
    return {"case": case, "profile": profile, "ports": ports,
            "digests": [identity(original(p)) for p in (profile, profile[::-1])], **details}


def roster():
    out = [profile_record(f"base-{q}-{t}", 13, {"L9": q, "L12": t}, core="seven", q=q, t=t) for q, t in KEYS]
    out.extend(profile_record(f"ray-{q}-{t}", 13, {"L9": q, "L12": t, "L3": 3},
                              core="seven", q=q, t=t) for q, t in ((11, 2), (15, 4)))
    out.append(profile_record("333-even-return", 17,
                              {"L16": 2, "L3": 3, "H16": 3, "L17": 3, "L18": 3,
                               **{f"{tag}{k}": 2 for k in range(5, 9) for tag in "LH"}},
                              core="333"))
    out.append(profile_record("dominant-even-cap-six", 12, {"L8": 11, "L11": 2, "L3": 3}, core="midpoint"))
    assert all(4+sum(map(len, r["profile"]))+sum(map(sum, r["profile"])) <=
               (69 if r["case"].startswith("base") else 256) for r in out)
    return out
