"""Construct the actual names from independently frozen packet selections."""

from collections import Counter

from research.d253_size_six_cap import named
from research.d259_small_return import core, packets
from research.d263_balanced_pair.fixed import verify_named

from . import construct as m, suppliers


def normalization(pairs):
    base = min(q for pair in pairs for q in pair) - 2
    normalized = [tuple(sorted(min(q-base,6) for q in pair)) for pair in pairs]
    return base, "".join(sorted(m.PAIR_CODE[pair] for pair in normalized))


def choose(entry, menu, charge):
    groups = entry["sides"]
    pairs = [pair for side in ("1","2") for pair in groups.get(side, [])]
    kind = entry["kind"]
    if kind == "mixed":
        block = (("L2","LL",0,1), ("L4","LL",1,0), ("L3","UU",0,0), ("L3","UU",1,1))
        rows = suppliers.steps(suppliers.D235, ((0,block),), charge)
        base, label = 0, "mixed"
    else:
        require_even_pairs(groups)
        base, label = normalization([p["values"] for p in pairs])
        if kind == "S1":
            rows, _, _ = suppliers.parity(suppliers.D235, charge, priority=(1,))
        elif label == "AAAA":
            rows = m.P2
        else:
            rows = tuple(menu[label]["rows"])
    seed = rows
    quotas = m.quotas(rows)
    available = list(pairs)
    by_host, normal = {}, {}
    for k, h in enumerate(m.HOSTS[::2]):
        pair = tuple(sorted(quotas[2*k:2*k+2]))
        match = next(p for p in available if tuple(sorted(
            p["values"] if kind == "mixed" else (min(q-base,6) for q in p["values"]))) == pair)
        available.remove(match)
        tag_hosts = m.HOSTS[2*k:2*k+2]
        physical = sorted(zip(match["values"], match["names"], strict=True))
        for port, (q, name) in zip(sorted(tag_hosts,key=lambda b: quotas[m.HOSTS.index(b)]), physical, strict=True):
            by_host[port] = name
            normal[port] = q-base
    m.require(not available, "all actual physical pairs assigned")
    for h, q in zip(m.HOSTS, quotas, strict=True):
        rows = suppliers.steps(rows, (suppliers.operation(h),)*((normal[h]-q)//2), charge)
    m.check(rows, charge, tuple(normal[h] for h in m.HOSTS))
    for _ in range(base//2):
        rows = m.common(rows, charge)
    m.check(rows, charge, tuple(normal[h]+base for h in m.HOSTS))
    return rows, by_host, {"key":label,"seed":seed,"normalized_demands":normal,"common":base}


def require_even_pairs(groups):
    for group in groups.values():
        all_values = sorted(q for p in group for q in p["values"])
        m.require(all(type(q) is int and q > 0 and q % 2 == 0 for q in all_values),
                  "positive even physical selection")
        pairs = Counter(tuple(sorted(p["values"])) for p in group)
        m.require(pairs == Counter(zip(all_values[::2],all_values[1::2],strict=True)),
                  "adaptive adjacent pairing on each actual side")


def join_names(names, fresh, width=4):
    shifted = {named.shift(h,width):name for h, name in names.items()}
    m.require(not (shifted.keys() & fresh.keys()), "no numerical host collision")
    combined = shifted | fresh
    m.require(len(set(combined.values())) == len(combined), "no physical branch collision")
    return combined


def verify(entry, menu, meter):
    profile, g = entry["profile"], entry["g"]
    charge = meter.charge
    if g == 6:
        before = named.core_seed(profile[3][0])
    else:
        seed, i, w = core.seed("unit",charge)
        before = core.exterior(seed,i,w,profile[3][0],charge)
    names = entry["core"]
    rows = before
    returns = []
    for group in entry["groups"]:
        packet, actual, evidence = choose(group, menu, charge)
        previous = rows
        rows, log = m.attach(previous, packet, charge, mixed=group["kind"] == "mixed")
        names = join_names(names, actual)
        m.require(all(actual[h].split(":")[1] == actual["H"+h[1:]].split(":")[1]
                      for h in m.HOSTS[::2]), "same-side actual pairs")
        returns.append({"source":evidence,"actual_ports":actual,"packet":packet,"before_width":len(previous),
                        "rows":rows,"designations":log})
    pre_cap = rows
    rows, carries = packets.attach(rows, list(named.P1), 4, False, charge)
    names = join_names(names, entry["cap"])
    above = (profile[0][0]-1)//2
    size = len(rows)
    final = [(h,x+above,y+above,e) for h,x,y,e in rows]
    final.extend(("L3",x,x,j+1) for j,x in enumerate((*range(above),*range(size+above,size+2*above))))
    named.exact_rows(final,charge)
    named_roster = verify_named(profile,names,final,entry["identities"],400,meter)
    return {"id":entry["id"],"core":before,"returns":returns,"pre_cap":pre_cap,"cap_replacements":carries,
            "final":final,"names":names,"named":named_roster}
