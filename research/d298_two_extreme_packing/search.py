"""Metered indexed distance packing, with a separate least-slot traversal."""

from collections import Counter
from itertools import combinations_with_replacement

from research.d293_compact_spectrum.model import need
from research.d293_compact_spectrum.search import Case, Limit


ORDERS = (6,9,12,15,18)


def registry(charge):
    groups = []
    for L in ORDERS:
        profiles = []
        for distances in combinations_with_replacement(range(1,L//2+1),L//3):
            charge(1+len(distances))
            key = f"{L}:"+",".join(map(str,distances))
            profiles.append(dict(key=key,distances=list(distances)))
        groups.append(dict(L=L,slots=list(range(L)),profiles=profiles))
    need([len(g["profiles"]) for g in groups]==[6,20,126,462,3003],"exact five roster counts")
    return dict(groups=groups)


def verify_pairs(L, distances, pairs, charge):
    charge(1+len(distances)+len(pairs))
    actual = Counter()
    used = set()
    for a,b in pairs:
        charge()
        if type(a) is not int or type(b) is not int or not 0<=a<b<L or a in used or b in used:
            return False
        used.update((a,b))
        actual[b-a] += 1
    return actual == Counter(distances)


def primary(L, distances, counter, ceiling, retained=0):
    start = counter.events
    nodes = 0
    counts = Counter(distances)
    witness = []

    def charge(amount=1):
        if counter.events-start+amount > ceiling:
            raise Limit("individual profile event ceiling")
        counter.charge(amount)

    def visit(used, left):
        nonlocal nodes
        charge()
        nodes += 1
        if not left:
            return list(witness)
        best = None
        for dist in counts:
            charge()
            if counts[dist] == 0:
                continue
            options = []
            for i in range(L-dist):
                charge()
                pair = (1<<i)|(1<<(i+dist))
                if not used & pair:
                    options.append((i,i+dist,pair))
            if not options:
                return None
            if best is None or len(options)<len(best[1]):
                best = (dist,options)
        # At most left distances' options for the current comparison, and one
        # selected option list on each active frame. Include the retained rows.
        size = retained+2*L*(len(witness)+2)+len(counts)+1
        charge()
        if size>100_000:
            raise Limit("live state ceiling")
        counter.max_live = max(counter.max_live,size)
        dist, options = best
        counts[dist] -= 1
        for i,j,bits in options:
            charge()
            witness.append((i,j))
            found = visit(used|bits,left-1)
            witness.pop()
            if found is not None:
                counts[dist] += 1
                return found
        counts[dist] += 1
        return None

    try:
        charge(len(distances)+1)
        found = visit(0,len(distances))
    except Limit as error:
        return dict(status="INCOMPLETE",reason=str(error),nodes=nodes,events=counter.events-start)
    return dict(status="POSITIVE" if found is not None else "EXHAUSTED",pairs=found,
                nodes=nodes,events=counter.events-start)


def adverse(L, distances, counter, retained=0):
    remaining = Counter(distances)
    found = []
    nodes = 0

    def scan(unprocessed,left):
        nonlocal nodes
        counter.live(retained+L*(L+1)+len(remaining)+len(found)+1)
        nodes += 1
        if not left:
            return list(found)
        if len(unprocessed)<2*left:
            return None
        u,*later = unprocessed
        result = scan(later,left)
        if result is not None:
            return result
        for v in later:
            counter.charge()
            dist = v-u
            if not remaining[dist]:
                continue
            counter.charge(len(later)+1)
            remaining[dist] -= 1
            found.append((u,v))
            result = scan([w for w in later if w!=v],left-1)
            found.pop()
            remaining[dist] += 1
            if result is not None:
                return result
        return None

    try:
        counter.charge(len(distances)+L)
        result = scan(list(range(L)),len(distances))
    except Limit as error:
        return dict(status="INCOMPLETE",reason=str(error),nodes=nodes,events=counter.events)
    return dict(status="POSITIVE" if result is not None else "EXHAUSTED",
                pairs=result,nodes=nodes,events=counter.events)


def resolve(first, second):
    if first != "EXHAUSTED":
        return first
    if second == "EXHAUSTED":
        return "EXCLUDED"
    if second == "POSITIVE":
        return "CONTRADICTION_REVIEW_REQUIRED"
    return "INCOMPLETE"


def run_science(roster, folder, meter):
    stop = None
    started = adverse_starts = visited = 0
    summary = []
    for group in roster["groups"]:
        L = group["L"]
        rows = []
        counter = Case(meter,16_000_000)
        if stop is None:
            started += 1
        for profile in group["profiles"]:
            key,distances = profile["key"],profile["distances"]
            if stop is not None:
                meter.charge()
                rows.append(dict(key=key,status="UNVISITED"))
                continue
            retained = 2*(len(rows)+3617)+32
            first = primary(L,distances,counter,200_000,retained=retained)
            visited += 1
            item = dict(key=key,primary=first)
            second = None
            if first["status"] == "EXHAUSTED":
                need(adverse_starts==0,"single adverse start")
                counter.flush()
                adverse_counter = Case(meter,32_000_000)
                second = adverse(L,distances,adverse_counter,retained)
                adverse_counter.flush()
                adverse_starts += 1
                item["adverse"] = second
                item["adverse_live"] = adverse_counter.max_live
            chosen = first if second is None else second
            status = resolve(first["status"],None if second is None else second["status"])
            if "pairs" in chosen and chosen["pairs"] is not None:
                need(verify_pairs(L,distances,chosen["pairs"],meter.charge),"exact adopted index-pair operand")
            rows.append(item | dict(status=status))
            if status != "POSITIVE":
                stop = key
        counter.flush()
        meter.write(folder/f"L{L}.json",dict(L=L,rows=rows,group_events=counter.events,
                    maximum_live=counter.max_live))
        summary.append(dict(L=L,counts=dict(Counter(row["status"] for row in rows))))
    meter.write(folder/"DISPOSITIONS.json",summary)
    return dict(groups=summary,primary_starts=started,adverse_starts=adverse_starts,
                visited=visited,stopped=stop)
