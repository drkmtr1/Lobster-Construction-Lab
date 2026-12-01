"""Exact fixed-use structural projection, Euler segments and marked intervals."""
from collections import Counter, defaultdict, deque

from research.d284_dormant_banks.audit import require

ALPHABET = "SDUEO"


def accepts(automaton, word):
    initial,final,arcs=automaton
    states={initial}
    for token in word:
        states={y for x,t,y in arcs if t==token and x in states}
    return bool(states.intersection(final))


def realize_segment(arcs,counts,initial,final,limit):
    """Construct the fixed demonstration Euler trail or reject exact conditions."""
    require(len(arcs)==len(counts) and all(type(n) is int and n>=0 for n in counts),
            "exact transition multiplicities")
    total=sum(counts)
    require(total<=limit,"fixed Euler expansion bound")
    if not total:
        require(initial==final,"empty segment boundary")
        return []
    balance=Counter()
    incident=defaultdict(set)
    outgoing=defaultdict(list)
    for i,((u,_,v),n) in enumerate(zip(arcs,counts,strict=True)):
        if n:
            balance[u]+=n
            balance[v]-=n
            incident[u].add(v)
            incident[v].add(u)
            outgoing[u].append(i)
    require(all(balance[u]==(u==initial)-(u==final) for u in incident.keys()|{initial,final}),
            "exact directed endpoint balance")
    require(initial in incident and final in incident,"Euler endpoints in support")
    visited={initial}
    pending=[initial]
    while pending:
        u=pending.pop()
        for v in incident[u]-visited:
            pending.append(v)
            visited.add(v)
    require(visited==incident.keys(),"disconnected used transition support")
    left=list(counts)
    walk=[(initial,-1)]
    answer=[]
    while walk:
        u,i=walk[-1]
        candidates=outgoing[u]
        while candidates and left[candidates[-1]]==0:
            candidates.pop()
        if not candidates:
            _,used=walk.pop()
            if used>=0:
                answer.append(used)
            continue
        take=candidates[-1]
        left[take]-=1
        walk.append((arcs[take][2],take))
    answer.reverse()
    # Check exact directed walk and multiplicity independently of its construction.
    u=initial
    for i in answer:
        x,_,v=arcs[i]
        require(x==u,"Euler trail arc orientation")
        u=v
    require(u==final and Counter(answer)=={i:n for i,n in enumerate(counts) if n},
            "exact Euler trail inventory")
    return answer


def project(automaton, physical):
    """Expand each annotated transition using private intermediate states."""
    start,final,arcs=automaton
    out=[]
    for i,(u,t,v) in enumerate(arcs):
        expansion=physical[t]
        require(bool(expansion) and all(x in ALPHABET for x in expansion),
                "fixed nonempty physical projection")
        path=[("state",u)]+[(i,j) for j in range(1,len(expansion))]+[("state",v)]
        out.extend((path[j],x,path[j+1]) for j,x in enumerate(expansion))
    return ("state",start),[("state",u) for u in final],out


def missing(reference,cover,charge,limit=4096):
    """Reachability in the product of exact reachable subset automata."""
    def index(arcs):
        out=defaultdict(set)
        for x,t,y in arcs:
            charge(1)
            out[x,t].add(y)
        return out
    left,right=index(reference[2]),index(cover[2])
    first=(frozenset({reference[0]}),frozenset({cover[0]}))
    pending=deque([first])
    trace={first:None}
    while pending:
        state=pending.popleft()
        charge(1)
        u,v=state
        if u.intersection(reference[1]) and not v.intersection(cover[1]):
            word=[]
            while trace[state] is not None:
                state,t=trace[state]
                word.append(t)
                charge(1)
            return "".join(reversed(word)),len(trace)
        for t in ALPHABET:
            charge(1+len(u)+len(v))
            a=frozenset(y for x in u for y in left.get((x,t),()))
            if a:
                b=frozenset(y for x in v for y in right.get((x,t),()))
                pair=a,b
                if pair not in trace:
                    trace[pair]=state,t
                    require(len(trace)<=limit,"fixed product reachability bound")
                    pending.append(pair)
    return None,len(trace)


def rank_map(program):
    types=program["types"]
    maps={t:{} for t in types}
    for priority,(sign,words) in enumerate(program["classes"]):
        require(type(sign) is int and sign in (-1,1) and words.keys()<=types.keys(),
                "exact rank-class directions and types")
        for t,roles in words.items():
            for j,r in enumerate(roles):
                require(r not in maps[t],"duplicate rank role")
                maps[t][r]=priority,sign,j
    for t,data in types.items():
        demand=data["parameters"]
        require(type(demand) is int and demand>=0,"exact annotation arity")
        declared=[]
        for symbol,roles in data["parts"]:
            require(symbol in ALPHABET and len(symbol)==1 and roles and
                    (len(roles)==1 if symbol in "SD" else len(roles)>1),
                    "physical atoms and slots")
            declared.extend(roles)
            require(data["width"][roles[0]]==[1]+[0]*demand,"actual singleton role")
        require(len(declared)==len(set(declared)) and set(declared)==maps[t].keys()==data["width"].keys(),
                "exact declared rank roles")
        require(all(len(w)==demand+1 and w[0]>0 and all(type(x) is int and x>=0 for x in w)
                    for w in data["width"].values()),"positive integral affine slot")
    return maps


def positions(program,word,params):
    require(len(word)==len(params),"independent packet parameters")
    maps=rank_map(program)
    keys={}
    widths={}
    for i,(t,p) in enumerate(zip(word,params,strict=True)):
        data=program["types"][t]
        require(len(p)==data["parameters"] and all(type(x) is int and x>=0 for x in p),
                "independent nonnegative magnitudes")
        for r,w in data["width"].items():
            z,sign,j=maps[t][r]
            keys[i,r]=z,sign*i,j
            widths[i,r]=w[0]+sum(a*x for a,x in zip(w[1:],p,strict=True))
    cursor=0
    spans={}
    for key in sorted(keys,key=keys.get):
        w=widths[key]
        spans[key]=cursor,cursor+w-1
        cursor+=w
    return spans


def bind_original(program,word,spans):
    """Bind actual original names and edges using the physical-order scan."""
    needs=[]
    names={}
    host=None
    profile=[]
    for i,t in enumerate(word):
        for symbol,roles in program["types"][t]["parts"]:
            key=(i,roles[0])
            if symbol=="S":
                section=len(profile)
                profile.append([])
                names[key]=[f"s:{section}"]
                if host is not None:
                    needs.append((host,key))
                host=key
                continue
            require(host is not None,"attachment without actual spine parent")
            section=len(profile)-1
            branch=len(profile[section])
            names[key]=[f"b:{section}:{branch}"]
            needs.append((host,key))
            quota=0
            for slot in roles[1:]:
                leaf=(i,slot)
                a,b=spans[leaf]
                names[leaf]=[f"l:{section}:{branch}:{j}" for j in range(quota,quota+b-a+1)]
                needs.append((key,leaf))
                quota+=b-a+1
            require((symbol=="D" and quota==0) or (symbol=="U" and quota==1) or
                    (symbol=="E" and quota>=2 and quota%2==0) or
                    (symbol=="O" and quota>=3 and quota%2==1),"exact projected quota chamber")
            profile[section].append(quota)
    require(profile,"nonempty actual spine")
    return profile,names,needs


def adjacent(program,marked,edge,segments):
    """Exact marked edge guard. Segment strings contain the physical symbols."""
    roles={}
    physical=[]
    for i,t in enumerate(marked):
        atoms=program["types"][t]["parts"]
        physical.append("".join(p for p,_ in atoms))
        for j,(kind,word) in enumerate(atoms):
            for v in word:
                roles[i,v]=(j,kind,word[0],v==word[0])
    (i,a),(k,b)=edge
    x,A,pa,root_a=roles[i,a]
    y,B,pb,root_b=roles[k,b]
    if not root_a or not root_b:
        return i==k and ((not root_a and root_b and pa==b) or
                         (root_a and not root_b and pb==a))
    if (i,x)>(k,y):
        return adjacent(program,marked,((k,b),(i,a)),segments)
    if (i,x)==(k,y) or A!="S":
        return False
    if i==k:
        return "S" not in physical[i][x+1:y]
    inside=physical[i][x+1:]+physical[k][:y]+"".join(physical[i+1:k])
    return "S" not in inside and all("S" not in segments[j] for j in range(i+1,k+1))


def prefix(program,marked,endpoint,boundaries):
    """Return unshifted affine prefix in occupancies, sums and marked parameters."""
    maps=rank_map(program)
    def key(q,t,r):
        rank,sign,j=maps[t][r]
        return rank,q*sign,j
    i,r=endpoint
    stop=key(2*i+1,marked[i],r)
    result=Counter()
    for q,t in boundaries:
        for role,w in program["types"][t]["width"].items():
            if key(2*q,t,role)<stop:
                result["n",q,t,0]+=w[0]
                for j,a in enumerate(w[1:]):
                    result["s",q,t,j]+=a
    for q,t in enumerate(marked):
        for role,w in program["types"][t]["width"].items():
            if key(2*q+1,t,role)<stop:
                result["constant",0,"",0]+=w[0]
                for j,a in enumerate(w[1:]):
                    result["m",q,t,j]+=a
    return result
