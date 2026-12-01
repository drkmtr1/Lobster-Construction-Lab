"""Independent bounded traversals of exact local programs and pair words."""
from itertools import combinations, permutations, product
from time import perf_counter, process_time

from . import model as m

SCIENCE = [
    {"local":3_486_998,"per_layout":68_185,"pair":12_000_000,"per_case_pair":2_000_000,"generator":0},
    {"local":3_074_058,"per_layout":60_480,"pair":12_000_000,"per_case_pair":2_000_000,"generator":4_000_000},
]
FIXED = [
    {"local":200_000,"per_layout":50_000,"pair":200_000,"per_case_pair":50_000,"generator":200_000},
    {"local":200_000,"per_layout":50_000,"pair":200_000,"per_case_pair":50_000,"generator":200_000},
]
KEYS = ("core","layouts","local","pair","generator")


class Limited(Exception):
    pass


class Engine:
    def __init__(self,meter,caps,total,independent):
        self.meter,self.caps,self.total=meter,caps,total
        self.independent=independent
        self.count=dict.fromkeys(KEYS,0)
        self.current=0

    def tick(self,kind,weight=1):
        cfg=self.meter.limits
        if (self.meter.events+weight>=cfg["events"]-min(10_000_000,cfg["events"]//4)
                or process_time()-self.meter.start_cpu>=cfg["cpu_seconds"]-20
                or perf_counter()-self.meter.start_wall>=cfg["wall_seconds"]-20
                or (kind in {"local","pair","generator"} and self.total[kind]>=self.caps[kind])
                or (kind=="local" and self.current>=self.caps["per_layout"])
                or (kind=="pair" and self.count["pair"]>=self.caps["per_case_pair"])):
            raise Limited()
        if kind=="local":
            self.current+=1
        self.count[kind]+=1
        self.total[kind]+=1
        m.require(self.total["core"]<=135 and self.total["layouts"]<=330,
                  "exact core and layout visit ceilings")
        self.meter.charge(weight)


def local_inserts(old,new,eng):
    word=list(old)
    def insert(j):
        eng.tick("local")
        if j==len(new):
            yield word.copy()
        else:
            for pos in range(len(word)+1):
                word.insert(pos,new[j])
                yield from insert(j+1)
                word.pop(pos)
    yield from insert(0)


def local_positions(old,new,eng):
    size=len(old)+len(new)
    for positions in combinations(range(size), len(new)):
        eng.tick("generator")
        taken=set(positions)
        for fresh in permutations(new):
            eng.tick("local")
            a,b=iter(old),iter(fresh)
            yield [next(b) if i in taken else next(a) for i in range(size)]


def primary_minima(x,word,eng):
    w=x["widths"]
    starts=m.vertex_starts(word,w)
    rows=[]
    used=0
    total=sum(w)
    eng.meter.charge(len(w)+len(x["edges"]))
    for i,(a,b,leaf) in enumerate(x["edges"]):
        if starts[a]>starts[b]:
            a,b=b,a
        d=starts[b]-starts[a]-w[a]+1
        wid=1 if leaf<0 else w[leaf]
        if d<1 or d+wid>total:
            return None
        mask=((1<<wid)-1)<<(d-1)
        if used&mask:
            return None
        used|=mask
        rows.append((d,i))
    return [i for _,i in sorted(rows)]


def independent_intervals(x,word,w,eng):
    bands={}
    at=0
    for i in word:
        bands[i]=(at,at+w[i]-1)
        at+=w[i]
    rows=[]
    for a,b,_ in x["edges"]:
        p,q=sorted((bands[a],bands[b]))
        rows.append((q[0]-p[1],q[1]-p[0]))
    eng.meter.charge(len(word)+len(rows))
    return rows


def literal_tiles(rows,order,total):
    next_value=1
    for i in order:
        lower,upper=rows[i]
        if lower!=next_value or upper<lower:
            return False
        next_value=upper+1
    return next_value==total


def minima(x,word,eng):
    if not eng.independent:
        return primary_minima(x,word,eng)
    w=x["widths"]
    rows=independent_intervals(x,word,w,eng)
    order=sorted(range(len(rows)),key=rows.__getitem__)
    return order if literal_tiles(rows,order,sum(w)) else None


def affine(x,word,rank,dirs,eng):
    for step in m.vectors(x,dirs):
        if eng.independent:
            w=m.add(x["widths"],step)
            ok=literal_tiles(independent_intervals(x,word,w,eng),rank,sum(w))
        else:
            eng.meter.charge(len(word)+len(rank))
            ok=m.exact_rows(x,word,rank,step,0)
        if not ok:
            return False
    return True


def local_directions(case,x,word,rank,layout,eng):
    choices=[]
    for group,(which,kind,_,slots,_,_) in enumerate(x["groups"]):
        m.require(which==group,"first packet local indexing")
        eligible=[]
        for d in m.slope_steps(kind,layout[group]):
            eng.meter.charge(len(word)+len(rank))
            if kind not in "EO":
                eligible.append(d)
                continue
            v=[0]*len(word)
            for i,y in zip(slots,d,strict=True):
                v[i]=y
            if eng.independent:
                w=m.add(x["widths"],v)
                ok=literal_tiles(independent_intervals(x,word,w,eng),rank,sum(w))
            else:
                ok=m.exact_rows(x,word,rank,v,0)
            if ok:
                eligible.append(d)
        if not eligible:
            return
        choices.append(eligible)
    yield from product(*choices)


def gaps(word,k):
    anchors=[]
    groups=[[]]
    for i in word:
        if i<k:
            anchors.append(i)
            groups.append([])
        else:
            groups[-1].append(i)
    return anchors,groups


def pair_inserts(word,k,r,eng):
    core,parts=gaps(word,k)
    out=[]
    def between(j):
        eng.tick("pair")
        if j==len(parts):
            yield out.copy()
            return
        a=parts[j]
        b=[i+r for i in a]
        def merge(s,t):
            eng.tick("pair")
            if s==len(a) and t==len(b):
                if j<len(core):
                    out.append(core[j])
                yield from between(j+1)
                if j<len(core):
                    out.pop()
                return
            if s<len(a):
                out.append(a[s])
                yield from merge(s+1,t)
                out.pop()
            if t<len(b):
                out.append(b[t])
                yield from merge(s,t+1)
                out.pop()
        yield from merge(0,0)
    yield from between(0)


def pair_positions(word,k,r,eng):
    core,parts=gaps(word,k)
    out=[]
    def join(j):
        eng.tick("pair")
        if j==len(parts):
            yield out.copy()
            return
        a=parts[j]
        size=len(a)
        for positions in combinations(range(2*size),size):
            eng.tick("pair",2*size+1)
            taken=set(positions)
            x,y=iter(a),iter(a)
            new=[next(x) if i in taken else next(y)+r for i in range(2*size)]
            if j<len(core):
                new.append(core[j])
            out.extend(new)
            yield from join(j+1)
            for _ in new:
                out.pop()
    yield from join(0)


def project_to(word,k,r,copy):
    return [i if i<k else i-r*copy for i in word if i<k or (i-k)//r==copy]


def triple_order(local,pair,k,r,eng):
    """Pull back the common ordered comparison and check the whole triple."""
    pivots,parts=gaps(local,k)
    rank={v:i for i,v in enumerate(pair)}
    own={v:i for i,v in enumerate(local)}
    out=[]
    for j,group in enumerate(parts):
        tokens=[(a,v) for a in range(3) for v in group]
        score=dict.fromkeys(tokens,0)
        if eng.independent:
            # Count all predecessors of each candidate, without a graph traversal.
            for b,y in tokens:
                for a,x in tokens:
                    eng.tick("pair")
                    if (a==b and own[x]<own[y]
                            or a<b and rank[x]<rank[y+r]
                            or a>b and rank[x+r]<rank[y]):
                        score[b,y]+=1
        else:
            for pos,(a,x) in enumerate(tokens):
                for b,y in tokens[pos+1:]:
                    eng.tick("pair")
                    precedes=own[x]<own[y] if a==b else rank[x]<rank[y+r]
                    score[(b,y) if precedes else (a,x)]+=1
        order=sorted(tokens,key=score.__getitem__)
        if [score[i] for i in order]!=list(range(len(order))):
            return None
        out.extend(v+r*a for a,v in order)
        if j<len(pivots):
            out.append(pivots[j])
    return out


def compatible(case,core,layout,x,local,lrank,dirs,eng):
    k=case["K"]
    r=len(x["widths"])-k
    ecore=k-1
    pair=m.instance(case,layout,2)
    merge=pair_positions if eng.independent else pair_inserts
    for vw in merge(local,k,r,eng):
        rank=minima(pair,vw,eng)
        if rank is None or any(project_to(rank,ecore,r,a)!=lrank for a in range(2)):
            continue
        eng.meter.charge(2*len(rank))
        if not affine(pair,vw,rank,dirs,eng):
            continue
        tv=triple_order(local,vw,k,r,eng)
        if tv is None:
            continue
        te=triple_order(lrank,rank,ecore,r,eng)
        if te is None:
            continue
        third=m.instance(case,layout,3)
        # This is arithmetic on a single comparison pullback, never a triple search.
        m.require(minima(third,tv,eng)==te and affine(third,tv,te,dirs,eng),
                  "exact coherent three-copy pullback")
        return {"core_labels":list(core),"layout":[list(y) for y in layout],"directions":[list(y) for y in dirs],
                "local":local,"local_edges":lrank,"pair":vw,"pair_edges":rank,
                "triple":tv,"triple_edges":te}
    return None


def solve(case,eng):
    k=case["K"]
    local_orders=local_positions if eng.independent else local_inserts
    for core in permutations(range(k)):
        eng.tick("core")
        diffs=[abs(a-b) for a,b in zip(core,core[1:])]
        if sorted(diffs)!=list(range(1,k)):
            continue
        vertices=sorted(range(k),key=core.__getitem__)
        edges=sorted(range(k-1),key=diffs.__getitem__)
        for layout in m.layouts(case["kind"]):
            eng.tick("layouts")
            eng.current=0
            x=m.instance(case,layout,1)
            for word in local_orders(vertices,tuple(range(k,len(x["widths"]))),eng):
                rank=minima(x,word,eng)
                if rank is None or [i for i in rank if i<k-1]!=edges:
                    continue
                for dirs in local_directions(case,x,word,rank,layout,eng):
                    eng.tick("pair")
                    out=compatible(case,core,layout,x,word,rank,dirs,eng)
                    if out:
                        return out
    return None


def attempt(case,eng):
    try:
        out=solve(case,eng)
    except Limited:
        return {"status":"INCOMPLETE","counts":eng.count}
    return {"status":"SUPPLIED" if out else "EXHAUSTED","witness":out,"counts":eng.count}
