"""D423 exact binary palettes and scoped cut comparison."""
from collections import Counter
from hashlib import sha256
from itertools import combinations_with_replacement,permutations
import base64
import struct

from d423_inputs import RHO,FRAME_OPS,base_graph,encode,require
from d420_row_verifier import classify
from lcl.verify import verify_certificate

class Cap(Exception):
    pass

class Meter:
    def __init__(self,limit,pause=None):
        self.limit=limit
        self.count=0
        self.next_poll=0
        self.pause=pause

    def tick(self,units=1):
        if self.count+units>self.limit:
            raise Cap("primitive cap")
        if self.count>=self.next_poll:
            self.next_poll=self.count+2048
            if self.pause is not None and self.pause.exists():
                raise Cap("native drain")
        self.count+=units

def literal(mask):
    while mask:
        low=mask&-mask
        yield low.bit_length()-1
        mask-=low

def asymmetric_counter(counters,key):
    counters[key]+=1
    require(counters["source_sat"]<=45 and counters["J_formulas"]<=420 and counters["I_checks"]<=1260,
            "Frame formula or cut allowance")

def solve(num,forbids,pins,meter):
    """2-SAT on forbidden simultaneous truth of one/two assignment literals."""
    n=2*num
    meter.tick(8+6*n+4*(len(forbids)+len(pins)))
    edges=[0]*n
    reverse=[0]*n

    def edge(u,v):
        edges[u]|=1<<v
        reverse[v]|=1<<u

    for u,v in forbids:
        edge(u,v^1)
        edge(v,u^1)
    for i,value in enumerate(pins):
        opposite=2*i+(1-value)
        edge(opposite,opposite^1)
    visited=set()
    finished=[]

    def forward(u):
        visited.add(u)
        meter.tick(1+edges[u].bit_count())
        for v in literal(edges[u]):
            if v not in visited:
                forward(v)
        finished.append(u)

    comp=[-1]*n

    def backward(u,k):
        comp[u]=k
        meter.tick(1+reverse[u].bit_count())
        for v in literal(reverse[u]):
            if comp[v]==-1:
                backward(v,k)

    for u in range(n):
        if u not in visited:
            forward(u)
    k=0
    for u in reversed(finished):
        if comp[u]==-1:
            backward(u,k)
            k+=1
    answer=[]
    for i in range(num):
        meter.tick()
        if comp[2*i]==comp[2*i+1]:
            return None
        answer.append(int(comp[2*i+1]>comp[2*i]))
    return tuple(answer)

def masks_for_options(options,min_rank,max_rank,meter):
    masks=[]
    for values in options:
        meter.tick(1+len(values))
        if any(v<min_rank or v>max_rank for v in values):
            masks.append(None)
        else:
            bits=0
            for v in values:
                bits|=1<<v
            masks.append(bits if bits.bit_count()==len(values) else None)
    return masks

def conflicts(pairs,meter):
    """Forbidden bit assignments, using two ordered masks per physical group."""
    clauses=[]
    for i,pair in enumerate(pairs):
        meter.tick(2)
        if pair[0] is None and pair[1] is None:
            return None
        for bit,mask in enumerate(pair):
            u=2*i+bit
            if mask is None:
                clauses.append((u,u))
                continue
            for j in range(i):
                meter.tick(2)
                for opt,other in enumerate(pairs[j]):
                    if other is not None and mask&other:
                        clauses.append((2*j+opt,u))
    return clauses

def compile_frame(q,shell,hmap,gmap,meter):
    b=len(q["vertices"])-1
    a=hmap["cut"]
    g=gmap["labels"]
    s=len(g)-1
    raw=hmap["labels"]
    h={v:t+(s if t>=a else 0) for v,t in raw.items()}
    owner={v:i for i,part in enumerate(shell["parts"]) for v in part["names"]}
    require(set(owner)|set(h)==set(q["vertices"]) and set(owner).isdisjoint(h),"Source shell/quotient ownership differs")
    if g[RHO] not in (0,s):
        meter.tick(8+2*b)
        return dict(reason="NONEXTREME_QUOTIENT_ROOT")
    pairs=[]
    options=[]
    offsets=[]
    natural=[]
    for part in shell["parts"]:
        names=part["names"]
        host,v=part["host"],part["attachment"]
        meter.tick(6+4*len(names))
        low=raw[host]<a
        w=abs(g[v]-g[RHO])
        y=h[host]+w if low else h[host]-w
        offset=a-1-h[host] if low else h[host]-(a+s)
        offsets.append(offset)
        natural.append(0 if low else 1)
        signs=[{u:y+sign*(g[u]-g[v]) for u in names} for sign in (1,-1)]
        masks=masks_for_options([list(x.values()) for x in signs],a,a+s-1,meter)
        pairs.append(masks)
        options.append(signs)
    bad=conflicts(pairs,meter)
    if bad is None:
        return dict(reason="COMPONENT_HAS_NO_SOURCE_OPTION",displacements=offsets)
    return dict(reason=None,h=h,options=options,owner=owner,source_masks=pairs,clauses=bad,
                natural=tuple(natural),displacements=offsets,a=a,b=b)

def source_selection(frame,meter,c):
    bad=frame["clauses"]
    n=len(frame["options"])
    asymmetric_counter(c,"source_sat")
    base=solve(n,bad,(),meter)
    if base is None:
        return []
    selected=[]
    for preferred in (0,1):
        prefix=[]
        for i in range(n):
            asymmetric_counter(c,"source_sat")
            if solve(n,bad,(*prefix,preferred),meter) is None:
                prefix.append(1-preferred)
            else:
                prefix.append(preferred)
        selected.append(("min" if preferred==0 else "max",tuple(prefix)))
    natural=frame["natural"]
    meter.tick(1+len(bad))
    if all(not (natural[u//2]==u%2 and natural[v//2]==v%2) for u,v in bad):
        selected.append(("natural",natural))
    return selected

def source_map(frame,bits):
    labels=dict(frame["h"])
    for i,b in enumerate(bits):
        labels.update(frame["options"][i][b])
    return labels

def pay_groups(original,frame,meter):
    fixed=[]
    groups=[[] for _ in frame["options"]]
    for u,v in original["edges"]:
        a,b=frame["owner"].get(u),frame["owner"].get(v)
        require(a is None or b is None or a==b,"Cross-component actual target owner")
        g=a if a is not None else b
        meter.tick()
        if g is None:
            fixed.append((u,v))
        else:
            groups[g].append((u,v))
    return fixed,groups

def holes(cuts,order):
    return {v:c+i for i,(c,v) in enumerate(zip(cuts,order))}

def stretched(q,cuts,order):
    p,z=cuts
    f={v:h+(h>=p)+(h>=z) for v,h in q.items()}
    f.update(holes(cuts,order))
    return f

def joint_formula(frame,groups,cuts,order,meter):
    b=frame["b"]
    fixed,variable=groups
    p,q=cuts
    F=[i+(i>=p)+(i>=q) for i in range(b+1)]
    static={v:F[r] for v,r in frame["h"].items()}|holes(cuts,order)
    weights=[abs(static[u]-static[v]) for u,v in fixed]
    fixed_mask=masks_for_options([weights],1,b+2,meter)[0]
    meter.tick(2*b+8)
    if fixed_mask is None:
        return "C",None
    masks=[]
    for i,edges in enumerate(variable):
        opts=[]
        for bit,part in enumerate(frame["options"][i]):
            meter.tick(3+len(part)+len(edges))
            if frame["source_masks"][i][bit] is None:
                opts.append(None)
                continue
            local={v:F[r] for v,r in part.items()}|static
            pays=[abs(local[u]-local[v]) for u,v in edges]
            value=masks_for_options([pays],1,b+2,meter)[0]
            opts.append(value if value is not None and not value&fixed_mask else None)
        masks.append(opts)
    extra=conflicts(masks,meter)
    if extra is None:
        return "O",None
    return "G",frame["clauses"]+extra

def charged_verify(graph,labels,meter):
    meter.tick(12*len(labels)**2)
    require(verify_certificate(graph,labels)["valid"],"Unchanged original checker rejected a candidate positive")

def difference_rows(graph,labels):
    return [(u,v,abs(labels[u]-labels[v])) for u,v in graph["edges"]]

def materialize(row,frame,source,bits,cuts,order,meter,formula_sha=None):
    q=row["Q"]
    original=row["original"]
    labels=stretched(source,cuts,order)
    charged_verify(original,labels,meter)
    meter.tick(20*len(labels))
    prior=sorted((abs(source[u]-source[v]),abs(labels[u]-labels[v]),u,v) for u,v in q["edges"])
    inversions=[x[0] for x,y in zip(prior,prior[1:]) if x[1]>y[1]]
    proper=[]
    for gone in row["deleted"]:
        keep=set(labels)-{gone}
        small=base_graph(keep,[e for e in original["edges"] if gone not in e])
        compressed={v:labels[v]-(labels[v]>labels[gone]) for v in keep}
        meter.tick(12*len(keep)**2)
        checked=verify_certificate(small,compressed)
        proper.append(dict(deleted=gone,valid=checked["valid"],errors=checked["errors"]))
    category="ARM_NO_PENDANT_RAY"
    if row["kind"]!="arm":
        parent={u:v for a in row["restored"] for u,v in (a,a[::-1]) if u in row["deleted"]}
        meter.tick(16*len(labels)**2)
        cert=classify(q,source,cuts,[parent[v] for v in order],target_graph=original,added_names=order)
        category=cert["category"]
        require(category!="NONE","Independent ray checker returned ordinary failure")
    record=dict(source=source,target=labels,bits=bits,cuts=cuts,hole_names=order,
                old_owners=prior,actual_differences=difference_rows(original,labels),
                restored_weights=sorted(abs(labels[u]-labels[v]) for u,v in row["restored"]),
                inversions=inversions,proper=proper,category=category,
                checker="PASS",source_formula_sha=sha256(encode(frame["clauses"])).hexdigest())
    if formula_sha is not None:
        record["joint_formula_sha"]=formula_sha
    return record

def make_test_tape(sequence,deltas):
    import zlib
    require(len(sequence)==len(deltas),"Unequal deterministic tape lengths")
    data=struct.pack("<"+"I"*len(deltas),*deltas)
    return dict(status="".join(sequence),charge_u32le_zlib=base64.b64encode(zlib.compress(data)).decode())

def tests(n,removed):
    yield from ((cuts,order) for cuts in combinations_with_replacement(range(n+1),2)
                for order in permutations(removed))

def frame_run(row,shell,hmap,gmap,frame_id,meter,freeze_bank):
    c=Counter()
    i_codes,i_deltas,j_codes,j_deltas=[],[],[],[]
    base=dict(frame_id=frame_id,source="UNENTERED",I_scope="UNENTERED",J_scope="UNENTERED")
    i_pos=j_pos=d_pos=None
    bank=[]
    frame=None
    stage="SOURCE"
    try:
        frame=compile_frame(row["Q"],shell,hmap,gmap,meter)
        base["source"]=frame["reason"] or "SOURCE_FORMULA"
        base["displacements"]=frame.get("displacements",[])
        if frame["reason"] is None:
            selected=source_selection(frame,meter,c)
            signature={}
            for name,bits in selected:
                named=source_map(frame,bits)
                key=tuple(named[v] for v in row["Q"]["vertices"])
                if key in signature:
                    bank[signature[key]]["aliases"].append(dict(kind=name,bits=bits))
                    continue
                charged_verify(row["Q"],named,meter)
                signature[key]=len(bank)
                bank.append(dict(labels=named,bits=bits,aliases=[dict(kind=name,bits=bits)]))
            base["source"]="SAT" if bank else "SOURCE_UNSAT"
        bank_sha=freeze_bank(bank)
        base["bank_sha"]=bank_sha
        base["bank_size"]=len(bank)
        if row["route"]=="D":
            stage="DIRECT"
            base["I_scope"]=base["J_scope"]="NA_DIRECT"
            if bank:
                chosen=bank[0]
                charged_verify(row["Q"],chosen["labels"],meter)
                meter.tick(3*len(chosen["labels"]))
                d_pos=dict(labels=chosen["labels"],bits=chosen["bits"],checker="PASS",
                           actual_differences=difference_rows(row["Q"],chosen["labels"]),
                           source_formula_sha=sha256(encode(frame["clauses"])).hexdigest())
        elif not bank:
            base["I_scope"]=base["J_scope"]="IMPLIED_UNSAT_SOURCE"
        else:
            stage="I"
            base["I_scope"]="COMPLETE"
            n=len(row["Q"]["vertices"])
            for k,member in enumerate(bank):
                for cuts,order in tests(n,row["deleted"]):
                    begin=meter.count
                    entered=False
                    try:
                        meter.tick(8+4*n)
                        asymmetric_counter(c,"I_checks")
                        entered=True
                        f=stretched(member["labels"],cuts,order)
                        pays=[abs(f[u]-f[v]) for u,v in row["original"]["edges"]]
                        if sorted(pays)==list(range(1,n+2)):
                            i_pos=materialize(row,frame,member["labels"],member["bits"],cuts,order,meter)
                            i_pos["bank_index"]=k
                            i_codes.append("+")
                        else:
                            i_codes.append("-")
                    except Cap:
                        i_codes.append("!" if entered else "?")
                        raise
                    finally:
                        i_deltas.append(meter.count-begin)
                    if i_pos:
                        break
                if i_pos:
                    base["I_scope"]="POSITIVE_PREFIX"
                    break
            stage="J"
            grouped=pay_groups(row["original"],frame,meter)
            base["J_scope"]="COMPLETE"
            for cuts,order in tests(n,row["deleted"]):
                begin=meter.count
                entered=False
                try:
                    meter.tick()
                    asymmetric_counter(c,"J_formulas")
                    entered=True
                    code,formula=joint_formula(frame,grouped,cuts,order,meter)
                    if formula is None:
                        j_codes.append(code)
                    else:
                        c["J_sat"]+=1
                        bits=solve(len(frame["options"]),formula,(),meter)
                        if bits is None:
                            j_codes.append("U")
                        else:
                            named=source_map(frame,bits)
                            charged_verify(row["Q"],named,meter)
                            j_pos=materialize(row,frame,named,bits,cuts,order,meter,
                                              formula_sha=sha256(encode(formula)).hexdigest())
                            j_pos["in_exact_I_bank"]=any(a["labels"]==named for a in bank)
                            j_codes.append("+")
                except Cap:
                    j_codes.append("!" if entered else "?")
                    raise
                finally:
                    j_deltas.append(meter.count-begin)
                if j_pos:
                    base["J_scope"]="POSITIVE_PREFIX"
                    break
    except Cap as err:
        base["incomplete_phase"]=stage
        base["cap"]=str(err)
        if stage=="SOURCE" and bank and "bank_sha" not in base:
            base["bank_sha"]=freeze_bank(bank)
            base["bank_size"]=len(bank)
            base["source"]="SOURCE_BANK_PREFIX"
        if stage=="I":
            base["I_scope"]="INCOMPLETE"
        if stage=="J":
            base["J_scope"]="INCOMPLETE"
    base.update(counts=dict(c),ops=meter.count,I=make_test_tape(i_codes,i_deltas),
                J=make_test_tape(j_codes,j_deltas),I_positive=i_pos,J_positive=j_pos,D_positive=d_pos)
    if frame is not None and "clauses" in frame:
        base["source_formula_sha"]=sha256(encode(frame["clauses"])).hexdigest()
        base["source_forbidden_count"]=len(frame["clauses"])
    return base
