"""Guarded D354 source traversal with persistent per-H first/adaptive cursors."""
from itertools import permutations

from shell353 import shells, quotient, circular_cuts, check_labels
from pair354 import safe_ports, solve


class SearchLimit(RuntimeError):
    def __init__(self, scope, reason):
        super().__init__(reason)
        self.scope=scope


def assignment_menu(group,m,meter=None):
    """Every normalized A/B role assignment on the supplied physical shell."""
    adj={}
    for u,v in group:
        adj.setdefault(u,set()).add(v)
        adj.setdefault(v,set()).add(u)
    middle=[v for v in adj if len(adj[v])==3]
    if middle:
        center=middle[0]
        for a,b,c in permutations(sorted(adj[center])):
            if meter: meter("events",28)
            yield "A",{center:0,a:m,b:m-1,c:m-2}
        return
    for start in sorted(v for v in adj if len(adj[v])==1):
        path=[start]
        while len(path)<4:
            nxt=adj[path[-1]]-set(path)
            if len(nxt)!=1:
                raise ValueError("invalid actual H path")
            path.append(next(iter(nxt)))
        if meter: meter("events",52)
        yield "B",dict(zip(path,(m,0,m-1,1),strict=True))


def run_search(graph,context,meter,emit):
    """No candidate loop is reachable before the actual receipt and operand guard."""
    from guard354 import admit_search, registry
    mode=admit_search(graph,context)

    def bfs(vertices,edges,root):
        nd={v:set() for v in vertices}
        for u,v in edges:
            meter("events",12)
            nd[u].add(v)
            nd[v].add(u)
        path=[root]
        parent={root:None}
        for u in path:
            meter("events",10+len(nd[u])**2)
            for v in sorted(nd[u]):
                meter("events",6)
                if v not in parent:
                    path.append(v)
                    parent[v]=u
        if len(path)!=len(vertices):
            raise ValueError("unreachable declared tree vertex")
        return path,parent

    def sources(q,state):
        order,parents=bfs(q["vertices"],q["edges"],q["root"])
        n=len(order)
        ranks={q["root"]:0}
        load=[0]*(n//2+1)
        def dfs(i,unused):
            if i==n:
                state["balanced"]+=1
                cuts=circular_cuts(order,q["edges"],ranks,meter)
                if cuts:
                    t=cuts[0]
                    h={v:(x-t)%n for v,x in ranks.items()}
                    meter("events",40*n)
                    if not check_labels(q,h,meter):
                        raise ValueError("cut consumer did not supply ordinary source")
                    state["sources"]+=1
                    state["cursor"]=dict(ranks)
                    yield dict(ranks),list(cuts)
                return
            v=order[i]
            choices=unused
            while choices:
                b=choices&-choices
                choices^=b
                x=b.bit_length()-1
                state["cursor"]={**ranks,v:x}
                meter("attempts",1)
                state["attempts"]+=1
                meter("events",38+3*len(ranks))
                d=abs(ranks[parents[v]]-x)
                k=min(d,n-d)
                if load[k]>=(1 if 2*k==n else 2):
                    continue
                ranks[v]=x
                load[k]+=1
                yield from dfs(i+1,unused^b)
                load[k]-=1
                del ranks[v]
        return dfs(1,((1<<n)-1)^1)

    def fresh():
        return dict(attempts=0,balanced=0,sources=0,cursor=None)

    def ordinary():
        emit({"kind":"stage_begin","stage":"U"})
        try:
            verts=graph["vertices"]
            edges=graph["edges"]
            degree={v:0 for v in verts}
            for a,b in edges:
                degree[a]+=1
                degree[b]+=1
                meter("events",6)
            root=min(verts,key=lambda v:(-degree[v],v))
            order,par=bfs(verts,edges,root)
            used={}
            def dfs(i,unused,weights):
                if i==len(order):
                    return dict(used)
                v=order[i]
                unused_candidates=unused
                while unused_candidates:
                    meter("attempts",1)
                    meter("events",28)
                    bit=unused_candidates&-unused_candidates
                    unused_candidates^=bit
                    x=bit.bit_length()-1
                    d=1<<abs(x-used[par[v]]) if i else 0
                    if weights&d:
                        continue
                    used[v]=x
                    ans=dfs(i+1,unused^bit,weights|d)
                    if ans is not None:
                        return ans
                    del used[v]
                return None
            ans=dfs(0,(1<<len(verts))-1,0)
            if ans is None:
                result={"status":"NO_POSITIVE_RETAINED","evidence_level":"PROVISIONAL"}
            else:
                if not check_labels(graph,ans,meter):
                    raise ValueError("literal ordinary witness rejected")
                witness={"labels":ans}
                emit({"kind":"positive","level":"U","witness":witness})
                result={"status":"POSITIVE","evidence_level":"PROVISIONAL","witness":witness}
        except SearchLimit as e:
            result={"status":"INCOMPLETE","evidence_level":"PROVISIONAL","reason":str(e)}
        emit({"kind":"stage_end","stage":"U",**result})
        return result["status"]

    if mode=="fixture":
        stats=fresh()
        for _ in sources(graph|{"root":graph["vertices"][0]},stats):
            pass
        count=2 if len(graph["vertices"])==3 else 1
        if stats["sources"]!=count or stats["balanced"]!=count:
            raise ValueError("tiny expected quotient-source count")
        emit({"kind":"tiny_quotient","balanced_ranks":count,"circular_sources":count,"cut_free_ranks":0})
        return {"U":ordinary()}

    result={"first_source":"COMPLETE","first_R_s":"NONFINDING","first_C":"NONFINDING",
            "first_P":"NONFINDING","adaptive":"UNVISITED","P":"NONFINDING"}
    case=next(x for x in registry() if x["id"]==context["configuration"]["operand"])
    hmenu=[]
    first_positive=set()
    emit({"kind":"stage_begin","stage":"R"})
    try:
        groups=shells(graph,meter)
        frozen=case["shells"]
        if groups!=tuple(tuple(map(tuple,x["edges"])) for x in frozen) or len(groups)>32:
            raise ValueError("omitted or altered physical shell")
        for h,group in zip(frozen,groups,strict=True):
            q=quotient(graph,group,meter)
            expected={(x["host"],next(v for v in x["original"] if v!=x["host"]))
                      for x in h["inverse"] if x["host"] is not None}
            if (q["root"]!=h["root"] or q["vertices"]!=h["quotient"]["vertices"] or
                set(q["edges"])!=set(map(tuple,h["quotient"]["edges"])) or
                set(q["attachments"])!=expected or list(q["shell"])!=h["names"]):
                raise ValueError("quotient physical inverse not frozen")
            menu=[x for x in assignment_menu(group,len(graph["edges"]),meter)
                  if safe_ports(graph,q,x,meter) is not None]
            if menu:
                state=fresh()
                hmenu.append({"id":h["id"],"shell":group,"quotient":q,"assignments":menu,
                              "state":state,"iterator":sources(q,state)})
        if not hmenu:
            raise ValueError("universal safe-shell structural control did not hold")
        emit({"kind":"shell_inventory","shell_count":len(groups),
              "eligible_shell_ids":[x["id"] for x in hmenu]})
        live=[]

        def start(row,phase):
            emit({"kind":"quotient_begin","phase":phase,"shell_id":row["id"],
                  "shell":row["shell"],"quotient":row["quotient"],"assignments":row["assignments"],
                  "at_source_ordinal":row["state"]["sources"],
                  "at_attempt_ordinal":row["state"]["attempts"],"cursor":row["state"]["cursor"]})
        def end(row,phase,status,reason=None):
            emit({"kind":"quotient_end","phase":phase,"shell_id":row["id"],"status":status,
                  "cursor":row["state"].copy(),"limit":reason})

        def check(row,source,entry,phase):
            g,cuts=source
            outcomes=solve(graph,row["quotient"],entry,g,meter,pair_only=phase=="adaptive")
            if phase=="first" or outcomes["P"]["labels"] is not None:
                emit({"kind":"log_result","phase":phase,"shell_id":row["id"],"pattern":entry[0],
                      "shell_labels":entry[1],"ranks":g,"valid_cuts":cuts,"outcomes":outcomes})
            return {k for k,v in outcomes.items() if v["labels"] is not None}

        for row in hmenu:
            start(row,"first")
            reason=None
            try:
                a=next(row["iterator"],None)
                if a is None:
                    status="NO_SOURCE"
                else:
                    live.append(row)
                    for entry in row["assignments"]:
                        first_positive.update(check(row,a,entry,"first"))
                    status="FIRST_SOURCE"
            except SearchLimit as e:
                result["first_source"]="INCOMPLETE"
                status="INCOMPLETE"
                reason=e
            end(row,"first",status,str(reason) if reason else None)
            if reason is not None and reason.scope!="Q":
                raise reason

        if result["first_source"]=="COMPLETE" and "P" not in first_positive:
            result["adaptive"]="NONFINDING"
            for row in live:
                start(row,"adaptive")
                reason=None
                status="EXHAUSTED"
                try:
                    for a in row["iterator"]:
                        for entry in row["assignments"]:
                            if "P" in check(row,a,entry,"adaptive"):
                                status="POSITIVE"
                                break
                        if status=="POSITIVE":
                            break
                except SearchLimit as e:
                    status="INCOMPLETE"
                    reason=e
                if status=="INCOMPLETE":
                    result["adaptive"]="INCOMPLETE"
                if status=="POSITIVE":
                    result["adaptive"]="POSITIVE"
                end(row,"adaptive",status,str(reason) if reason else None)
                if reason is not None and reason.scope!="Q":
                    raise reason
                if status=="POSITIVE":
                    break
    except SearchLimit:
        if result["adaptive"]=="UNVISITED":
            result["first_source"]="INCOMPLETE"
        elif result["adaptive"]!="POSITIVE":
            result["adaptive"]="INCOMPLETE"

    for level in ("R_s","C","P"):
        result["first_"+level]=("POSITIVE" if level in first_positive else
                                 "INCOMPLETE" if result["first_source"]=="INCOMPLETE" else "NONFINDING")
    if result["first_P"]=="POSITIVE" or result["adaptive"]=="POSITIVE":
        result["P"]="POSITIVE"
    elif result["first_source"]=="INCOMPLETE" or result["adaptive"]=="INCOMPLETE":
        result["P"]="INCOMPLETE"
    emit({"kind":"stage_end","stage":"R","outcomes":result.copy()})
    result["U"]=ordinary() if result["P"]=="NONFINDING" else "UNVISITED"
    return result
