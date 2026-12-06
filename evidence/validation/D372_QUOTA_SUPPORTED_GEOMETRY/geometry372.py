"""D372 independent core geometry, support and pre-count panels."""
from collections import Counter
from itertools import combinations
from entry368 import sweep
from reduction372 import reduce_support, binary_count


def core_maps(physical, meter):
    names = sorted(physical["quotas"])
    spine = physical["spine"]
    quotas = physical["quotas"]
    neighbors = {u: set() for u in names}
    for a, b in physical["core_edges"]:
        meter.charge("ops")
        neighbors[a].add(b)
        neighbors[b].add(a)
    colors, stack = {spine[0]: 0}, [spine[0]]
    while stack:
        u = stack.pop()
        for v in sorted(neighbors[u]):
            meter.charge("ops")
            if v not in colors:
                colors[v] = 1-colors[u]
                stack.append(v)
    assert len(colors) == len(names)
    banks = [[u for u in names if colors[u] == b] for b in (0, 1)]
    meter.charge("ops", 20*len(names)**2)
    candidates = [("sweep-first", sweep(spine, neighbors)),
                  ("sweep-last", sweep(spine[::-1], neighbors))]
    for description, sign in (("banks-quota-up", 1), ("banks-quota-down", -1)):
        owners = [u for bank in banks for u in sorted(bank, key=lambda u: (sign*quotas[u],u))]
        candidates.append((description, dict(zip(owners, range(len(names)), strict=True))))
    by_map = {}
    for recipe, g in candidates:
        k = tuple(g[u] for u in names)
        assert sorted(k) == list(range(len(names)))
        if recipe.startswith("sweep"):
            assert {abs(g[a]-g[b]) for a,b in physical["core_edges"]} == set(range(1,len(names)))
        by_map.setdefault(k, []).append(recipe)
    return names, list(by_map.items())


def all_gaps(size, N, meter):
    gaps = []
    for count in range(1,min(3,N)+1):
        for indices in combinations(range(size), count):
            for cuts in combinations(range(1, N), count-1):
                meter.charge("ops", 2*size+count)
                candidate = [0]*size
                endpoints = (0,*cuts,N)
                for position, a, b in zip(indices,endpoints[:-1],endpoints[1:],strict=True):
                    candidate[position] = b-a
                gaps.append(tuple(candidate))
    meter.charge("ops", len(gaps)*max(1,len(gaps).bit_length())*size)
    return sorted(gaps)


def inspect_frame(key, h, edges, quota, m, meter):
    meter.charge("ops", len(edges) + 3*m)
    weights = [abs(h[a]-h[b]) for a,b in edges]
    row = {"event":"frame","key":key,"h":h,"core_weights":weights}
    if len(weights) != len(set(weights)):
        row["contradiction"] = ["duplicate-core-spectrum"]
        return row
    R = sorted(set(range(m+1))-set(h))
    D = sorted(set(range(1,m+1))-set(weights))
    needed = set(D)
    raw = []
    for x in R:
        for u,n in enumerate(quota):
            meter.charge("ops")
            d = abs(x-h[u])
            if n and d in needed:
                raw.append((x,d,u))
    red = reduce_support(R,D,raw,quota,h,meter)
    row.update({"raw":raw,"R":R,"D":D,"reduction":red})
    return row


def geometry(graph_row, meter, emit):
    physical = graph_row["physical"]
    names, maps = core_maps(physical, meter)
    quota = [physical["quotas"][u] for u in names]
    assert len(names) <= 10 and 1 <= sum(quota) <= 8
    m = len(graph_row["graph"]["edges"])
    menu = all_gaps(len(names)+1, sum(quota), meter)
    name_ids = {u:i for i,u in enumerate(names)}
    edge_ids = [(name_ids[a],name_ids[b]) for a,b in physical["core_edges"]]
    frames, summaries, positions = {}, {}, {}
    emit({"event":"rank-maps","hosts":names,"maps":maps,"quota":quota,"gap_menu_size":len(menu)})
    for i, (ranks, recipes) in enumerate(maps):
        for gaps in menu:
            meter.charge("geometry")
            key = (i,gaps)
            h = [rank+sum(gaps[:rank+1]) for rank in ranks]
            meter.charge("ops", 2*len(ranks)**2+2*m)
            row = inspect_frame(key, h, edge_ids, quota, m, meter)
            position = emit(row)
            if "contradiction" in row:
                summaries[key] = "core"
                continue
            red = row["reduction"]
            if red["contradiction"]:
                summaries[key] = red["contradiction"][0]
                continue
            category = "forced" if not red["labels"] else "binary" if red["binary"] else "nonbinary"
            zero = any(not any(f["switch"]) for f in red["factors"])
            shape = tuple(sorted(map(len,(red["projection"] or {}).get("scc",[]))))
            positions[key] = position
            frames[key] = (category, red["active_hosts"], zero, shape)
            summaries[key] = category
    pairs, singles, keys = select_panels(frames, len(maps), menu, meter)
    # The all-frame raw trace stores full reductions. Rehydrate selected frames from that trace.
    return {"pairs":pairs,"singles":singles,"keys":keys,"summary":summaries,"hosts":names,"quota":quota,
            "offsets":[positions[k] for k in keys]}


def select_panels(frames, map_count, gaps, meter):
    pairs = {cat:[] for cat in "ABC"}
    occupied = {cat:set() for cat in pairs}
    for i in range(map_count):
        for a in gaps:
            neighbors = set()
            for j, n in enumerate(a[:-1]):
                meter.charge("transfer")
                meter.charge("ops")
                if n:
                    meter.charge("ops", 2*len(a)+2)
                    b = list(a)
                    b[j] -= 1
                    b[j+1] += 1
                    if sum(x>0 for x in b)<=3:
                        neighbors.add(tuple(b))
            # b is always lexically lower than a, so sort pairs after enumeration.
            for b in sorted(neighbors):
                l, r = (i,b), (i,a)
                status_a, status_b = frames.get(l), frames.get(r)
                if status_a and status_b and min(status_a[1],status_b[1])>=3:
                    ca, _, za, sa = status_a
                    cb, _, zb, sb = status_b
                    cat = ("A" if {ca,cb}=={"binary","nonbinary"}
                           else "B" if ca==cb=="binary" and za!=zb
                           else "C" if ca==cb=="nonbinary" and sa!=sb
                           else None)
                    if cat:
                        pairs[cat].append((l,r))
    for cat, menu in pairs.items():
        meter.charge("ops", max(1,len(menu))*max(1,len(menu).bit_length()))
        ordered = sorted(menu)
        degrees = Counter()
        for a,b in ordered:
            meter.charge("ops")
            degrees.update((a,b))
        selected = []
        for a,b in ordered:
            meter.charge("ops")
            if len(ordered)-degrees[a]-degrees[b]+1 > 0:
                selected.append((a,b))
                for l,r in ordered:
                    meter.charge("ops")
                    if a not in (l,r) and b not in (l,r):
                        selected.append((l,r))
                        break
                assert len(selected) == 2
                break
        if not selected and ordered:
            selected = ordered[:1]
        occupied[cat] = {k for pair in selected for k in pair}
        pairs[cat] = {"eligible_pairs":len(menu),"selected":selected}
    keys = {k for used in occupied.values() for k in used}
    singles = {}
    for cat in ("binary","nonbinary","forced"):
        singles[cat] = []
        for k,(c,h,_,_) in frames.items():
            meter.charge("ops")
            if c==cat and (cat=="forced" or h>=3) and k not in keys:
                singles[cat].append(k)
                keys.add(k)
                if len(singles[cat])==2:
                    break
    assert len(keys)<=18
    return pairs,singles,sorted(keys)


def raw_count(rows, D, raw, quotas, meter):
    """Independent of reduction, exact count of full physical host-pool words."""
    options = {x: {} for x in rows}
    for x,d,u in raw:
        meter.charge("ops")
        assert u not in options[x]
        options[x][u] = 1 << d
    required = sum(1 << d for d in D)
    remain = list(quotas)
    chosen = []
    witness = None

    def descend(i, used):
        nonlocal witness
        meter.charge("prefixes")
        if i == len(rows):
            assert used == required and not any(remain)
            if witness is None:
                witness = chosen.copy()
            return 1
        result = 0
        for u, v in options[rows[i]].items():
            meter.charge("options")
            if remain[u] and not used & v:
                remain[u] -= 1
                chosen.append(u)
                result += descend(i+1,used|v)
                chosen.pop()
                remain[u] += 1
        return result

    total = descend(0,0)
    return total,witness


def coefficient(record, frame, hosts, quota, meter, validate):
    R,D,raw,red = (frame[key] for key in ("R","D","raw","reduction"))
    count,witness = raw_count(R,D,raw,quota,meter)
    prediction = binary_count(red,meter) if red["binary"] else 1 if not red["labels"] else None
    if prediction is not None:
        assert count == prediction, (count,prediction)
    labels = None
    checked = None
    if witness is not None:
        pools = {u:[] for u in hosts}
        for x,u in zip(R,witness,strict=True):
            pools[hosts[u]].append(x)
        labels = dict(zip(hosts,frame["h"],strict=True))
        for u in hosts:
            labels.update(zip(record["leaves"][u],pools[u],strict=True))
        meter.charge("ops", 8*len(labels))
        checked = validate(labels)
    return {"N_h":count,"parity":count%2,"binary_prediction":prediction,
            "allocation":witness,"named_labels":labels,"checker":checked}
