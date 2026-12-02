"""Exact marked-height traversals using literal named actual edges."""

from itertools import combinations

from research.d293_compact_spectrum.model import need
from research.d293_compact_spectrum.search import Case, Limit, check_final
from research.d299_marked_sum_pairs.model import greedy, marked, restore


def primary(spec, case):
    base, root, cap = spec["base"], spec["root"], spec["cap"]
    names = base["vertices"]
    mark = spec["mark"]
    adjacent = {v: [] for v in names}
    try:
        for u, v in base["edges"]:
            case.charge()
            adjacent[u].append(v)
            adjacent[v].append(u)
    except Limit as error:
        return dict(status="INCOMPLETE",reason=str(error),palettes=0,nodes=0)
    count = len(names)-1
    labels = {root: 0}
    palettes = nodes = 0

    def visit(labels_left, weights_left, maximum):
        nonlocal nodes
        nodes += 1
        case.live(count*(len(labels)+1)+len(labels)+len(adjacent))
        if not labels_left:
            return dict(labels)
        best = None
        for v in names:
            case.charge(1+len(adjacent[v]))
            if v in labels:
                continue
            parents = [labels[u] for u in adjacent[v] if u in labels]
            if not parents:
                continue
            need(len(parents) == 1, "connected actual frontier")
            parent = parents[0]
            choices = []
            remaining = labels_left
            while remaining:
                case.charge()
                bit = remaining & -remaining
                remaining ^= bit
                value = bit.bit_length()-1
                weight = 1 << abs(value-parent)
                if weights_left & weight and (v!=mark or 2*value>=maximum):
                    choices.append((bit, value, weight))
            if not choices:
                return None
            if best is None or len(choices) < len(best[1]):
                best = (v, choices)
        need(best is not None, "nonempty actual frontier")
        v, choices = best
        for bit, value, weight in choices:
            case.charge()
            labels[v] = value
            found = visit(labels_left ^ bit, weights_left ^ weight,maximum)
            del labels[v]
            if found is not None:
                return found
        return None

    need(mark in adjacent and mark!=root and count>0,"two actual distinct marked hosts")
    try:
        for maximum in range(count, cap+1):
            case.charge()
            high = 1 << maximum
            for palette in combinations(range(1, maximum), count-1):
                case.charge(len(palette)+1)
                palettes += 1
                mask = sum(1 << x for x in palette)
                for end in adjacent[root]:
                    case.charge()
                    labels[end] = maximum
                    found = visit(mask,mask,maximum)
                    del labels[end]
                    if found is not None:
                        return dict(status="POSITIVE", labels=found, palettes=palettes, nodes=nodes)
    except Limit as error:
        return dict(status="INCOMPLETE", reason=str(error), palettes=palettes, nodes=nodes)
    return dict(status="EXHAUSTED", palettes=palettes, nodes=nodes)


def adverse(spec, case):
    base, root, cap = spec["base"], spec["root"], spec["cap"]
    edges = base["edges"]
    oriented = [(root, None)]
    admitted = {root}
    try:
        for parent, _ in oriented:
            for e in edges:
                case.charge()
                if parent in e:
                    child = e[1-e.index(parent)]
                    if child not in admitted:
                        oriented.append((child,parent))
                        admitted.add(child)
    except Limit as error:
        return dict(status="INCOMPLETE",reason=str(error),nodes=0)
    need(len(oriented) == len(base["vertices"]), "actual signed integration tree")
    labels = {root: 0}
    nodes = 0

    def integrate(pos, label_bits, weights):
        nonlocal nodes
        nodes += 1
        case.live(len(oriented)+len(labels)+pos)
        if pos == len(oriented):
            return dict(labels) if label_bits == weights and 2*labels[spec["mark"]]>=max(labels.values()) else None
        child, parent = oriented[pos]
        for w in range(cap, 0, -1):
            case.charge()
            w_bit = 1 << w
            if w_bit & weights:
                continue
            for delta in (-w, w):
                case.charge()
                value = labels[parent]+delta
                if not (1 <= value <= cap):
                    continue
                bit = 1 << value
                if bit & label_bits or (label_bits | bit | weights | w_bit).bit_count() > len(edges):
                    continue
                labels[child] = value
                found = integrate(pos+1,label_bits | bit,weights | w_bit)
                del labels[child]
                if found is not None:
                    return found
        return None

    try:
        found = integrate(1,0,0)
    except Limit as error:
        return dict(status="INCOMPLETE", reason=str(error), nodes=nodes)
    return dict(status="POSITIVE", labels=found, nodes=nodes) if found is not None else dict(status="EXHAUSTED", nodes=nodes)


def checked(spec, f, meter):
    need(marked(spec,f,meter.charge),"exact compact half-height base")
    L,m = max(f.values()),spec["row"]["order"]-1
    scale = 2*(m//(2*L))
    need(scale>=2,"admitted actual reconstruction scale")
    cert = restore(spec,f,scale,greedy(spec,f,scale,meter.charge),meter.charge)
    row = spec["row"]
    check_final(row, [cert["labels"][v] for v in row["graph"]["vertices"]], meter)
    return cert


def run_science(rows, folder, meter):
    results = {}
    stopped = None
    adverse_starts = 0
    primary_starts = 0
    for spec in rows:
        name = spec["row"]["case"]
        meter.charge()
        if stopped:
            results[name] = "UNVISITED"
            continue
        counter = Case(meter, 16_000_000)
        result = primary(spec, counter)
        counter.flush()
        primary_starts += 1
        data = dict(base=spec["digest"], original=spec["row"]["digest"],
                    reverse=spec["row"]["reverse_digest"], primary=result,
                    primary_events=counter.events, primary_live=counter.max_live)
        status = result["status"]
        if status == "EXHAUSTED" and not adverse_starts:
            adverse_starts += 1
            counter = Case(meter, 32_000_000)
            second = adverse(spec, counter)
            counter.flush()
            data.update(adverse=second, adverse_events=counter.events, adverse_live=counter.max_live)
            status, result = second["status"], second
            if status == "EXHAUSTED":
                status = "COMPACT_EXCLUDED"
            elif status == "POSITIVE":
                status = "CONTRADICTION_REVIEW_REQUIRED"
        elif status == "EXHAUSTED":
            status = "INCOMPLETE"
            data["reason"] = "independent adverse start already consumed"
        if status in {"POSITIVE", "CONTRADICTION_REVIEW_REQUIRED"}:
            data["certificate"] = checked(spec, result["labels"], meter)
        if status != "POSITIVE":
            stopped = name
        data["status"] = status
        results[name] = status
        meter.write(folder/(name+".json"), data)
    meter.write(folder/"DISPOSITIONS.json", results)
    return dict(dispositions=results, primary_starts=primary_starts, adverse_starts=adverse_starts, stopped=stopped)
