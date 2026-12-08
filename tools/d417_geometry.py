"""Exact, bounded D417 operands, reflected geometry, free allocation and lifts."""
import hashlib
from itertools import pairwise, permutations
import json
import math
from pathlib import Path

from lcl.model import graph_digest
from lcl.verify import verify_certificate, verify_graph


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "evidence/validation/D417_WEIGHTED_GEOMETRY"
PURPOSE = "D417 frozen weighted geometry"
FIXTURE = "D417 disposable controls"
CORE = {
    "P6": (6, tuple(pairwise(range(6))), (0, 1, 2, 3, 4, 5)),
    "C4": (4, ((0, 1), (0, 2), (0, 3)), (1, 0, 2)),
    "C6": (6, ((0, 1), (1, 2), (1, 3), (2, 4), (1, 5)), (0, 1, 2, 4)),
    "C8": (8, (*pairwise(range(5)), (1, 5), (2, 6), (3, 7)), (0, 1, 2, 3, 4)),
    "C9": (9, (*pairwise(range(5)), (1, 5), (1, 6), (3, 7), (3, 8)), (0, 1, 2, 3, 4)),
}
TOTAL = dict(permutations=410_000, reflected=30_000_000, adjacent=80*256, cells=5_120,
             transitions=512_000_000, checks=41_000, cuts=40_000, operations=600_000_000_000)
JOB = dict(permutations=362_880, reflected=362_880, adjacent=256, cells=64,
           transitions=6_400_000, checks=512, cuts=432, operations=8_000_000_000)
# Per-event conservative envelopes for loops on at most 36 vertices, including
# sorting, hashing bounded tuples, the unchanged verifier and branch bookkeeping.
CHARGE = dict(permutations=1_024, reflected=4_096, adjacent=4_096, cells=98_304,
              transitions=1_024, checks=32_768, cuts=4_096)
CELL_LIMIT = 100_000


class Limit(Exception):
    """A scoped resource stop, never a mathematical nonfinding."""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def wire(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))+"\n").encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def put(path, value):
    raw = wire(value)
    require(len(raw)<=7*2**20,"Record exceeds reserved local seal size")
    with path.open("xb") as out:
        out.write(raw)
    return digest(raw)


def freeze():
    cores, originals, tasks = {}, {}, []
    for key, (k, edges, spine) in CORE.items():
        graph = dict(vertices=[str(i) for i in range(k)], edges=[[str(i), str(j)] for i,j in edges],
                     spine=[str(i) for i in spine])
        require(verify_graph(graph)["valid"], f"Invalid marked core {key}")
        cores[key] = dict(k=k, graph=graph, edge_indices=edges, digest=graph_digest(graph))
    for key, (k, edges, _) in CORE.items():
        degrees = [sum(i in edge for edge in edges) for i in range(k)]
        patterns = {"H": [2+i%2 for i in range(k)]}
        if key != "P6":
            patterns["M"] = [0 if i%2==0 and degrees[i]>=2 else 1+(i+1)%3 for i in range(k)]
        if key == "C9":
            patterns["U"] = [2]*k
        for title, quota in patterns.items():
            case = f"{key}-{title}"
            pools = [[f"{i}:{j}" for j in range(count)] for i,count in enumerate(quota)]
            core_graph = cores[key]["graph"]
            original = attach(core_graph, pools)
            originals[case] = dict(core=key, graph=original, digest=graph_digest(original), quotas=quota)
            for host in (None, *[i for i in range(k) if quota[i]]):
                actual = [pool[1:] if i==host else pool for i,pool in enumerate(pools)]
                graph = attach(core_graph, actual)
                removed = None if host is None else pools[host][0]
                role = case+"-"+("O" if host is None else f"D{host}")
                require(len(graph["vertices"])<=36 and verify_graph(graph)["valid"], f"Invalid role {role}")
                tasks.append(dict(key=role, core=key, original=case, host=host, removed=removed,
                                  pools=actual, graph=graph, digest=graph_digest(graph)))
    require(len(originals)==10 and len(tasks)<=80, "Changed original or role envelope")
    return dict(purpose=PURPOSE, cores=cores, originals=originals, roles=tasks)


def attach(core, pools):
    return dict(vertices=[*core["vertices"], *[name for pool in pools for name in pool]],
                edges=[*core["edges"], *[[str(i),name] for i,pool in enumerate(pools) for name in pool]],
                spine=core["spine"])


def budgets(scope):
    core_caps, role_caps = {}, {}
    for key, core in scope["cores"].items():
        trials = math.factorial(core["k"])
        core_caps[key] = dict(dict.fromkeys(TOTAL,0), permutations=trials,
                              operations=trials*CHARGE["permutations"])
    for row in scope["roles"]:
        trials = math.factorial(scope["cores"][row["core"]]["k"])
        n = len(scope["originals"][row["original"]]["graph"]["vertices"])
        cuts = 12*n if row["host"] is not None else 0
        cap = dict(JOB, permutations=0, reflected=trials, cuts=cuts, checks=12+cuts, operations=0)
        cap["operations"] = sum(cap[key]*value for key,value in CHARGE.items())
        # Operation limit may independently bind on the largest reserved jobs.
        cap["operations"] = min(cap["operations"], JOB["operations"])
        role_caps[row["key"]] = cap
    require(all(sum(b[key] for b in (*core_caps.values(),*role_caps.values()))<=total
                for key,total in TOTAL.items()), "Aggregate role reservations exceed allocation")
    require(all(all(value<=JOB[key] for key,value in b.items())
                for b in (*core_caps.values(),*role_caps.values())), "Per-job envelope exceeded")
    return dict(core=core_caps, role=role_caps)


class Meter:
    def __init__(self, caps, pause):
        self.caps = caps
        self.pause = pause
        self.count = dict.fromkeys(TOTAL, 0)
        self.ticks = 0

    def touch(self, key, units=1):
        operations = self.count["operations"] + CHARGE[key]*units
        amount = self.count[key] + units
        if amount>self.caps[key] or operations>self.caps["operations"]:
            raise Limit(f"job_{key}_or_operations")
        if not self.ticks % 128 and self.pause.exists():
            raise Limit("native_pause")
        self.ticks += 1
        self.count[key], self.count["operations"] = amount, operations


def core_maps(core, meter, retained):
    k = core["k"]
    want = set(range(1,k))
    for ranks in permutations(range(k)):
        meter.touch("permutations")
        if {abs(ranks[u]-ranks[v]) for u,v in core["edge_indices"]} == want:
            retained.append(ranks)


def reflection_blocks(ranks, pools):
    hosts = sorted(range(len(ranks)), key=ranks.__getitem__)
    return tuple(reversed(hosts))


def literal(ranks, pools, owners):
    starts, intervals, total = [], {}, 0
    for owner in owners:
        starts.append(total)
        intervals[owner] = range(total+1,total+1+len(pools[owner]))
        total += 1+len(pools[owner])
    marks = tuple(starts[i] for i in ranks)
    labels = {str(i):mark for i,mark in enumerate(marks)}
    for i,pool in enumerate(pools):
        labels.update(zip(pool,intervals[i],strict=True))
    return marks, labels


def defects(edges, labels, n):
    spectrum = sorted(abs(labels[u]-labels[v]) for u,v in edges)
    missing = sorted(set(range(1,n))-set(spectrum))
    repeated = [w for previous,w in pairwise(spectrum) if w==previous]
    return missing, repeated


def resources(edges, marks, pools):
    n = len(marks)+sum(map(len,pools))
    weights = tuple(abs(marks[u]-marks[v]) for u,v in edges)
    require(len(set(marks))==len(marks) and all(0<=x<n for x in marks), "Invalid core coordinates")
    if len(set(weights))!=len(weights):
        return None
    return sorted(set(range(n))-set(marks)), sorted(set(range(1,n))-set(weights))


def allocate(edges, marks, pools, meter, *, limit=CELL_LIMIT):
    """D394 Boolean recurrence with literal host colors and bounded memo."""
    meter.touch("cells")
    inventory = resources(edges, marks, pools)
    if inventory is None:
        return dict(status="CORE_COLLISION", transitions=0, memo=0)
    labels, weights = inventory
    bits = {d:1<<j for j,d in enumerate(weights)}
    need = tuple(map(len,pools))
    n, k = len(labels), len(need)
    greatest = max(marks)
    zero = marks.index(0)
    tail = sum(x>greatest for x in labels)
    if need[zero]<tail:
        return dict(status="HOST_CAPACITY", cause="FORCED_ZERO_TAIL", needed=tail, available=need[zero],
                    transitions=0,memo=0)
    # Precharged as cell compilation, including all row, column and capacity scans.
    rows = [(x,tuple((h,bits[d]) for h,y in enumerate(marks)
                     if need[h] and (x<=greatest or h==zero) and (d:=abs(x-y)) in bits)) for x in labels]
    rows.sort(key=lambda item:(len(item[1]),item[0]))
    suffix = [[0]*k for _ in range(n+1)]
    support = 0
    for i in range(n-1,-1,-1):
        suffix[i] = suffix[i+1].copy()
        for h, bit in rows[i][1]:
            suffix[i][h] += 1
            support |= bit
    capacities = suffix[0]
    if any(a>b for a,b in zip(need,capacities,strict=True)):
        return dict(status="HOST_CAPACITY", capacities=capacities, transitions=0,memo=0)
    if any(not row for _,row in rows) or support != (1<<n)-1:
        return dict(status="EMPTY_LABEL_OR_WEIGHT", transitions=0,memo=0)
    visited, path, dead = 0, [], set()

    def spend():
        nonlocal visited
        if visited>=limit:
            raise Limit("placement_transition_guard")
        meter.touch("transitions")
        visited += 1

    def choose(i, used, quota):
        spend()  # entry, memo probe and suffix capacity prune
        if i==n:
            return not any(quota)
        state = (used,quota)
        if state in dead or any(q>c for q,c in zip(quota,suffix[i],strict=True)):
            return False
        x, row = rows[i]
        for h, bit in row:
            spend()  # each actual attempted host, including rejected attempts
            if used&bit or quota[h]==0:
                continue
            next_quota = quota[:h]+(quota[h]-1,)+quota[h+1:]
            path.append((x,h))
            if choose(i+1,used|bit,next_quota):
                return True
            path.pop()
        if len(dead)>=limit:
            raise Limit("placement_memo_guard")
        dead.add(state)
        return False

    try:
        found = choose(0,0,need)
    except Limit as error:
        return dict(status="INCOMPLETE",reason=str(error),transitions=visited,memo=len(dead))
    result = dict(status="POSITIVE" if found else "SCOPED_NONFINDING",transitions=visited,memo=len(dead))
    if found:
        unassigned = [[] for _ in pools]
        for x,h in path:
            unassigned[h].append(x)
        witness = {str(i):mark for i,mark in enumerate(marks)}
        for pool, ranks in zip(pools,unassigned,strict=True):
            witness.update(zip(pool,sorted(ranks),strict=True))
        result["labels"] = witness
    return result


def check(graph, labels, bound, meter):
    meter.touch("checks")
    result = verify_certificate(graph,labels,expected_graph_digest=bound)
    require(result["valid"], f"Unchanged verifier rejected a certificate: {result}")


def literal_lifts(task, original, labels, meter, receipt):
    host, removed = str(task["host"]), task["removed"]
    if removed is None:
        return
    n = len(original["graph"]["vertices"])
    wanted = set(range(1,n))
    for hole in range(n):
        meter.touch("cuts")
        receipt["entered"] += 1
        stretched = {v:x+(x>=hole) for v,x in labels.items()}
        retained = {abs(stretched[u]-stretched[v]) for u,v in task["graph"]["edges"]}
        payment = abs(hole-stretched[host])
        if len(retained)!=n-2:
            receipt["retained_collision"] += 1
            receipt["cut_tape"] += "C"
        elif retained|{payment}!=wanted:
            receipt["wrong_actual_payment"] += 1
            receipt["cut_tape"] += "P"
        else:
            check(original["graph"],stretched|{removed:hole},original["digest"],meter)
            receipt["positive_cuts"].append(hole)
            receipt["cut_tape"] += "+"


def order_key(row):
    return len(row["missing"]),tuple(row["marks"])


def search_role(task, core, original, ranks_roster, meter, out):
    graph, pools, edges = task["graph"],task["pools"],core["edge_indices"]
    n = len(graph["vertices"])
    r_rows, g_rows, placements, positives = [], [], {"F":[],"G":[]}, {"R":[],"F":[],"G":[]}
    r_catalog, r_unique = {}, set()
    f_menu, g_menu = [], []
    row_bytes = 0
    status, reason = "COMPLETE", None

    def keep(lane, row, labels):
        check(graph,labels,task["digest"],meter)
        positives[lane].append(dict(marks=row["marks"],labeling=labels,rank_index=row["rank_index"],
                                    width_move=row.get("width_move")))

    def solve(lane, rows):
        for row in rows[:32]:
            if len(positives[lane])>=4:
                break
            answer = allocate(edges,row["marks"],pools,meter)
            labels = answer.pop("labels",None)
            placements[lane].append(dict(row,**answer))
            if labels is not None:
                keep(lane,row,labels)
            elif answer.get("reason") not in (None,"placement_transition_guard","placement_memo_guard"):
                raise Limit(answer["reason"])

    try:
        for index,ranks in enumerate(ranks_roster):
            if row_bytes>=6*2**20:
                raise Limit("reflected_tape_headroom")
            meter.touch("reflected")
            owners = reflection_blocks(ranks,pools)
            marks,labels = literal(ranks,pools,owners)
            missing,repeated = defects(graph["edges"],labels,n)
            row = dict(rank_index=index,marks=marks,missing=missing,repeated=repeated,
                       collision=resources(edges,marks,pools) is None)
            r_rows.append(row)
            row_bytes += len(wire(row))
            if marks in r_unique:
                continue
            r_unique.add(marks)
            if missing:
                r_catalog[marks] = row
            elif len(positives["R"])<4:
                keep("R",row,labels)
        failed = sorted(r_catalog.values(),key=order_key)
        f_menu = [row for row in failed if not row["collision"]][:32]
        solve("F",f_menu)
        g_catalog = {}
        for row in failed[:32]:
            ranks = ranks_roster[row["rank_index"]]
            owners = reflection_blocks(ranks,pools)
            for move in range(len(owners)-1):
                meter.touch("adjacent")
                shifted = list(owners)
                shifted[move:move+2] = shifted[move:move+2][::-1]
                marks,labels = literal(ranks,pools,shifted)
                missing,repeated = defects(graph["edges"],labels,n)
                candidate = dict(rank_index=row["rank_index"],width_move=move,marks=marks,
                                 missing=missing,repeated=repeated,
                                 collision=resources(edges,marks,pools) is None,
                                 repeated_marks=marks in r_unique or marks in g_catalog)
                g_rows.append(candidate)
                if marks not in r_unique and not candidate["collision"]:
                    previous = g_catalog.get(marks)
                    # Preserve the best literal candidate for a repeated geometry.
                    if previous is None or order_key(candidate)<order_key(previous):
                        g_catalog[marks] = candidate
        g_menu = sorted(g_catalog.values(),key=order_key)[:32]
        solve("G",g_menu)
    except Limit as error:
        status,reason = "INCOMPLETE",str(error)
    if any(p["status"]=="INCOMPLETE" for lane in placements.values() for p in lane):
        status,reason = "INCOMPLETE",reason or "placement_cap"

    for lane in positives.values():
        for witness in lane:
            receipt = dict(entered=0,retained_collision=0,wrong_actual_payment=0,positive_cuts=[],cut_tape="")
            witness["lift"] = receipt
            try:
                literal_lifts(task,original,witness["labeling"],meter,receipt)
            except Limit as error:
                status,reason = "INCOMPLETE",str(error)
                break
    raw = dict(reflected=r_rows,adjacent=g_rows,placements=placements,
               selected={name:[(x["rank_index"],x.get("width_move")) for x in menu]
                         for name,menu in (("F",f_menu),("G",g_menu))})
    return dict(status=status,reason=reason,positive=positives,counts=meter.count,
                raw_sha256=put(out/"GEOMETRY.json",raw),
                unique_R=len(r_unique),failed_R=len(r_catalog))
