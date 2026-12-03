"""Disjoint exact and lifecycle controls with a literal oracle."""
from itertools import permutations

from research.d293_compact_spectrum.fixed import rejected
from research.d311_global_release import admission
from research.d320_direct_classes.cohort import verify_named
from research.d323_leaf_augmentation.cohort import check_witness, need
from research.d323_leaf_augmentation.model import Budget, indexed_edges, signature, mask_choices, unit
from research.d323_leaf_augmentation.search import execute


def literal_signature(row,q,coords,budget):
    actual=row["variants"][row["levels"].index(q)]["original"]
    m=len(actual["edges"])
    b=len(row["edges"])
    names=row["names"]
    a=coords[row["root"]]
    budget.charge(30+15*(m+1)**2)
    if not 0<=a<=m//2 or len(set(coords))!=len(names) or any(x<0 or x>m for x in coords):
        return None
    left=sorted(set(range(m+1))-set(coords))
    label=dict(zip(actual["vertices"],[*coords,*left],strict=True))
    weights=[abs(label[v]-label[w]) for v,w in actual["edges"]]
    if sorted(weights)!=list(range(1,m+1)):
        return None
    order=tuple(sorted(range(len(names)),key=lambda i:label[names[i]]))
    low=tuple(label[names[i]] for i in order if label[names[i]]<=2*a)
    code=[]
    for u,v in row["edges"]:
        d=abs(label[v]-label[u])
        if d<=a:
            code.append(d)
        elif d+a>m:
            code.append(-(d+a-m))
        else:
            code.append(b+1+coords.index(a+d))
    return a,order,low,tuple(code)


def check_tiny(row,budget):
    edges=indexed_edges(row)
    root=row["root"]
    hits=frames=masks=0
    for q in row["levels"]:
        m=len(edges)+q
        for h in permutations(range(m+1),len(row["names"])):
            budget.state("frames",50+24*len(h)**2)
            frames+=1
            expected=literal_signature(row,q,h,budget)
            got=signature(h,m,root,edges)
            need(got==expected,"independent exact signature versus literal original")
            if expected is None:
                continue
            hits+=1
            check_witness(row,q,h,budget)
            if q<2:
                continue
            independent={}
            for mask in range(1<<len(h)):
                budget.state("masks",30+8*len(h))
                masks+=1
                target=tuple(x-((mask>>i)&1) for i,x in enumerate(h))
                if literal_signature(row,q-1,target,budget)==expected:
                    independent[mask]=target
            primary={}
            for mask in mask_choices(h,m,got,budget):
                budget.state("masks",50+24*len(h)**2)
                masks+=1
                target=unit(h,m,got,edges,mask)
                if target is not None:
                    primary[mask]=target
            need(primary==independent,"independent literal unit and exact signature ownership")
    return dict(frames=frames,feasible=hits,masks=masks)


def exercise(bundle,meter,folder):
    cap=dict(frames=100_000,masks=100_000,generated=100_000,expanded=100_000,records=50_000)
    budget=Budget(meter,limits=cap)
    items={r["id"]:r for r in bundle["rows"]}
    path=items["path2"]
    edges=indexed_edges(path)
    h=(0,4,2)
    a=signature(h,4,0,edges)
    check_witness(path,2,h,budget)
    tested=list(mask_choices(h,4,a,budget))
    need(tested and all(unit(h,4,a,edges,mask) is None for mask in tested)
         and signature((0,2,1),3,0,edges)==a,"Control A same-signature nonunit contrast")
    alt=check_witness(path,1,(0,2,1),budget)
    h=(1,4,0)
    b=signature(h,4,0,edges)
    check_witness(path,2,h,budget)
    target=unit(h,4,b,edges,2)
    need(target==(1,3,0) and signature(target,3,0,edges)==b,"Control B u-only move")
    b_target=check_witness(path,1,target,budget)
    for h in ((1,3,4),(1,4,2),(0,2,4),(0,1,1)):
        need(signature(h,4,0,edges) is None and literal_signature(path,2,h,budget) is None,
             "disjoint occupancy, missing upper, repeated weight and duplicate label adverses")
    fold=items["fold"]
    central=(3,0,6,4,5)
    f=signature(central,6,0,indexed_edges(fold))
    need(f is not None and not list(mask_choices(central,6,f,budget)),"central-fold unit bound")
    check_witness(fold,2,central,budget)
    rejected(lambda:verify_named(path["variants"][0],{"r":0,"u":4,"v":2,"leaf:r:1":1},
                                 budget.charge,meter),"unchanged original/reversal checker")
    literal={key:check_tiny(items[key],budget) for key in ("path2","half","star","edge")}
    # Every fixed operation above is bounded far below the suite cap.
    thin=Budget(meter,limits=cap|dict(frames=1))
    run=execute(path,meter,thin)
    need(run["status"]=="INCOMPLETE" and run["cursor"][1]["ordinal"]==1
         and run["counts"]["frames"]==1 and run["untested_levels"]==[2],"prospective frame prefix")
    zero=Budget(meter,limits=cap|dict(records=0))
    run2=execute(path,meter,zero)
    need(run2["status"]=="INCOMPLETE" and run2["counts"]["records"]==0
         and run2["cursor"][1]["source_feasibility_known"],"prospective record prefix")
    maskcap=Budget(meter,limits=cap|dict(masks=0))
    run3=execute(path,meter,maskcap)
    need(run3["status"]=="INCOMPLETE" and "next_mask" in run3["cursor"][1]
         and run3["cursor"][1]["attempted_masks_for_source"]==0,"prospective unit-mask prefix")
    legacy=admission.controls(folder/"publication-controls",meter)
    counters={k:sum(b.counts[k] for b in (budget,thin,zero,maskcap)) for k in budget.counts}
    return dict(science_starts=0,fixture_invocations=17,shared_fixed_counts=counters,
                controls=dict(A=dict(no_unit=True,target=alt),B=b_target,fold=list(central),
                              exact_literal=literal,frame_cap=run["cursor"],record_cap=run2["cursor"],
                              mask_cap=run3["cursor"],nonreplacement=legacy))
