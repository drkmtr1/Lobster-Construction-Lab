"""Independent raw vacancy and actual endpoint audit of fixed operands."""

from collections import Counter


def insist(condition, reason):
    if not condition:
        raise ValueError(reason)


def packet(reflected, n, expected, marks, charge, f):
    m = f + 2*n - 1
    raw = [(h, x if tag[0]=="L" else m-3-x, y if tag[1]=="L" else m-3-y)
           for h,tag,x,y in reflected]
    raw += [("L4",2,1), ("L3",m,m)]
    absent = set(range(f)) - {2,f-1}
    absent_weights = set(range(f)) - {1,f-1}
    missing_input = set(range(m+1)) - {x+n for x in absent}
    missing_output = set(range(m+1)) - {y+n-4 for y in absent_weights}
    insist(sorted(x for _,x,_ in raw) == sorted(missing_input)
           and sorted(y for _,_,y in raw) == sorted(missing_output), "independent raw vacancy partition")
    actual = Counter(role for role,_,_ in raw)
    insist(actual == Counter(expected) + Counter({"L7":1,"L8":1}), "independent host quotas")
    for role,x,y in raw:
        k = int(role[1:])
        insist(y-x == 3-k if role[0]=="L" else x+y == m-k, "independent raw packet equations")
    for signed,c in marks.items():
        free, claimed = set(), set()
        for tag in ("L","U"):
            for y in range(c-abs(signed),c+abs(signed)):
                if (tag == "L") == (signed > 0):
                    if y >= c:
                        claimed.add((tag,y))
                elif y < c:
                    free.add((tag,y))
        prior = {(tag[1],y) for _,tag,x,y in reflected if x<c}
        all_prior = {(tag[1],y) for _,tag,_,y in reflected if y<c}
        insist(3 <= c <= n-4 and all_prior-prior == free and prior-all_prior == claimed,
               "independent exact marked cut")
        charge(2*len(raw))
    charge(6*len(raw))


def endpoints(profile, labels, reverse, charge):
    tree = profile[::-1] if reverse else profile
    edges = [(f"s:{s}", f"s:{s+1}") for s in range(3)]
    nodes = {f"s:{s}" for s in range(4)}
    for s, part in enumerate(tree):
        for index,q in enumerate(part):
            branch = f"b:{s}:{index}"
            nodes.add(branch)
            edges.append((f"s:{s}",branch))
            for i in range(q):
                leaf = f"l:{s}:{index}:{i}"
                nodes.add(leaf)
                edges.append((branch,leaf))
    insist(nodes == labels.keys() and sorted(labels.values()) == list(range(len(nodes))),
           "independent original vertex inventory")
    original = [abs(labels[a]-labels[b]) for a,b in edges]
    folded_edges = [(("s:1" if a=="s:0" else "s:2"),b)
                    if (a,b) in {("s:0","b:0:0"),("s:3","b:3:0")} else (a,b) for a,b in edges]
    folded = [abs(labels[a]-labels[b]) for a,b in folded_edges]
    insist(sorted(original) == sorted(folded) == list(range(1,len(nodes))),
           "independent actual endpoint spectra")
    swaps = sorted((a,b) for a,b in zip(original,folded,strict=True) if a != b)
    h = (len(tree[1])+len(tree[2])+3)//2
    exterior = len(nodes)-h
    insist(swaps == [(3,exterior),(exterior,3)], "literal two-edge exchange")
    charge(8*len(edges))
    return original, folded
