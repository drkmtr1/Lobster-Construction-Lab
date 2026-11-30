"""Freeze named profiles separately from fixed shell rows and check both graphs."""

from collections import Counter
import json
from pathlib import Path

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import identity, original, reverse
from research.d253_size_six_cap import named
from research.d267_even_packets import construct as even
from research.d268_parity_skeleton import construct as exchange
from research.d269_transfer_orders import construct as preservation
from research.d270_reflected_allocation import algebra as a

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT / "evidence/validation/D269_TRANSFER_ORDERS/repair-003"
PLANS = (
    ("even", "science-001", "B2-raw", "B2", [[0, "L1", 1], [1, "H1", 2],
                                            [2, "L3", 1], [2, "H2", 3], [7, "L7", 1], [7, "H6", 2]]),
    ("odd", "qualification-001", "known-raw", "mixed-split", [[5, "H3", 2], [9, "L6", 1]]),
)
EXCHANGE = ((4, 2, 1, 2, 1), (5, 2, 0, 1, 0), (6, 3, 1, 1, 0), (7, 3, 2, 2, 0))


def load(directory, stem, meter):
    value, _, _ = meter.read(OLD / directory / f"{stem}.json")
    return value


def profile_for(ports, demands, sizes):
    result = [[0]*n for n in sizes]
    for role, branch in ports.items():
        _, s, j = branch.split(":")
        result[int(s)][int(j)] = demands[role]
    a.require(all(all(q > 0 for q in part) for part in result), "complete independently assigned role quotas")
    return result


def entry(key, profile, spec):
    return {"id": key, "profile": profile, "spec": spec,
            "graphs": [identity(original(profile)), identity(original(profile[::-1]))]}


def ex_recipe(cap, x, z, right, packets):
    b0 = 6+z
    roles = [f"L{k}" for k in range(1, 9) if k != b0]
    roles += [f"H{k}" for k in range(1, 6) if k != b0-2*x]
    base = Counter(dict.fromkeys(roles, 1))
    base[f"L{b0-x}"] = right
    core_ops, core_add = a.plan(roles, 3, 5, "core", {"H2" if "H2" in roles else "H3": 1}, True)
    cap_roles = [f"{tag}{k}" for tag in "LH" for k in range(1, cap+1)]
    cap_ops, cap_add = a.plan(cap_roles, 3, cap, "cap", {f"L{x}": 2, f"H{cap}": 1})
    cap_base = 2 if packets else 1
    final = Counter({named.shift(h, cap+4*packets): q for h, q in (base+core_add).items()})
    final.update({r: cap_base+cap_add[r] for r in cap_roles})
    if packets:
        final.update({f"{tag}{cap+k}": 2 for k in range(1, 5) for tag in "LH"})
    return base, core_ops, core_add, cap_ops, cap_add, cap_base, final


def roster(meter):
    entries = []
    for parity, directory, _, known, requests in PLANS:
        ref = load(directory, known, meter)
        p, spec = ref["profile"], ref["spec"]
        ports = preservation.names(p, spec)
        quotas = Counter({role: preservation.quota(p, v) for role, v in ports.items()})
        for style in ("sparse", "outer"):
            if style == "sparse":
                extra = Counter()
                for _, role, count in requests:
                    extra[role] += 2*count
            else:
                _, extra = a.plan(list(ports), 1, preservation.height(p), "preservation", {"L1": 2, "H4": 3})
            entries.append(entry(f"{parity}-{style}", profile_for(ports, quotas+extra, list(map(len, p))), spec))
    for cap, x, z, right, packets in EXCHANGE:
        h = 6+cap+4*packets
        sizes = (1, 2, 2*h-5, 1)
        ports, _ = exchange.marked_ports([[1]*n for n in sizes], x, z, [])
        *_, demand = ex_recipe(cap, x, z, right, packets)
        entries.append(entry(f"exchange-{cap}", profile_for(ports, demand, sizes),
                             {"cap": cap, "mark": [x,z], "right": right, "packets": packets}))
    return {"schema": "lcl.d270.originals.v1", "entries": entries}


def preservation_rows(entry_, meter):
    parity, style = entry_["id"].split("-")
    _, directory, raw, known, requests = next(row for row in PLANS if row[0] == parity)
    source = [tuple(row) for row in load(directory, raw, meter)["rows"]]
    ref = load(directory, known, meter)
    got, exc = a.audit(source, len(source), 1, Counter(row[0] for row in source), meter.charge)
    a.require(len(source)%2 == (parity == "odd"), "both exact source parities")
    a.require(bool(exc), "actual central exceptions in retained source")
    if style == "sparse":
        rows = a.sparse(source, 1, requests, meter.charge)
    else:
        h = preservation.height(ref["profile"])
        operations, _ = a.plan(list(preservation.names(ref["profile"], ref["spec"])), 1, h,
                               "preservation", {"L1": 2, "H4": 3})
        shell, size = a.emit(operations, 1)
        rows = a.outside(source, shell, size)
    profile, spec = entry_["profile"], entry_["spec"]
    ports = preservation.names(profile, spec)
    leaves = {role: [] for role in ports}
    h = preservation.height(profile)
    demand = Counter({role: preservation.quota(profile, v) for role, v in ports.items()})
    _, later = a.audit(rows, len(rows), 1, demand, meter.charge)
    a.require(len(later)==len(exc), "all retained and only retained central exceptions")
    for role, i, _ in rows:
        leaves[role].append(h+2+i)
    labels = preservation.labels_from(profile, spec, leaves)
    return labels, {"rows": rows, "exceptions": later, "ports": ports, "source_exceptions": exc,
                    "splices": requests if style == "sparse" else []}


def local_cap(old_width, width, seed_quota):
    if width == 4:
        n = 4*seed_quota
        if seed_quota == 1:
            return [(role, i+old_width*(tag[0]=="U"), w+old_width*(tag[1]=="U"))
                    for role, tag, i, w in named.P1], n
        return [(role, i+old_width*(tag[0]=="U"), w+old_width*(tag[1]=="U"))
                for role, tag, i, w in even.raw(even.P2)], n
    reflect = old_width+width
    result = []
    for token in exchange.CAP[width].split(";"):
        tag, role, sx, sy = token.split()
        x, y = int(sx), int(sy)
        result.append((role, reflect-x if tag[0]=="U" else x, reflect-y if tag[1]=="U" else y))
    return result, width


def exchange_rows(entry_, meter):
    spec, profile = entry_["spec"], entry_["profile"]
    cap, (x,z), right, packets = spec["cap"], spec["mark"], spec["right"], spec["packets"]
    base, core_ops, core_add, cap_ops, cap_add, cap_base, demand = ex_recipe(cap, x, z, right, packets)
    source = exchange.source(6, (x,z), right, meter.charge)
    a.audit([row[:3] for row in source], len(source), 3, base, meter.charge)
    shell, size = a.emit(core_ops, 3)
    next_width = len(source)+2*size
    initial = []
    anchor = {("L3",0):(next_width-1,next_width-1),("L4",0):(2,1)}
    counters = Counter(base)
    for role, i, w, index in source:
        if (role,index) in anchor:
            index = counters[role]
            counters[role] += 1
        initial.append((role, i+size, w+size, index))
    for role,i,w in a.decode(shell,next_width):
        where = (role,0)
        index = 0 if anchor.get(where)==(i,w) else counters[role]
        counters[role] += index!=0
        initial.append((role,i,w,index))
    named.exact_rows(initial,meter.charge,True)
    a.audit([r[:3] for r in initial], next_width, 3, base+core_add, meter.charge)
    a.require(len({(r,index) for r,_,_,index in initial}) == next_width, "distinct actual terminal identities")
    state = initial
    return_carries = []
    if packets:
        state, return_carries = even.attach(state, even.P2, meter.charge)
    fresh, n = local_cap(len(state), cap, cap_base)
    cap_shell, g = a.emit(cap_ops, 3)
    f = len(state)
    top = f+2*n+2*g-1
    fresh = [(r,i+g,w+g) for r,i,w in fresh] + a.decode(cap_shell,top+1)
    joined, carries = named.append_packet(state,fresh,n+g,cap,False)
    named.exact_rows(joined,meter.charge)
    a.audit([r[:3] for r in joined], len(joined), 3, demand, meter.charge)
    ports, ends = exchange.marked_ports(profile, x, z, [])
    labels = exchange.skeleton(profile, ports, ends)
    h = exchange.height(profile)
    for role, i, w, index in joined:
        branch = ports[role]
        terminal = f"l:{branch[2:]}:{index}"
        a.require(terminal not in labels and abs(h+3+i-labels[branch])==h+w, "literal named carry")
        labels[terminal] = h+3+i
    return labels, {"rows": joined, "ports": ports, "source": source, "returning": initial, "with_packet": state,
                    "return_carries": return_carries, "cap_carries": carries, "fresh": fresh,
                    "core_shell_count": dict(core_add), "cap_shell_count": dict(cap_add)}


def endpoint_audit(entry_, lab, meter):
    p = entry_["profile"]
    records = []
    for way in (0,1):
        p0, labels = (p,lab) if way==0 else (p[::-1],{reverse(v):q for v,q in lab.items()})
        graph = original(p0)
        m = len(graph["edges"])
        a.require(m<240 and set(labels)==set(graph["vertices"]) and sorted(labels.values())==list(range(m+1)),
                  "exact frozen bijection and named order cap")
        a.require(identity(graph)==entry_["graphs"][way], "independent reversed and original identity")
        actual = [abs(labels[v]-labels[w]) for v,w in graph["edges"]]
        fold_edges = {("s:0","b:0:0"):"s:1", ("s:3","b:3:0"):"s:2"}
        folded = [abs(labels[w]-labels[fold_edges[v,w]]) if (v,w) in fold_edges else d
                  for (v,w),d in zip(graph["edges"],actual,strict=True)]
        positions = [i for i, edge in enumerate(graph["edges"]) if tuple(edge) in fold_edges]
        outer = [actual[i] for i in positions]
        wanted = outer[::-1] if entry_["id"].startswith("exchange") else outer
        a.require(len(positions)==2 and [folded[i] for i in positions]==wanted,"literal exterior preservation or exchange")
        a.require(sorted(actual)==sorted(folded)==list(range(1,m+1)), "both actual endpoint spectra")
        meter.charge(8*m)
        meter.named+=1
        a.require(meter.named<=meter.limits["named_evaluations"], "fixed checker bound")
        checked=verify_certificate(graph,labels,expected_graph_digest=entry_["graphs"][way])
        a.require(checked["valid"] and checked["edge_differences"]==actual, "unchanged checker")
        records.append({"labels": labels, "actual": actual, "folded": folded, "graph": entry_["graphs"][way]})
    return records
