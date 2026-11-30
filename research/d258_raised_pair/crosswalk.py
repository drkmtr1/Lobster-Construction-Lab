"""Arithmetic classification and actual whole-pair selectors for two odd levels."""

from functools import lru_cache


VECTORS=("000000","001000","011000","021000","111100","112100","211200","122110","212111","222000","222222")
PAIRS=(("L1","H1"),("L2","H2"),("L4","H4"),("L5","H5"),("L6","H6"),("L7","H7"))
CORE_PAIRS=(("L1","H1"),("L3","H3"),("L4","H4"))
RESIDUAL=((4,4,0),(10,10,0),(16,16,0))


@lru_cache(maxsize=1)
def signatures():
    result={}
    for vector in VECTORS:
        digits=tuple(map(int,vector))
        for mask in range(64):
            left=[d for index,d in enumerate(digits) if mask>>index&1]
            result.setdefault((len(left),sum(left),sum(digits)),(vector,mask))
    return tuple(sorted(result.items()))


def classify(pairs,low_left_single,right_high):
    if pairs in (0,3):
        return 1
    if pairs==2:
        return 2
    if low_left_single and right_high==3:
        return 3
    if low_left_single or right_high==1:
        return 4
    return 5


def selection(ell,ah,bh,charge):
    j=23-ell
    cl,cr=(ell-2)//2,(j-3)//2
    best=None
    for (r,x,k),(v,mask) in signatures():
        charge(1)
        if r>cl or 6-r>cr:
            continue
        for z in range(1 if k==1 else 2):
            left_cap,right_cap=cl-r,cr-6+r
            lh,ll=ah-x-z,ell-ah-2*r+x-1+z
            rh,rl=bh-k+x,j-bh-2*(6-r)+k-x
            if min(lh,ll,rh,rl)<0:
                continue
            for pl in range(left_cap+1):
                for pr in range(right_cap+1):
                    charge(1)
                    singles=(lh-2*pl,ll-2*(left_cap-pl),rh-2*pr,rl-2*(right_cap-pr))
                    lhi,llo,rhi,rlo=singles
                    if min(singles)<0 or lhi+llo!=1 or rhi+rlo!=3:
                        continue
                    stage=classify(pl+pr,llo==1,rhi)
                    row={"key":[ell,ah,bh],"stage":stage,"vector":v,"mask":mask,"cap_single":z,
                         "core_pair_counts":[left_cap,right_cap],"core_raised_pairs":[pl,pr],
                         "core_single_high":[lhi,rhi]}
                    if best is None or row["stage"]<best["stage"]:
                        best=row
                    if stage==1:
                        return best
    if best is None:
        raise ValueError("uncovered arithmetic index")
    if best["stage"]==5:
        if (ell,ah,bh) not in RESIDUAL:
            raise ValueError("unexpected residual arithmetic index")
        r=(ell-4)//2
        vector={0:"000000",3:"222000",6:"222222"}[r]
        best={"key":[ell,ah,bh],"stage":5,"vector":vector,"mask":(1<<r)-1,"cap_single":1,
              "core_pair_counts":[1,2],"core_raised_pairs":[1,0],"core_single_high":[1,0]}
    return best


def scan(charge):
    if len(signatures())!=156:
        raise ValueError("exact cap signature census")
    rows=[selection(ell,a,b,charge) for ell in range(2,21,2)
          for a in range(ell+1) for b in range(24-ell)]
    counts=[sum(row["stage"]==i for row in rows) for i in range(1,6)]
    if len(rows)!=1230 or counts!=[1174,42,5,6,3]:
        raise ValueError("unexpected ordered supplier census")
    return {"schema":"lcl.d258.crosswalk.v1","signatures":len(signatures()),"counts":counts,"patterns":rows}


def high_hosts(vector):
    if vector=="000000":
        return set()
    if vector=="001000":
        return {"H4"}
    if vector=="222000":
        return {h for pair in PAIRS[:3] for h in pair}
    if vector=="222222":
        return {h for pair in PAIRS for h in pair}
    return set({
        "011000":("L2","L4"),"021000":("L2","H2","L4"),"111100":("L1","L2","L4","L5"),
        "112100":("L1","L2","L4","H4","L5"),"211200":("L1","H1","L2","L4","L5","H5"),
        "122110":("L1","L2","H2","L4","H4","L5","H6"),
        "212111":("L1","H1","L2","L4","H4","L5","L6","L7"),
    }[vector])


def physical(row,u,v,p,t,restore=0):
    """Bind roles to unique actual branch indices before any allocation."""
    active=high_hosts(row["vector"])
    cap=[["H3"],[]]
    for index,pair in enumerate(PAIRS):
        cap[0 if row["mask"]>>index&1 else 1].extend(pair)
    cap_quota={h:v if h in active or (h=="H3" and row["cap_single"]) else u
               for side in cap for h in side}
    count=sum(row["core_raised_pairs"])
    high={0:(),1:(1,),2:(0,2),3:(0,1,2)}[count]
    left_counts=list(row["core_raised_pairs"])+[
        c-p for c,p in zip(row["core_pair_counts"],row["core_raised_pairs"],strict=True)]
    sides=[["L2"],["H5","L6","L7"]]
    cquota={"L2":v if row["core_single_high"][0] else u,"L5":t}
    cquota.update({h:v if i<row["core_single_high"][1] else u for i,h in enumerate(sides[1])})
    for i,pair in enumerate(CORE_PAIRS):
        offset=0 if i in high else 2
        side=0 if left_counts[offset] else 1
        left_counts[offset+side]-=1
        sides[side].extend(pair)
        cquota.update({h:v if i in high else u for h in pair})
    if any(left_counts):
        raise ValueError("invalid actual pair quota placement")
    interiors=[[cap_quota[h] for h in a]+[cquota[h] for h in b] for a,b in zip(cap,sides,strict=True)]
    ell,ah,bh=row["key"]
    if tuple(map(len,interiors))!=(ell,23-ell) or [s.count(v) for s in interiors]!=[ah,bh]:
        raise ValueError("wrong actual physical names or quantities")
    profile=[[p],interiors[0],interiors[1]+[restore]*8*bool(restore),[t]]
    return {"profile":profile,"cap_hosts":cap,"cap_quotas":cap_quota,"core_hosts":sides,
            "core_quotas":cquota,"restore":restore,"selection":row,"u":u,"v":v}
