"""Constructive inherited-mark matching over the accepted D253 archive."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

from research.d253_size_six_cap.model import HOSTS, INTERIOR, cap_roles


EVIDENCE = Path("evidence/validation/D254_ARCHIVED_DONOR")
ARCHIVE = Path("evidence/runs/d253-size-six-cap-001")
PREDECESSOR = Path("evidence/validation/D253_SIZE_SIX_CAP/ORIGINALS.json")
OFFSETS = tuple(range(-3, 5))


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


class Meter:
    def __init__(self, limits):
        self.limits = limits
        self.start_cpu, self.start_wall = process_time(), perf_counter()
        self.events = self.input = self.output = self.named = 0

    def charge(self, amount=1):
        self.events += amount
        require(self.events <= self.limits["events"], "D254 event ceiling")
        require(process_time() - self.start_cpu <= self.limits["cpu_seconds"] and
                perf_counter() - self.start_wall <= self.limits["wall_seconds"], "D254 time ceiling")

    def read(self, path, expected=None):
        size = path.stat().st_size
        self.input += size
        require(self.input <= self.limits["input_mib"] * 1024**2, "D254 input ceiling")
        data = path.read_bytes()
        require(len(data) == size, f"unstable input: {path}")
        digest = sha256(data).hexdigest()
        require(expected is None or digest == expected, f"source identity: {path}")
        self.charge(1 + size // 64)
        return json.loads(data, object_pairs_hook=unique), digest, size

    def write(self, path, record):
        data = (json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
        self.output += len(data)
        require(self.output <= self.limits["output_mib"] * 1024**2, "D254 output ceiling")
        self.charge(1 + len(data) // 64)
        with path.open("xb") as stream:
            stream.write(data)
            stream.flush()

    def measurements(self):
        return {"events": self.events, "input_bytes": self.input, "output_bytes": self.output,
                "named_evaluations": self.named, "cpu_seconds": process_time() - self.start_cpu,
                "wall_seconds": perf_counter() - self.start_wall}


def offset(host):
    return (3 if host.startswith("L") else 5) - int(host[1:])


def actual_palettes(n):
    width = 11 + 2*n
    reflected_sum = width - 6
    used_inputs = set(range(n, n+11)) - {n+2, n+10}
    used_weights = set(range(n-6, n+5)) - {n-5, n+4}

    def resources(used, threshold):
        return {(0, r) if r < threshold else (1, reflected_sum-r): r
                for r in range(width) if r not in used}

    return resources(used_inputs, n+10), resources(used_weights, n+4)


def recover(rows, charge):
    """Recover numerical demands and every available exact uniform cut."""
    require(len(rows) % 2 == 0 and len(rows) >= 14, "exact full cap length")
    n = (len(rows)-2)//2
    inputs, outputs = actual_palettes(n)
    demands = Counter()
    sources, targets = set(), set()
    for host, a, i, b, w in rows:
        require(host in HOSTS and all(type(x) is int for x in (a,i,b,w)) and
                (a,i) in inputs.keys()-sources and (b,w) in outputs.keys()-targets, "exact tagged palette partition")
        sources.add((a,i))
        targets.add((b,w))
        demands[host] += 1
        low = host.startswith("L")
        k = int(host[1:])
        x,y = inputs[a,i],outputs[b,w]
        require((a==b)==low and (y-x==3-k if low else x+y==11+2*n-1-k), "raw endpoint equation")
        charge(6)
    require(sources==inputs.keys() and targets==outputs.keys() and demands.keys()==set(HOSTS), "full raw resources")
    marks = {}
    for cut in range(n-5):
        earlier = {(b,w) for _,_,i,b,w in rows if i<cut}
        behind = {item for item in outputs if item[1]<cut}
        free,claimed = behind-earlier,earlier-behind
        charge(len(rows)+len(outputs)+len(OFFSETS))
        for s in OFFSETS:
            tag = int(s<0)
            if (free=={(1-tag,w) for w in range(cut-abs(s),cut)} and
                    claimed=={(tag,w) for w in range(cut,cut+abs(s))}):
                marks.setdefault(s, []).append(cut)
    return n, demands, marks


def constraints(hosts, demands, marks):
    fixed = Counter(demands[h] for h in hosts if offset(h) not in marks)
    movable = sorted((demands[h],h) for h in hosts if offset(h) in marks)
    return fixed, movable


def assign(hosts, supplies, target, demands):
    fixed, movable = supplies
    remaining = target.copy()
    remaining.subtract(fixed)
    if fixed[5] or min(remaining.values(), default=0)<0:
        return None
    values = sorted(remaining.elements())
    if len(values)!=len(movable) or any(d>q for (d,_),q in zip(movable,values)):
        return None
    assignment = {h:demands[h] for h in hosts}
    assignment.update({h:q for (_,h),q in zip(movable,values,strict=True)})
    return assignment


def plan(registration, frozen, meter):
    inventory, _, _ = meter.read(ARCHIVE/"INVENTORY.json", registration["inventory_sha256"])
    terminal, _, _ = meter.read(ARCHIVE/"terminal.json", registration["terminal_sha256"])
    donors = sorted(p for p in inventory if p.startswith("candidate-") and p.endswith(".json"))
    require(len(donors)==registration["donors"] and terminal["unresolved"]==registration["targets"], "registered population")
    targets = [(target["id"], tuple(map(Counter,target["cap"]))) for target in frozen["types"]]
    require([i for i,_ in targets]==registration["targets"], "independently frozen targets")
    count = len(donors)*registration["masks"]*len(targets)
    require(count==registration["direct_pass"]["combinations"], "exact registered crosswalk size")
    meter.charge(count)
    archive_proof, links = [], {}
    compatible = Counter()
    proposed = {58:("candidate-336.json",0),215:("candidate-325.json",1),216:("candidate-325.json",1)}
    sides = [cap_roles(mask) for mask in range(registration["masks"])]
    for file in donors:
        expected=inventory[file]
        record,digest,size=meter.read(ARCHIVE/file,expected["sha256"])
        require(expected["bytes"]==size,"archived donor length")
        n,demands,marks=recover(record["rows"],meter.charge)
        vector=[demands[h] for h in INTERIOR]
        require(vector==record["vector"] and all(q in (1,3,5) for q in vector) and 1 in vector and
                all(demands[h]==1 for h in ("L3","L9","L10")) and
                all(offset(h) in marks for h in INTERIOR if demands[h]==5), "accepted donor demand and marks")
        archive_proof.append({"file":file,"sha256":digest,"bytes":size,"n":n,"vector":vector,"marks":marks})
        for mask, (left,right) in enumerate(sides):
            supply_left=constraints(left,demands,marks)
            supply_right=constraints(right,demands,marks)
            for key, (a,b) in targets:
                if sum(a.values())!=len(left):
                    continue
                first=assign(left,supply_left,a,demands)
                second=assign(right,supply_right,b,demands) if first is not None else None
                if second is None:
                    continue
                compatible[key]+=1
                target=first|second
                if key not in links or proposed.get(key)==(file,mask):
                    links[key]={"file":file,"mask":mask,"target":[target[h] for h in INTERIOR]}
            meter.charge()
    require(all((links[key]["file"],links[key]["mask"])==proposal for key,proposal in proposed.items()), "Director operand linkage")
    return {"direct_combinations":count,"donors":archive_proof,"direct":links,
            "compatible_link_counts":compatible,"unresolved":sorted(set(registration["targets"])-links.keys())}


def main():
    registration=json.loads((EVIDENCE/"REGISTRATION.json").read_bytes(),object_pairs_hook=unique)
    meter=Meter(registration["direct_pass"])
    frozen, frozen_sha256, _=meter.read(EVIDENCE/"ORIGINALS.json")
    result=plan(registration,frozen,meter)
    result["originals_sha256"]=frozen_sha256
    meter.write(EVIDENCE/"DIRECT_CROSSWALK.json",result)
    measured=meter.measurements()
    meter.write(EVIDENCE/"DIRECT_MEASUREMENTS.json",measured)
    print(json.dumps({"covered":sorted(result["direct"]),"unresolved":result["unresolved"],"meter":measured}))


if __name__=="__main__":
    main()
