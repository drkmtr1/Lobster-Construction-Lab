"""Exact marked-copy spectrum systems and finite integer decisions."""
from itertools import combinations, product
from math import gcd

from research.d284_dormant_banks.audit import require


def role_maps(program):
    """Record each type's gap, priority class, direction, and within-copy rank."""
    k = program["core"]
    types = program["types"]
    require(type(k) is int and k >= 1 and len(program["gaps"]) == k + 1,
            "exact core and gap inventory")
    require(len(program["old"]) == k-1, "exact old edge roster")
    joined = {0}
    for a,b in program["old"]:
        require(type(a) is int and type(b) is int and a in joined and 0 <= b < k
                and b not in joined, "actual parent-first core tree")
        joined.add(b)
    maps = [{} for _ in types]
    for gap,classes in enumerate(program["gaps"]):
        for priority,(direction,roles) in enumerate(classes):
            require(type(direction) is int and direction in (-1,1),
                    "exact signed class direction")
            require(len(roles) == len(types), "exact class type roster")
            for t,word in enumerate(roles):
                for within,r in enumerate(word):
                    require(type(r) is int and r not in maps[t], "duplicate vertex role")
                    maps[t][r] = (2*gap,priority,direction,within)
    for t,kind in enumerate(types):
        roles = kind["roles"]
        require(type(kind["parameters"]) is int and kind["parameters"]>=0,
                "exact parameter count")
        require(set(maps[t]) == set(range(len(roles))), "complete declared vertex roles")
        for r,(is_leaf,width,(fresh,parent)) in enumerate(roles):
            require(len(width) == kind["parameters"]+1 and all(type(x) is int for x in width)
                    and width[0]>0 and min(width)>=0, "positive affine vertex width")
            require(type(is_leaf) is bool and (is_leaf or width==[1]+[0]*kind["parameters"]),
                    "structural vertex is singleton")
            require(type(fresh) is bool and type(parent) is int
                    and (0 <= parent < r and not roles[parent][0] if fresh else 0 <= parent < k),
                    "actual structural parent")
    return maps


def word_order(program, types):
    """Independent direct serialization, also used for actual reconstruction."""
    order = []
    for gap,classes in enumerate(program["gaps"]):
        for sign,menus in classes:
            positions = range(len(types))
            if sign == -1:
                positions = reversed(positions)
            for i in positions:
                order.extend((i,r) for r in menus[types[i]])
        if gap < program["core"]:
            order.append((-1,gap))
    return order


def actual(program, types, values):
    """Compute intervals by literal ordered endpoint coordinates."""
    kinds = program["types"]
    require(len(types)==len(values) and all(type(t) is int and 0<=t<len(kinds) for t in types),
            "exact word and parameter roster")
    order = word_order(program, types)
    spans = {}
    cursor = 0
    for i,r in order:
        width = 1
        if i >= 0:
            data = kinds[types[i]]["roles"][r][1]
            require(len(data)==len(values[i])+1 and
                    all(type(v) is int and v>=0 for v in values[i]), "actual nonnegative parameters")
            width = data[0]+sum(a*b for a,b in zip(data[1:],values[i],strict=True))
        spans[i,r] = cursor,cursor+width-1
        cursor += width
    intervals = {}
    for kind,a,b in actual_edges(program,types):
        lo,hi = sorted((spans[a],spans[b]))
        intervals[kind] = hi[0]-lo[1],hi[1]-lo[0]
    return spans,intervals,cursor-1


def actual_edges(program, types):
    for e,(a,b) in enumerate(program["old"]):
        yield (-1,e),(-1,a),(-1,b)
    for i,t in enumerate(types):
        for r,(_,_,(fresh,p)) in enumerate(program["types"][t]["roles"]):
            yield (i,r),(i if fresh else -1,p),(i,r)


def pairs(program):
    """Mark old, one-copy, and two-copy distinct edges in word order."""
    old = [(-1,e) for e in range(len(program["old"]))]
    for a,b in combinations(old,2):
        yield (),a,b
    sizes = [len(t["roles"]) for t in program["types"]]
    for t,s in enumerate(sizes):
        fresh = [(0,e) for e in range(s)]
        for a in old:
            for b in fresh:
                yield (t,),a,b
        for a,b in combinations(fresh,2):
            yield (t,),a,b
        for u,z in enumerate(sizes):
            for a,b in product(range(s),range(z)):
                yield (t,u),(0,a),(1,b)


def variables(program, marks, support):
    """Each occupied segment/type has shifted count and exact parameter sums."""
    for s,t in support:
        yield ("count",s,t,0)
        for j in range(program["types"][t]["parameters"]):
            yield ("sum",s,t,j)
    for i,t in enumerate(marks):
        for j in range(program["types"][t]["parameters"]):
            yield ("mark",i,t,j)


def edge_system(program, maps, marks, edges, support):
    """Primary coefficients by strict ordered span and pendant-block width."""
    def key(i,t,r):
        if i<0:
            return 2*r+1,0,0,0
        gap,c,sign,j = maps[t][r]
        return gap,c,sign*i,j

    def endpoint(edge):
        i,r=edge
        if i<0:
            a,b=program["old"][r]
            return key(-1,0,a),key(-1,0,b),None
        t=marks[i]
        i=2*i+1
        is_leaf,width,(fresh,p)=program["types"][t]["roles"][r]
        return key(i if fresh else -1,t,p),key(i,t,r),(i,t,r) if is_leaf else None

    def interval(edge):
        a,b,terminal=endpoint(edge)
        a,b=sorted((a,b))
        lo=1+sum(a<key(-1,0,r)<b for r in range(program["core"]))
        hi=lo
        low,high=[],[]
        for s,t in support:
            inside=[role[1] for r,role in enumerate(program["types"][t]["roles"])
                    if a<key(2*s,t,r)<b]
            increments=[sum(w[j] for w in inside)
                        for j in range(program["types"][t]["parameters"]+1)]
            lo+=increments[0]
            hi+=increments[0]
            low.extend(increments)
            high.extend(increments)
        for i,t in enumerate(marks):
            lp=[0]*(1+program["types"][t]["parameters"])
            hp=lp.copy()
            for r,role in enumerate(program["types"][t]["roles"]):
                own=a<key(2*i+1,t,r)<b
                outer=own or (2*i+1,t,r)==terminal
                for j,amount in enumerate(role[1]):
                    lp[j]+=own*amount
                    hp[j]+=outer*amount
            lo+=lp[0]
            hi+=hp[0]
            low.extend(lp[1:])
            high.extend(hp[1:])
        return (lo,*low),(hi-(terminal is not None),*high)

    (a,b),(c,d)=(interval(edge) for edge in edges)
    return tuple(zip((y-x for x,y in zip(a[1:],d[1:],strict=True)),
                     (y-x for x,y in zip(c[1:],b[1:],strict=True)),strict=True)),(a[0]-d[0],c[0]-b[0])


def realize(program, marks, support, vector):
    keys=list(variables(program,marks,support))
    require(len(keys)==len(vector), "empty support or wrong parameter vector")
    assignment = dict(zip(keys,vector,strict=True))
    require(all(type(v) is int and v>=0 for v in vector), "exact nonnegative integer branch")
    tword,params,shape=[],[],[]
    for s in range(len(marks)+1):
        for t,kind in enumerate(program["types"]):
            key=("count",s,t,0)
            if key in assignment:
                count=1+assignment[key]
                tword.extend([t]*count)
                params.append([assignment["sum",s,t,j] for j in range(kind["parameters"])])
                params.extend([[0]*kind["parameters"] for _ in range(count-1)])
        if s<len(marks):
            t=marks[s]
            shape.append(len(tword))
            tword.append(t)
            params.append([assignment["mark",s,t,j] for j in range(program["types"][t]["parameters"])])
    return tword,params,shape


def by_probe(program,marks,edges,support,charge):
    """Independent literal baseline and every unit change, with no span coefficients."""
    v=len(list(variables(program,marks,support)))
    def gaps(z):
        word,params,positions=realize(program,marks,support,z)
        _,ranges,_=actual(program,word,params)
        charge(4*(len(ranges)+1))
        (a,b),(c,d)=(ranges[i if i<0 else positions[i],e] for i,e in edges)
        return d-a,b-c
    base=gaps([0]*v)
    columns=[]
    for j in range(v):
        change=[0]*v
        change[j]=1
        diff=gaps(change)
        columns.append(tuple(y-x for x,y in zip(base,diff,strict=True)))
    return tuple(columns),tuple(-x for x in base)


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]


def feasible(columns,b,tick):
    """Exact fast certificates, then the finite signed-minor bound."""
    if all(x<=0 for x in b):
        return ("POINT",[0]*len(columns))
    normals=[(1,0),(0,1)]
    normals.extend((abs(y),abs(x)) for x,y in columns if x*y<0)
    for q in normals:
        tick(1+len(columns))
        products=[dot(q,a) for a in columns]
        target=dot(q,b)
        if max(products,default=0) > 0:
            continue
        if target>0:
            return ("SEPARATOR",list(q))
        if target==0 and min(q)>0:
            # Both coordinate inequalities are equalities and strict-negative
            # columns vanish. A divisibility test can certify this equality.
            g=0
            for a,p in zip(columns,products,strict=True):
                if p==0:
                    g=gcd(g,abs(a[0]))
            if (g==0 and b[0]!=0) or (g and b[0]%g):
                return ("RESIDUE",list(q))
    # A column componentwise <= 0 never helps Ax >= b; set it to zero.
    active=[i for i,a in enumerate(columns) if max(a)>0]
    h=max(1,*map(abs,b),*(abs(x) for a in columns for x in a))
    v=len(active)+3
    coordinate=2*v*h*h
    budget=6*v*h*h-1
    z=[0]*len(columns)
    def visit(j,remaining,limit):
        tick(1)
        if max(remaining)<=0:
            return z.copy()
        if j==len(active):
            return None
        i=active[j]
        a=columns[i]
        for val in range(min(coordinate,limit)+1):
            z[i]=val
            out=visit(j+1,(remaining[0]-val*a[0],remaining[1]-val*a[1]),limit-val)
            if out is not None:
                return out
        z[i]=0
        return None
    point=visit(0,b,budget)
    return ("BOUNDED",[]) if point is None else ("POINT",point)


def certify(program,charge,limit=50_000):
    """Both fixed coefficient traversals and independently check their arithmetic."""
    maps=role_maps(program)
    systems=[]
    work=0
    def tick(cost):
        nonlocal work
        work+=1
        require(work<=limit,"fixed exact arithmetic decision ceiling")
        charge(cost)
    for marks,a,b in pairs(program):
        candidates=list(product(range(len(marks)+1),range(len(program["types"]))))
        for bits in product((0,1),repeat=len(candidates)):
            support=[x for x,flag in zip(candidates,bits,strict=True) if flag]
            charge(12+len(program["types"])*(1+len(support))*len(candidates))
            columns,target=edge_system(program,maps,marks,(a,b),support)
            require((columns,target)==by_probe(program,marks,(a,b),support,charge),
                    "independently probed system")
            reason,data=feasible(columns,target,tick)
            if reason=="POINT":
                # Large witnesses remain in their exact compressed form.
                require(all(sum(x[j]*z for x,z in zip(columns,data,strict=True))>=target[j]
                            for j in (0,1)), "exact compressed collision")
            systems.append([marks,a,b,support,columns,target,reason,data])
            require(len(systems)<=50_000,"fixed system ceiling")
    return systems,work
