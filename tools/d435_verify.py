"""Independently verify a retained source-stock witness and its named graft."""

from collections import Counter

from d430_engine import edge, require, same_graph
from d433_verify import graft_certificate
from lcl.verify import verify_certificate


def _resource_cycles(mapping):
    unvisited = set(mapping)
    require(unvisited == set(mapping.values()), "Residual label-to-payment positions are not a permutation")
    cycles = []
    while unvisited:
        start = min(unvisited)
        current, cycle = start,[]
        while current in unvisited:
            unvisited.remove(current)
            cycle.append(current)
            current = mapping[current]
        require(current==start, "Residual positions failed to return to their actual cycle")
        cycles.append(cycle)
    return cycles


def check_stock_witness(row, stock, n, labels):
    actual = row["shell"]
    outer, spine = actual["graph"], actual["spine"]
    alternative = stock["shell"]
    banks, original_banks = alternative["banks"], actual["banks"]
    vector = stock["vector"]
    donor = row["donor"]
    m = len(outer["edges"])
    require(type(n) is int and n==row["n"] and 1<=n<=4 and m<=13 and m+n+1<=16
            and 1<=len(spine)<=5 and spine==alternative["spine"]
            and donor==stock["donor"]==spine[-1] and same_graph(outer,alternative["graph"])
            and len(spine)==len(vector)==len(banks)==len(original_banks)
            and all(type(k) is int and k>=0 for k in vector) and sum(vector)<=6,
            "Wrong frozen source-stock scope or actual graft")
    require(set(labels)==set(outer["vertices"]) and all(type(x) is int for x in labels.values())
            and sorted(labels.values())==list(range(m+1)),
            "Returned actual source is not a rank bijection")
    cut = labels[donor]+1
    sweep = stock["sweep"]
    aux_labels = sweep["labels"]
    aux = sweep["graph"]
    aux_check = verify_certificate(aux, aux_labels)
    require(aux_check["valid"] and set(aux_labels)==set(labels) and sweep["cut"]==cut
            and all(aux_labels[v]==labels[v] for v in spine)
            and sorted(sweep["low"])==sorted(v for v,x in aux_labels.items() if x<cut),
            "Auxiliary graceful source, actual spine marks or cut changed")
    pre = sweep["pre_complement_labels"]
    require(type(sweep["complemented"]) is bool and set(pre)==set(aux_labels)
            and all(type(x) is int for x in pre.values())
            and aux_labels=={v:m-x if sweep["complemented"] else x for v,x in pre.items()},
            "Frozen orientation changed the independent auxiliary source labels")
    backbone = [edge(u,v) for u,v in zip(spine,spine[1:])]
    fixed_edges = list(backbone)
    auxiliary_edges = list(backbone)
    terminal_owner, aux_source = {},{}
    by_rank, by_weight = {},{}
    inventory = {}
    suffix = 0
    for i in reversed(range(len(spine))):
        b, old, h, r = banks[i],original_banks[i],spine[i],vector[i]
        source_names = stock["source_names"][h]
        quota = sum(len(terms) for terms in old["branches"].values())
        names_fixed = [*old["branches"],*old["directs"]]
        size = len(names_fixed)+r
        require(b["host"]==old["host"]==h and b["branches"]==old["branches"] and b["directs"]==old["directs"]
                and b["h"]==labels[h] and b["tau"] in (-1,1) and type(b["tau"]) is int
                and b["stock"]==size and b["M"]==suffix and b["source_count"]==r==len(source_names)
                and b["source_names"]==source_names,
                "Changed literal bank coordinates, source stock or physical owners")
        expected = {str(x): labels[h]+b["tau"]*(suffix+x) for x in range(1,size+1)}
        require(b["ranks"]==expected and b["coords"]==list(range(1,size+1))
                and sorted(expected.values())==sorted(aux_labels[v] for v in (*names_fixed,*source_names))
                and (labels[h]<cut)==(b["tau"]==1),
                "Source-bank vertices or prescribed ranks differ from the auxiliary sweep")
        for x,y in expected.items():
            coord = int(x)
            w = suffix+coord
            require(y not in by_rank and w not in by_weight and (y>=cut)==(b["tau"]==1),
                    "Duplicate or wrongly sided source-bank resource")
            by_rank[y] = (h,coord,w)
            by_weight[w] = (h,coord,y)
        info = dict(host=h,host_rank=labels[h],polarity=b["tau"],offset=suffix,source_stock=r,
                    physical_demand=quota,center_coords={},direct_coords={},terminal_sources=[],terminal_weights=[])
        inventory[h] = info
        for v in names_fixed:
            require(labels[v] in by_rank and by_rank[labels[v]][0]==h, "Moved fixed actual owner outside its bank")
            kind = "center_coords" if v in old["branches"] else "direct_coords"
            info[kind][v] = by_rank[labels[v]][1]
            fixed_edges.append(edge(h,v))
        for c,terminals in old["branches"].items():
            require(terminals,"Physical branch quota disappeared")
            for v in terminals:
                require(v not in terminal_owner,"Actual terminal occurs twice")
                terminal_owner[v] = (h,c)
        for v in source_names:
            require(v not in aux_source,"Auxiliary terminal occurs twice")
            aux_source[v] = h
        auxiliary_edges.extend(edge(h,v) for v in (*names_fixed,*source_names))
        suffix += size+1
    auxiliary_expected = dict(vertices=outer["vertices"],edges=sorted(auxiliary_edges))
    actual_expected = dict(vertices=outer["vertices"],
                           edges=sorted([*fixed_edges,*(edge(v,c) for v,(_,c) in terminal_owner.items())]))
    require(set(stock["source_names"])==set(spine) and stock["source_host_of"]==aux_source
            and set(terminal_owner)==set(aux_source) and sum(vector)==len(terminal_owner)
            and same_graph(auxiliary_expected,aux) and same_graph(actual_expected,outer),
            "Temporary source names or an altered physical edge reached the original")
    require(len(sweep["collapse"])==len(terminal_owner)
            and sorted(map(tuple,sweep["collapse"]))==sorted((aux_source[v],c,v)
                                                             for v,(_,c) in terminal_owner.items()),
            "Frozen auxiliary-to-actual incidence transport is incomplete")
    require([list(x) for x in sweep["spine_payments"]]
            ==[[u,v,abs(labels[u]-labels[v])] for u,v in zip(spine,spine[1:])]
            and set(by_rank).isdisjoint(labels[v] for v in spine)
            and set(by_rank)|{labels[v] for v in spine}==set(range(m+1))
            and sorted([*by_weight,*(abs(labels[u]-labels[v]) for u,v in backbone)])==list(range(1,m+1)),
            "Original spine plus independent bank resources do not partition both palettes")
    strict = any((labels[u]<cut)==(labels[v]<cut) for u,v in outer["edges"])
    checked = graft_certificate(outer,donor,n,row["originals"][str(n)],labels,strict=strict)
    payments = {tuple(raw["edge"]):raw for raw in checked["rows"]}
    fixed_weights = set()
    for ep in fixed_edges:
        raw = payments[ep]
        require(raw["crossing"],"Physical fixed edge lost its crossing")
        fixed_weights.add(raw["compensated"])
    terminal_rows, resource_map = [],{}
    src_side, dst_side, side_cells = Counter(),Counter(),Counter()
    for v,(destination,c) in sorted(terminal_owner.items()):
        x, center_rank = labels[v],labels[c]
        raw = payments[edge(v,c)]
        y = raw["compensated"]
        require(x in by_rank and y in by_weight and y not in fixed_weights,
                "Actual terminal took fixed backbone or owner resource")
        source, source_coord, _ = by_rank[x]
        image, image_coord, image_rank = by_weight[y]
        inventory[source]["terminal_sources"].append(source_coord)
        inventory[image]["terminal_weights"].append(image_coord)
        s,d = int(x>=cut),int(center_rank>=cut)
        src_side[s] += 1
        dst_side[d] += 1
        side_cells[s,d] += 1
        resource_map[x] = image_rank
        terminal_rows.append(dict(name=v,center=c,source_bank=source,destination_bank=destination,
                                  weight_bank=image,rank=x,center_rank=center_rank,source_coord=source_coord,
                                  weight_coord=image_coord,raw=raw["raw"],corrected=y,same_side=s==d,
                                  sign=1 if center_rank>x else -1))
    for bank in inventory.values():
        bank["terminal_sources"].sort()
        bank["terminal_weights"].sort()
        require(bank["terminal_sources"]==bank["terminal_weights"]
                and len(bank["terminal_sources"])==bank["source_stock"],
                "Exact source stock or payment-slot consumption changed")
    a,b = side_cells[1,1],side_cells[0,0]
    d = src_side[1]-dst_side[0]
    hi,lo = max(0,m-cut-n),max(0,cut-1-n)
    low_fixed = sum(labels[v]<cut for v in spine)+sum(
        len(x["center_coords"])+len(x["direct_coords"]) for x in inventory.values() if x["polarity"]==-1)
    require(a-b==d and max(0,d)<=a<=min(src_side[1],dst_side[1],hi,d+lo,(max(hi,lo)+d)//2)
            and a+b==checked["noncrossing"] and cut==low_fixed+src_side[0],
            "Cut or actual named side conservation disagrees")
    side = dict(source_high=src_side[1],source_low=src_side[0],demand_high=dst_side[1],demand_low=dst_side[0],
                d=d,same_high=a,same_low=b,high_to_low=side_cells[1,0],low_to_high=side_cells[0,1],
                high_capacity=hi,low_capacity=lo,forced_same_side=abs(d),fixed_low=low_fixed)
    return checked | dict(stock=stock["key"],source_vector=list(vector),strict=strict,side=side,
                          auxiliary_digest=aux_check["graph_digest"],sections=[inventory[h] for h in spine],
                          terminal_rows=terminal_rows,resource_cycles=_resource_cycles(resource_map))
