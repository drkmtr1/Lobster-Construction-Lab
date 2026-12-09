"""Independent D330 shell banks and exact colored residual allocation."""

from collections import Counter
from itertools import chain


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def edge(u, v):
    return tuple(sorted((u, v)))


def prepare(row, charge):
    """Bind actual bank resources and physical edges. A target is not an operand."""
    shell = row["shell"]
    graph = shell["graph"]
    names = tuple(graph["vertices"])
    m = len(names) - 1
    charge(1024 + 192 * (m + 2)**2, 1)
    spine = tuple(shell["spine"])
    raw_banks = tuple(shell["banks"])
    donor = row["donor"]
    require(names and len(set(names)) == len(names) and all(isinstance(v, str) and v for v in names)
            and spine and len(spine) == len(set(spine)) == len(raw_banks)
            and donor == spine[-1], "Invalid names, banks or final donor")
    original_edges = tuple(edge(*e) for e in graph["edges"])
    ranks = {}
    points, banks, colors, centers, names_used = [], [], [], [], list(spine)
    for i, bank in enumerate(raw_banks):
        host, h, tau, offset = (bank[k] for k in ("host", "h", "tau", "M"))
        stock = bank["stock"]
        require(host == spine[i] and all(type(a) is int for a in (h, tau, offset, stock))
                and tau in (-1, 1) and stock >= 0 and offset >= 0,
                "Invalid physical bank or spine rank")
        coords = tuple(range(1, stock + 1))
        computed_ranks = {str(x): h + tau * (offset + x) for x in coords}
        require(tuple(bank["coords"]) == coords and bank["ranks"] == computed_ranks,
                "Frozen independent bank geometry changed")
        ranks[host] = h
        point_ids = tuple(range(len(points), len(points) + stock))
        points.extend((i, x, computed_ranks[str(x)], offset + x) for x in coords)
        branch_colors = []
        for center, terminal_list in sorted(bank["branches"].items()):
            terminals = tuple(sorted(terminal_list))
            require(terminals and len(terminals) == len(set(terminals)), "Invalid actual branch quota")
            names_used.extend((center, *terminals))
            branch_colors.append(len(colors))
            centers.append(len(colors))
            colors.append(dict(bank=i, name=center, names=terminals, quota=len(terminals), direct=False))
        directs = tuple(sorted(bank["directs"]))
        names_used.extend(directs)
        direct_color = len(colors)
        colors.append(dict(bank=i, name=host, names=directs, quota=len(directs), direct=True))
        total_terminals = sum(colors[c]["quota"] for c in branch_colors)
        require(stock == len(branch_colors) + total_terminals + len(directs), "Bank stock is not actual")
        banks.append(dict(host=host, h=h, tau=tau, offset=offset, points=point_ids,
                          centers=tuple(branch_colors), direct=direct_color, terminal_count=total_terminals))
    require(len(names_used) == len(names) and set(names_used) == set(names), "Actual owners changed or repeat")
    require(sorted(chain(ranks.values(), (p[2] for p in points))) == list(range(m + 1)),
            "Frozen bank labels do not partition the named alphabet")
    cut = ranks[donor] + 1
    spine_edges = tuple(edge(u, v) for u, v in zip(spine, spine[1:]))
    payments = [abs(ranks[u] - ranks[v]) for u, v in spine_edges]
    require(all((ranks[u] < cut) != (ranks[v] < cut) for u, v in spine_edges)
            and all((p[2] < cut) != (ranks[spine[p[0]]] < cut)
                    and ((p[2] < cut) == (banks[p[0]]["tau"] == -1)) for p in points)
            and sorted(chain(payments, (p[3] for p in points))) == list(range(1, m + 1)),
            "Independent collapsed crossing resource inventory changed")
    expected_edges = set(spine_edges)
    for color in colors:
        host = spine[color["bank"]]
        expected_edges.update(edge(color["name"], v) for v in color["names"])
        if not color["direct"]:
            expected_edges.add(edge(host, color["name"]))
    require(len(original_edges) == m and set(original_edges) == expected_edges,
            "Wrong literal shell edges or physical center and terminal owners")
    return dict(graph=graph, donor=donor, m=m, spine=spine, ranks=ranks, cut=cut, points=tuple(points),
                weights={p[3]: i for i, p in enumerate(points)}, colors=tuple(colors), banks=tuple(banks),
                centers=tuple(centers), edges=original_edges)


def _order_points(base, bank_ids):
    return tuple(p for b in bank_ids for p in base["banks"][b]["points"])


def _search(base, n, lane, bank_ids, charge, scope):
    """First exact residual allocation, or complete restricted exclusion."""
    banks, colors, points = (base[k] for k in ("banks", "colors", "points"))
    all_points = _order_points(base, bank_ids)
    allowed = set(all_points)
    color_ids = tuple(c for b in bank_ids for c in (*banks[b]["centers"], banks[b]["direct"]))
    quota = tuple(colors[c]["quota"] for c in color_ids)
    local_color = {c: i for i, c in enumerate(color_ids)}
    ordered_centers = tuple(sorted((c for c in color_ids if not colors[c]["direct"]),
                                   key=lambda c: (colors[c]["bank"], -colors[c]["quota"], colors[c]["name"])))
    stats = Counter()
    scope.update(status="ENTERED", counts=stats, adverse={}, cursor=None)
    domains = {}
    options = {}
    placed = {}
    direction = {}
    memo_peak = 0
    last_centers = {}
    max_memo = 8192
    answer = None

    def step(action, work, states=0, **cursor):
        scope["cursor"] = dict(action=action, **cursor)
        charge(work, states)
        stats[action] += 1

    def adverse(reason, **receipt):
        stats[reason] += 1
        if reason not in scope["adverse"]:
            scope["adverse"][reason] = dict(centers={colors[c]["name"]:points[p][2] for c,p in placed.items()},
                                              **receipt)

    def solve_residual(center_mask):
        nonlocal memo_peak
        residual = tuple(x for x in all_points if not center_mask & (1 << x))
        free = sum(1 << x for x in residual)
        terminal_allowed = free
        if lane == "L":
            terminal_allowed = sum(1 << x for x in residual if points[x][1] <=
                                   banks[points[x][0]]["terminal_count"])
        upper_rows = [() for _ in points]
        step("frame", 512 + 112 * (len(residual) + 1) * (len(color_ids) + 1), 1,
             centers=dict(placed), residual_mask=free)
        for x in residual:
            i = points[x][0]
            dc = banks[i]["direct"]
            row = []
            if colors[dc]["quota"] and (lane != "L" or not terminal_allowed & (1 << x)):
                row.append((x, local_color[dc]))
            if terminal_allowed & (1 << x):
                for c in ordered_centers:
                    y = options[c, placed[c]].get(x)
                    if y is not None and terminal_allowed & (1 << y):
                        row.append((y, local_color[c]))
            upper_rows[x] = tuple(sorted(row))
        option_count = sum(map(len, upper_rows))
        selection = {}
        memo = set()
        qleft = list(quota)

        def visit(left, weights):
            nonlocal memo_peak
            if not left:
                return not weights and not any(qleft)
            state = (left, weights, tuple(qleft))
            step("residual_state", 164 + 26*(len(residual)*(len(quota)+1)+option_count+len(quota)), 1,
                 centers=dict(placed), remaining_labels=left, remaining_weights=weights,
                 remaining_quota=state[2], assigned=dict(selection))
            if state in memo:
                stats["memo_hit"] += 1
                return False
            candidate_x, candidates = None, None
            supported_weights = 0
            color_weight = [0] * len(quota)
            color_labels = [0] * len(quota)
            unused = left
            while unused:
                bit = unused & -unused
                unused -= bit
                x = bit.bit_length() - 1
                valid = []
                used_colors = 0
                for y,c in upper_rows[x]:
                    by = 1 << y
                    if qleft[c] and weights & by:
                        valid.append((y,c))
                        supported_weights |= by
                        used_colors |= 1 << c
                        color_weight[c] |= by
                if not valid:
                    adverse("LABEL_SUPPORT", x=x, remaining_labels=left, remaining_weights=weights)
                    break
                for c in range(len(quota)):
                    if used_colors & (1 << c):
                        color_labels[c] += 1
                if candidates is None or len(valid) < len(candidates):
                    candidate_x, candidates = x, valid
            else:
                if supported_weights != weights:
                    adverse("WEIGHT_SUPPORT", remaining_weights=weights, support=supported_weights)
                elif any(q > min(color_labels[c], color_weight[c].bit_count()) for c,q in enumerate(qleft)):
                    adverse("COLOR_CAPACITY", remaining_quota=list(qleft), label_support=color_labels,
                            weight_support=[v.bit_count() for v in color_weight])
                else:
                    for y,c in candidates:
                        step("allocation_choice", 98 + 8 * len(quota), 1,
                             centers=dict(placed), remaining_labels=left, remaining_weights=weights,
                             remaining_quota=tuple(qleft), assigned=dict(selection), x=candidate_x,
                             y=y, color=color_ids[c])
                        qleft[c] -= 1
                        selection[candidate_x] = (y,color_ids[c])
                        if visit(left ^ (1 << candidate_x), weights ^ (1 << y)):
                            return True
                        del selection[candidate_x]
                        qleft[c] += 1
            if len(memo) < max_memo:
                memo.add(state)
                memo_peak = max(memo_peak, len(memo))
                scope["memo_peak_entries"] = memo_peak
            return False

        if visit(free, free):
            return selection
        return None

    step("initialize", 480 + 112 * (len(all_points) + 1) * (len(color_ids) + 1), 1)
    for c in ordered_centers:
        color = colors[c]
        i = color["bank"]
        bank = banks[i]
        x_points = all_points if lane == "G" else bank["points"]
        domain = []
        for cp in bank["points"]:
            step("center_domain", 172 + 80 * (len(x_points) + 1), 1, center=color["name"], slot=cp)
            if lane == "L" and points[cp][1] <= bank["terminal_count"]:
                continue
            table = {}
            for x in x_points:
                if x == cp or (lane == "L" and points[x][1] > bank["terminal_count"]):
                    continue
                sx, _, rx, _ = points[x]
                corrected = abs(rx - points[cp][2]) - n * (banks[sx]["tau"] == bank["tau"])
                y = base["weights"].get(corrected)
                if y is None or y == cp or y not in allowed:
                    continue
                if lane != "G" and points[y][0] != i:
                    continue
                if lane == "L" and points[y][1] > bank["terminal_count"]:
                    continue
                table[x] = y
            if min(len(table),len(set(table.values()))) < color["quota"]:
                adverse("CENTER_CAPACITY", center=color["name"], slot=cp, quota=color["quota"],
                        label_support=len(table), weight_support=len(set(table.values())))
                continue
            options[c,cp] = table
            domain.append(cp)
            direction[c,cp] = points[cp][1] - (n + bank["offset"] + bank["terminal_count"] + 1)
        domains[c] = domain
        if not domain:
            scope.update(status="EXHAUSTED", reason="EMPTY_CENTER_DOMAIN", cursor=None,
                         alternatives="COMPLETE_BY_EXACT_CENTER_DOMAIN")
            return None

    def place(depth, center_mask, moment):
        nonlocal answer
        if depth == len(ordered_centers):
            if lane == "L" and moment:
                step("compact_moment_failure", 96 + 12 * len(ordered_centers), 1,
                     centers=dict(placed), displacement_moment=moment)
                adverse("COMPACT_MOMENT", displacement_moment=moment)
                return False
            selected = solve_residual(center_mask)
            if selected is None:
                return False
            answer = dict(centers=dict(placed), rows=selected)
            return True
        c = ordered_centers[depth]
        color = colors[c]
        orbit = color["bank"], color["quota"]
        previous = last_centers.get(orbit,-1)
        for cp in domains[c]:
            step("center_attempt", 108 + 11 * len(ordered_centers), 1, center=color["name"], slot=cp,
                 centers=dict(placed), center_mask=center_mask)
            bit = 1 << cp
            if cp <= previous:
                # Equal-quota branches at this same host are physically isomorphic.
                # Assigning their increasing coordinates to literal center order
                # retains one representative of each whole-star transport.
                stats["equal_quota_orbit"] += 1
                continue
            if center_mask & bit:
                continue
            placed[c] = cp
            last_centers[orbit] = cp
            if place(depth+1, center_mask|bit, moment+color["quota"]*direction[c,cp]):
                return True
            del placed[c]
            if previous < 0:
                del last_centers[orbit]
            else:
                last_centers[orbit] = previous
        return False

    found = place(0,0,0)
    scope.update(status="FIRST_POSITIVE" if found else "EXHAUSTED", cursor=None,
                 alternatives="UNVISITED_AFTER_FIRST_POSITIVE" if found else "COMPLETE_REGISTERED_BANK_SCOPE",
                 memo_peak_entries=memo_peak)
    return answer


def _materialize(base, parts, n, charge):
    banks, colors, points = (base[k] for k in ("banks", "colors", "points"))
    charge(1024 + 192*(base["m"]+1)**2, 1)
    labels = dict(base["ranks"])
    placements = {c:p for a in parts.values() for c,p in a["centers"].items()}
    selected = {x:row for a in parts.values() for x,row in a["rows"].items()}
    for c,p in placements.items():
        labels[colors[c]["name"]] = points[p][2]
    pools = {c: [] for c in range(len(colors))}
    for x,(y,c) in selected.items():
        pools[c].append((x,y))
    terminal_rows, direct_rows = [], []
    for c,color in enumerate(colors):
        center = color["name"]
        rows = sorted(pools[c], key=lambda row: points[row[0]][2])
        require(len(rows) == color["quota"], "Residual witness did not consume actual physical quota")
        for actual,(x,y) in zip(color["names"],rows):
            source_bank, source_coord, label, _ = points[x]
            weight_bank, weight_coord, _, payment = points[y]
            labels[actual] = label
            raw = abs(label-labels[center])
            crossing = (label < base["cut"]) != (labels[center] < base["cut"])
            require(raw-n*(not crossing) == payment, "Residual claimed corrected weight changed")
            receipt = dict(name=actual, owner=center, label=label, owner_label=labels[center], raw=raw,
                           corrected=payment, crossing=crossing, origin_bank=banks[source_bank]["host"],
                           center_bank=banks[color["bank"]]["host"], weight_bank=banks[weight_bank]["host"],
                           origin_coord=source_coord, weight_coord=weight_coord,
                           sign=1 if label>labels[center] else -1)
            (direct_rows if color["direct"] else terminal_rows).append(receipt)
    m = base["m"]
    require(set(labels) == set(base["graph"]["vertices"]) and sorted(labels.values()) == list(range(m+1)),
            "Reconstructed shell label inventory failed")
    token_rows = [(u,v,abs(labels[u]-labels[v]),(labels[u]<base["cut"])!=(labels[v]<base["cut"]))
                  for u,v in base["edges"]]
    raw_spectrum = sorted(d for _,_,d,_ in token_rows)
    corrected_spectrum = sorted(d-n*(not cross) for _,_,d,cross in token_rows)
    require(corrected_spectrum == list(range(1,m+1)), "Reconstructed shell corrected inventory failed")
    r = sum(not cross for _,_,_,cross in token_rows)
    return dict(labels=labels,cut=base["cut"],n=n,noncrossing=r,strict=bool(r),
                mechanism="STRICT" if r else "CLEAN",raw_spectrum=raw_spectrum,
                corrected_spectrum=corrected_spectrum,terminal_rows=terminal_rows,direct_rows=direct_rows,
                centers={colors[c]["name"]:dict(bank=banks[colors[c]["bank"]]["host"],
                         coord=points[p][1],label=points[p][2],quota=colors[c]["quota"])
                         for c,p in placements.items()})


def allocate(base, n, lane, charge, *, cap_type=(), progress=None, local_cache=None):
    """Find a first source at the stated size and lane. Never consult a target."""
    require(lane in ("L","M","G") and type(n) is int and n>0, "Invalid lane or insertion size")
    report = {} if progress is None else progress
    report.update(status="INCOMPLETE", evidence="DISCOVERY", scopes=[], cursor=None)
    if lane == "G" and len(base["banks"]) == 1:
        report.update(status="INAPPLICABLE", reason="SINGLE_BANK")
        return report
    local_cache = {} if local_cache is None else local_cache
    groups = [tuple(range(len(base["banks"])))] if lane == "G" else [(i,) for i in range(len(base["banks"]))]
    report["scopes"] = [dict(banks=[base["spine"][b] for b in ids],status="UNENTERED") for ids in groups]
    parts = {}
    scope = None
    try:
        charge(320 + 72 * (len(groups)+base["m"]), 1)
        for ids,scope in zip(groups,report["scopes"]):
            report["cursor"] = dict(banks=scope["banks"],action="section_entry")
            charge(160 + 68 * len(ids),1)
            if lane == "M" and ids in local_cache:
                parts[ids] = local_cache[ids]
                scope.update(status="INHERITED", inherited_from="L")
                continue
            part = _search(base,n,lane,ids,charge,scope)
            if part is None:
                report.update(status="EXHAUSTED",reason="EXHAUSTED_REQUIRED_BANK_SCOPE",cursor=None)
                return report
            parts[ids] = part
            if lane == "L":
                local_cache[ids] = part
        report["cursor"] = dict(action="materialize")
        witness = _materialize(base,parts,n,charge)
        report.update(status="POSITIVE",witness=witness,cursor=None,alternatives="UNVISITED_AFTER_FIRST_POSITIVE")
    except cap_type as exc:
        report["reason"] = str(exc)
        if scope is not None and scope["status"] == "ENTERED":
            scope["status"] = "INCOMPLETE"
            report["cursor"] = dict(banks=scope["banks"], pending=scope.get("cursor"))
    return report


def select(base, sizes, charge, *, carried=None, cap_type=(), progress=None):
    """Apply the issued L/M/G sequence on one cumulative cell meter."""
    sizes = tuple(sorted(sizes))
    require(sizes and len(set(sizes)) == len(sizes) and all(type(n) is int and n>0 for n in sizes),
            "Invalid insertion size roster")
    carried = {} if carried is None else carried
    single = len(base["banks"]) == 1
    results = {str(n):dict(lanes={lane:dict(status="INAPPLICABLE",reason="SINGLE_BANK")
                                if single and lane=="G" else dict(status="UNENTERED")
                                for lane in "LMG"}) for n in sizes}
    report = {} if progress is None else progress
    report.update(sizes=results,status="INCOMPLETE",cursor=None)
    capped = False
    try:
        charge(560 + 180*len(sizes) + 30*base["m"],1)
        for n in sizes:
            for lane,entry in carried.get(str(n),{}).items():
                require(lane in "LMG" and entry["status"] in ("POSITIVE","EXHAUSTED")
                        and not (single and lane=="G"), "Invalid exact prior lane carry")
                results[str(n)]["lanes"][lane] = dict(entry)
            bound = results[str(n)]["lanes"]
            require(not any(bound[a]["status"]=="POSITIVE" and bound[b]["status"]=="EXHAUSTED"
                            for a,b in ("LM","LG","MG")), "Contradictory exact lane carry")
        for n in sizes:
            lanes = results[str(n)]["lanes"]
            local_cache = {}
            for lane in "LMG":
                if lanes[lane]["status"] != "UNENTERED":
                    continue
                report["cursor"] = dict(n=n,lane=lane,action="lane_entry")
                charge(136,1)
                inherited_from = ("L" if lanes["L"]["status"]=="POSITIVE" else
                                  ("M" if lanes["M"]["status"]=="POSITIVE" else None))
                if inherited_from is not None and lane != "L":
                    prior = lanes[inherited_from]
                    lanes[lane] = dict(status="POSITIVE", evidence=prior["evidence"],
                                       inherited_from=inherited_from,witness=prior["witness"],
                                       reason="EXACT_LANE_INCLUSION")
                    continue
                allocate(base,n,lane,charge,cap_type=cap_type,progress=lanes[lane],local_cache=local_cache)
                if lanes[lane]["status"] == "POSITIVE":
                    require(not any(a==lane and lanes[b]["status"]=="EXHAUSTED" for a,b in ("LM","LG","MG")),
                            "Found positive contradicts exact lane carry")
                if lanes[lane]["status"] == "INCOMPLETE":
                    report["cursor"]["pending"] = lanes[lane].get("cursor")
                    report["reason"] = lanes[lane].get("reason")
                    capped = True
                    break
            if capped:
                break
    except cap_type as exc:
        report["reason"] = str(exc)
        capped = True
    if not capped:
        report.update(status="COMPLETE",cursor=None)
    return report
