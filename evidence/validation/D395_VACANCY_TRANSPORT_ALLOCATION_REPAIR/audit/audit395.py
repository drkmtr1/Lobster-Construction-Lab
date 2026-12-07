"""Independent audit of the exact D395 sealed receipts, with no producer imports."""
from collections import Counter, defaultdict
from hashlib import sha1, sha256
from math import comb, prod
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/"evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR"
GROUP=ROOT/"runs/d395-initial"
SCRATCH=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT),str(ROOT/"evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from support366 import Native

CASES="ABCDEF"
FREEZE="85b47c8d176cef0c0f1734bcfcc4339ee6c35c32f96f778b4da48d12c5099483"
RELEASE="073cd714b67a5de0cae200d5e2721db00078ee0f3fbfe77503187dc256f520d4"
ROSTER="43e4e5f4c398bffbecb543bffef1d65c114323c4376ef7b3572551d28f627d37"
CHECKER_BLOB="d008f35f0843e1a5c770db3e7f42ed7d987360d7"
MIB=2**20
CAPS=dict(cpu=3780,wall=5670,read=512*MIB,write=512*MIB,raw=64*MIB,
          attempts=1,events=510_000_000,states=127_000_000,ops=152_000_000_000)
FILES={"EVENTS.jsonl","OUTCOME.json","PULSE.json"}


def pack(x,lf=True):
    return (json.dumps(x,sort_keys=True,separators=(",",":"))+("\n" if lf else "")).encode()


def sha(data):
    return sha256(data).hexdigest()


def identity(x,lf=True):
    return sha(pack(x,lf))


def is_hash(x):
    return isinstance(x,str) and len(x)==64 and set(x)<=set("0123456789abcdef")


class Read:
    def __init__(self):
        self.total=0

    def __call__(self,path,limit=MIB):
        n=path.stat().st_size
        assert 0<n<=limit and self.total+n<=64*MIB,(path,n,self.total)
        raw=path.read_bytes()
        assert len(raw)==n
        self.total+=n
        return raw


class Trace:
    def __init__(self,raw):
        self.entries=[]
        at=0
        for line in raw.splitlines(keepends=True):
            assert line.endswith(b"\n") and len(line)<=16384
            self.entries.append((at,json.loads(line)))
            at+=len(line)
        assert at==len(raw)
        self.pos=0

    def kind(self):
        return self.entries[self.pos][1]["event"] if self.pos<len(self.entries) else None

    def take(self,kind):
        assert self.kind()==kind,(kind,self.pos,self.entries[self.pos:self.pos+1])
        result=self.entries[self.pos]
        self.pos+=1
        return result


def adj(graph):
    ans={u:set() for u in graph["vertices"]}
    for u,v in graph["edges"]:
        assert u<v and u not in ans[v]
        ans[u].add(v)
        ans[v].add(u)
    return ans


def omit(graph,name):
    return {"vertices":[u for u in graph["vertices"] if u!=name],
            "edges":[e for e in graph["edges"] if name not in e]}


def graceful(graph,f,checker):
    assert f.keys()==set(graph["vertices"]) and all(type(a) is int for a in f.values())
    assert sorted(f.values())==list(range(len(f)))
    d=[abs(f[u]-f[v]) for u,v in graph["edges"]]
    assert sorted(d)==list(range(1,len(f)))
    got=checker(graph,f,identity(graph,False))
    assert got["valid"] and got["edge_differences"]==d,got
    return len(d)


def geometry(graph,h):
    a=adj(graph)
    old=[(u,v,abs(h[u]-h[v])) for u,v in graph["edges"] if u in h and v in h]
    pools={u:sorted(a[u]-h.keys()) for u in sorted(h)}
    assert all(a[z]=={u} for u,p in pools.items() for z in p)
    R=sorted(set(range(len(a)))-set(h.values()))
    W=sorted(set(range(1,len(a)))-{d for _,_,d in old})
    assert len(R)==sum(map(len,pools.values()))
    assert len(W)-len(R)==len(old)-len({d for _,_,d in old})
    return {"R":R,"W":W,"pools":pools,"core_edges":old}


def marks(order,gaps):
    return {u:i+sum(gaps[:i+1]) for i,u in enumerate(order)}


def deficit(g,v):
    return sum(max(0,a-b) for a,b in zip(g,v,strict=True))


def descriptor(g,row,lane):
    n=len(g)
    lineage=row["lineage"]
    G=g.copy()
    if lane=="L0":
        (j,)=lineage
        assert type(j) is int and 0<=j<n
        G[j]+=1
        raw=filtered=j
    else:
        i,j,k=lineage
        assert all(type(a) is int and 0<=a<n for a in lineage)
        assert g[i]>0 and j<=k and i not in (j,k)
        G[i]-=1
        G[j]+=1
        G[k]+=1
        donor_rank=sum(d>0 for d in g[:i])
        raw=donor_rank*comb(n+1,2)+j*n-j*(j-1)//2+(k-j)
        x,y=j-int(i<j),k-int(i<k)
        filtered=donor_rank*comb(n,2)+x*(n-1)-x*(x-1)//2+(y-x)
        assert deficit(g,G)==1
    assert G==row["G"]
    want=[]
    for j,width in enumerate(G):
        if not width:
            continue
        previous=G.copy()
        previous[j]-=1
        if (g==previous if lane=="L0" else deficit(g,previous)<=1):
            want.append([j,width,previous])
    assert row["predecessors"]==want
    return raw,filtered


def sign(a,b,x,y,cut):
    return abs((y+(y>=cut))-(x+(x>=cut)))-abs(y-x)==int(a>=b)


def verify_matching(g,h,M,f,cut=None,w=None):
    assert sorted(x for x,d,u in M)==g["R"] and sorted(d for x,d,u in M)==g["W"]
    chosen=defaultdict(list)
    for x,d,u in M:
        assert type(x) is type(d) is int and u in h and abs(h[u]-x)==d
        if cut is not None:
            assert sign(d,w,x,h[u],cut)
        chosen[u].append(x)
    reconstructed=h.copy()
    for u,p in g["pools"].items():
        reconstructed.update(zip(p,sorted(chosen[u]),strict=True))
    assert f==reconstructed


def screen(h,edges,adjacency,pools,old,m):
    owners=defaultdict(list)
    for u,v,d in edges:
        owners[d].append([u,v,abs(old[u]-old[v])])
    repeated=[[w,e] for w,e in sorted(owners.items()) if len(e)>1]
    ends=[next((u for u,x in h.items() if x==y),None) for y in (0,m)]
    live=[u for u in ends if u is not None]
    maximum=(live[1] in adjacency[live[0]] if len(live)==2 else bool(pools[live[0]]) if live else False)
    parity=sum((len(adjacency[u])-1)*x for u,x in h.items())%2
    return {"core_collision":repeated,"parity":parity,"maximum":maximum,"extreme_hosts":ends}


def partial(rec,desc,h,g):
    old=rec["source_labels"]
    gg=rec["gaps"]
    G=desc["G"]
    lineage=desc["lineage"]
    if len(lineage)==1:
        (j,)=lineage
        mark=None
        holes=[j+sum(G[:j])]
    else:
        i,j,k=lineage
        mark=i+sum(gg[:i])
        holes=[j+sum(G[:j]),k+sum(G[:k])+int(j==k)]
    omit_name=next((u for u,r in old.items() if r==mark),None)
    if mark is not None:
        assert omit_name not in h and omit_name in old
    owner=sorted(old,key=old.__getitem__)
    stretched=dict(zip([u for u in owner if u!=omit_name],
                       [x for x in range(len(rec["target"]["vertices"])) if x not in holes],strict=True))
    assert {u:stretched[u] for u in h}==h
    buckets=defaultdict(list)
    change={}
    for u,v in rec["source"]["edges"]:
        if omit_name in (u,v):
            continue
        d=abs(stretched[u]-stretched[v])
        d0=abs(old[u]-old[v])
        change[d0]=d-d0
        inside=[x for x in (u,v) if x in h]
        assert inside
        if len(inside)==2:
            buckets[d].append((0,"",""))
        else:
            (host,)=inside
            (leaf,)=set((u,v))-{host}
            buckets[d].append((1,leaf,host))
    keep=[]; rejected=[]
    for d,entries in sorted(buckets.items()):
        first,*later=sorted(entries)
        if first[0]:
            _,leaf,host=first
            keep.append([stretched[leaf],d,host])
        for flag,leaf,host in later:
            assert flag==1
            rejected.append([leaf,stretched[leaf],d,host])
    labels=sorted(set(g["R"])-{x for x,_,_ in keep})
    weights=sorted(set(g["W"])-{d for _,d,_ in keep})
    assert len(labels)==len(weights)==len(g["R"])-len(keep)
    assert sum(map(len,g["pools"].values()))-len(keep)==len(labels)
    if mark is None:
        descents=[d for d in sorted(change) if (change[d],change.get(d+1))==(1,0)]
        assert len(descents)==len(rejected) and len(labels)==1+len(rejected)
    else:
        descents=None
        assert len(labels)==2+len(rejected)
    return {"removed_rank":mark,"removed_name":omit_name,"holes":holes,"old_stretched":stretched,
            "matching":sorted(keep),"discarded":rejected,"deficit":len(labels),"descents":descents,
            "exposed_labels":labels,"exposed_weights":weights}


def path_valid(receipt,p,h,g,recipient):
    assert p["deficit"]==1
    (x,)=p["exposed_labels"]
    rows={a:(d,u) for a,d,u in p["matching"]}
    used={x}
    for a,b,d,u in receipt["steps"]:
        assert a==x and b not in used and rows.pop(b)==(d,u)
        assert abs(a-h[u])==abs(b-h[u])==d
        rows[a]=(d,u)
        used.add(b)
        x=b
    assert receipt["finish"]==[x,p["exposed_weights"][0],recipient]
    d=p["exposed_weights"][0]
    assert x not in rows and abs(x-h[recipient])==d
    rows[x]=(d,recipient)
    assert sorted(rows)==g["R"] and sorted(d for d,u in rows.values())==g["W"]
    assert Counter(u for d,u in rows.values())==Counter({u:len(v) for u,v in g["pools"].items()})


def repair(old,new,parts):
    M,N=set(map(tuple,old)),set(map(tuple,new))
    wanted={("-",*r) for r in M-N}|{("+",*r) for r in N-M}
    seen=set(); vertices=set(); paths=0
    total=Counter()
    for p in parts:
        assert p["kind"] in {"path","cycle"} and p["arcs"]
        a,b=map(tuple,p["endpoints"])
        current=a
        touched={a}
        signs=[]; net=Counter()
        for edge in p["arcs"]:
            kind,x,d,u=edge
            options={(0,x),(1,d)}
            assert current in options and tuple(edge) in wanted-seen
            seen.add(tuple(edge))
            (current,)=options-{current}
            touched.add(current)
            signs.append(kind)
            net[u]+=1 if kind=="+" else -1
        assert current==b and not (vertices&touched)
        vertices|=touched
        assert all(x!=y for x,y in zip(signs,signs[1:]))
        if p["kind"]=="path":
            assert a!=b and signs[0]==signs[-1]=="+"
            paths+=1
        else:
            assert a==b and signs[0]!=signs[-1]
        assert p["net"]=={u:n for u,n in net.items() if n}
        total.update(net)
    assert seen==wanted and paths==len(N)-len(M)
    want=Counter(u for _,_,u in N); want.subtract(u for _,_,u in M)
    assert total==want
    return paths,len(parts)-paths


class Audit:
    def __init__(self,rec,trace,checker):
        self.rec=rec
        self.T=rec["target"]
        self.adj=adj(self.T)
        self.tr=Trace(trace)
        self.checker=checker
        self.charge=Counter()
        self.stats=Counter()
        self.positives=[]
        self.geometries=[]
        self.phase_bound=Counter()
        self.expected_rows={}
        self.event(524288)
        self.event(32768,len(self.tr.entries)-3)
        assert rec["core"]==sorted(u for u,p in self.adj.items() if len(p)>1)
        assert rec["marks"]==marks(rec["mark_order"],rec["gaps"])
        assert rec["marks"]=={u:rec["source_labels"][u] for u in rec["core"]}
        assert rec["digest"]==identity(self.T)
        assert rec["source"]==omit(self.T,rec["deleted"])
        assert self.adj[rec["deleted"]]=={rec["attachment"]}
        assert rec["source_digest"]==identity(rec["source"]) and rec["H_digest"]==identity(rec["H"])
        self.stats["bound_source_checks"]+=2
        self.stats["bound_literal_differences"]+=graceful(rec["source"],rec["source_labels"],checker)
        self.stats["bound_literal_differences"]+=graceful(rec["H"],rec["base_labels"],checker)
        assert [r["removed"] for r in rec["singles"]]==[[u] for u,p in self.adj.items() if len(p)==1]
        for log in rec["singles"]:
            (leaf,)=log["removed"]; (host,)=self.adj[leaf]
            assert log["graph"]==omit(self.T,leaf) and log["digest"]==identity(log["graph"])
            assert log["skeleton"]==rec["core"] and log["kind"]=="single"
            assert log["boundary"]==[{"host":host,"removed":leaf}]
            assert log["restored_edges"]==[sorted((host,leaf))]

    def event(self,size,n=1):
        self.charge["events"]+=n
        self.charge["ops"]+=n*size

    def state(self,n=1):
        self.event(24,n)
        self.charge["states"]+=n

    def allocation(self,g,h,info,cut=None,w=None,M=None):
        """Check recorded forced reductions and deficiencies, without solving any memo or matching."""
        R,W=set(g["R"]),set(g["W"])
        q={u:len(p) for u,p in g["pools"].items()}
        opts={(x,abs(x-h[u]),u) for x in R for u,n in q.items() if n and abs(x-h[u]) in W
              and (cut is None or sign(abs(x-h[u]),w,x,h[u],cut))}
        self.event(4096)
        self.event(96,len(R)*len(q))
        saved=info["forced"]
        self.stats["allocation_records"]+=1
        self.stats["allocation_"+info["status"]]+=1
        self.stats["forced_receipts"]+=len(saved)
        if M is not None:
            assert set(map(tuple,saved))<=set(map(tuple,M))
        for i in range(len(saved)+1):
            self.event(4096)
            self.event(96,len(opts))
            opts={(x,d,u) for x,d,u in opts if x in R and d in W and q[u]>0}
            bx={x:[a for a in opts if a[0]==x] for x in R}
            bw={d:[a for a in opts if a[1]==d] for d in W}
            empty={"labels":sorted(x for x,p in bx.items() if not p),"weights":sorted(d for d,p in bw.items() if not p)}
            missing=[u for u in sorted(q) if q[u]>min(len({x for x,d,v in opts if u==v}),
                                                     len({d for x,d,v in opts if u==v}))]
            if i<len(saved):
                assert not (empty["labels"] or empty["weights"] or missing)
                chosen=tuple(saved[i])
                singleton={p[0] for p in (*bx.values(),*bw.values()) if len(p)==1}
                assert singleton and chosen==min(singleton)
                x,d,u=chosen
                R.remove(x)
                W.remove(d)
                q[u]-=1
                self.event(512)
        status=info["status"]
        detail=info["detail"]
        if empty["labels"] or empty["weights"]:
            assert status=="EMPTY_RESOURCE" and detail==empty
            return
        if missing:
            assert status=="HOST_CAPACITY" and detail==missing
            return
        assert not any(len(p)==1 for p in (*bx.values(),*bw.values()))
        self.event(8192)
        # An augment can enter at most |W|+1 rows, each with at most |W| probes.
        self.phase_bound["max_hall_probes"]+=len(R)*(len(W)+1)*len(W)
        if status=="HALL":
            S=set(detail["rows"])
            Wn={d for x,d,u in opts if x in S}
            assert S and S<=R and detail["neighbors"]==sorted(Wn) and len(Wn)<len(S)
            return
        assert status in {"POSITIVE","DP_NEGATIVE"} and detail is None
        keys,hits,edges=(info[k] for k in ("keys","hits","transitions"))
        assert all(type(v) is int and v>=0 for v in (keys,hits,edges))
        assert 1<=keys<=(1<<len(W))*prod(n+1 for n in q.values())
        assert keys+hits<=edges+1 and edges<=keys*max((len(r) for r in bx.values()),default=0)
        self.state(keys)
        self.event(256,keys+hits)
        self.event(384,edges)
        self.stats.update(dp_calls=1,dp_keys=keys,dp_hits=hits,dp_transitions=edges)

    def guard(self,desc,h):
        positives=[]
        result=dict(visited=0,positive=0,core_reject=0,negative=0)
        for j,slots,prev in desc["predecessors"]:
            for hole in range(j+sum(desc["G"][:j]),j+sum(desc["G"][:j])+slots):
                self.state()
                self.event(4096)
                assert hole not in h.values()
                old={u:x-int(x>hole) for u,x in h.items()}
                assert old==marks(self.rec["mark_order"],prev)
                for log in self.rec["singles"]:
                    self.state()
                    self.event(32768)
                    (leaf,)=log["removed"]; (host,)=self.adj[leaf]
                    at,cell=self.tr.take("guard_cell")
                    assert (cell["j"],cell["hole"],cell["removed"])==(j,hole,leaf)
                    w=abs(h[host]-hole)
                    assert cell["restored_weight"]==w and 1<=w<len(self.adj)
                    g=geometry(log["graph"],old)
                    assert log["quotas"]=={u:len(p) for u,p in g["pools"].items()}
                    result["visited"]+=1
                    status=cell["status"]
                    self.stats["guarded_"+status]+=1
                    if len(g["R"])!=len(g["W"]):
                        assert status=="CORE_COLLISION"
                        result["core_reject"]+=1
                        continue
                    if not all(sign(d,w,old[u],old[v],hole) for u,v,d in g["core_edges"]):
                        assert status=="CORE_CROSSING"
                    else:
                        assert status in {"SOURCE_FIBER_NEGATIVE","POSITIVE"}
                        a=cell["allocation"]
                        assert (a["status"]=="POSITIVE")== (status=="POSITIVE")
                        self.allocation(g,old,a,hole,w,cell.get("matching"))
                    if status=="POSITIVE":
                        assert cell["marks"]==old
                        named=cell["source"]
                        verify_matching(g,old,cell["matching"],named,hole,w)
                        out={u:x+int(x>=hole) for u,x in named.items()}|{leaf:hole}
                        assert cell["target"]==out
                        self.stats["guard_source_differences"]+=graceful(log["graph"],named,self.checker)
                        self.stats["guard_target_differences"]+=graceful(self.T,out,self.checker)
                        self.event(32768)
                        result["positive"]+=1
                        positives.append({"offset":at,"receipt":cell})
                    else:
                        result["negative"]+=1
        return result,positives

    def one_geometry(self,lane,entered):
        offset,row=entered
        desc=row["descriptor"]
        h=marks(self.rec["mark_order"],desc["G"])
        assert h==row["marks"]
        g=geometry(self.T,h)
        m=len(self.adj)-1
        screens=screen(h,g["core_edges"],self.adj,g["pools"],self.rec["marks"],m)
        assert row["screens"]==screens
        self.event(16384)
        p=0
        positive=None
        if not screens["core_collision"]:
            at,part=self.tr.take("partial")
            history=partial(self.rec,desc,h,g)
            assert part["literal"]==history
            p=history["deficit"]
            self.event(32768)
            self.event(160,len(self.rec["source"]["edges"]))
            self.stats["partial_checked"]+=1
            self.stats["partial_defect_"+str(p)]+=1
            if p==1:
                self.event(4096)
                self.event(96,len(history["matching"]))
                self.phase_bound["max_host_path_probes"]+=len(g["R"])
                self.phase_bound["min_host_path_probes"]+=1
            path=part["fixed_weight_host_path"]
            if path is not None:
                self.stats["fixed_weight_path_positive"]+=1
                path_valid(path,history,h,g,self.rec["attachment"])
                self.expected_rows[at]=part
            expected_status="PARITY" if screens["parity"] else "MAXIMUM" if not screens["maximum"] else None
            if self.tr.kind()=="ordinary_positive":
                assert expected_status is None
                at,pw=self.tr.take("ordinary_positive")
                assert pw["allocation"]["status"]=="POSITIVE"
                self.allocation(g,h,pw["allocation"],M=pw["matching"])
                verify_matching(g,h,pw["matching"],pw["target"])
                self.stats["ordinary_literal_differences"]+=graceful(self.T,pw["target"],self.checker)
                ps,cs=repair(history["matching"],pw["matching"],pw["repair_components"])
                self.stats.update(repair_paths=ps,repair_cycles=cs)
                self.event(32768,2)
                expect,retained=self.guard(desc,h)
                guard="POSITIVE" if expect["positive"] else "COMPLETE_NONFINDING"
                self.stats["ordinary_with_guard_"+guard]+=1
                positive={"offset":at,"geometry_offset":offset,"lane":lane,"literal_deficit":p,
                          "path_count":ps,"cycle_count":cs,"ordinary":pw,"guards":retained,
                          "marks":h,"descriptor":desc,"guard_digest":identity(expect)}
                self.expected_rows[at]=pw
            else:
                assert path is None
        else:
            expected_status="CORE_COLLISION"
        at,finish=self.tr.take("geometry_finish")
        if positive:
            assert finish=={"event":"geometry_finish","status":"POSITIVE","ordinary_positive":True,
                            "guard":guard,"guarded_counts":expect}
            self.positives.append(positive)
        else:
            assert finish["ordinary_positive"] is False and finish["guard"]=="DEPENDENT_EXCLUSION"
            if expected_status:
                assert finish["status"]==expected_status and "allocation" not in finish
            else:
                allocation=finish["allocation"]
                assert allocation["status"]==finish["status"]!="POSITIVE"
                self.allocation(g,h,allocation)
        self.geometries.append({"lane":lane,"offset":offset,"finish":at,"lineage":desc["lineage"],
                                "descriptor":desc,"status":finish["status"],"deficit":p})
        return finish["status"]

    def lane(self,lane):
        counts=Counter(); digest=sha256(); previous_attempts=0; n=0
        displayed=self.rec["counts"]
        while self.tr.kind()=="geometry_enter":
            entered=self.tr.take("geometry_enter")
            desc=entered[1]["descriptor"]
            raw,filtered=descriptor(self.rec["gaps"],desc,lane)
            assert filtered==n and 0<=raw<displayed[lane+"_generation_attempts"]
            assert raw+1>=previous_attempts+1
            n+=1
            self.state(raw+1-previous_attempts)
            self.event(1024,raw+1-previous_attempts)
            previous_attempts=raw+1
            self.event(192,len(desc["G"]))
            self.event(2048)
            digest.update(pack(desc))
            status=self.one_geometry(lane,entered)
            counts[status]+=1
            if status=="POSITIVE" and lane=="L1":
                break
        ended=lane=="L0" or not counts["POSITIVE"]
        if ended:
            assert n==displayed[lane+"_unique_geometries"] and digest.hexdigest()==self.rec["lineage_sha256"][lane]
            remainder=displayed[lane+"_generation_attempts"]-previous_attempts
            assert remainder>=0
            self.state(remainder)
            self.event(1024,remainder)
            previous_attempts+=remainder
        self.stats[lane+"_geometries_visited"]+=n
        self.stats[lane+"_ordinary_positive"]+=counts["POSITIVE"]
        if not ended:
            self.stats["L1_geometry_suffix_unvisited"]+=displayed[lane+"_unique_geometries"]-n
        return {"status":"COMPLETE" if ended else "POSITIVE_STOP","attempts":previous_attempts,
                "grammar_omitted":previous_attempts-n,"duplicates":0,"geometries":n,"positive":counts["POSITIVE"],
                "lineage_sha256":digest.hexdigest(),"dispositions":dict(counts)}

    def run(self,case,scope,outcome):
        assert self.tr.take("frozen_original")[1]=={"event":"frozen_original","case":case,"bindings":scope}
        assert self.tr.take("attempt_start")[1]=={"event":"attempt_start","lane":"C"}
        rec=self.rec
        assert self.tr.take("actual_start")[1]=={"event":"actual_start","source":rec["source_digest"],
                "gaps":rec["gaps"],"marks":rec["marks"],"attachment":rec["attachment"]}
        l0=self.lane("L0")
        release=l0["positive"]==0
        assert self.tr.take("L1_gate")[1]=={"event":"L1_gate","L0":l0,"released":release}
        if release:
            l1=self.lane("L1")
        else:
            l1={"status":"UNVISITED"}
            self.stats["L1_geometry_whole_unvisited"]+=rec["counts"]["L1_unique_geometries"]
        self.stats["L1_released"]+=release
        assert self.tr.take("lane_finish")[1]=={"event":"lane_finish","L1":l1}
        assert self.tr.take("attempt_finish")[1]=={"event":"attempt_finish","lane":"C",**outcome}
        assert self.tr.pos==len(self.tr.entries)
        assert outcome["status"]=="COMPLETE" and outcome["reason"] is None and outcome["tally"]=={"L0":l0,"L1":l1}
        measured=outcome["measurement"]
        assert measured["within_time"] is True and is_hash(measured["digest"])
        if measured["state_stack"]:
            finish_at=self.geometries[-1]["finish"]
            final=next(row for at,row in self.tr.entries if at==finish_at)
            assert measured["pending"]["phase"]=="target-allocation"
            assert measured["pending"]["allocation_phase"]=="reduce" and not final["ordinary_positive"]
            assert measured["state_stack"]==final["allocation"]["forced"]
            self.stats["terminal_retained_forcing_stack"]+=len(measured["state_stack"])
        assert self.charge["states"]==measured["states"],(case,self.charge,measured)
        e=measured["events"]-self.charge["events"]
        o=measured["ops"]-self.charge["ops"]
        assert o%96==0 and e>=0,(case,self.charge,measured)
        host_probes=o//96-e
        hall_probes=e-host_probes
        assert 0<=hall_probes<=self.phase_bound["max_hall_probes"],(case,hall_probes,self.phase_bound)
        assert self.phase_bound["min_host_path_probes"]<=host_probes<=self.phase_bound["max_host_path_probes"],(
            case,host_probes,self.phase_bound,self.charge,measured)
        self.stats.update(hall_probes_inferred=hall_probes,host_path_probes_inferred=host_probes)
        return {"attempts":1,**{k:measured[k] for k in ("states","events","ops")}}


def bounded(values,names):
    for k in names:
        assert type(values[k]) in (int,float) and 0<=values[k]<=CAPS[k],(k,values[k])


def audit_case(case,rec,bindings,journal,read,checker,compact,selected):
    book,close=journal
    assert book=={"event":"book","case":case,**bindings}
    assert close["case"]==case and close["event"]=="sealed"
    directory=GROUP/case
    seal_raw=read(directory/"SEAL.json")
    seal=json.loads(seal_raw)
    assert sha(seal_raw)==close["seal"] and seal["case"]==case and set(seal["files"])==FILES
    data={}
    for name,record in seal["files"].items():
        raw=read(directory/name,CAPS["raw"])
        assert record=={"bytes":len(raw),"sha256":sha(raw)}
        data[name]=raw
    total=sum(map(len,data.values()))
    assert total+len(seal_raw)<=CAPS["raw"]
    native,booked,controller=(seal["native"],seal["booked"],close["controller_io"])
    assert booked=={**native,"read":native["read"]+total+MIB,"write":native["write"]+MIB,
                    "cpu":native["cpu"]+1,"wall":native["wall"]+1}
    for values in (native,booked):
        bounded(values,("cpu","wall","read","write"))
        assert values["memory_limit"]==1<<30 and values["active_process_limit"]==1
        assert 0<values["peak_commit"]<=1<<30
    assert set(controller)=={"read","write"} and all(type(v) is int and 0<=v<=112*MIB for v in controller.values())
    bounded({k:booked[k]+controller[k] for k in controller},("read","write"))
    assert 0<=close["poll"]["booked_bytes"]<=40*MIB
    scope={"target":rec["digest"],"singles":identity(rec["singles"]),"independent_source":rec["source_digest"],
           "lineage":rec["lineage_sha256"],**bindings}
    out=json.loads(data["OUTCOME.json"])
    assert out["bindings"]==scope and out["case"]==case
    episode=out["lanes"]["C"]
    run=Audit(rec,data["EVENTS.jsonl"],checker)
    charged=run.run(case,scope,episode)
    bounded(charged,("states","attempts","ops","events"))
    assert out["counters"]==charged
    clocks={k:episode["measurement"][k] for k in ("cpu","wall")}
    assert out["lane_counters"]["C"]=={**charged,**clocks}
    assert all(0<=clocks[k]<=native[k] for k in clocks)
    pulse=json.loads(data["PULSE.json"])
    assert pulse["job"]==charged and pulse["prefix_stack"]==[]
    assert all(pulse[k] is None for k in ("mode","used","lane","pending","candidate_digest"))
    assert compact["outcome"]==out and compact["seal"]==seal and compact["controller"]==controller
    assert compact["retained_bytes"]==total+len(seal_raw) and compact["row_count"]==len(run.tr.entries)
    for a,b in zip(run.geometries,compact["geometries"],strict=True):
        assert a["offset"]==b["offset"] and a["lane"]==b["lane"] and a["descriptor"]==b["descriptor"]
        assert a["status"]==b["finish"]["status"]
    for a,b in zip(run.positives,compact["positive_certificates"],strict=True):
        assert a["ordinary"]==b["ordinary"] and a["offset"]==b["geometry"]["ordinary_offset"]
        assert a["geometry_offset"]==b["geometry"]["offset"] and a["guards"]==b["guards"]
    by_offset=dict(run.tr.entries)
    for item in selected.values():
        g=item["geometry"]
        assert by_offset[g["offset"]]["descriptor"]==g["descriptor"]
        if "ordinary" in item:
            assert item["ordinary"]==by_offset[g["ordinary_offset"]]
            assert all(row["receipt"]==by_offset[row["offset"]] for row in item["guards"])
        else:
            row=item["receipt"]
            if row["event"]=="partial":
                assert by_offset[g["partial_offset"]]==row
            else:
                at=next(x["finish"] for x in run.geometries if x["offset"]==g["offset"])
                assert by_offset[at]==row
    return {"seal":close["seal"],"charged":charged,"native":native,"booked":booked,"controller":controller,
            "raw_bytes":total+len(seal_raw),"row_count":len(run.tr.entries),"verified":run.stats,
            "ordinary_positives":run.positives,"gates":compact["gates"],
            "accounting_hidden_probe_bounds":run.phase_bound}


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    output=SCRATCH/"AUDIT.json"
    assert not output.exists()
    native=Native()
    before=native.sample()
    from lcl.verify import verify_certificate
    read=Read()
    checker=read(ROOT/"lcl/verify.py")
    assert sha1(f"blob {len(checker)}\0".encode()+checker).hexdigest()==CHECKER_BLOB
    f=read(DOC/"SOURCE_FREEZE.json"); r=read(DOC/"RELEASE.json")
    assert sha(f)==FREEZE and sha(r)==RELEASE
    fz,rz=json.loads(f),json.loads(r)
    assert fz["group"]==rz["group"]==GROUP.name and rz["cases"]==list(CASES)
    assert rz["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED" and rz["envelope"]=="I"
    assert len(rz["files"])==7
    for name,h in rz["files"].items():
        assert Path(name).name==name and sha(read(DOC/name))==h
    for name,h in fz["environment"]["sources"].items():
        p=(ROOT/name).resolve()
        assert p.is_relative_to(ROOT) and sha(read(p))==h
    roster=read(DOC/"FROZEN_ROSTER.json")
    assert sha(roster)==ROSTER
    frozen=json.loads(roster)
    assert list(frozen)==list(CASES)
    raw=read(GROUP/"JOURNAL.jsonl")
    journal=[json.loads(row) for row in raw.splitlines()]
    assert len(journal)==2*len(CASES)
    compact=json.loads(read(DOC/"RESULTS.json"))
    assert compact["journal"]==journal
    selected=json.loads(read(DOC/"SELECTED_RECEIPTS.json"))
    binding={"freeze":FREEZE,"release":RELEASE}
    reports={case:audit_case(case,frozen[case],binding,journal[2*i:2*i+2],read,verify_certificate,
                             compact["cases"][case],selected[case]) for i,case in enumerate(CASES)}
    verified,charged=Counter(),Counter()
    for rec in reports.values():
        charged.update(rec["charged"]); verified.update(rec["verified"])
        verified.update(sealed_raw_bytes=rec["raw_bytes"],row_count=rec["row_count"])
    assert charged["attempts"]==6 and all(charged[k]<=6*CAPS[k] for k in ("states","events","ops"))
    assert verified["bound_source_checks"]==12 and verified["L0_geometries_visited"]==47
    assert verified["L0_ordinary_positive"]==6 and verified["L1_ordinary_positive"]==verified["L1_released"]==2
    assert verified["guarded_POSITIVE"]==16
    scope=compact["manifest_science"]
    actual={"initial_sealed_jobs":6,"L0_completed_jobs":6,"L1_releases":verified["L1_released"],
            "L0_ordinary_positive":6,"L1_ordinary_positive":2,"verified_guarded_positive_cells_retained":16,
            "ordinary_with_guarded_positive":verified["ordinary_with_guard_POSITIVE"],
            "ordinary_with_guarded_complete_nonfinding":verified["ordinary_with_guard_COMPLETE_NONFINDING"],
            "invalidations":0,"reruns":0,"numerical_promotions":0,"reserves_closed_unused":3}
    assert all(scope[k]==v for k,v in actual.items())
    assert (actual["ordinary_with_guarded_positive"],actual["ordinary_with_guarded_complete_nonfinding"])==(5,3)
    sid=sha(read(Path(__file__)))
    audit={"status":"PASS_RETAINED_SCOPE","binding":binding,"checker_git_blob":CHECKER_BLOB,"roster_sha256":ROSTER,
           "source_sha256":sid,"journal_sha256":sha(raw),"verified":verified,"charged":charged,"cases":reports,
           "scope":"Independently verifies named certificates and retained exact receipts, geometry prefix, literal guards, "
                   "screen proofs, forced debits and accounts. Hall and path probe subtotals reconciled algebraically inside "
                   "proved bounds. No augmenting visitation, allocation DP, candidate traversal or independent exhaustion.",
           "logical_input_bytes":read.total,"native_before":before,"native_before_receipt":native.sample()}
    data=pack(audit)
    assert len(data)<=MIB
    with output.open("xb") as fp:
        assert fp.write(data)==len(data)
    brief={case:{"verified":r["verified"],"positives":[
        {"offset":p["offset"],"lineage":p["descriptor"]["lineage"],"deficit":p["literal_deficit"],
         "paths":p["path_count"],"cycles":p["cycle_count"],"guards":[
             [x["offset"],x["receipt"]["j"],x["receipt"]["hole"],x["receipt"]["removed"],x["receipt"]["restored_weight"]]
              for x in p["guards"]]} for p in r["ordinary_positives"]]} for case,r in reports.items()}
    print(json.dumps({"receipt_bytes":len(data),"receipt_sha256":sha(data),"source_sha256":sid,
                      "verified":verified,"charged":charged,"logical":read.total,
                      "native_before":before,"native_after":native.sample(),"cases":brief},sort_keys=True))


if __name__=="__main__":
    main()
