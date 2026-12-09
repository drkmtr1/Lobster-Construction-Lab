"""Independent named and palette verification for one D434 bank witness."""

from d430_engine import edge, require, same_graph
from d433_verify import graft_certificate


def check_bank_witness(row, n, lane, labels):
    outer = row["shell"]["graph"]
    banks = row["shell"]["banks"]
    spine = row["shell"]["spine"]
    m = len(outer["edges"])
    require(lane in {"L","M","G"} and len(outer["vertices"]) <= 13 and 1 <= n <= 4, "Wrong admitted witness scope")
    require(type(n) is int and row["donor"] == spine[-1] and len(banks) == len(spine), "Wrong actual endpoint donor")
    require(set(labels) == set(outer["vertices"]) and all(type(i) is int for i in labels.values()) and
            set(labels.values()) == set(range(m+1)), "Returned shell is not an exact literal rank bijection")
    by_rank = {}
    by_weight = {}
    fixed_edges = [edge(u,v) for u,v in zip(spine,spine[1:])]
    terminals = {}
    inventory = []
    offset = 0
    for i in range(len(banks)-1,-1,-1):
        bank = banks[i]
        host = spine[i]
        tau, h = bank["tau"],bank["h"]
        require(bank["host"] == host and h == labels[host] and tau in (-1,1),
                "Changed an independently supplied spine label or physical bank host")
        branches = bank["branches"]
        directs = bank["directs"]
        quota = sum(len(names) for names in branches.values())
        size = len(branches)+len(directs)+quota
        require(bank["M"] == offset and bank["stock"] == size and bank["coords"] == list(range(1,size+1)),
                "Incorrect literal bank interval or stock")
        positions = {str(v):h+tau*(offset+v) for v in range(1,size+1)}
        require(bank["ranks"] == positions and not set(positions.values()).intersection(by_rank),
                "Wrong independent numerical bank or duplicate actual rank")
        for x,value in positions.items():
            pos = int(x)
            by_rank[value]=(i,pos)
            by_weight[offset+pos]=(i,pos)
        inventory.append(dict(host=host,host_rank=h,polarity=tau,offset=offset,effective_order=n+offset,
                              center_coords={},direct_coords={},terminal_coords=[],terminal_payments=[]))
        for v in (*branches,*directs):
            require(labels[v] in by_rank and by_rank[labels[v]][0] == i,
                    "Moved an actual center or direct leaf outside its own bank")
            fixed_edges.append(edge(host,v))
            field="center_coords" if v in branches else "direct_coords"
            inventory[-1][field][v]=by_rank[labels[v]][1]
        for center,names in branches.items():
            require(names and len(set(names))==len(names),"Invalid actual terminal quota pool")
            for name in names:
                require(name not in terminals,"Terminal used twice")
                terminals[name]=(i,center)
        offset += size + 1
    inventory.reverse()
    expected = dict(vertices=outer["vertices"],edges=sorted([*fixed_edges,*(edge(v,c) for v,(_,c) in terminals.items())]))
    require(same_graph(outer,expected) and set(by_rank)|{labels[v] for v in spine} == set(range(m+1)) and
            set(by_rank).isdisjoint(labels[v] for v in spine),"Frozen independent banks did not cover actual outer topology")
    cut=labels[row["donor"]]+1
    for bank in banks:
        require(all((value >= cut)==(bank["tau"]==1) for value in bank["ranks"].values()),
                "Frozen bank changed physical sides at the donor cut")
    strict=any((labels[u]<cut)==(labels[v]<cut) for u,v in outer["edges"])
    checked=graft_certificate(outer,row["donor"],n,row["originals"][str(n)],labels,strict=strict)
    payments={tuple(r["edge"]):r for r in checked["rows"]}
    fixed_weights=set()
    for endpoints in fixed_edges:
        r=payments[endpoints]
        require(r["crossing"],"An actual spine, center or direct incidence lost its crossing")
        fixed_weights.add(r["raw"])
    terminal_rows=[]
    for name,(di,center) in terminals.items():
        rank,center_rank=labels[name],labels[center]
        require(rank in by_rank,"Terminal took an independent spine rank")
        si,x=by_rank[rank]
        r=payments[edge(name,center)]
        corrected=r["compensated"]
        require(corrected in by_weight and corrected not in fixed_weights,"Terminal took a fixed payment")
        wi,y=by_weight[corrected]
        if lane in {"L","M"}:
            require(si==di==wi,"A local allocation migrated a literal terminal resource")
        inventory[si]["terminal_coords"].append(x)
        inventory[wi]["terminal_payments"].append(y)
        terminal_rows.append(dict(name=name,center=center,source_bank=spine[si],destination_bank=spine[di],
                                  weight_bank=spine[wi],source_coord=x,weight_coord=y,
                                  center_coord=by_rank[center_rank][1],raw=r["raw"],corrected=corrected,
                                  same_side=not r["crossing"],global_sign=1 if center_rank>rank else -1,
                                  local_sign=(1 if by_rank[center_rank][1]>x else -1) if si==di else None))
    for bank in inventory:
        bank["terminal_coords"].sort()
        bank["terminal_payments"].sort()
        xs=bank["terminal_coords"]
        if lane in {"L","M"}:
            require(xs==bank["terminal_payments"],"Local terminal coordinates and weights differ")
        if lane=="L" and xs:
            require(xs==list(range(1,len(xs)+1)) and min(bank["center_coords"].values())>xs[-1],
                    "Compact lane changed its declared terminal interval or above-terminal guard")
    return checked | dict(lane=lane,strict=strict,sections=inventory,
                          terminal_rows=sorted(terminal_rows,key=lambda r:r["name"]))

