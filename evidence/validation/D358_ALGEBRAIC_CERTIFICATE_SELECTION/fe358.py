"""Exact forced/extremal consumer on three literal residual inventories."""


def extremal(xx, dd, slots, hosts, tick):
    """Decide the prescribed moment endpoint, then check literal weights."""
    tick("events",64+40*len(xx))
    numerator=sum(x*x for x in xx)+sum(hosts[u]**2 for u in slots)-sum(d*d for d in dd)
    lower=2*sum(x*hosts[u] for x,u in zip(xx,reversed(slots),strict=True))
    upper=2*sum(x*hosts[u] for x,u in zip(xx,slots,strict=True))
    if numerator%2 or not lower<=numerator<=upper:
        return "X", None
    if lower<numerator<upper:
        return "I", None
    choice=slots if numerator==upper else list(reversed(slots))
    if sorted(abs(x-hosts[u]) for x,u in zip(xx,choice,strict=True))!=sorted(dd):
        return "X", None
    return "F", tuple(choice)


def certify(labels, differences, hosts, quotas, tick):
    """Return F with the unique host word, X for proved zero, or I for unresolved."""
    tick("attempts")
    tick("events", 48+12*(len(labels)+len(differences)+len(hosts)))
    if (len(hosts)!=len(quotas) or any(type(x) is not int for x in (*labels,*differences,*hosts,*quotas))
            or any(q<0 for q in quotas)
            or len(set(labels))!=len(labels) or len(set(differences))!=len(differences)
            or len(set(hosts))!=len(hosts) or set(hosts)&set(labels)
            or any(d<=0 for d in differences)):
        raise ValueError("D358_INVALID_RESOURCE_OPERAND")
    if not len(labels)==len(differences)==sum(quotas):
        return "X", None
    remaining=list(quotas)
    live_x=set(labels)
    live_d=set(differences)
    word={}
    while live_x:
        rows={x:[] for x in sorted(live_x)}
        cols={d:[] for d in sorted(live_d)}
        active=[u for u,q in enumerate(remaining) if q]
        tick("events",32+16*(len(rows)+len(cols)+len(hosts)))
        for x, choices in rows.items():
            for u in active:
                tick("attempts")
                tick("events",24)
                d=abs(x-hosts[u])
                if d in live_d:
                    arc=(x,d,u)
                    choices.append(arc)
                    cols[d].append(arc)
        groups=(*rows.values(),*cols.values())
        tick("events",16+12*len(groups))
        if any(not choices for choices in groups):
            return "X", None
        forced=next((choices[0] for choices in groups if len(choices)==1),None)
        if forced is None:
            break
        x,d,u=forced
        word[x]=u
        live_x.remove(x)
        live_d.remove(d)
        remaining[u]-=1
        tick("events",28)

    if not live_x:
        return "F", tuple(word[x] for x in labels)
    # The leading type tag separates numeric row/column values and named hosts.
    incidence={(0,x):[] for x in live_x}
    incidence.update({(1,d):[] for d in live_d})
    incidence.update({(2,u):[] for u in active})
    tick("events",36+32*len(incidence))
    for arcs in rows.values():
        for x,d,u in arcs:
            a,b,c=(0,x),(1,d),(2,u)
            incidence[a].extend((b,c))
            incidence[b].append(a)
            incidence[c].append(a)
            tick("events",34)
    visited=set()
    unresolved=False
    for start in sorted(incidence):
        if start in visited:
            continue
        groups=[[],[],[]]
        pending=[start]
        visited.add(start)
        while pending:
            vertex=pending.pop()
            kind,value=vertex
            groups[kind].append(value)
            tick("events",28)
            for neighbor in incidence[vertex]:
                tick("events",8)
                if neighbor not in visited:
                    visited.add(neighbor)
                    pending.append(neighbor)
        xx,dd,uu=groups
        slots=[u for u in sorted(uu,key=lambda u:hosts[u]) for _ in range(remaining[u])]
        tick("events",88+45*(len(xx)+len(dd)+len(uu)+len(slots)))
        if not len(xx)==len(dd)==len(slots):
            return "X", None
        xx.sort()
        status,choice=extremal(xx,dd,slots,hosts,tick)
        if status=="X":
            return "X", None
        if status=="I":
            unresolved=True
            continue
        word.update(zip(xx,choice,strict=True))
    if unresolved:
        return "I", None
    return "F", tuple(word[x] for x in labels)
