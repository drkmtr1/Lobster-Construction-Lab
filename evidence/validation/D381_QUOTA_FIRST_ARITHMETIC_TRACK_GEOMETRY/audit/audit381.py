"""Independent D381 retained evidence audit.

Check only frozen descriptors, attempted-result custody and retained positives.
No producer is imported and there is no candidate, flow, spectrum-search or DFS replay.
"""
from collections import Counter
from hashlib import sha256
from itertools import pairwise
from math import comb
from pathlib import Path
from struct import Struct
import json
import sys

ROOT=Path.cwd()
D=ROOT/"evidence/validation/D381_QUOTA_FIRST_ARITHMETIC_TRACK_GEOMETRY"
SUPPORT=D.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
sys.path[:0]=[str(ROOT),str(SUPPORT)]
from lcl.verify import verify_graph, verify_certificate
from support366 import Native

SPEC={
 "A":(4,(1,2),(1,1,0,1,1,2),"c5eb4fb014006e6e3719ef816013f87938ccaf5ad201df0945dbca3fc4b88269"),
 "B":(5,(1,2,3),(1,0,1,1,1,2,2,1),"d90278073a6b78b07dd891ecd9748c5b25b07e0e2c0f73ff5da2dcb906e6571a"),
 "C":(3,(1,1,1),(1,0,2,1,2,1),"d47802e33c2b9abada802cc7c2690bc8bd2dc3912ecbac62839d9ffb3a6779db"),
 "D":(6,(1,4),(1,0,0,2,0,1,2,1),"a860bb872a61a3e44d205649e88b163dc53268e4e26953dd5e7ecbd2fc01e328"),
 "E":(7,(1,3,5),(1,0,0,1,0,0,1,1,1,1),"7f8685b8d60508ff34380cfd77fac2a667a2baa98b926c02e648e6c7320920b1"),
 "F":(5,(1,1,3,3),(1,0,1,0,1,1,2,1,1),"5208a89badc14fc38f4950a15c116701864bb5bdba8c857c91c090671434e58c"),
}
CAPS={"geometry":15000,"pairings":1200000,"ops":1500000000,"comparators":12,
      "prefixes":1200000,"options":12000000,"raw":64<<20}
NATIVE={"cpu":1200,"wall":1800,"read":512<<20,"write":512<<20}
MIB=1<<20
GIB=1<<30
PAIR=Struct("<HBBB")
FROZEN="775c2bf91c775e0ada60e18fda06081909d56b1376de4831e0a54d15d393936e"

def need(ok,label):
    if not ok:
        raise ValueError(label)

def pack(x):
    return json.dumps(x,sort_keys=True,separators=(",",":")).encode("utf-8")+b"\n"

def compact(path,limit=65536):
    size=path.stat().st_size
    need(0<size<=limit,("compact receipt size",path.name,size))
    b=path.read_bytes()
    return json.loads(b),sha256(b).hexdigest(),len(b)

def roster_check(roster):
    need(list(roster)==list(SPEC),"exact six issued cases")
    for case,(p,attach,q,digest) in SPEC.items():
        o=roster[case]
        spine=[f"p{i}" for i in range(p)]
        names=spine+[f"b{i+1}" for i in range(len(attach))]
        core=[[i,i+1] for i in range(p-1)]+[[p+i,a] for i,a in enumerate(attach)]
        leaves=[[f"l:{u}:{i}" for i in range(n)] for u,n in zip(names,q,strict=True)]
        edges=sorted(sorted(edge) for edge in ([[names[a],names[b]] for a,b in core]+
              [[u,x] for u,z in zip(names,leaves,strict=True) for x in z]))
        vertices=sorted(names+[v for pool in leaves for v in pool])
        original={"vertices":vertices,"edges":edges,"spine":spine}
        deg=Counter(v for edge in edges for v in edge)
        need(set(names)=={v for v,d in deg.items() if d>=2} and len(vertices)==len(edges)+1
             and max(len(vertices),0)<=19 and len(names)<=10 and sum(q)<=9,
             "exact actual named tree and positive core-leaf quotas")
        need(o["graph"]==original and o["q"]==list(q) and o["Q"]==sum(q) and o["names"]==names
             and o["leaves"]==leaves and o["core"]==core and o["m"]==len(edges)
             and o["spine_size"]==p and o["attach"]==list(attach),"independently reconstructed frozen original")
        need(o["topology"]==digest==sha256(pack({"edges":edges,"vertices":vertices})).hexdigest(),
             "canonical physical topology identity")
        check=verify_graph(o["graph"])
        need(check["valid"] and check["graph_digest"]==o["digest"],"unchanged checker graph identity")

def ranks_for(o,j):
    v=list(range(o["spine_size"]))
    if j>=3:
        v.reverse()
    q,names=o["q"],o["names"]
    group="nonnested" if j%3==2 else "nested"
    order=1 if j%3==1 else -1
    if group=="nonnested":
        order=-1
    bushes={}
    for u in v:
        branch=[i for i,p in enumerate(o["attach"],o["spine_size"]) if p==u]
        bushes[u]=sorted(branch,key=lambda a:(-order*q[a],names[a]))
    if group=="nonnested":
        ranks=v+[a for x in v for a in bushes[x]]
    else:
        available=list(range(1,len(names)))
        number={v[0]:0}
        for i,x in enumerate(v):
            for a in bushes[x]+v[i+1:i+2]:
                number[a]=available.pop(-1 if i%2==0 else 0)
        need(not available,"exact recorded D290 order on actual core")
        ranks=sorted(number,key=number.__getitem__)
    return [j,group,ranks]

def expected_geometry_count(k,Q):
    return 6*(1+sum(comb(k,t)*comb(Q-1,t-1) for t in range(1,min(3,Q)+1)))

def geometry_records(path,o):
    frames=[]
    IDs={}
    k,Q=len(o["q"]),o["Q"]
    recipes=[ranks_for(o,j) for j in range(6)]
    before=None
    pending=None
    checks=Counter()
    probes=0
    n=0
    digest=sha256()
    with path.open("rb") as stream:
        for raw in iter(lambda:stream.readline(MIB+1),b""):
            n+=len(raw)
            need(n<=CAPS["raw"] and raw.endswith(b"\n") and len(raw)<=MIB,"bounded geometry framing")
            digest.update(raw)
            record=json.loads(raw)
            t=record["type"]
            if t=="probe":
                need(pending is None,"a second geometry start lacks its earlier retained outcome")
                j,group,kind,w=(record[x] for x in ("recipe","group","kind","w"))
                need(type(j) is int and 0<=j<6 and recipes[j][1]==group and len(w)==k
                     and all(type(v) is int and v>=0 for v in w) and sum(w)==Q,"actual probe width/recipe scope")
                rank=recipes[j][2]
                if kind=="direct":
                    need(w==[o["q"][u] for u in reversed(rank)],"exact retained reverse-quota descriptor")
                    descriptor=(j,4,(),())
                else:
                    indices=tuple(i for i,a in enumerate(w) if a)
                    need(kind=="sparse" and 1<=len(indices)<=3,"registered sparse descriptor")
                    total=0
                    split=[]
                    for i in indices[:-1]:
                        total+=w[i]
                        split.append(total)
                    descriptor=(j,len(indices),indices,tuple(split))
                need(before is None or before<descriptor,"strict registered geometry descriptor order")
                before=descriptor
                coord=[None]*k
                g=0
                for u,width in zip(rank,w,strict=True):
                    coord[u]=g
                    g+=1+width
                pending=([j,group,kind,w],coord)
                checks[j]+=1
                probes+=1
                continue
            need(pending is not None,"unmatched geometry receipt")
            lineage,coord=pending
            key=tuple(coord)
            if t=="duplicate":
                need(key in IDs and IDs[key]==record["id"] and record["lineage"]==lineage,
                     "exact recorded dedup lineage")
                frames[record["id"]]["lineage"].append(lineage)
            else:
                need(t=="frame" and record["id"]==len(frames) and key not in IDs
                     and record["h"]==coord and record["lineage"]==[lineage],
                     "exact unique original geometry ordinal")
                inv=record["inventory"]
                if "reject" in inv:
                    need(inv["reject"] in ("invalid-core-placement","duplicate-core-weight"),
                         "actual recorded rejection class")
                else:
                    need(set(inv)=={"R","D","core_weights","lh","dh"} and len(inv["R"])==len(inv["D"])==Q,
                         "registered recorded residual alphabet shape")
                IDs[key]=record["id"]
                frames.append(record)
            pending=None
    need(probes<=expected_geometry_count(k,Q) and all(v<=expected_geometry_count(k,Q)//6 for v in checks.values()),
         "finite registered width descriptor cardinality")
    return frames,probes,checks,pending,recipes,n,digest.hexdigest()

def literal_inventory(o,frame):
    h=frame["h"]
    m=o["m"]
    need(len(h)==len(o["q"]) and len(set(h))==len(h) and all(type(n) is int and 0<=n<=m for n in h),
         "actual retained positive fixed injection")
    weights=[abs(h[u]-h[v]) for u,v in o["core"]]
    need(all(weights) and len(set(weights))==len(weights),"actual positive admissible core spectrum")
    R=sorted(set(range(m+1))-set(h))
    Df=sorted(set(range(1,m+1))-set(weights))
    need(frame["inventory"]=={"R":R,"D":Df,"core_weights":weights,
            "lh":[v-i for i,v in enumerate(sorted(h))],"dh":[v-1-i for i,v in enumerate(sorted(weights))]},
         "literal retained positive unused labels, weights and hole events")
    return R,Df

def permutation(tracks,Q):
    image={}
    for t in tracks:
        a,r,b,s,n=t
        need(all(type(v) is int for v in t) and r>0 and s!=0 and n>0,
             "literal retained track bounds")
        for i in range(n):
            x,y=a+i*r,b+i*s
            need(0<=x<Q and 0<=y<Q and x not in image,"actual row track partition")
            image[x]=y
    need(set(image)==set(range(Q)) and set(image.values())==set(range(Q)),
         "actual difference track partition")
    return [image[i] for i in range(Q)]

def menus_check(menus,Q):
    need(set(menus)=={"C2","P"} and len(menus["C2"])==6*Q-12 and len(menus["P"])==2*Q,
         "deduplicated complete declared C2 and P grammar cardinalities")
    for lane,declared in menus.items():
        known=set()
        before=None
        for item in declared:
            pi,ts=item["pi"],item["tracks"]
            need(permutation(ts,Q)==pi and tuple(pi) not in known,"actual declared partition/dedup identity")
            known.add(tuple(pi))
            if lane=="C2":
                need(len(ts) in (1,2) and all(r==1 and s in (-1,1) for _,r,_,s,_ in ts)
                     and ts[0][0]==0,"declared C2 schema")
                if len(ts)==1:
                    order=(0,ts[0][3]==-1)
                else:
                    (a,r,b,s,n),(a2,r2,b2,s2,n2)=ts
                    need(a2==n and n2==Q-n and pi[n]-pi[n-1] not in (-1,1)
                         and (n>1 or s==1) and (n2>1 or s2==1),
                         "canonical two-block C2 description")
                    order=(n,min(pi[:n])!=0,s==-1,s2==-1)
            else:
                shift=pi[1]
                residue=(pi[0]-shift)%Q
                need(residue in (1,Q-1),"declared P reflected or translated cyclic sign")
                sign=1 if residue==1 else -1
                need(all(j==(shift+sign*(i^1 if i<2*(Q//2) else i))%Q for i,j in enumerate(pi)),
                     "declared exact P permutation")
                prefix=ts[:-1] if Q%2 else ts
                if Q%2:
                    need(ts[-1]==[Q-1,1,pi[-1],1,1],"actual odd fixed rank")
                groups=Counter()
                old=-1
                for a,r,b,s,n in prefix:
                    parity=a%2
                    need(r==2 and s==2*sign and groups[parity]==a//2 and parity>=old,
                         "canonical retained P wrap/stride starts")
                    groups[parity]+=n
                    need(groups[parity]==Q//2 or not 0<=b+s*n<Q,"P run prematurely truncated before wrap")
                    old=parity
                need(groups[0]==groups[1]==Q//2,"both exact adjacent-braid parities")
                order=(shift,sign==-1)
            need(before is None or before<order,"actual declared grammar order")
            before=order


def choices(o,h,R,Df,pi):
    pos={v:1<<i for i,v in enumerate(h)}
    return [pos.get(x-Df[j],0)|pos.get(x+Df[j],0) for x,j in zip(R,pi,strict=True)]

def direct_cells(h,R,Df,tracks):
    pos={v:1<<i for i,v in enumerate(h)}
    output=[]
    for track in tracks:
        a,r,b,s,n=track
        offsets=[(R[a+r*t]-a-r*t,Df[b+s*t]-b-s*t-1) for t in range(n)]
        lo=0
        while lo<n:
            A,B=offsets[lo]
            hi=lo+1
            while hi<n and offsets[hi]==(A,B):
                hi+=1
            terms=[[r-s,a-b+A-B-1],[r+s,a+b+A+B+1]]
            fixed=0
            for delta,base in terms:
                if delta==0:
                    fixed|=pos.get(base,0)
            hits=[]
            for t in range(lo,hi):
                var=0
                for delta,base in terms:
                    if delta!=0:
                        var|=pos.get(delta*t+base,0)
                if var:
                    hits.append([t,var|fixed])
            output.append({"track":track,"lo":lo,"hi":hi,"A":A,"B":B,"terms":terms,
                           "ordinary_mask":fixed,"hits":hits})
            lo=hi
    return output

def actual_certificate(o,frame,lab,pi):
    R,Df=literal_inventory(o,frame)
    h=frame["h"]
    g=o["graph"]
    need(set(lab)==set(g["vertices"]) and all(type(v) is int for v in lab.values())
         and sorted(lab.values())==list(range(o["m"]+1))
         and all(lab[u]==h[i] for i,u in enumerate(o["names"])),"exact original-alphabet named witness")
    differences=sorted(abs(lab[u]-lab[v]) for u,v in g["edges"])
    need(differences==list(range(1,o["m"]+1)) and verify_certificate(g,lab,o["digest"])["valid"],
         "unchanged original-target certificate verification")
    assigned={lab[x]:u for u,pool in enumerate(o["leaves"]) for x in pool}
    need(set(assigned)==set(R),"actual named pendant receipt labels")
    actual=[assigned[x] for x in R]
    need([Df.index(abs(x-h[u])) for x,u in zip(R,actual,strict=True)]==pi,
         "claimed pairing is not witness's actual physical assignment")
    return R,Df,actual,len(differences)

def track_positive(o,frame,event,declared):
    lane=event["lane"]
    i=event["ordinal"]
    need(lane in declared and type(i) is int and 0<=i<len(declared[lane]),"actual retained pairing identity")
    entry=declared[lane][i]
    pi,tracks=event["pairing"],event["tracks"]
    need(entry=={"pi":pi,"tracks":tracks},"positive must use a frozen declared pairing")
    R,Df,assignment,weights=actual_certificate(o,frame,event["labels"],pi)
    ms=choices(o,frame["h"],R,Df,pi)
    counts=Counter(ms)
    need(0 not in counts and event["classes"]=={str(k):n for k,n in counts.items()},
         "positive exact eligible host classes")
    need(event["cells"]==direct_cells(frame["h"],R,Df,tracks),"positive exact maximal affine cells/masks/hits")
    flow={}
    for mask,u in zip(ms,assignment,strict=True):
        need(mask&(1<<u),"positive recorded actual host eligible in its literal class")
        flow.setdefault(str(mask),Counter())[str(u)]+=1
    need(event["quota_flow"]=={m:dict(y) for m,y in flow.items()} and
         [assignment.count(i) for i in range(len(o["q"]))]==o["q"],
         "positive class flow and actual host quota reconstruction")
    return weights

def run_description(pi):
    j=0
    out=[]
    while j<len(pi):
        k=j+1
        s=pi[k]-pi[j] if k<len(pi) else 0
        if s in (-1,1):
            while k<len(pi) and pi[k]-pi[k-1]==s:
                k+=1
        out.append([j,1,pi[j],s if s in (-1,1) else 1,k-j])
        j=k
    return out

def comparator_check(o,frame,result,declared,history):
    state=result["status"]
    need(state in ("POSITIVE","EXHAUSTED","INCOMPLETE"),"recorded comparator disposition")
    for key,cap in (("prefixes",100000),("options",1000000)):
        need(type(result[key]) is int and 0<=result[key]<=cap,"actual per-frame comparator use")
    if state!="POSITIVE":
        need(not {"labels","pairing","tracks","in_menus"}&result.keys(),"nonpositive cannot claim a certificate")
        if state=="INCOMPLETE":
            need(result["reason"] in ("frame-prefixes","frame-options"),"specific authorized comparator cap")
        return 0
    pi=result["pairing"]
    actual=actual_certificate(o,frame,result["labels"],pi)[-1]
    need(result["tracks"]==run_description(pi)
         and permutation(result["tracks"],o["Q"])==pi,"exact reported contiguous description of retained witness")
    members=[lane for lane in ("C2","P") if any(e["pi"]==pi for e in declared[lane])]
    need(result["in_menus"]==members and all(history["results"][name]["status"]!="EXHAUSTED" for name in members),
         "unrestricted witness membership and literal exhausted-menu separation")
    return actual

class PairReader:
    def __init__(self,stream):
        self.stream=stream
        self.n=0
        self.sha=sha256()
        self.starts=0
        self.terminals=Counter()

    def one(self):
        b=self.stream.read(PAIR.size)
        if not b:
            return None
        need(len(b)==PAIR.size,"partial five-byte scientific receipt")
        self.sha.update(b)
        self.n+=len(b)
        need(self.n<=CAPS["raw"],"bounded scientific pair file")
        result=PAIR.unpack(b)
        if result[-1]==0:
            self.starts+=1
        else:
            self.terminals[result[-1]]+=1
        return result

def obstruction_check(o,event,terminal):
    if terminal is None:
        need(event is None,"reported obstruction without a recorded deficient flow")
        return
    lane,ord=terminal
    need(event is not None and event["lane"]==lane and event["ordinal"]==ord,
         "actual retained first deficient flow identity")
    mask=event["host_mask"]
    cls={int(k):n for k,n in event["classes"].items()}
    k=len(o["q"])
    need(type(mask) is int and 0<=mask<1<<k and all(0<u<1<<k and type(n) is int and n>0 for u,n in cls.items())
         and sum(cls.values())==o["Q"],"actual retained obstruction class and cut domain")
    d=sum(n for H,n in cls.items() if H&~mask==0)
    c=sum(q for u,q in enumerate(o["q"]) if mask&(1<<u))
    need(event["demand"]==d and event["capacity"]==c and d>c,
         "literal deficient cut arithmetic on its retained class receipt")

def recorded_pair_prefix(reader,row,declared,positives,o):
    frame=row["id"]
    results=row["results"]
    need(set(results)=={"C2","P"},"retained results both fixed lanes")
    obstruction=None
    for i,lane in enumerate(("C2","P")):
        status=results[lane]["status"]
        attempts=results[lane]["attempted"]
        total=len(declared[lane])
        need(status in ("EXHAUSTED","POSITIVE") and type(attempts) is int and 0<attempts<=total
             and results[lane]["unvisited"]==total-attempts,
             "per-lane exact attempted and unvisited scope")
        positive=positives.get((frame,lane))
        for n in range(attempts):
            start=reader.one()
            end=reader.one()
            need(start==(frame,i,n,0) and end is not None and end[:3]==(frame,i,n) and end[-1] in (1,2,3),
                 "ordered five-byte attempt and terminal result custody")
            code=end[-1]
            if code==2 and obstruction is None:
                obstruction=(lane,n)
            yes=(status=="POSITIVE" and n==attempts-1)
            need((code==3)==yes and (not yes or positive is not None and positive["ordinal"]==n),
                 "literal first positive synchronized with pairing receipts")
        need((status=="POSITIVE")==bool(positive) and (status!="EXHAUSTED" or attempts==total),
             "claimed exact stop or complete finite exhaustion bound")
    obstruction_check(o,row["obstruction"],obstruction)
    screens=row["screens"]
    if all(v["status"]=="EXHAUSTED" for v in results.values()):
        need(isinstance(screens,dict) and set(screens)=={"projected_matching","individual_capacity"}
             and all(type(v) is bool for v in screens.values()),"retained scope of necessary screens")
    else:
        need(screens is None,"screens issued only for a recorded jointly exhausted-negative frame")

def frozen_panel(visited,frames):
    chosen=[]
    used=set()
    for recipe in range(6):
        retained=[v for v in visited if v["screens"] is not None and any(x[0]==recipe for x in frames[v["id"]]["lineage"])]
        feasible=next((v for v in retained if all(v["screens"].values())),None)
        current=feasible if feasible is not None else retained[0] if retained else None
        if current is not None and current["id"] not in used:
            chosen.append([current["id"],recipe,"both-negative-with-screens" if feasible is not None else "both-negative-fallback"])
            used.add(current["id"])
    for recipe in range(6):
        current=next((v for v in visited if any(x[0]==recipe for x in frames[v["id"]]["lineage"])),None)
        if current is not None and current["id"] not in used:
            chosen.append([current["id"],recipe,"first-evaluated"])
            used.add(current["id"])
    return chosen[:12]

def next_frame(frames,start,groups):
    for frame in frames[start:]:
        wait=sorted({t[1] for t in frame["lineage"] if len(groups[t[1]])<2})
        if "R" in frame["inventory"] and wait:
            return frame["id"],wait
    return None,[]

def partial_tail(r,first,frame,declared,positives):
    result=first
    lane=position=0
    pending=False
    n=0
    while result is not None:
        f,j,i,code=result
        if not pending and j!=lane:
            need(j==lane+1 and position==len(declared[("C2","P")[lane]]),
                 "partial lane changes before declared stop")
            lane,position=j,0
        need(f==frame and j==lane and lane in (0,1) and i==position and i<len(declared[("C2","P")[lane]]),
             "partial final frame receipt order")
        if pending:
            need(code in (1,2,3),"partial terminal code")
            if code==3:
                name=("C2","P")[lane]
                need(positives.get((frame,name),{}).get("ordinal")==position,"partial retained positive linkage")
                lane+=1
                position=0
            else:
                position+=1
        else:
            need(code==0,"partial terminal without a probe")
        pending=not pending
        n+=1
        result=r.one()
    return {"rows":n,"unmatched_start":pending}


def audit_case(case,o,path,completed):
    outcome,out_sha,out_n=compact(path/"OUTCOME.json")
    seal,seal_sha,seal_n=compact(path/"SEAL.json")
    need(completed=={"event":"sealed","case":case,"status":outcome["status"],"seal":seal_sha}
         and seal["case"]==outcome["case"]==case and outcome["digest"]==o["digest"]
         and outcome["status"] in ("COMPLETE","INCOMPLETE"),"actual case seal and retained caller graph")
    frames,probes,geom_per_recipe,pending,recipes,geom_n,geom_sha=geometry_records(path/"GEOMETRY.jsonl",o)
    ev_sha=sha256()
    ev_n=0
    declared=None
    frozen=False
    visited=[]
    seen={}
    positives={}
    groups={"nested":{},"nonnested":{}}
    panel=None
    start_id=None
    completed_comparators=[]
    attempts=0
    dfs=Counter()
    comparator_status=Counter()
    proof_cells=Counter()
    grade_notes=[]
    pos_notes=[]
    with (path/"PAIRINGS.bin").open("rb") as pairings,(path/"EVENTS.jsonl").open("rb") as events:
        pair=PairReader(pairings)
        for raw in iter(lambda:events.readline(MIB+1),b""):
            at=ev_n
            ev_n+=len(raw)
            ev_sha.update(raw)
            need(raw.endswith(b"\n") and len(raw)<=MIB and ev_n<=CAPS["raw"],"bounded actual event framing")
            row=json.loads(raw)
            t=row["type"]
            if t=="pairing-menu":
                need(declared is None and at==0,"single pregeometry declared correspondence menus")
                declared=row["menus"]
                menus_check(declared,o["Q"])
            elif t=="geometry-frozen":
                need(declared and not frozen and row["ranks"]==recipes and pending is None
                     and row["sha256"]==geom_sha==outcome["geometry_sha256"]
                     and row["unique"]==len(frames)==outcome["unique"]
                     and row["admissible"]==sum("R" in z["inventory"] for z in frames)==outcome["admissible"]
                     and probes==expected_geometry_count(len(o["q"]),o["Q"])
                     and geom_per_recipe==Counter({j:probes//6 for j in range(6)}),
                     "exact complete geometry prefreeze, sizes and recipe lineages")
                frozen=True
            elif t=="positive":
                need(frozen and panel is None,"checked track positive must precede its panel")
                frame=row["id"]
                expected,active=next_frame(frames,visited[-1]["id"]+1 if visited else 0,groups)
                need(frame==expected and (frame,row["lane"]) not in positives,"positive outside actual active frame order")
                count=track_positive(o,frames[frame],row,declared)
                proof_cells["track_witnesses"]+=1
                proof_cells["checked_differences"]+=count
                proof_cells["actual_affine_cells"]+=len(row["cells"])
                proof_cells["track_"+row["lane"]]+=1
                positives[frame,row["lane"]]=row
                pos_notes.append({"id":frame,"lane":row["lane"],"ordinal":row["ordinal"],"offset":at,
                                  "pairing":row["pairing"],"tracks":row["tracks"],
                                  "groups":active,"classes":row["classes"],
                                  "labels_sha256":sha256(pack(row["labels"])).hexdigest()})
            elif t=="visited":
                need(frozen and panel is None,"track traversal outside registered phase")
                expected,active=next_frame(frames,visited[-1]["id"]+1 if visited else 0,groups)
                need(row["id"]==expected and row["active_groups"]==active,"retained first-witness group stop boundary")
                recorded_pair_prefix(pair,row,declared,positives,o)
                for name in active:
                    for lane,result in row["results"].items():
                        if result["status"]=="POSITIVE" and lane not in groups[name]:
                            groups[name][lane]=row["id"]
                visited.append(row)
                seen[row["id"]]=row
            elif t=="panel-frozen":
                need(frozen and panel is None and next_frame(frames,visited[-1]["id"]+1 if visited else 0,groups)[0] is None,
                     "unrestricted panel before recorded group menu completion")
                panel=row["panel"]
                need(panel==frozen_panel(visited,frames) and len(panel)==outcome["selected"]<=CAPS["comparators"],
                     "exact frozen panel from recorded visits and screen fields only")
            elif t=="comparator-start":
                need(panel is not None and start_id is None and attempts<len(panel)
                     and row["id"]==panel[attempts][0],"actual declared comparator prefix")
                start_id=row["id"]
                attempts+=1
            elif t=="comparator":
                need(start_id is not None and start_id==row["id"],"unrestricted result without actual start")
                result=row["result"]
                history=seen[start_id]
                count=comparator_check(o,frames[start_id],result,declared,history)
                if count:
                    proof_cells["comparator_witnesses"]+=1
                    proof_cells["checked_differences"]+=count
                    note={"id":start_id,"offset":at,"tracks":result["tracks"],"pi":result["pairing"],
                          "in_menus":result["in_menus"],"track_results":history["results"],"screens":history["screens"],
                          "lineage":frames[start_id]["lineage"],"coordinates":frames[start_id]["h"],
                          "labels_sha256":sha256(pack(result["labels"])).hexdigest()}
                    grade_notes.append(note)
                    if all(v["status"]=="EXHAUSTED" for v in history["results"].values()):
                        need(all(history["screens"].values()),"literal witness contradicts retained necessary screen")
                        proof_cells["positive_jointly_track_negative"]+=1
                for k in ("prefixes","options"):
                    dfs[k]+=result[k]
                comparator_status[result["status"]]+=1
                completed_comparators.append(start_id)
                start_id=None
            else:
                raise ValueError(("unknown recorded event type",t))
        first=pair.one()
        partial=None
        if first is not None:
            current,_=next_frame(frames,visited[-1]["id"]+1 if visited else 0,groups)
            need(frozen and panel is None and current is not None and outcome["status"]=="INCOMPLETE",
                 "unexplained pairing tail outside a retained incomplete frame")
            partial=partial_tail(pair,first,current,declared,positives)
    counts=outcome["counters"]
    need(set(counts)==set(CAPS) and all(type(n) is int and 0<=n<=CAPS[k] for k,n in counts.items())
         and counts["geometry"]==probes and counts["pairings"]==pair.starts and counts["comparators"]==attempts
         and counts["raw"]==geom_n+pair.n+ev_n and all(counts[k]>=dfs[k] for k in ("prefixes","options")),
         "exact durable starts, raw and authorized individual accounting")
    need(outcome["visited"]==len(visited) and outcome["groups"]==groups and outcome["comparator_done"]==len(completed_comparators)
         and (frozen or outcome["unique"] is None and outcome["admissible"] is None and outcome["geometry_sha256"] is None)
         and (panel is not None or outcome["selected"] is None),"actual disposition, frozen scope and group identity")
    if outcome["status"]=="COMPLETE":
        need(outcome["reason"] is None and frozen and panel is not None and attempts==len(panel)==len(completed_comparators)
             and start_id is None and partial is None and not comparator_status["INCOMPLETE"]
             and all(counts[k]==dfs[k] for k in ("prefixes","options"))
             and all(k[0] in seen for k in positives),"complete recorded finite menu with all receipts reconciled")
    sizes={"GEOMETRY.jsonl":{"bytes":geom_n,"sha256":geom_sha},
           "PAIRINGS.bin":{"bytes":pair.n,"sha256":pair.sha.hexdigest()},
           "EVENTS.jsonl":{"bytes":ev_n,"sha256":ev_sha.hexdigest()},
           "OUTCOME.json":{"bytes":out_n,"sha256":out_sha}}
    need(seal["files"]==sizes and {p.name for p in path.iterdir()}==set(sizes)|{"SEAL.json"},
         "exact actual sealed file identities")
    own=seal["native"]
    native=seal["booked"]
    retained=seal["retained_booked"]
    raw=sum(z["bytes"] for z in sizes.values())+seal_n
    need(own["memory_limit"]==GIB and own["active_process_limit"]==1 and 0<own["peak_commit"]<=GIB
         and raw<=retained==raw-seal_n+8192<=CAPS["raw"]
         and native=={"read":own["read"]+retained+2*MIB,"write":own["write"]+2*MIB,
                      "cpu":own["cpu"]+.75,"wall":own["wall"]+.75}
         and all(type(v) in (int,float) and 0<=v<=NATIVE[k] for k,v in native.items()),
         "actual native observations, individual technical caps and conservative bookings")
    categories=Counter()
    for r in visited:
        C2,P=r["results"]["C2"]["status"],r["results"]["P"]["status"]
        categories[C2+"/"+P]+=1
    return {"terminal":outcome["status"],"geometry_probes":probes,"unique":outcome["unique"],"admissible":outcome["admissible"],
            "disposition_counts":dict(categories),"visited":len(visited),
            "unvisited_admissible":outcome["admissible"]-len(visited) if frozen else None,
            "group_firsts":groups,"pair_starts":pair.starts,"pair_terminals":dict(pair.terminals),
            "partial_pairing":partial,"declared_menus":{k:len(v) for k,v in declared.items()} if declared else None,
            "positive_audit":dict(proof_cells),"track_positives":pos_notes,"comparator_status":dict(comparator_status),
            "comparator_witnesses":grade_notes,"panel":panel,"counters":counts,"native_booked":native,"native_observed":own,
            "retained_booked":retained,"raw_bytes":raw,"sealed_files":sizes,"seal_sha256":seal_sha}

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "actual isolated standalone reader")
    need(len(sys.argv)==2,"one fresh isolated audit receipt")
    output=Path(sys.argv[1]).resolve()
    folder=(ROOT/"runs"/"d381-independent-audit").resolve()
    need(output.parent==folder and not output.exists(),"ignored fresh documentary output only")
    native=Native()
    start=native.sample()
    try:
        roster,rs,rn=compact(D/"FROZEN_ROSTER.json")
        freeze,fs,fn=compact(D/"SOURCE_FREEZE.json")
        release,ls,ln=compact(D/"RELEASE.json")
        need(fs==FROZEN and ls=="f1b7f34c16c458fb7daa77ab55885ce6284cba5591e0dcc70d4cd349fe69a94f",
             "actual independently admitted release identity")
        roster_check(roster)
        need(freeze["caps"]==CAPS and freeze["native"]==NATIVE and freeze["topology"]=={k:v[-1] for k,v in SPEC.items()}
             and freeze["frame_dfs"]==[100000,1000000] and release["group"]=="d381-initial-v2"
             and release["envelope"]=="I" and release["cases"]==list(SPEC)
             and release["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED",
             "actual qualified original and technical caps")
        logical=rn+fn+ln
        bindings={}
        for name,expected in release["files"].items():
            need(Path(name).name==name,"actual reviewed release file")
            data=(D/name).read_bytes()
            logical+=len(data)
            bindings[name]=sha256(data).hexdigest()
            need(bindings[name]==expected,"frozen release file bytes")
        run=ROOT/"runs"/release["group"]
        j=(run/"JOURNAL.jsonl").read_bytes()
        need(j.endswith(b"\n") and len(j)<=65536,"closed ordered controller journal")
        logical+=len(j)
        events=[json.loads(x) for x in j.splitlines()]
        need(0<len(events)<=2*len(SPEC) and len(events)%2==0,"bounded actual serial bookings")
        reports={}
        allocations=[]
        charged=Counter()
        for case,(b,z) in zip(SPEC,zip(events[::2],events[1::2],strict=True)):
            need(b=={"event":"book","case":case,"freeze":fs,"release":ls} and z["case"]==case,
                 "actual one-controller-attributed booking")
            if z["event"]!="sealed":
                need(z==events[-1] and z["event"]=="unsealed" and z["conservative"]=={**CAPS,**NATIVE},
                     "uncertain booked authority stays conservatively charged")
                allocations.append([case,"unsealed"])
                charged.update(z["conservative"])
                continue
            info=audit_case(case,roster[case],run/case,z)
            reports[case]=info
            allocations.append([case,info["terminal"]])
            logical+=info["raw_bytes"]
            charged.update({**info["counters"],**info["native_booked"],"raw":info["retained_booked"]})
        need(all(0<=n<=6*({**CAPS,**NATIVE})[k] for k,n in charged.items()),"actual initial aggregate ceiling")
        own=Path(__file__).read_bytes()
        logical+=len(own)
        end=native.sample()
        result={"status":"PASS_RETAINED_ONLY" if len(reports)==len(SPEC) else "PASS_RETAINED_SCOPE_PARTIAL",
                "scope":"Literal named witnesses, retained track descriptors/cells/eligible classes and physical flow, exact recorded attempt/result custody and panel/stopping/account linkage only. No new or rejected candidate evaluation, scientific generation, DFS replay or coefficient count.",
                "audit_source_sha256":sha256(own).hexdigest(),"source_freeze_sha256":fs,"release_sha256":ls,
                "roster_sha256":rs,"release_gate_files":bindings,"controller_sha256":sha256(j).hexdigest(),
                "initial_bookings":allocations,"actual_initial_booked":dict(charged),"independent_literal_read_bytes":logical,
                "cases":reports,"native_start":start,"native_prewrite":end}
        raw=pack(result)
        need(len(raw)<16*MIB,"new documentary support evidence ceiling")
        with output.open("xb") as f:
            f.write(raw)
        print(result["status"],len(raw),sha256(raw).hexdigest(),flush=True)
    except Exception:
        print("D381_AUDIT_FAILURE_NATIVE",start,native.sample(),flush=True)
        raise

if __name__=="__main__":
    main()
