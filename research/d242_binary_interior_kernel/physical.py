"""Exact physical consumer and independent original/fold/reversal endpoint audit."""
from collections import Counter
from hashlib import sha256

from lcl.verify import verify_certificate

from .originals import canonical, identity, original, reverse


def compatibility(physical_key, core, cap):
    h, ell, a, b = physical_key
    g, c, a1, a2, a3, a4 = core
    b3, d1, d2, d4 = cap
    j = 2*h-3-ell
    left, right = a-a1-b3, b-a2-a3-a4
    if (g == h-4 and left % 2 == right % 2 == 0 and 0 <= left <= ell-2
            and 0 <= right <= j-3 and (left+right)//2 == c+d1+d2+d4):
        return left//2, right//2
    return None


def lift(core, cap, charge):
    size = len(core)
    n = (len(cap)-2)//2
    carried = []
    for (side,k), i, w in core:
        charge(1)
        x, y = i[1], w[1]
        if ((side,k,x,y) not in (("L", 3, size-1, size-1), ("L", 4, 2, 1))):
            carried.append(((side,k+4), x+n, y+n-4))
    for host, i, w in cap:
        charge(1)
        carried.append((host, i[1]+size*(i[0]=="U"), w[1]+size*(w[0]=="U")))
    return carried


def grow_right(core, g, cut, amount, charge):
    i_cut, w_cut = cut
    result = []
    for host, (_,i), (_,w) in core:
        charge(1)
        result.append((host, ("C",i+amount*(i>=i_cut)), ("C",w+amount*(w>=w_cut))))
    for j in range(amount):
        charge(1)
        result.append((("L",g-1), ("C",i_cut+j), ("C",w_cut+j)))
    return result


def lift_again(core, cap, charge):
    return lift([(host,("C",i),("C",w)) for host,i,w in core], cap, charge)


def grow_left(rows, amount, charge):
    b = amount//2
    charge(len(rows)+2*b)
    return ([(host,i+b,w+b) for host,i,w in rows]
            + [(("L",3),i,i) for i in range(b)]
            + [(("L",3),i,i) for i in range(len(rows)+b,len(rows)+2*b)])


def labels_for(sections, rows, left_triple_pairs, charge):
    ell,j = len(sections[1]), len(sections[2])
    h = (ell+j+3)//2
    f = len(rows)
    m = 2*h+2+f
    terminal = {}
    for host,i,w in rows:
        charge(1)
        terminal.setdefault(host, []).append((i,w))
    free = [k for k in range(1,h-1) if k not in (3,h-4)]
    triples = [k for k in free if len(terminal["L",k]) == 3]
    units = [k for k in free if len(terminal["L",k]) == 1]
    nleft = (ell-2)//2
    nunit = nleft-left_triple_pairs
    if not (0<=left_triple_pairs<=len(triples) and 0<=nunit<=len(units)):
        raise ValueError("impossible whole-pair side split")
    left_free = set(triples[:left_triple_pairs]+units[:nunit])
    roles = {0:[("L",3)],1:[("H",3),("L",h-4)],
             2:[("H",h-1),("L",h),("L",h+1)],3:[("L",h-1)]}
    for k in free:
        charge(1)
        section = 1 if k in left_free else 2
        if len(terminal["L",k]) != len(terminal["H",k]):
            raise ValueError("nonhomogeneous free pair in binary consumer")
        roles[section].extend((("L",k),("H",k)))
    labels = {"s:0":m-h+4,"s:1":0,"s:2":m,"s:3":h+2}
    assignment = {}
    for section, requested in enumerate(sections):
        available = sorted(roles[section], key=lambda host:(-len(terminal[host]),host))
        if len(available) != len(requested):
            raise ValueError("wrong physical side")
        for a, quota in enumerate(requested):
            charge(1+quota)
            host = available[a]
            kind,k = host
            branch = f"b:{section}:{a}"
            assignment[branch] = host
            if len(terminal[host]) != quota:
                raise ValueError("physical quota mismatch")
            labels[branch] = k if kind=="L" else m-k
            for e,(i,w) in enumerate(sorted(terminal[host])):
                labels[f"l:{section}:{a}:{e}"] = h+3+i
                if abs(h+3+i-labels[branch]) != h+w:
                    raise ValueError("lifted terminal mismatch")
    if len(assignment) != len(terminal):
        raise ValueError("extra or missing host")
    return labels, assignment


def independently_audit(sections, labels, assignment, check, charge, rows=None, frozen=None):
    graph = original(sections)
    rev_graph = original(sections[::-1])
    reversed_labels = {reverse(name):v for name,v in labels.items()}
    m = len(graph["edges"])
    h = (len(sections[1])+len(sections[2])+3)//2
    folded = [tuple(e) for e in graph["edges"]]
    expected_moves = (("s:0","b:0:0"), ("s:3","b:3:0"))
    folded[folded.index(expected_moves[0])] = ("s:1","b:0:0")
    folded[folded.index(expected_moves[1])] = ("s:2","b:3:0")
    reverse_fold = [tuple(reverse(v) for v in e) for e in folded]
    if frozen is not None and tuple(frozen) != (identity(graph), identity(rev_graph)):
        raise ValueError("frozen original or reversal identity")
    if sorted(tuple(sorted(reverse(v) for v in e)) for e in graph["edges"]) != sorted(
            tuple(sorted(e)) for e in rev_graph["edges"]):
        raise ValueError("wrong actual reversal")
    if (labels["s:0"], labels["s:1"], labels["s:2"], labels["s:3"],
            labels["b:0:0"], labels["b:3:0"]) != (m-h+4,0,m,h+2,3,h-1):
        raise ValueError("wrong reserved marks or special role")
    if (abs(labels["s:0"]-labels["b:0:0"]),abs(labels["s:3"]-labels["b:3:0"])) != (m-h+1,3):
        raise ValueError("wrong exterior exchange")
    # Independently bind roles, sides and quotas to the actual retained profile.
    pair_sides = {}
    if set(assignment) != {v for v in graph["vertices"] if v.startswith("b:")}:
        raise ValueError("wrong assignment names")
    for name, (side,k) in assignment.items():
        charge(1)
        sec = int(name.split(":")[1])
        pair_sides.setdefault(k, set()).add(1 if sec<=1 else 2)
        if labels[name] != (k if side=="L" else m-k):
            raise ValueError("wrong host label")
    if (set(assignment.values()) != ({("L",k) for k in range(1,h+2)}
              | {("H",k) for k in range(1,h) if k!=h-4})
            or any(len(sides)!=1 for sides in pair_sides.values())
            or pair_sides[3]!={1} or pair_sides[h-4]!={1}
            or any(pair_sides[k]!={2} for k in (h-1,h,h+1))):
        raise ValueError("wrong physical side or role inventory")

    if rows is not None:
        charge(m)
        normalized = Counter((assignment[u], labels[v]-h-3, abs(labels[u]-labels[v])-h)
                             for u,v in graph["edges"] if v.startswith("l:"))
        if normalized != Counter(rows):
            raise ValueError("named endpoints disagree with transported inventories")
    results = []
    for source, edges, lab, protect in (
            (graph,graph["edges"],labels,True), (graph,folded,labels,False),
            (rev_graph,rev_graph["edges"],reversed_labels,True),
            (rev_graph,reverse_fold,reversed_labels,False)):
        charge(9*m)
        if (set(source["vertices"]) != set(lab) or any(type(v) is not int for v in lab.values())
                or sorted(lab.values()) != list(range(m+1))):
            raise ValueError("original vertex inventory")
        spectrum = Counter(abs(lab[u]-lab[v]) for u,v in edges)
        if spectrum != Counter(range(1,m+1)):
            raise ValueError("named graph endpoint spectrum")
        graph_hash = identity(dict(source, edges=edges))
        if protect:
            check()
            report = verify_certificate(source, lab, expected_graph_digest=graph_hash)
            if not report["valid"] or report["graph_digest"] != graph_hash:
                raise ValueError("protected original checker rejection")
        body = {"edges":sorted(sorted(e) for e in edges),"labels":lab}
        results.append((graph_hash,sha256(canonical(body)).hexdigest()))
    return results
