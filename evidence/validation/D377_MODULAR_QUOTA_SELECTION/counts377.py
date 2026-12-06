"""Raw-support physical words, lane union and independent modular parity DP."""
from collections import Counter
from circulation375 import band_maps
from graded375 import circulation,reconstruct,raw_words


def lane(R,h,word,bands,choices,anchor_map,meter):
    la,db,_ = band_maps(bands)
    meter.charge("ops",6*len(R))
    cross = [(la[x],db[abs(x-h[u])],u) for x,u in zip(R,word,strict=True)
             if la[x]!=db[abs(x-h[u])]]
    if not cross:
        return "O",[],[]
    used = set()
    for pair in choices:
        meter.charge("ops",len(cross)+4)
        a,b = pair["pair"]
        u = pair["host"]
        if len(cross)==2*pair["width"] and all(v==u and (p,q) in ((a,b),(b,a)) for p,q,v in cross):
            used.add((a,b,u))
    if not used:
        return "G-only",[],[]
    [choice] = used
    auxiliary = [[x,abs(x-h[u]),u,anchor_map[la[x]]] for x,u in zip(R,word,strict=True)
                 if la[x] not in choice[:2] and u!=anchor_map[la[x]]]
    meter.charge("ops",4*len(R))
    return "W",list(choice),auxiliary


def modular_parity(q,a,meter):
    unit = a & -a
    if any(n%unit for n in q):
        return 0,{"scale":unit,"reason":"quota-divisibility"}
    demand = tuple(n//unit for n in q)
    c = a//unit
    size = len(demand)
    # In this menu only c=1 occurs. The recurrence also multiplies c copies
    # of Q, sharing actual quota receipts and resetting only column occupancy.
    states = {(0,demand)}
    visits = 0
    for _ in range(c):
        assert all(mask==0 for mask,_ in states)
        for j in range(size):
            nxt = set()
            for mask,left in states:
                visits += 1
                for l in range(size):
                    meter.charge("ops",4)
                    bit = 1<<l
                    if mask&bit:
                        continue
                    for i in (j+l,j-l-1):
                        meter.charge("ops",3)
                        if 0<=i<size and left[i]:
                            key = (mask|bit,left[:i]+(left[i]-1,)+left[i+1:])
                            if key in nxt:
                                nxt.remove(key)
                            else:
                                nxt.add(key)
            states = nxt
        states = {(0,left) for _,left in states}
    return int((0,(0,)*size) in states),{"scale":unit,"average":c,"state_visits":visits}


def count_frame(record,layout,frame,meter,check):
    R,D,h = frame["R"],frame["D"],frame["h"]
    bands = frame.get("bands")
    choices = frame.get("pair_choices",[])
    representative,grade,tallies,pair_counts = {},Counter(),Counter(),Counter()
    anchor_map = {int(k):v for k,v in (layout["anchors"] or {}).items()}

    def capture(word):
        meter.charge("ops",len(R)+1)
        if bands is None:
            name,used,aux,stats = "comparison",[],[],None
            cross = None
        else:
            name,used,aux = lane(R,h,word,bands,choices,anchor_map,meter)
            stats = circulation(R,D,h,word,bands,meter)
            cross = stats["crossing"]
            grade[cross] += 1
            loads = Counter(a for a,b,n in stats["arcs"] for _ in range(n) if a!=b)
            assert all(loads[i]<=cap for i,cap in frame["cut_caps"])
        tallies[name] += 1
        if used:
            pair_counts[tuple(used)] += 1
        key = (name,cross)
        if key in representative:
            representative[key]["count"] += 1
        else:
            labels = reconstruct(record,layout,R,h,word)
            assert check(labels)["valid"]
            representative[key] = {"count":1,"host_word":word,"named_labels":labels,
                "lane":name,"pair":used,"non_guaranteed_aux":aux,"statistics":stats}

    total = raw_words(R,D,frame["raw"],layout["q"],meter,capture)
    assert total == sum(tallies.values())
    if bands is not None:
        assert sum(grade.values())==total and not grade[1] and grade[0]==tallies["O"]
    if any(word is not None for word in frame["extremes"]):
        assert total==1
    if frame["necessary"] is not None:
        assert total==0
    modular = None
    size = len(h)
    a,rest = divmod(len(R)+1,size)
    if bands is not None and not rest and a and tuple(frame["key"][1])==(a-1,)+(a,)*(size-1):
        ranks = sorted(range(size),key=h.__getitem__)
        q = [layout["q"][u]+int(layout["hosts"][u]==layout["host"]) for u in ranks]
        parity,modular = modular_parity(q,a,meter)
        modular.update({"parity":parity,"original_quota_by_rank":q,"forced_exterior_total":a})
        assert total%2 == parity
    return {"N_h":total,"parity":total%2,"W":tallies["W"] if bands is not None else None,
            "O":tallies["O"] if bands is not None else None,
            "crossings":dict(sorted(grade.items())) if bands is not None else None,
            "pair_counts":[[*p,n] for p,n in sorted(pair_counts.items())],"modular":modular,
            "representatives":list(representative.values())}
