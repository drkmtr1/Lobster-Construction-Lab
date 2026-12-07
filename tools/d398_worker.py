"""Bounded D398 nested-block source grammar and sealed-source lift worker."""
from collections import Counter
import hashlib
from itertools import permutations, product
import json
from pathlib import Path
import sys
from types import ModuleType

CHUNK = 32
SOURCE_COST, FINAL_COST, LIFT_COST, STARTUP = 32768, 65536, 8192, 1_000_000
MIB = 1 << 20
COUNTER_CAPS = {"source": 600000, "final": 144, "lift": 300000}
COST = {"source": SOURCE_COST, "final": FINAL_COST, "lift": LIFT_COST}


def wire(o):
    return (json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))+"\n").encode()


def read_bound(path, expected, cap):
    with Path(path).open("rb") as handle:
        raw = handle.read(cap+1)
    if len(raw) > cap or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Frozen input or source identity drift")
    return raw


def source_module(name, path, expected):
    body = read_bound(path, expected, 128 << 10)
    module = ModuleType(name)
    exec(compile(body, str(path), "exec"), module.__dict__)
    return module


class Writer:
    def __init__(self, path, cap, carried=None):
        self.path = path
        self.cap = cap
        self.used = 0
        self.counts = dict.fromkeys(COUNTER_CAPS, 0) if carried is None else dict(carried)
        self.operations = STARTUP+sum(COST[k]*n for k,n in self.counts.items())
        self.stream = path.open("xb", buffering=0)

    def frame(self, kind, **data):
        row = wire({"type":kind, **data})
        if len(row) > 128 << 10 or self.used+len(row) > self.cap:
            raise RuntimeError("D398 raw frame or phase byte bound")
        if self.stream.write(row) != len(row):
            raise OSError("Short raw receipt write")
        self.used += len(row)

    def charge(self, counter, count, **coords):
        value = self.counts[counter]+count
        operations = self.operations+COST[counter]*count
        if not 1 <= count <= CHUNK or value > COUNTER_CAPS[counter] or operations > 23_000_000_000:
            raise RuntimeError("D398 candidate or operation bound")
        self.frame("charge", counter=counter, count=count, ops=COST[counter]*count, **coords)
        self.counts[counter] = value
        self.operations = operations

    def terminal(self):
        self.frame("terminal", counts=self.counts, operations=self.operations)


def sections(q, reverse):
    adj = {name:[] for name in q["names"]}
    for u,v in q["edges"]:
        adj[u].append(v)
        adj[v].append(u)
    spine = list(reversed(q["spine"])) if reverse else q["spine"]
    spine_names = set(spine)
    out = []
    for i,u in enumerate(spine):
        w = spine[i+1] if i+1 < len(spine) else None
        branches = []
        direct = []
        local = []
        for v in sorted(adj[u]):
            if v in spine_names:
                continue
            local.append((u,v))
            if len(adj[v]) == 1:
                direct.append(v)
            else:
                leaves = sorted(x for x in adj[v] if x != u)
                branches.append((v,leaves))
                local.extend((v,x) for x in leaves)
        if w is not None:
            local.append((u,w))
        out.append({"host":u, "child":w, "branches":branches, "direct":direct, "local":local})
    seen = [u for s in out for u in
            [s["host"], *s["direct"], *(v for v,_ in s["branches"]),
             *(leaf for _,leaves in s["branches"] for leaf in leaves)]]
    specs = [sorted(e) for section in out for e in section["local"]]
    if sorted(seen) != sorted(q["names"]) or sorted(specs) != sorted(sorted(e) for e in q["edges"]):
        raise ValueError("Section forest does not match the actual named retained tree")
    return out


def options(section, child_size):
    banks = (["L","B"] if section["branches"] else []) + (["W"] if child_size else [])
    branch_orders = (0,1) if len(section["branches"]) >= 2 else (0,)
    endpoints = (0,1) if child_size >= 2 else (0,)
    return list(product(permutations(banks), endpoints, branch_orders, branch_orders))


def local_signature(section, labels, child_block):
    owners = {}
    edges = []
    witnesses = []
    for i,(u,v) in enumerate(section["local"]):
        x,y = sorted((labels[u], labels[v]))
        weight = y-x
        crossing = child_block is not None and child_block[0] < child_block[1] and x <= child_block[0] and y >= child_block[1]
        key = (weight, crossing)
        if key in owners:
            witnesses.append((owners[key], i))
        else:
            owners[key] = i
        edges.append((u,v,x,y,weight,crossing))
    return edges,witnesses


def candidate(section, option, parent):
    order, far, pivot_order, leaf_order = option
    labels = {section["host"]:0}
    r = 1
    block = None
    for bank in order:
        if bank == "W":
            size = len(parent["labels"])
            block = (r,r+size-1)
            labels.update({u:(block[1]-x if far else r+x) for u,x in parent["labels"].items()})
            r += size
        elif bank == "L":
            for _,leaves in section["branches"][::-1 if leaf_order else 1]:
                for v in leaves:
                    labels[v] = r
                    r += 1
        else:
            for v,_ in section["branches"][::-1 if pivot_order else 1]:
                labels[v] = r
                r += 1
    for u in section["direct"]:
        labels[u] = r
        r += 1
    receipts, blocked = local_signature(section, labels, block)
    spectrum = parent["spectrum"] | {e[4] for e in receipts}
    return {"labels":labels, "spectrum":spectrum, "delta":len(labels)-1-len(spectrum),
            "B":parent["B"]+bool(blocked), "lineage":parent["lineage"]+[option]}


def summary(q, parts, labels):
    old_weights = [abs(labels[u]-labels[v]) for u,v in q["edges"]]
    if sorted(labels.values()) != list(range(len(q["names"]))) or set(labels) != set(q["names"]):
        raise ValueError("Source labels do not form the actual named inventory")
    lower = upper = None
    records = []
    blocked_count = 0
    owned = {}
    for i,edge in enumerate(q["edges"]):
        owned.setdefault(old_weights[i],[]).append(i)
    for section in reversed(parts):
        child_block = None if lower is None else (lower,upper)
        edges, blocked = local_signature(section, labels, child_block)
        ranks = [labels[section["host"]], *(x for edge in edges for x in edge[2:4])]
        if child_block is not None:
            ranks.extend(child_block)
        lower,upper = min(ranks),max(ranks)
        blocked_count += bool(blocked)
        records.append({"host":section["host"], "block":[lower,upper], "child_block":child_block,
                        "edges":edges, "shell_pairs":blocked})
    return {"old_weights":old_weights, "B":blocked_count, "delta":len(old_weights)-len(owned),
            "repeat_owners":[[d,ids] for d,ids in sorted(owned.items()) if len(ids)>1],
            "sections":list(reversed(records))}


def beam(parts, arm, coord, writer):
    frontier = [{"labels":{}, "spectrum":set(), "delta":0, "B":0, "lineage":[]}]
    for level,section in enumerate(reversed(parts)):
        opts = options(section, len(frontier[0]["labels"]))
        if len(opts) > 48:
            raise ValueError("Local option envelope")
        writer.frame("level", **coord, level=level, host=section["host"],
                     parents=len(frontier), options=opts)
        seen = {}
        ranked = []
        total = len(opts)*len(frontier)
        for offset in range(0,total,CHUNK):
            count = min(CHUNK,total-offset)
            writer.charge("source", count, **coord, level=level, offset=offset)
            scores = []
            for i in range(offset,offset+count):
                p,o = divmod(i,len(opts))
                item = candidate(section, opts[o], frontier[p])
                key = tuple(item["labels"][v] for v in sorted(item["labels"]))
                prior = seen.get(key)
                scores.append([item["delta"], item["B"], prior])
                if prior is None:
                    seen[key] = i
                    priority = (item["delta"],item["B"]) if arm == "D" else (item["B"],item["delta"])
                    ranked.append((priority,key,i,item))
            writer.frame("scores", **coord, level=level, offset=offset, scores=scores)
        chosen = sorted(ranked, key=lambda row:row[:3])[:4]
        writer.frame("frontier", **coord, level=level,
                     kept=[{"ordinal":i,"labels":item["labels"],"delta":item["delta"],
                            "B":item["B"],"lineage":item["lineage"]} for _,_,i,item in chosen])
        frontier = [item for _,_,_,item in chosen]
    return frontier


def source_phase(job, output, engine):
    writer = Writer(output/"raw.jsonl", 95*MIB)
    catalog = []
    writer.frame("job", phase="source", job=job["job"], operation_charge=STARTUP)
    for log in job["deletion_logs"]:
        q = log["source"]
        for rev in (False,True):
            parts = sections(q,rev)
            for arm in ("D","S"):
                coord = {"log":log["ordinal"], "reverse":rev, "arm":arm}
                for lane,item in enumerate(beam(parts,arm,coord,writer)):
                    keep_final(writer,catalog,coord,lane,q,parts,item["labels"],item["lineage"],
                               (item["delta"],item["B"]))
        if job["baseline"]:
            for lane,(order,rev) in enumerate(product((0,-1),(False,True))):
                coord = {"log":log["ordinal"], "reverse":rev, "arm":"baseline"}
                writer.charge("source",1,**coord, baseline=lane)
                seed = engine.d384(q,reverse=rev,branch_order=order)
                if seed["directed_spine"] != [part["host"] for part in sections(q,rev)]:
                    raise ValueError("Literal bank source changed its prescribed spine")
                writer.frame("baseline", **coord, baseline=lane, order=order, defect=seed["defect"])
                keep_final(writer,catalog,coord,lane,q,sections(q,rev),seed["labels"],
                           {"branch_order":order}, (seed["defect"],None))
    writer.terminal()
    writer.stream.close()
    body = wire({"job":job["job"],"slots":catalog,"counts":writer.counts,"operations":writer.operations})
    if len(body) > MIB:
        raise ValueError("Source catalog exceeds seal envelope")
    with (output/"sources.json").open("xb") as sealed:
        sealed.write(body)


def keep_final(writer,catalog,coord,lane,q,parts,labels,lineage, expected):
    index = len(catalog)
    writer.charge("final",1,source=index,**coord,lane=lane)
    keep = summary(q,parts,labels)
    if keep["delta"] != expected[0] or (expected[1] is not None and keep["B"] != expected[1]):
        raise ArithmeticError("Final suffix score failed literal check")
    obj = {"source":index,**coord,"lane":lane,"labels":labels,"lineage":lineage,
           "delta":keep["delta"],"B":keep["B"]}
    writer.frame("final",**obj, old_weights=keep["old_weights"],sections=keep["sections"],
                 repeat_owners=keep["repeat_owners"])
    catalog.append(obj)


def lift_phase(job, output, catalog, consumer):
    if catalog["job"] != job["job"] or catalog["counts"]["final"] != len(catalog["slots"]) or catalog["counts"]["lift"]:
        raise ValueError("Unexpected source catalog")
    writer = Writer(output/"raw.jsonl", 31*MIB, catalog["counts"])
    if writer.operations != catalog["operations"]:
        raise ValueError("Source charged operations changed")
    writer.frame("job", phase="lift", job=job["job"], carried=writer.counts)
    logs = {row["ordinal"]:row for row in job["deletion_logs"]}
    t = job["original"]["graph"]
    for item in catalog["slots"]:
        index = item["source"]
        log = logs[item["log"]]
        q, removed = log["source"], log["removed"]
        k = len(removed)
        consumer.validate_log(t,log)
        if item["arm"] == "baseline" and k == 1:
            if job.get("job") != "control-N4" or item["B"] < 2:
                raise ValueError("Unexpected fixed-bank branch exclusion")
            writer.frame("excluded",source=index,reason="N4 fixed bank requires at least two cuts",
                         unvisited_positions=len(t["names"]))
            continue
        f = item["labels"]
        rows,a,p = consumer.source_inventory(q,f)
        screen = consumer.gap_screen(k,len(rows),a,p)
        actual = [tuple(f.get(v,v) for v in edge) for edge in log["restored_edges"]]
        total = len(t["names"]) if k == 1 else len(t["names"])*(len(t["names"])-1)
        proposals = iter(consumer.menu(len(rows),removed))
        for offset in range(0,total,CHUNK):
            count = min(CHUNK,total-offset)
            writer.charge("lift",count,source=index,offset=offset)
            codes = bytearray()
            for _ in range(count):
                cuts,names = next(proposals)
                codes.append(consumer.comparison(rows,p,actual,cuts,names,k,screen))
            writer.frame("lifts",source=index,offset=offset,codes=codes.hex())
        if next(proposals,None) is not None:
            raise RuntimeError("Uncharged candidate remaining")
    writer.terminal()
    writer.stream.close()


def main():
    if sys.stdin.buffer.readline() != b"contained\n":
        raise SystemExit("Native containment handshake required")
    args = json.loads(read_bound(sys.argv[1],sys.argv[2],512<<10))
    output = Path(args["output"])
    job = json.loads(read_bound(args["job"],args["job_sha"],512<<10))
    if not 1 <= len(job["original"]["graph"]["names"]) <= 45 or len(job["deletion_logs"]) > 8:
        raise ValueError("Unexpected job scope")
    if args["phase"] == "source":
        engine = source_module("engine_graph",args["engine"],args["engine_sha"])
        source_phase(job,output,engine)
    elif args["phase"] == "lift":
        consumer = source_module("d397_worker",args["consumer"],args["consumer_sha"])
        catalog = json.loads(read_bound(args["catalog"],args["catalog_sha"],MIB))
        lift_phase(job,output,catalog,consumer)
    else:
        raise ValueError("Unexpected phase")


if __name__ == "__main__":
    main()
