"""Literal band analysis and pre-count matched selection."""
from collections import Counter
from itertools import combinations
from circulation375 import all_widths, band_maps, check_frame, recipes
from reduction372 import indices, projected, reduce_support


def anchors(layout, meter):
    g = layout["g"]
    size = len(g)
    by_rank = {x:u for u,x in enumerate(g)}
    spans = sorted([(min(g[u],g[v]),max(g[u],g[v])) for u,v in layout["core_edges"]]
                   + [(0,size)], key=lambda s:s[1]-s[0])
    anchor_by_cut = {}
    active = 0
    for (lo,hi),(newlo,newhi) in zip(reversed(spans),reversed(spans[:-1])):
        meter.charge("ops",8)
        if newlo != lo:
            assert newlo == lo+1 and newhi == hi
            cut, removed, opposite = newlo,lo,hi
        else:
            assert newhi == hi-1
            cut, removed, opposite = hi,hi,lo
        anchor_by_cut[cut] = by_rank[opposite]
        if removed == active:
            active = opposite
    lo,hi = spans[0]
    assert active in (lo,hi) and hi == lo+1 and hi not in anchor_by_cut
    anchor_by_cut[hi] = by_rank[active]
    return anchor_by_cut


def capacities(triples, q, meter):
    rows = [set() for _ in q]
    cols = [set() for _ in q]
    for x,d,u in triples:
        meter.charge("ops",3)
        rows[u].add(x)
        cols[u].add(d)
    meter.charge("ops",len(q)*3)
    return [(len(xs),len(ds)) for xs,ds in zip(rows,cols,strict=True)]


def pair_choices(frame, q, anchor_map, meter):
    bands,h = frame["bands"],frame["h"]
    by_coord = {x:u for u,x in enumerate(h)}
    la,db,_ = band_maps(bands)
    raw = {tuple(triple) for triple in frame["raw"]}
    pairs = []
    for left,right in combinations(bands,2):
        meter.charge("ops",12)
        i,w,r,d = left
        j,v,s,e = right
        a = anchor_map[i]
        if w != v or anchor_map[j] != a:
            continue
        u = by_coord.get(r+s+w-1-h[a])
        if u is None or u == a or q[u] < 2*w:
            continue
        left_side = h[u] < r and h[a] >= s+w
        right_side = h[a] < r and h[u] >= s+w
        if not (left_side or right_side):
            continue
        xs = set(range(r,r+w))
        ys = set(range(s,s+w))
        wd = set(range(d,d+w))
        we = set(range(e,e+w))
        meter.charge("ops",10*w)
        if ({abs(x-h[u]) for x in xs} != we or {abs(x-h[u]) for x in ys} != wd
                or any((x,abs(x-h[u]),u) not in raw for x in xs|ys)):
            continue
        debit = list(q)
        debit[u] -= 2*w
        free = [x for x in frame["R"] if x not in xs|ys]
        needed = [z for z in frame["D"] if z not in wd|we]
        auxiliary = [t for t in frame["raw"] if t[0] in free and t[1] in needed
                     and la[t[0]]==db[t[1]] and debit[t[2]]]
        meter.charge("ops",6*len(frame["raw"]))
        rr,_,_ = indices(auxiliary,free,needed,meter)
        proj = projected(free,needed,rr,meter)
        cap = capacities(auxiliary,debit,meter)
        active = {anchor_map[b[0]] for b in bands if b[0] not in (i,j)}
        stranded = [[v,z] for v,z in enumerate(debit) if z and v not in active]
        bad = [a for a,z in enumerate(debit) if z>min(cap[a])]
        reduction = reduce_support(free,needed,auxiliary,debit,h,meter)
        viable = "hall" not in proj and not bad and reduction["contradiction"] is None
        pairs.append({"pair":[i,j],"anchor":a,"host":u,"width":w,
                      "orientation":"upper-anchor" if left_side else "lower-anchor",
                      "stranded":stranded,"q_debit":debit,"capacity_rejects":bad,
                      "projection":{k:v for k,v in proj.items() if k!="component"},
                      "auxiliary_contradiction":reduction["contradiction"],"viable":viable})
    return pairs


def add_nested(row,layout,meter):
    bands,q = row["bands"],layout["q"]
    la,db,_ = band_maps(bands)
    active = {layout["anchors"][b[0]] for b in bands}
    not_anchors = [u for u,n in enumerate(q) if n and u not in active]
    own = [t for t in row["raw"] if la[t[0]]==db[t[1]]]
    cap = capacities(own,q,meter)
    row["nonanchor"] = [[u,q[u],*cap[u]] for u in not_anchors]
    row["nonanchor_capacity"] = not any(q[u]>min(cap[u]) for u in not_anchors)
    row["cut_caps"] = []
    for i,w,r,d in bands:
        internal,outgoing,incoming = [],[],[]
        for t in row["raw"]:
            meter.charge("ops",3)
            left,right = la[t[0]]==i,db[t[1]]==i
            if left and right:
                internal.append(t)
            elif left:
                outgoing.append(t)
            elif right:
                incoming.append(t)
        a,b = capacities(outgoing,q,meter),capacities(incoming,q,meter)
        cap_i = min(w,len(row["R"])-w,
                    sum(min(n,*a[u]) for u,n in enumerate(q)),
                    sum(min(n,*b[u]) for u,n in enumerate(q)),
                    sum(min(n,min(a[u])+min(b[u])) for u,n in enumerate(q))//2)
        meter.charge("ops",10*len(q))
        row["cut_caps"].append([i,cap_i])
        if not cap_i and not row["own"] and row["necessary"] is None:
            rows,cols = list(range(r,r+w)),list(range(d,d+w))
            ix,_,_ = indices(internal,rows,cols,meter)
            test = projected(rows,cols,ix,meter)
            if "hall" in test:
                row["necessary"]=["zero-cross-cut-and-internal-Hall",i,*test["hall"]]
    row["pair_choices"] = pair_choices(row,q,layout["anchors"],meter)
    row["W_screen"] = any(p["viable"] for p in row["pair_choices"])


def adjacent(width):
    for i in range(len(width)-1):
        for donor,recipient in ((i,i+1),(i+1,i)):
            if width[donor]:
                b = list(width)
                b[donor] -= 1
                b[recipient] += 1
                yield tuple(b)


def reference_widths(size, count, meter):
    average,remainder = divmod(count,size)
    if not remainder:
        reference = (average-1,)+(average,)*(size-1)
        out = [reference,*sorted(set(adjacent(reference)))[:2]]
    else:
        assert count in (size-1,size+1),count
        reference = (0,)+(1,)*(size-1)
        delta = count-size
        candidates = set()
        for i,w in enumerate(reference):
            if w+delta>=0:
                wd = list(reference)
                wd[i] += delta
                candidates.add(tuple(wd))
        out = sorted(candidates)[:2]
    meter.charge("ops",32*size*size)
    return out


def select(facts,maps,shapes,count,meter):
    references = [(i,w) for i in (0,2) for w in reference_widths(len(maps[i]["g"]),count,meter)]
    assert all(key in facts for key in references),references
    used = set(references)
    qualified = {cat:[] for cat in "ABC"}
    for i in (0,2):
        for a in shapes:
            for j,n in enumerate(a[:-1]):
                meter.charge("comparisons")
                if not n:
                    continue
                meter.charge("ops",3*len(a))
                b = list(a)
                b[j] -= 1
                b[j+1] += 1
                left,right = (i,tuple(b)),(i,a)
                f,g = facts.get(left),facts.get(right)
                if f is None or g is None:
                    continue
                if not f["necessary"] and not g["necessary"] and f["W"]!=g["W"]:
                    qualified["A"].append((left,right))
                if f["full"] and g["full"] and (f["own"],f["nonanchor"])!=(g["own"],g["nonanchor"]):
                    qualified["C"].append((left,right))
        for w in shapes:
            meter.charge("comparisons")
            left,right = (i,w),(i+1,w)
            f,g = facts.get(left),facts.get(right)
            if f and g and f["full"] and g["full"] and (f["ext"],f["D"])!=(g["ext"],g["D"]):
                qualified["B"].append((left,right))
    pairs = {}
    for cat,options in qualified.items():
        chosen = []
        meter.charge("ops",1+len(options)*max(1,len(options).bit_length()))
        for pair in sorted(options):
            meter.charge("ops")
            if len(chosen)<2 and not any(k in used for k in pair):
                chosen.append(pair)
                used.update(pair)
        pairs[cat] = {"qualifying":len(options),"selected":chosen}
    additional = {}
    for cat in ("W-screen","nonextremal-no-pair"):
        chosen,total = [],0
        for key,f in facts.items():
            meter.charge("ops")
            if f["W"] is None or f["necessary"]:
                continue
            if (cat=="W-screen" and f["W"]) or (cat=="nonextremal-no-pair" and not f["pair"] and not any(f["ext"])):
                total += 1
                if len(chosen)<2 and key not in used:
                    chosen.append(key)
                    used.add(key)
        additional[cat] = {"qualifying":total,"selected":chosen}
    assert len(used)<=24
    return {"reference":references,"pairs":pairs,"additional":additional,"keys":sorted(used)}


def geometry(record,meter,emit):
    maps = recipes(record,meter)
    count = 1+sum(maps[0]["q"])
    for layout in maps:
        if layout["recipe"]=="comparison":
            layout["threshold"] = None
            layout["anchors"] = None
            layout["nonanchor_quotas"] = None
        else:
            layout["anchors"] = anchors(layout,meter)
            reach = set(layout["anchors"].values())
            layout["nonanchor_quotas"] = [[u,q] for u,q in enumerate(layout["q"]) if q and u not in reach]
    shapes = all_widths(count-1,len(maps[0]["g"]),meter)
    emit({"event":"maps","layouts":maps,"menu":len(shapes)})
    facts,offsets = {},{}
    summary = Counter()
    for i,layout in enumerate(maps):
        for widths in shapes:
            meter.charge("geometry")
            key = (i,widths)
            row = check_frame(layout,widths,key,meter)
            if "R" not in row:
                offsets[key] = emit(row)
                summary["inadmissible"] += 1
                continue
            if "bands" in row:
                add_nested(row,layout,meter)
                summary["nested"] += 1
                if row["pair_choices"]:
                    summary["W-eligible"] += 1
                if row["W_screen"]:
                    summary["W-necessary-viable"] += 1
            offsets[key] = emit(row)
            summary["admissible"] += 1
            if row["full"]:
                summary["full-projection"] += 1
            if row["necessary"]:
                summary["necessary-rejection"] += 1
            if any(word is not None for word in row["extremes"]):
                summary["extremal"] += 1
            facts[key] = {"full":row["full"],"necessary":row["necessary"] is not None,
                          "ext":tuple(x is not None for x in row["extremes"]),"D":tuple(row["D"]),
                          "own":row.get("own"),"nonanchor":row.get("nonanchor_capacity"),
                          "W":row.get("W_screen"),"pair":bool(row.get("pair_choices"))}
    panel = select(facts,maps,shapes,count,meter)
    panel["offsets"] = [offsets[k] for k in panel["keys"]]
    return maps,panel,dict(summary)
