"""Bind frozen D435 source banks and reuse exact D434 joint allocation."""

from collections import Counter

from d434_quota import _materialize, _search, edge, require


def side_screen(m, n, cut, source_high, source_low, demand_high, demand_low):
    """Exact aggregate count feasibility, conditional on the particular cut."""
    require(all(type(v) is int for v in (m,n,cut,source_high,source_low,demand_high,demand_low))
            and m >= 0 and n >= 1 and 1 <= cut <= m+1
            and min(source_high,source_low,demand_high,demand_low) >= 0
            and source_high+source_low == demand_high+demand_low,
            "Inconsistent actual source and destination side totals")
    hi = max(0,m-cut-n)
    lo = max(0,cut-1-n)
    d = source_high-demand_low
    lower = max(0,d)
    upper = min(source_high,demand_high,hi,d+lo,(max(hi,lo)+d)//2)
    return dict(cut=cut,source_high=source_high,source_low=source_low,demand_high=demand_high,
                demand_low=demand_low,d=d,high_capacity=hi,low_capacity=lo,minimum_same_side=abs(d),
                high_interval=[lower,upper],feasible=lower<=upper,clean_possible=lower==0 and upper>=0 and d==0)


def prepare(row, stock, charge):
    """Validate independent resources without changing physical destinations."""
    physical, shell = row["shell"], stock["shell"]
    graph = physical["graph"]
    names = tuple(graph["vertices"])
    m, n = len(names)-1, row["n"]
    charge(1800 + 280*(m+2)**2,1)
    require(0 <= m <= 13 and type(n) is int and 1 <= n <= 4 and m+n+1 <= 16
            and len(names)==len(set(names)) and all(isinstance(v,str) and v for v in names),
            "Wrong D435 literal shell or insertion size")
    owned_edges = tuple(edge(*e) for e in graph["edges"])
    require(sorted(shell["graph"]["vertices"])==sorted(names)
            and sorted(edge(*e) for e in shell["graph"]["edges"])==sorted(owned_edges),
            "Source stock changed the physical shell")
    spine, donor = tuple(physical["spine"]), row["donor"]
    require(1 <= len(spine) <= 5 and len(set(spine))==len(spine) and set(spine)<=set(names)
            and tuple(shell["spine"])==spine and donor==stock["donor"]==spine[-1],
            "Auxiliary stock changed the actual spine or donor")
    vector, raw_banks, old_banks = tuple(stock["vector"]), tuple(shell["banks"]), tuple(physical["banks"])
    require(len(vector)==len(raw_banks)==len(old_banks)==len(spine)
            and all(type(r) is int and r>=0 for r in vector) and sum(vector)<=6,
            "Invalid frozen source-stock vector")
    sweep = stock["sweep"]
    auxiliary, aux_labels, initial = (sweep[k] for k in ("graph","labels","pre_complement_labels"))
    complemented = sweep["complemented"]
    require(type(complemented) is bool and set(aux_labels)==set(initial)==set(names)
            and all(type(v) is int for v in (*aux_labels.values(),*initial.values()))
            and sorted(aux_labels.values())==sorted(initial.values())==list(range(m+1))
            and all(aux_labels[v]==(m-initial[v] if complemented else initial[v]) for v in names),
            "Invalid numerical orientation or auxiliary inventory")
    cut = aux_labels[donor]+1
    require(type(sweep["cut"]) is int and sweep["cut"]==cut
            and sorted(sweep["low"])==sorted(v for v in names if aux_labels[v]<cut),
            "Auxiliary cut changed the actual donor or low stock")
    spine_edges = [edge(u,v) for u,v in zip(spine,spine[1:])]
    actual_edges, auxiliary_edges = list(spine_edges),list(spine_edges)
    points, colors, banks, actual_names = [],[],[],list(spine)
    centers, assigned_sources, destinations, ranks = [],{},{},{}
    low_fixed = sum(aux_labels[v]<cut for v in spine)
    source_side, demand_side = Counter(),Counter()
    suffix = m
    for i,(host,r,original,bank) in enumerate(zip(spine,vector,old_banks,raw_banks)):
        branches = bank["branches"]
        direct_names = tuple(bank["directs"])
        source_names = tuple(stock["source_names"][host])
        require(host==original["host"]==bank["host"] and branches==original["branches"]
                and direct_names==tuple(original["directs"]) and len(source_names)==r
                and tuple(bank["source_names"])==source_names and type(bank["source_count"]) is int
                and bank["source_count"]==r, "Source stock changed physical quotas or auxiliary hosts")
        require(set(source_names)<=set(names) and not set(source_names).intersection(assigned_sources)
                and len(set(source_names))==r, "Actual auxiliary terminal changed or repeated")
        assigned_sources.update((v,host) for v in source_names)
        physical_neighbors = [*branches,*direct_names]
        actual_names.extend(physical_neighbors)
        actual_edges.extend(edge(host,v) for v in physical_neighbors)
        auxiliary_edges.extend(edge(host,v) for v in (*physical_neighbors,*source_names))
        size = len(physical_neighbors)+r
        suffix -= size
        offset = suffix
        suffix -= int(i<len(spine)-1)
        tau,h = bank["tau"],bank["h"]
        require(type(bank["stock"]) is type(bank["M"]) is type(h) is type(tau) is int
                and bank["stock"]==size and bank["M"]==offset and offset>=0
                and tau in (-1,1) and h==aux_labels[host] and (h<cut)==(tau==1),
                "Wrong independently frozen host, bank size, side or suffix offset")
        coords = tuple(range(1,size+1))
        values = {str(x):h+tau*(offset+x) for x in coords}
        require(tuple(bank["coords"])==coords and values==bank["ranks"]
                and sorted(values.values())==sorted(aux_labels[v] for v in (*physical_neighbors,*source_names))
                and all((v>=cut)==(tau==1) for v in values.values()),
                "Frozen auxiliary rank slots do not match their named owners")
        ranks[host] = h
        source_side[tau] += r
        low_fixed += len(physical_neighbors)*(tau==-1)
        point_ids = tuple(range(len(points),len(points)+size))
        points.extend((i,x,values[str(x)],offset+x) for x in coords)
        branch_colors = []
        for center,actual_pool in sorted(branches.items()):
            terminals = tuple(sorted(actual_pool))
            require(terminals and len(set(terminals))==len(terminals)
                    and not set(terminals).intersection(destinations), "Invalid literal physical center pool")
            destinations.update((v,center) for v in terminals)
            actual_names.extend(terminals)
            actual_edges.extend(edge(center,v) for v in terminals)
            demand_side[tau] += len(terminals)
            branch_colors.append(len(colors))
            centers.append(len(colors))
            colors.append(dict(bank=i,name=center,names=terminals,quota=len(terminals),direct=False))
        direct_color = len(colors)
        colors.append(dict(bank=i,name=host,names=tuple(sorted(direct_names)),
                           quota=len(direct_names),direct=True))
        banks.append(dict(host=host,h=h,tau=tau,offset=offset,points=point_ids,
                          centers=tuple(branch_colors),direct=direct_color,terminal_count=r))
    require(set(stock["source_names"])==set(spine) and stock["source_host_of"]==assigned_sources
            and set(assigned_sources)==set(destinations) and cut==low_fixed+source_side[-1] and suffix==0,
            "Wrong total or unavailable numerical-side source stock")
    require(sorted(map(tuple,sweep["collapse"]))==sorted((assigned_sources[v],c,v)
                                                          for v,c in destinations.items()),
            "Frozen auxiliary-to-actual incidence transport changed")
    require(len(actual_names)==len(names) and set(actual_names)==set(names)
            and len(owned_edges)==len(actual_edges)==len(auxiliary_edges)==m
            and sorted(owned_edges)==sorted(actual_edges)
            and sorted(auxiliary["vertices"])==sorted(names)
            and sorted(edge(*e) for e in auxiliary["edges"])==sorted(auxiliary_edges),
            "Temporary source edges leaked into the original, or literal names changed")
    spine_payments = [abs(ranks[u]-ranks[v]) for u,v in zip(spine,spine[1:])]
    require([list(x) for x in sweep["spine_payments"]]
            ==[[u,v,d] for u,v,d in zip(spine,spine[1:],spine_payments)]
            and all((aux_labels[u]<cut)!=(aux_labels[v]<cut) for u,v in auxiliary_edges)
            and sorted([*spine_payments,*(p[3] for p in points)])==list(range(1,m+1)),
            "Auxiliary D330 crossing spectrum or actual spine identity changed")
    side = side_screen(m,n,cut,source_side[1],source_side[-1],demand_side[1],demand_side[-1])
    frozen_counts = dict(source_hi=side["source_high"],source_lo=side["source_low"],
                         target_hi=side["demand_high"],target_lo=side["demand_low"],
                         difference=side["d"],high_capacity=side["high_capacity"],low_capacity=side["low_capacity"],
                         same_high_min=side["high_interval"][0],same_high_max=side["high_interval"][1],
                         feasible=side["feasible"])
    require(stock["aggregate"]==frozen_counts,"Frozen aggregate claim disagrees with actual stock")
    return dict(graph=graph,donor=donor,m=m,n=n,spine=spine,ranks=ranks,cut=cut,edges=owned_edges,
                points=tuple(points),weights={p[3]:i for i,p in enumerate(points)},colors=tuple(colors),
                banks=tuple(banks),centers=tuple(centers),source_vector=vector,side=side)


def allocate(base, n, charge, *, cap_type=(), progress=None):
    """Enter a stock once. A denied precharge preserves the pending cursor."""
    require(type(n) is int and n==base["n"], "Changed frozen insertion order")
    report = {} if progress is None else progress
    scope = dict(status="UNENTERED",banks=list(base["spine"]))
    report.update(status="INCOMPLETE",side=base["side"],source_vector=base["source_vector"],
                  scope=scope,cursor=dict(action="stock_entry"))
    try:
        charge(480+48*base["m"],1)
        if not base["side"]["feasible"]:
            scope.update(status="EXHAUSTED",reason="EXACT_AGGREGATE_SIDE_COUNT")
            report.update(status="EXHAUSTED",reason=scope["reason"],cursor=None)
            return report
        ids = tuple(range(len(base["banks"])))
        part = _search(base,n,"G",ids,charge,scope)
        if part is None:
            report.update(status="EXHAUSTED",reason=scope.get("reason","EXACT_COLORED_BANK_SCOPE"),cursor=None)
            return report
        report["cursor"] = dict(action="materialize")
        witness = _materialize(base,{ids:part},n,charge)
        witness["source_vector"] = base["source_vector"]
        report.update(status="POSITIVE",witness=witness,cursor=None,
                      alternatives="UNVISITED_AFTER_FIRST_POSITIVE")
    except cap_type as exc:
        report["reason"] = str(exc)
        if scope["status"]=="ENTERED":
            scope["status"]="INCOMPLETE"
            report["cursor"]=dict(action="allocation",pending=scope.get("cursor"))
    return report
