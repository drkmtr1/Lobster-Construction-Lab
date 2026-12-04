"""Exact registration and independently sourced initial sufficient regions."""
from itertools import combinations, permutations
from threshold350 import conj, disj, div, ge, neg

PORTFOLIO = {
    "S1": (("p","a"),("p","b"),("p","c")),
    "S2": (("p","a"),("p","b"),("p","c")),
    "S3": (("p","a"),("p","b"),("p","c")),
    "S4": (("p","z"),("z","a"),("p","b"),("p","c")),
    "S5": (("p","a"),("p","b"),("p","c"),("p","d")),
    "S6": (("p","q"),("p","a"),("p","b"),("q","c"),("q","d")),
}
QUOTAS = {
    "S1": dict(a=1,b=1,c=1),
    "S2": dict(a=2,b=1,c=1),
    "S3": dict(p=1,a=1,b=1,c=1),
    "S4": dict(z=1,a=1,b=1,c=1),
    "S5": dict(a=1,b=1,c=1,d=1),
    "S6": dict(a=1,b=1,c=1,d=1),
}
SECTORS = {
    **{s:((0,),(1,),(2,)) for s in ("S1","S2","S3")},
    "S4": ((2,),(3,)),
    "S5": tuple(combinations(range(4),2)),
    "S6": ((1,3),(1,4),(2,3),(2,4)),
}

RAYS348 = {
    "S1": ((0,12,1),(30,30,0)),
    "S2": ((12,0,1),(30,30,0)),
    "S3": ((1,4,1),(30,30,0)),
    "S4": ((1,1,12,1),(30,0,30,0)),
    "S5": ((1,2,1,1),(30,30,0,0)),
    "S6": ((1,2,1,3,1),(30,30,0,30,0)),
}

class Linear:
    """Linear form in z=ell-1, including its integer constant."""
    def __init__(self, coef, constant=0):
        self.a = tuple(coef)
        self.b = constant
    def __add__(self, other):
        if type(other) is int:
            return Linear(self.a,self.b+other)
        return Linear(tuple(a+b for a,b in zip(self.a,other.a,strict=True)),self.b+other.b)
    __radd__=__add__
    def __neg__(self): return Linear(tuple(-a for a in self.a),-self.b)
    def __sub__(self, other): return self+-other
    def __rsub__(self, other): return (-self)+other
    def __mul__(self, k): return Linear(tuple(k*a for a in self.a),k*self.b)
    __rmul__=__mul__
    def nonnegative(self): return ge(self.a,self.b)
    def equal(self, n=0):
        x=self-n
        return conj((x.nonnegative(),(-x).nonnegative()))
    def modulo(self,mod,residue):
        return div(mod,self.a,self.b-residue)
    def at_least(self,n): return (self-n).nonnegative()

def length_forms(s):
    n=len(PORTFOLIO[s])
    return tuple(Linear(tuple(int(i==j) for j in range(n)),1) for i in range(n))

def admitted(s, lengths):
    return (s in PORTFOLIO and len(lengths)==len(PORTFOLIO[s]) and
            all(type(x) is int and x>=1 for x in lengths) and
            any(all(lengths[i]==1 for i in unit) for unit in SECTORS[s]))

def sector_formula(s, unit):
    if unit not in SECTORS[s]:
        raise ValueError("Unregistered sector")
    forms=length_forms(s)
    return conj(forms[i].equal(1) for i in unit)

def tail(k):
    return disj((k.modulo(2,1),k.modulo(3,2),k.modulo(10,4),k.modulo(10,6)))

def ll(a,b):
    n=2*b+10-a
    return conj((a.modulo(2,0),b.modulo(2,0),n.modulo(10,0),
                 n.at_least(20),(5*b+10-2*n).nonnegative()))

def hh(a,b):
    n=6*b+8-a
    return conj((a.modulo(2,0),b.modulo(2,0),n.modulo(10,0),
                 (n-5*b-20).nonnegative(),(20*b+10-3*n).nonnegative(),
                 (2*n-10*b-10).nonnegative()))

def ray_formula(forms, start, step):
    i=next(j for j,d in enumerate(step) if d>0)
    p=forms[i]-start[i]
    return conj([p.at_least(step[i]),p.modulo(step[i],0)]+[
        (step[i]*(f-c)-d*p).equal() for j,(f,c,d) in enumerate(zip(forms,start,step)) if j!=i])

def initial(s):
    a=length_forms(s)
    out=[["D348 exact registered ray",ray_formula(a,*RAYS348[s])]]
    def add(source,guards):
        out.append([source,conj(guards)])
    if s in ("S1","S2","S3"):
        for i,j,k in permutations(range(3)):
            start,end,short=a[i],a[j],a[k]
            unit=short.equal(1)
            tag=f"{i},{j},{k}"
            if s=="S1" or (s=="S2" and i==0):
                add("D346 exterior and exact tail "+tag,(unit,tail(end)))
                add("D347 two low gaps "+tag,(unit,ll(start,end)))
            if s=="S1":
                add("D348 two high gaps "+tag,(unit,hh(start,end)))
                add("D348 prefix high gap "+tag,(unit,(start-end).equal(12),end.modulo(2,0),end.at_least(4)))
            if s=="S2" and k==0:
                add("D346 doubled short "+tag,(unit,end.modulo(3,2),end.at_least(5)))
            if s=="S2" and j==0:
                add("D346 doubled terminal "+tag,(unit,end.modulo(3,1),end.at_least(7)))
            if s=="S3":
                add("D346 junction reserve "+tag,(unit,disj((end.modulo(3,0),end.equal(1)))))
                add("D347 junction move "+tag,(unit,start.modulo(30,0),end.modulo(30,0),(end-start).nonnegative()))
    elif s=="S4":
        for i,j in [(2,3),(3,2)]:
            start=a[0]+a[1]; end=a[i]; unit=a[j].equal(1)
            add(f"D346 marked-arm exterior {i},{j}",(unit,tail(end)))
            add(f"D347 marked even move {i},{j}",(unit,a[1].modulo(2,0),
                 start.modulo(30,0),end.modulo(30,0),(end-start).nonnegative()))
    elif s=="S5":
        for i,j in permutations(range(4),2):
            others=set(range(4))-{i,j}
            good=disj([*(a[j].equal(n) for n in (3,4,6)),conj((a[j].modulo(6,1),a[j].at_least(7)))])
            add(f"D346/D348 two short arms {i},{j}",(*[a[k].equal(1) for k in sorted(others)],good))
    else:
        center=a[0]
        for sector in SECTORS[s]:
            g=sector_formula(s,sector)
            add(f"D348/D349 central exchange {sector}",(g,disj((center.modulo(6,1),center.modulo(6,2)))))
            for end in sorted(set(range(1,5))-set(sector)):
                k=a[end]
                add(f"D346 central own band {sector},{end}",(g,center.modulo(3,1),k.modulo(3,2),
                                                            (center-2*k).at_least(6)))
    return tuple(out)

def fix_sector(node, unit):
    if type(node) is bool:
        return node
    op=node[0]
    if op=="not": return neg(fix_sector(node[1],unit))
    if op in ("and","or"):
        parts=(fix_sector(child,unit) for child in node[1])
        return conj(parts) if op=="and" else disj(parts)
    a,b=node[-2:]
    a=tuple(0 if i in unit else x for i,x in enumerate(a))
    return ge(a,b) if op=="ge" else div(node[1],a,b)

def uncovered(s, unit, formulas):
    # Fixed sector variables are zero in the nonnegative coordinates.
    return neg(disj(fix_sector(f,unit) for f in formulas))
