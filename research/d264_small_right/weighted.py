"""Fixed constructive check of the weighted D264 pattern transport."""

from collections import Counter

from research.d261_exceptional_basis import basis
from .reconstruction import audit, require


def weight(pattern):
    require(pattern["dominant"]=="L4","exterior-dominant pattern")
    vertices = pattern["vertices"]
    require(len(vertices)%2==0 and len(vertices)>=8,"even exceptional count")
    return sum(abs(basis.equation(h,-1)[1]) for h,e in vertices)-1


def threshold(pattern,margin):
    require(margin in (3,6),"registered weighted margin")
    return (weight(pattern)+1)//2+len(pattern["vertices"])//2+margin


def place(pattern,n,charge,margin=3):
    """Realize a pattern derived from a feasible tail allocation."""
    require(type(n) is int and n>=threshold(pattern,margin),"exact weighted tail boundary")
    paths,cycles = basis.components(pattern)
    vertices = pattern["vertices"]
    path, = paths
    require(vertices[path[-1]]==("L3",0),"literal anchored path ending")
    terms,_,_ = basis.signed_coordinates(path,vertices,-1)
    inward = [a*b for a,b in terms]
    require(terms[-1][0]==-1 and inward[-1]==0 and min(inward)>=0,"anchored signed walk")
    amax = max(inward)
    place_center = {j:s*(-n)+o for j,(s,o) in zip(path,terms,strict=True)}
    fixed,free = [],[]
    for cycle in cycles:
        terms,sign,offset = basis.signed_coordinates(cycle,vertices,-1)
        if sign==-1:
            require(offset%2==0,"integral fixed cycle")
            fixed.extend((j,s*(offset//2)+o) for j,(s,o) in zip(cycle,terms,strict=True))
        else:
            require(offset==0 and len(cycle)>=2,"closed free cycle")
            free.append((cycle,terms))
        charge(len(cycle))
    place_center.update(fixed)
    radius = max((abs(x) for _,x in fixed),default=0)
    for cycle,terms in free:
        offsets = [s*o for s,o in terms]
        root = radius+1-min(offsets)
        place_center.update((j,s*root+o) for j,(s,o) in zip(cycle,terms,strict=True))
        radius = root+max(offsets)
    require(2*(amax+radius)<=weight(pattern)+len(vertices),"weighted anchored and central separation")
    raw = {j:x+n for j,x in place_center.items()}
    require(len(set(raw.values()))==len(vertices) and all(0<=x<=2*n for x in raw.values())
            and 0 in raw.values() and 2 not in raw.values(),"exact exceptional inputs and anchor hole")
    rows = []
    for j,(h,e) in enumerate(vertices):
        tag,target = pattern["out"][j]
        rows.append((h,raw[j],2*n if tag=="t" else raw[target]-1,e))
    default = sorted(set(range(1,2*n+1))-set(raw.values()))
    default.remove(2)
    rows.extend(("L4",x,x-1,e) for e,x in enumerate((2,*default)))
    audit([r[:3] for r in rows],Counter(h for h,*_ in rows),amax+2 if margin==6 else None,charge)
    require(basis.extract(rows,"L4",charge)==pattern,"literal weighted pattern round trip")
    return rows,{"N":n,"A":amax,"R":radius,"fixed_vertices":len(fixed),"free_cycles":len(free),"cut":amax+2}
