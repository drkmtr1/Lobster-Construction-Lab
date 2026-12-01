"""Named weighted-slot templates, verified colored bijections, and exact lifts."""
from collections import Counter

from research.d281_sibling_inflation import model as named
from research.d279_two_axis_skew.model import require


def expanded_profile(profile, specs):
    out=[list(r) for r in profile]
    for p,amount in specs:
        tag,*ids=p.split(":")
        section=int(ids[0])
        if tag=="s":
            out[section].extend([0]*amount)
        else:
            out[section][int(ids[1])]+=amount
    return out


def template(key, profile, marked, split=True, override=None):
    gs=named.groups(profile)
    graph=named.original(profile)
    leaf_names={v for _,group in gs for v in group}
    struct=[v for v in graph["vertices"] if v not in leaf_names]
    names=list(struct)
    ix={v:i for i,v in enumerate(names)}
    edges=[[ix[a],ix[b]] for a,b in graph["edges"] if a in ix and b in ix]
    widths=[1]*len(struct)
    attached=[]
    base_added=[]
    grow=[]
    for index,(p,group) in enumerate(gs):
        change=bool(marked>>index&1)
        ws=[1]*len(group)
        if split and change and len(group)==1:
            ws=[1,2]
        if override and p in override:
            ws=override[p]
        slots=[]
        for count in ws:
            j=len(names)
            names.append(f"slot:{index}:{len(slots)}")
            widths.append(count)
            edges.append([ix[p],j])
            slots.append(j)
        attached.append([ix[p],slots,change])
        base_added.append((p,sum(ws)-len(group)))
        if change:
            grow.append((p,2))
    base=expanded_profile(profile,base_added)
    plus=expanded_profile(base,grow)
    digests=[[named.identity(named.original(row)) for row in (p,p[::-1])] for p in (base,plus)]
    return {"key":key,"original":profile,"mask":marked,"names":names,"structural":len(struct),
            "widths":widths,"edges":edges,"groups":attached,"base":base,"plus":plus,"digests":digests}


def colors(t):
    out=[[0,1,0] if v<t["structural"] else [1,t["widths"][v],0] for v in range(len(t["names"]))]
    for _,group,mark in t["groups"]:
        for v in group:
            out[v][2]=int(mark)
    return [tuple(x) for x in out]


def adjacent(t):
    out=[[] for _ in t["names"]]
    for a,b in t["edges"]:
        out[a].append(b)
        out[b].append(a)
    return out


def rooted(t):
    adj=adjacent(t)
    c=colors(t)
    def encode(v, parent):
        return c[v],tuple(sorted(encode(u,v) for u in adj[v] if u!=parent))
    root=min(range(len(adj)),key=lambda v:encode(v,-1))
    return encode(root,-1),root,encode,adj


def check_map(rep,other,mapping,charge):
    require(len(mapping)==len(rep["names"])==len(other["names"]) and set(mapping)==set(range(len(mapping))),
            "exact slot bijection")
    a,b=colors(rep),colors(other)
    require(all(a[i]==b[j] for i,j in enumerate(mapping)),"exact slot colors and widths")
    require({tuple(sorted((mapping[x],mapping[y]))) for x,y in rep["edges"]}==
            {tuple(sorted(row)) for row in other["edges"]},"exact slot incidence map")
    require({(mapping[p],tuple(sorted(mapping[x] for x in leaves)),mark) for p,leaves,mark in rep["groups"]}==
            {(p,tuple(sorted(leaves)),mark) for p,leaves,mark in other["groups"]},"exact actual sibling group correspondence")
    charge(3*len(mapping))


def match(rep, other, charge):
    ca,ra,ea,ga=rooted(rep)
    cb,rb,eb,gb=rooted(other)
    require(ca==cb,"compatible colored class codes")
    mapping=[-1]*len(ga)
    def bind(a,b,pa,pb):
        mapping[a]=b
        aa=sorted((ea(u,a),u) for u in ga[a] if u!=pa)
        bb=sorted((eb(v,b),v) for v in gb[b] if v!=pb)
        for (p,u),(q,v) in zip(aa,bb,strict=True):
            require(p==q,"exact colored rooted children")
            bind(u,v,a,b)
    bind(ra,rb,-1,-1)
    check_map(rep,other,mapping,charge)
    return mapping


def roster(originals, mask_data, charge):
    require(len(originals["cases"])==324 and len(mask_data)==324,"accepted source registry")
    groups={}
    counts=Counter()
    for row in originals["cases"]:
        key=row["key"]
        for mask, disposition in enumerate(mask_data[key]["masks"]):
            if disposition=="SUPPORTED":
                continue
            require(disposition in {"ANALYTICAL_STAR","JOINTLY_EXHAUSTED"},"preserve exact historical scopes")
            t=template(f"{key}-{mask}",row["profile"],mask)
            counts[disposition]+=1
            require(len(t["names"])<=12 and sum(t["widths"])<=16
                    and len(named.original(t["plus"])["vertices"])<=24,"frozen scientific order")
            code=rooted(t)[0]
            groups.setdefault(code,[]).append(t)
            charge(1)
    require(counts=={"JOINTLY_EXHAUSTED":74,"ANALYTICAL_STAR":1} and
            Counter(len(ts[0]["names"]) for ts in groups.values())=={9:2,10:4,11:6,12:1},"exact 75 and 13")
    classes=[]
    for candidates in groups.values():
        candidates.sort(key=lambda t:(t["original"]!=[[1,1,1]] or t["mask"]!=7,t["key"]))
        rep=candidates[0]
        classes.append({"rep":rep,"members":[[t,match(rep,t,charge)] for t in candidates]})
    classes.sort(key=lambda c:(c["rep"]["original"]!=[[1,1,1]] or c["rep"]["mask"]!=7,
                               -len(c["rep"]["names"]),c["rep"]["key"]))
    controls={
        "weighted":template("weighted",[[1,2,0]],0,override={"b:0:0":[2]}),
        "direct":template("direct",[[0]],1),
        "opposite":template("opposite",[[2],[2]],3),
        "coupled":template("coupled",[[1],[1],[1],[1]],6,split=False),
    }
    return {"classes":classes,"controls":controls,"dispositions":counts}


def starts_for(order, widths):
    starts=[0]*len(order)
    cursor=0
    for v in order:
        starts[v]=cursor
        cursor+=widths[v]
    return starts


def blocks(t, starts, widths):
    out=[]
    for a,b in t["edges"]:
        low,high=(a,b) if starts[a]<starts[b] else (b,a)
        minimum=starts[high]-starts[low]-widths[low]+1
        out.append((minimum,max(widths[a],widths[b])))
    return out


def fits_in_order(data, order):
    cursor=1
    for idx in order:
        lo,length=data[idx]
        if lo!=cursor:
            return False
        cursor+=length
    return True


def local_directions(t, order, edge_order, charge):
    n=len(order)
    pos={x:i for i,x in enumerate(order)}
    edge_pos={e:i for i,e in enumerate(edge_order)}
    incident={b:e for e,(_,b) in enumerate(t["edges"]) if b>=t["structural"]}
    all_dirs=[]
    for _,group,marked in t["groups"]:
        if not marked:
            continue
        a,b=group
        col=[]
        for v in (a,b):
            col.append(tuple(int(min(pos[x],pos[y])<pos[v]<max(pos[x],pos[y]))-
                             int(edge_pos[incident[v]]<edge_pos[e]) for e,(x,y) in enumerate(t["edges"])))
            charge(len(t["edges"]))
        if not any(col[0]):
            all_dirs.append([a,2,b,0])
        elif not any(col[1]):
            all_dirs.append([a,0,b,2])
        elif all(x==-y for x,y in zip(*col,strict=True)):
            all_dirs.append([a,1,b,1])
        else:
            return None
    return all_dirs


def width_change(t, directions):
    delta=[0]*len(t["names"])
    marked_pairs={frozenset(leaves) for _,leaves,mark in t["groups"] if mark}
    for a,x,b,y in directions:
        require(type(x) is type(y) is int and x>=0 and y>=0 and x+y==2,"exact pure +2")
        require(a!=b and frozenset((a,b)) in marked_pairs,"exact distinct slots of one marked parent")
        marked_pairs.remove(frozenset((a,b)))
        delta[a]+=x
        delta[b]+=y
    require(not marked_pairs and all(delta[p]==0 and sum(delta[x] for x in leaves)==2*marked for p,leaves,marked in t["groups"])
            and not any(delta[:t["structural"]]),"exact named group growth")
    return delta


def label_actual(t, starts, widths, profile):
    labels={t["names"][i]:starts[i] for i in range(t["structural"])}
    actual_groups=dict(named.groups(profile))
    for p,slots,_ in t["groups"]:
        parent=t["names"][p]
        names=actual_groups[parent]
        require(sum(widths[i] for i in slots)==len(names),"exact actual sibling count at retained parent")
        used=0
        extra=sum(t["widths"][i] for i in slots)
        for i in slots:
            old=t["widths"][i]
            added=widths[i]-old
            require(added>=0,"preserve all existing slot names")
            block=names[used:used+old]+names[extra:extra+added]
            for j,name in enumerate(block):
                require(name not in labels,"unique actual retained vertex identities")
                labels[name]=starts[i]+j
            used+=old
            extra+=added
    return labels


def certificate(t, order, directions, meter):
    require(sorted(order)==list(range(len(t["widths"]))),"exact slot order")
    widths=t["widths"]
    start=starts_for(order,widths)
    before=blocks(t,start,widths)
    edge_order=sorted(range(len(before)),key=lambda e:before[e][0])
    require(fits_in_order(before,edge_order),"exact baseline edge palette")
    delta=width_change(t,directions)
    for a,x,b,y in directions:
        single=list(widths)
        single[a]+=x
        single[b]+=y
        require(fits_in_order(blocks(t,starts_for(order,single),single),edge_order),"exact independent slope")
        meter.charge(len(before))
    large=[a+b for a,b in zip(widths,delta,strict=True)]
    new=starts_for(order,large)
    require(fits_in_order(blocks(t,new,large),edge_order),"simultaneous expanded interval palette")
    return {"order":order,"edge_order":edge_order,"directions":directions,"before":before,
            "base":named.exact_pair(t["base"],label_actual(t,start,widths,t["base"]),t["digests"][0],meter),
            "expanded":named.exact_pair(t["plus"],label_actual(t,new,large,t["plus"]),t["digests"][1],meter)}
