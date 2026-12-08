"""Exact D422 typed bands, source-only ranking, and post-freeze reconstruction."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations
import json

from d422_inputs import base_graph, encode, require
from d420_row_verifier import classify
from lcl.verify import verify_certificate

U_RANK, B_RANK = 500_000, 2_000_000
U_OPS, B_OPS = 1_020_000, 9_000_000
ORIENTATION_LIMIT = 32
TOP_OPS = 8_000_000
PROVENANCE = "target-informed source-side finite search"
BASE_PROVENANCE = "topology-only source-side finite search"

class Stop(Exception):
    pass

class Meter:
    def __init__(self, ranks, ops, pause=None):
        self.ranks = ranks
        self.ops = ops
        self.limits = ops
        self.pause = pause
        self.rank_count = self.op_count = 0
        self.next_poll = 0

    def tick(self, count=1):
        if self.op_count + count > self.limits:
            raise Stop("primitive transition cap")
        if self.op_count >= self.next_poll:
            self.next_poll = self.op_count + 1024
            if self.pause is not None and self.pause.exists():
                raise Stop("native drain request")
        self.op_count += count

    def assignment(self):
        if self.rank_count >= self.ranks:
            raise Stop("attempted rank assignment cap")
        self.tick()
        self.rank_count += 1

    def counts(self):
        return dict(ranks=self.rank_count, ops=self.op_count)

def adjacency(q):
    graph = {v: [] for v in q["vertices"]}
    for u,v in q["edges"]:
        graph[u].append(v)
        graph[v].append(u)
    return {v: sorted(neighbours) for v,neighbours in graph.items()}

def topology(log, meter):
    q = log["Q"]
    adj = adjacency(q)
    paths = sorted((u,v,w) for v in adj for u,w in combinations(adj[v],2))
    counts = Counter()
    seen = set()
    kept = []
    if not paths:
        return dict(attempts=0, kept=[], scope="no actual length-two path")
    deleted = json.dumps(log["deleted"], ensure_ascii=False, separators=(",", ":"))
    limit = 64
    for attempt in range(limit):
        meter.tick(25 + 10 * len(adj) + len(q["edges"]))
        path = paths[attempt % len(paths)]
        pinned = dict(zip(path,(0,2,0)))
        heights = {v: pinned[v] if v in pinned else
                   sha256(f"D422|{log['case']}|{deleted}|{attempt}|{v}".encode()).digest()[0] % 3
                   for v in adj}
        types = tuple(abs(heights[u]-heights[v]) for u,v in q["edges"])
        if types in seen:
            continue
        seen.add(types)
        layout = typed_layout(q,types,meter)
        family = "one" if len(layout["V"]) == 1 else "multiple"
        if counts[family] < 8:
            counts[family] += 1
            n0,n1,n2 = [types.count(i) for i in range(3)]
            ceiling = min(n0,n2-1)
            s1 = len(layout["middle"])
            if log["kind"] == "distinct":
                choices = sorted({0,ceiling})
            elif log["kind"] == "sibling":
                choices = [(s1-n1)//2] if (s1-n1)%2 == 0 else []
            else:
                choices = [n0-s1]
            cells = []
            for j in choices:
                if 0 <= j <= ceiling:
                    a, mid, c = n0-j,n1+2*j,n2-j
                    cells.append(dict(j=j,A=a,B=mid,C=c,W=[a+1,a+mid+2]))
            kept.append(dict(attempt=attempt, path=list(path), types=types, family=family, cells=cells))
    return dict(attempts=limit, distinct=len(seen), kept=kept, scope="all issued attempts")

def signed_parts(relations, meter):
    values, pieces = {}, []
    for start in sorted(relations):
        if start in values:
            continue
        stack = [start]
        values[start] = 0
        sides = [[],[]]
        while stack:
            v = stack.pop()
            sides[values[v]].append(v)
            meter.tick(1+len(relations[v]))
            for u,bit in relations[v]:
                color = values[v]^bit
                if u not in values:
                    values[u] = color
                    stack.append(u)
                else:
                    require(values[u] == color, "Contradictory typed relation")
        pieces.append(tuple(tuple(sorted(side)) for side in sides))
    return pieces

def typed_layout(q, types, meter):
    vertices, edges = q["vertices"],q["edges"]
    require(len(types)==len(edges) and all(type(x) is int and x in (0,1,2) for x in types),
            "Invalid typed row")
    require(2 in types, "Production typed layout needs an actual type-2 edge")
    zero = {v:[] for v in vertices}
    for (u,v),t in zip(edges,types):
        if t==0:
            zero[u].append((v,0))
            zero[v].append((u,0))
    fibers = {s[0]:s for s,_ in signed_parts(zero,meter)}
    fiber = {v:key for key,vs in fibers.items() for v in vs}
    one = {key:[] for key in fibers}
    two = []
    for (u,v),t in zip(edges,types):
        a,b = fiber[u],fiber[v]
        if t==1:
            one[a].append((b,1))
            one[b].append((a,1))
        if t==2:
            two.append((a,b))
    incident = set(x for edge in two for x in edge)
    middle, classes = [], []
    for a,b in signed_parts(one,meter):
        ea,eb = bool(incident.intersection(a)),bool(incident.intersection(b))
        require(ea != eb,"Invalid extreme side of a type-1 component")
        classes.append(a if ea else b)
        middle.extend(b if ea else a)
    vrel={v:[] for side in classes for v in side}
    for a,b in two:
        vrel[a].append((b,1))
        vrel[b].append((a,1))
    urel={v:list(r) for v,r in vrel.items()}
    for side in classes:
        for v in side[1:]:
            urel[side[0]].append((v,0))
            urel[v].append((side[0],0))

    def expand(side):
        return tuple(sorted(v for key in side for v in fibers[key]))
    return dict(middle=expand(middle), classes=[expand(side) for side in classes],
                V=[tuple(expand(side) for side in part) for part in signed_parts(vrel,meter)],
                U=[tuple(expand(side) for side in part) for part in signed_parts(urel,meter)])

def population_counts(parts, meter, pins=None, middle=()):
    if pins is not None:
        extremes={v for part in parts for side in part for v in side}
        require(all(v in extremes or v in middle for v in pins), "Unknown population pin")
        if any(type(h) is not int or h not in (0,1,2) or (v in middle)!=(h==1)
               for v,h in pins.items()):
            return {}
    layer={0:1}
    for left,right in parts:
        nxt=Counter()
        for i,low in enumerate((left,right)):
            meter.tick(1+len(left)+len(right))
            high=(right,left)[i]
            if pins is not None and (any(pins.get(v,0)!=0 for v in low)
                                     or any(pins.get(v,2)!=2 for v in high)):
                continue
            for count,n in layer.items():
                meter.tick()
                nxt[count+len(low)]+=n
        layer=nxt
    return dict(layer)

def suffix_masks(parts, meter):
    reachable=[0]*(len(parts)+1)
    reachable[-1]=1
    for i in range(len(parts)-1,-1,-1):
        meter.tick()
        reachable[i]=(reachable[i+1]<<len(parts[i][0])) | (reachable[i+1]<<len(parts[i][1]))
    return reachable

def orientations(parts, middle, permitted, meter):
    suffix=suffix_masks(parts,meter)
    membership={v:1 for v in middle}

    def visit(i,zero,bits):
        meter.tick()
        if not (suffix[i]<<zero)&permitted:
            return
        if i==len(parts):
            yield bits,dict(membership)
            return
        for bit in (0,1):
            low,high=parts[i][bit],parts[i][1-bit]
            meter.tick(len(low)+len(high)+1)
            membership.update((v,0) for v in low)
            membership.update((v,2) for v in high)
            yield from visit(i+1,zero+len(low),bits+str(bit))
    yield from visit(0,0,"")

def eligible_weights(cell,b):
    a,mid,j=cell["A"],cell["B"],cell["j"]
    result={t:set() for t in (0,1,2)}
    result[0].update(range(1,a+1))
    result[2].update(range(a+mid+1,b+1))
    for i in range(mid):
        d=a+i+1
        if j <= i//2+(mid-i-1)//2:
            result[1].add(d)
        if i+1 < mid and 1<=j<=1+i//2+(mid-i-2)//2:
            result[2].add(d)
        if i>0 and 1<=j<=1+(i-1)//2+(mid-i-1)//2:
            result[0].add(d)
    return result

def mask(values):
    return sum(1<<v for v in values)

def bit_values(bits):
    while bits:
        bit=bits & -bits
        yield bit.bit_length()-1
        bits-=bit

def band_ranges(heights,n):
    sizes=[sum(h==i for h in heights.values()) for i in range(3)]
    starts=(0,sizes[0],sizes[0]+sizes[1])
    return {v: range(starts[h],starts[h]+sizes[h]) for v,h in heights.items()},sizes

def matching_exists(supports,meter):
    owner={}
    def augment(edge,seen):
        for d in bit_values(supports[edge]&~seen[0]):
            meter.tick()
            if seen[0] & (1<<d):
                continue
            seen[0]|=1<<d
            if d not in owner or augment(owner[d],seen):
                owner[d]=edge
                return True
        return False
    return all(augment(e,[0]) for e in sorted(range(len(supports)),
                                               key=lambda e:(supports[e].bit_count(),e)))

def interval_support(q, bands, types, options, meter):
    supports=[]
    for (u,v),t in zip(q["edges"],types):
        a,h=bands[u],bands[v]
        meter.tick(1+len(options[t]))
        if a.start==h.start:
            lo,hi=1,len(a)-1
        else:
            if a.start>h.start:
                a,h=h,a
            lo,hi=h.start-(a.stop-1),h.stop-1-a.start
        possible=mask(d for d in options[t] if lo<=d<=hi)
        if not possible:
            return False
        supports.append(possible)
    return matching_exists(supports,meter)

def host_options(log,cuts,w,domains,meter):
    n=len(log["Q"]["vertices"])
    p,q=cuts
    inv={h+(h>=p)+(h>=q):h for h in range(n)}
    meter.tick(n)
    alternatives=[]
    for order in permutations(log["deleted"]):
        x=dict(zip(order,(p,q+1)))
        for payments in permutations(w):
            pins={}
            meter.tick(3)
            for (u,v),d in zip(log["restored"],payments):
                if u in x and v in x:
                    if abs(x[u]-x[v])!=d:
                        break
                    continue
                new,old=(u,v) if u in x else (v,u)
                current=mask({inv[y] for y in (x[new]-d,x[new]+d) if y in inv})
                pins[old]=pins.get(old,domains[old]) & current
                if not pins[old]:
                    break
            else:
                alternatives.append(pins)
    return alternatives

def anchors(q,meter, *, types=None, weights=None):
    adj=adjacency(q)
    b=len(adj)-1
    meter.tick(2*len(adj)+2*len(q["edges"]))
    if b<=1:
        if b==0:
            yield {}
        else:
            u,v=q["edges"][0]
            yield {u:0,v:1}
            yield {u:1,v:0}
        return
    ownership=dict(zip(map(tuple,q["edges"]),types)) if types is not None else {}
    def allowed(u,v,d):
        return not ownership or d in weights[ownership[tuple(sorted((u,v)))]]
    for a,h in q["edges"]:
        for u,v in ((a,h),(h,a)):
            meter.tick()
            if not allowed(u,v,b):
                continue
            for end,other,value in ((u,v,b-1),(v,u,1)):
                for w in adj[end]:
                    meter.tick()
                    if w!=other and allowed(end,w,b-1):
                        yield {u:0,v:b,w:value}

def anchor_options(q,types,weights,domains,options,meter):
    merged=[]
    for a in anchors(q,meter,types=types,weights=weights):
        if any(not (domains[v]>>r)&1 for v,r in a.items()):
            continue
        compatible=[]
        for pins in options:
            meter.tick(26+6*len(pins))
            amended=dict(pins)
            for v,r in a.items():
                amended[v]=amended.get(v,domains[v]) & (1<<r)
            if any(not bits for bits in amended.values()):
                continue
            free_mask=~mask(a.values())
            for v in amended.keys()-a.keys():
                amended[v] &= free_mask
            if any(not bits for bits in amended.values()):
                continue
            if len(pins)==2 and not any(r!=s for r in bit_values(amended[list(pins)[0]])
                                       for s in bit_values(amended[list(pins)[1]])):
                continue
            if amended not in compatible:
                compatible.append(amended)
        if compatible:
            merged.append((a,compatible))
    return merged

def search(q, domains, pin_options, meter):
    vertices=tuple(q["vertices"])
    links=adjacency(q)
    allowed={v:domains[v] for v in vertices}
    for v in vertices:
        meter.tick(1+len(pin_options))
        union=0
        for option in pin_options:
            union |= option.get(v,allowed[v])
        allowed[v] &= union
    pending=set(vertices)
    order=[]
    assigned={}
    predecessors={}
    while pending:
        meter.tick(1+sum(1+len(links[v]) for v in pending))
        v=min(pending,key=lambda x:(allowed[x].bit_count()!=1,
                                    -sum(w not in pending for w in links[x]),
                                    allowed[x].bit_count(),-len(links[x]),x))
        predecessors[v]=[w for w in links[v] if w not in pending]
        pending.remove(v)
        order.append(v)

    def visit(i, occupied, used_weights, options):
        if i==len(order):
            yield dict(assigned)
            return
        v=order[i]
        for rank in bit_values(allowed[v]&~occupied):
            meter.assignment()
            bit=1<<rank
            remaining=[]
            for option in options:
                meter.tick()
                if option.get(v,allowed[v]) & bit:
                    remaining.append(option)
            if not remaining:
                continue
            used=used_weights
            for u in predecessors[v]:
                meter.tick()
                diff=1<<abs(assigned[u]-rank)
                if diff&used:
                    break
                used|=diff
            else:
                assigned[v]=rank
                yield from visit(i+1,occupied|bit,used,remaining)
                assigned.pop(v)
    yield from visit(0,0,0,pin_options)

def verifier_charge(meter,n):
    meter.tick(24*n*n)

def checked(q, labels,meter):
    verifier_charge(meter,len(labels))
    require(verify_certificate(q,labels)["valid"],"Unchanged original checker rejected certificate")

def seek(log, pattern, cell, lane, meter, banks, orientations_seen):
    q=log["Q"]
    b=len(q["vertices"])-1
    if lane=="baseline":
        domain={v:(1<<(b+1))-1 for v in q["vertices"]}
        for anchor in anchors(q,meter):
            pins={v:1<<r for v,r in anchor.items()}
            for source in search(q,domain,[pins],meter):
                checked(q,source,meter)
                banks.append(dict(labels=source,anchor=anchor,provenance=BASE_PROVENANCE))
                if len(banks)==16:
                    return "SOURCE_BANK_CAP"
        return "COMPLETE"
    layout=typed_layout(q,pattern["types"],meter)
    parts=layout[lane]
    mid=len(layout["middle"])
    populations=population_counts(parts,meter)
    ok={}
    for s0,count in sorted(populations.items()):
        meter.tick()
        s2=b+1-s0-mid
        if s0 and s2:
            ok[s0]=count
    options=eligible_weights(cell,b)
    seen=set()
    exposed=0

    def note(record,outcome):
        record["outcome"]=outcome
        counts=orientations_seen["outcomes"]
        counts[outcome]=counts.get(outcome,0)+1
        if outcome=="EXPOSED" or counts[outcome]<=4:
            orientations_seen["representatives"].append(record)

    for bits,heights in orientations(parts,layout["middle"],mask(ok),meter):
        meter.tick(6*(b+1)+b)
        bands,sizes=band_ranges(heights,b+1)
        s0,s1,s2=sizes
        cuts=(s0,s0+s1)
        record=dict(bits=bits,sizes=sizes)
        orientations_seen["last_bits"]=bits
        if not interval_support(q,bands,pattern["types"],options,meter):
            note(record,"INTERVAL_REJECT")
            continue
        domains={v:mask(r) for v,r in bands.items()}
        pins=host_options(log,cuts,cell["W"],domains,meter)
        if not pins:
            note(record,"MARK_REJECT")
            continue
        plans=anchor_options(q,pattern["types"],options,domains,pins,meter)
        if not plans:
            note(record,"SHARED_ENDPOINT_REJECT")
            continue
        exposed+=1
        note(record,"EXPOSED")
        record["anchors"]=len(plans)
        record["sources"]=0
        nonuniform=any(len({heights[v] for v in cl})>1 for cl in layout["classes"])
        require(lane!="U" or not nonuniform,"Uniform source lane violated")
        for anchor, compatible in plans:
            for source in search(q,domains,compatible,meter):
                meter.tick(2*(b+1))
                sig=tuple(source[v] for v in q["vertices"])
                if sig in seen:
                    continue
                seen.add(sig)
                checked(q,source,meter)
                banks.append(dict(labels=source,anchor=anchor,bits=bits,sizes=sizes,
                                  nonuniform=nonuniform,cuts=cuts,provenance=PROVENANCE))
                record["sources"]+=1
                if len(banks)==8:
                    return "SOURCE_BANK_CAP"
        if exposed==ORIENTATION_LIMIT:
            return "ORIENTATION_CAP"
    return "COMPLETE"

def cut_map(source,cuts,order):
    p,q=cuts
    labels={v:h+(h>=p)+(h>=q) for v,h in source.items()}
    labels.update(zip(order,(p,q+1)))
    return labels

def literal_subsets(original,log,labels,meter):
    decisions=[]
    for gone in log["deleted"]:
        keep=set(labels)-{gone}
        edges=[e for e in original["edges"] if gone not in e]
        graph=base_graph(keep,edges)
        small={v:labels[v]-(labels[v]>labels[gone]) for v in keep}
        verifier_charge(meter,len(small))
        r=verify_certificate(graph,small)
        decisions.append(dict(deleted=gone,valid=r["valid"],errors=r["errors"]))
    return decisions

def reconstruct_one(original,log,member,cuts,order,cell,meter):
    q=log["Q"]
    source=member["labels"]
    n=len(source)
    meter.tick(12*n+35)
    labels=cut_map(source,cuts,order)
    old=sorted((abs(source[u]-source[v]),abs(labels[u]-labels[v]),[u,v]) for u,v in q["edges"])
    shifts=[value-d for d,value,_ in old]
    inversions=[d for (d,x,_),(_,y,_) in zip(old,old[1:]) if x>y]
    payments=sorted(abs(labels[u]-labels[v]) for u,v in log["restored"])
    if cell is not None and (payments!=cell["W"] or len(inversions)!=cell["j"]):
        return "PROSPECTIVE_SPECTRUM_MISMATCH",None
    if sorted([v for _,v,_ in old]+payments)!=list(range(1,n+2)):
        return "TARGET_PALETTE_REJECT",None
    checked(original,labels,meter)
    factors=literal_subsets(original,log,labels,meter)
    category="ARM_NOT_A_PENDANT_RAY"
    if log["kind"]!="arm":
        byname={u:v for edge in log["restored"] for u,v in (edge,edge[::-1]) if u in log["deleted"]}
        meter.tick(24*n*n)
        detail=classify(q,source,cuts,[byname[v] for v in order],target_graph=original,added_names=order)
        category=detail["category"]
        require(category!="NONE","Independent row verifier rejects literal positive")
    return "POSITIVE",dict(labels=labels,cuts=cuts,hole_names=order,payments=payments,
                           old_owners=old,shifts=shifts,inversions=inversions,
                           subsets=factors,category=category)

def reconstruction(original, log, lane, cell, banks, meter, witnesses, counts):
    n=len(log["Q"]["vertices"])
    for index,member in enumerate(banks):
        choices=(combinations_with_replacement(range(n+1),2) if lane=="baseline" else [member["cuts"]])
        mechanisms=set()
        for cuts in choices:
            for order in permutations(log["deleted"]):
                meter.tick()
                counts["entered"]+=1
                outcome,witness=reconstruct_one(original,log,member,cuts,order,cell,meter)
                counts[outcome]+=1
                if witness is not None:
                    key=(witness["category"],bool(witness["inversions"]),
                         any(x["valid"] for x in witness["subsets"]))
                    if lane!="baseline" or key not in mechanisms:
                        witnesses.append(dict(source_index=index,**witness))
                        mechanisms.add(key)

def run_job(original,log,pattern,cell,lane,meter,freeze_bank):
    banks, witnesses = [], []
    frame_log=dict(outcomes={},representatives=[],last_bits=None)
    counts=Counter()
    reserve=2_400_000 if lane=="baseline" else 140_000
    meter.limits=max(1,meter.ops-reserve)
    try:
        scope=seek(log,pattern,cell,lane,meter,banks,frame_log)
    except Stop as err:
        scope=f"INCOMPLETE: {err}"
    bank_identity=freeze_bank(banks)
    meter.limits=meter.ops
    try:
        reconstruction(original,log,lane,cell,banks,meter,witnesses,counts)
        target_state="COMPLETE"
    except Stop as err:
        target_state=f"INCOMPLETE: {err}"
    return dict(lane=lane,source_scope=scope,restore_scope=target_state,bank_sha=bank_identity,
                source_maps=len(banks),counts=meter.counts(),recon=dict(counts),
                frames=frame_log,witnesses=witnesses)
