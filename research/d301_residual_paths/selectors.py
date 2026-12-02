"""Declared structure/quota-only placement grammar for a later sealed selector."""
from research.d293_compact_spectrum.model import Tree, need


def placements(spec, family, charge):
    need(family=="core-sweep-block-ends","declared selector family")
    row=spec["row"]
    core=Tree(row["graph"])
    graceful=core.sweep()
    order=[core.names[i] for i in sorted(graceful,key=graceful.get)]
    m=row["order"]-1
    seen=set()
    choices=[]
    for orientation in (order,order[::-1]):
        for mode in (0,1,2,3):
            h={}
            cursor=0
            charge(len(order))
            for i,u in enumerate(orientation):
                q=spec["quotas"][u]
                offset=q if mode==1 or (mode>=2 and i%2==mode-2) else 0
                h[u]=cursor+offset
                cursor+=1+q
            if min(h.values()) != 0:
                if max(h.values())!=m:
                    continue
                h={u:m-x for u,x in h.items()}
            key=tuple(h[u] for u in row["core"])
            if key not in seen:
                seen.add(key)
                choices.append(h)
    need(len(choices)<=8,"selector placement envelope")
    return choices
