"""Independent standard-library audit of retained D276 evidence."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter, process_time

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
REPAIR = HERE / "repair-001"
SCIENCE = REPAIR / "science-001"
HOSTS = tuple(t + str(k) for k in range(1, 5) for t in "LH")
TOTAL = Counter()
START_CPU, START_WALL = process_time(), perf_counter()


def require(test, reason):
    if not test:
        raise ValueError(reason)


def raw_file(p):
    size = p.stat().st_size
    TOTAL["reads"] += 1
    TOTAL["input_bytes"] += size
    require(TOTAL["input_bytes"] <= 12 * 1024**2, "archive audit input reserve")
    require(process_time() - START_CPU <= 10, "archive audit CPU reserve")
    raw = p.read_bytes()
    sha = sha256(raw).hexdigest()
    require(len(raw) == size, f"stable length {p.name}")
    return raw, sha


def read(p, seal=None):
    raw, sha = raw_file(p)
    size = len(raw)
    if seal is not None:
        require(size == seal["bytes"] and sha == seal["sha256"], f"sealed bytes {p.name}")
        TOTAL["checked_seals"] += 1
    return json.loads(raw), sha


def profile_graph(profile):
    spine = [f"s:{s}" for s in range(4)]
    roles = {v: {"kind": "spine", "section": s} for s, v in enumerate(spine)}
    edges = [[spine[s], spine[s+1]] for s in range(3)]
    for s, side in enumerate(profile):
        for b, quota in enumerate(side):
            branch = f"b:{s}:{b}"
            roles[branch] = {"kind": "branch", "section": s, "branch": b}
            edges.append([spine[s], branch])
            for i in range(quota):
                leaf = f"l:{s}:{b}:{i}"
                roles[leaf] = {"kind": "leaf", "section": s, "branch": b, "leaf": i}
                edges.append([branch, leaf])
    basis = {"profile": profile, "spine": spine, "roles": roles,
             "vertices": sorted(roles), "edges": sorted(sorted(e) for e in edges)}
    digest = sha256(json.dumps(basis, separators=(",", ":"), sort_keys=True).encode()).hexdigest()
    return roles, edges, digest


def reflected_masks(width):
    return (
        {("L", x) for x in (*range(width), width+2) if x != 2} |
        {("U", x) for x in range(-2, width-2)},
        {("L", y) for y in (*range(width-4), width-3) if y != 1} |
        {("U", y) for y in range(-2, width+2)},
    )


def prefix(width, shift, c, alphabet):
    if not 3 <= c <= width-4:
        return None
    high, low = ("L", "U") if shift >= 0 else ("U", "L")
    scheduled = {(high, y) for y in range(c, c+abs(shift))}
    outstanding = {(low, y) for y in range(c-abs(shift), c)}
    old = {p for p in alphabet if p[1] < c}
    if scheduled <= alphabet and outstanding <= old:
        return old - outstanding | scheduled
    return None


def full(rows, context):
    f = len(rows)
    require(sorted(i for _, i, _, _ in rows) == sorted(w for _, _, w, _ in rows) == list(range(f)),
            f"{context} raw full palettes")
    counts = Counter()
    for role, i, w, index in rows:
        k = int(role[1:])
        require(type(i) is type(w) is type(index) is int, f"{context} exact integers")
        require(w-i == 3-k if role[0] == "L" else i+w == f-1-k, f"{context} raw full row")
        counts[role] += 1
    for role, q in counts.items():
        require(sorted(j for h, _, _, j in rows if h == role) == list(range(q)), f"{context} indices")
    return counts


def carries(old, new, inherited, width, context):
    present = {tuple(r) for r in new}
    reserved = {("L3", 0), ("L4", 0)}
    count = 0
    for role, i, w, index in old:
        target = role[0]+str(int(role[1:])+4)
        if (role, index) in reserved:
            same = [row for row in inherited if (row[0], row[3]) == (target, index)]
            require(len(same) == 1 and tuple(same[0]) in present, f"{context} same-parent replacement")
            TOTAL["replacement_identities"] += 1
        else:
            require((target, i+width, w+width-4, index) in present, f"{context} ordinary carry")
            count += 1
    require(len(inherited) == 2, f"{context} exactly two replacements")
    TOTAL["ordinary_carries"] += count


def section_reversal(labels):
    result = {}
    for name, label in labels.items():
        pieces = name.split(":")
        pieces[1] = str(3-int(pieces[1]))
        result[":".join(pieces)] = label
    return result


def certificate(entry, cert):
    key, n, q = entry["id"], entry["n"], entry["quota"]
    rows, marks = cert["reflected"], cert["marks"]
    ins, outs = reflected_masks(n)
    require(len(rows) == 2*n and {(t[0], x) for _, t, x, _ in rows} == ins
            and {(t[1], y) for _, t, _, y in rows} == outs, f"{key} reflected palettes")
    host_counts = Counter(h for h, *_ in rows) + Counter({"L3": 1, "L4": 1})
    require(host_counts == Counter(dict(zip(HOSTS, q))) + Counter({"L7": 1, "L8": 1}), f"{key} reflected counts")
    old, returned, final = (cert[field] for field in ("incoming", "returned", "final"))
    require(len(old) == 11 and len(returned) == 11+2*n and len(final) == len(returned)+8, f"{key} stage widths")
    reference = len(returned)-4
    decoded = set()
    for h, tags, x, y in rows:
        d = int(h[1:])-3
        require((tags[0] != tags[1]) == h.startswith("H"), f"{key} reflected tags")
        require(y-x == (d if tags[1] == "U" else -d), f"{key} reflected signed equation")
        i, w = ((reference-u if t == "U" else u) for t, u in zip(tags, (x, y)))
        decoded.add((h, i, w))
    decoded |= {("L3", len(returned)-1, len(returned)-1), ("L4", 2, 1)}
    prior = {(role[0]+str(int(role[1:])+4), i+n, w+n-4)
             for role, i, w, j in old if (role, j) not in {("L3", 0), ("L4", 0)}}
    require(len(decoded) == 2*n+2 and not decoded & prior, f"{key} exact incoming complement")
    require(decoded | prior == {tuple(x[:3]) for x in returned}, f"{key} decoded actual packet")
    for r in (old, returned):
        full(r, key)
        require(["L3", len(r)-1, len(r)-1, 0] in r and ["L4", 2, 1, 0] in r, f"{key} named outgoing anchors")
    carries(old, returned, cert["return_replacements"], n, key)
    carries(returned, final, cert["cap_replacements"], 4, key)
    final_counts = full(final, key)
    all_marks = {}
    for s in (-1, 0, 1, 2):
        for c in range(3, n-3):
            usable = prefix(n, s, c, outs)
            if usable is not None and {(t[1], y) for _, t, x, y in rows if x < c} == usable:
                all_marks[str(s)] = c
                break
    require(marks == all_marks, f"{key} actual available marks")
    if entry["mark"] is not None:
        s = str(3-int(entry["mark"][1:]))
        require(s in marks and marks[s] in entry["cuts"], f"{key} mandatory mark")
        TOTAL["required_marks"] += 1
    h = 14
    x, y = 2, 12
    ports = {"L2": "b:0:0", "L12": "b:3:0", "H2": "b:1:0", "L10": "b:1:1"}
    free = [k for k in range(1, 14) if k not in (2, 10, 12)]
    right = ["H12", "L15", "L16"] + [t+str(k) for k in free for t in "LH"]
    ports.update({r: f"b:2:{j}" for j, r in enumerate(right)})
    require(entry["packet_ports"] == {r: ports[r[0]+str(int(r[1:])+4)] for r in HOSTS}, f"{key} frozen physical ports")
    profile = entry["profile"]
    counts = {role: profile[int(port.split(":")[1])][int(port.split(":")[2])]
              for role, port in ports.items()}
    require(final_counts == counts, f"{key} final actual quotas")
    labels, m = cert["labelings"][0]["labels"], len(final)+30
    require([labels[f"s:{k}"] for k in range(4)] == [m-10, 0, m, 14], f"{key} actual spine")
    for role, port in ports.items():
        k = int(role[1:])
        require(labels[port] == (k if role[0] == "L" else m-k), f"{key} actual role label")
    for role, i, w, j in final:
        parent = ports[role]
        name = f"l:{parent[2:]}:{j}"
        require(labels[name] == h+3+i and abs(labels[name]-labels[parent]) == h+w, f"{key} exact named edge index")
    for reverse, record in enumerate(cert["labelings"]):
        expected = profile[::-1] if reverse else profile
        named, incidences, digest = profile_graph(expected)
        alloc = record["labels"]
        target = list(range(1, m+1))
        require(record["graph"] == entry["graphs"][reverse] == digest, f"{key} independent frozen graph digest")
        require(set(alloc) == set(named) and sorted(alloc.values()) == list(range(m+1)), f"{key} exact named vertex bijection")
        if reverse:
            require(alloc == section_reversal(labels), f"{key} literal reversal")
        detached = {"b:0:0": "s:1", "b:3:0": "s:2"}
        actual = [abs(alloc[a]-alloc[b]) for a, b in incidences]
        folded = [abs(alloc[detached.get(b, a)]-alloc[b]) for a, b in incidences]
        require(sorted(actual) == sorted(folded) == target
                and record["actual"] == actual and record["folded"] == folded, f"{key} exact endpoint spectra")
        swaps = sorted((a, b) for a, b in zip(actual, folded) if a != b)
        require(swaps == [(x, m-y), (m-y, x)], f"{key} exterior exchange")
        TOTAL["named_allocations"] += 1
        TOTAL["original_differences"] += m
        TOTAL["folded_differences"] += m
    TOTAL["positive_certificates"] += 1
    TOTAL["reflected_rows"] += len(rows)
    TOTAL["final_rows"] += len(final)
    TOTAL["actual_marks"] += len(marks)


TYPES = {
    "OOOOEEEE": 35,
    "OOEEOEOE": 89,
    "OEOEOEOE": 34,
    "EEEEOEOE": 59,
}
PARITY_WORDS = {tuple(sorted("".join(sorted(k[i:i+2])) for i in range(0, 8, 2))): v for k, v in TYPES.items()}
STATES = (-1, 0, 1, 2)
ALTERNATE = {
    "11142241": (),
    "11322223": (1,),
    "12312124": (1,),
    "11412232": (-1, 0),
    "11322241": (-1, 0),
}
EXCLUDED = {"11,14,14,22", "11,14,22,23", "11,22,23,23", "12,12,13,24"}


def physical(q):
    return ",".join(sorted("".join(map(str, sorted(q[i:i+2]))) for i in range(0, 8, 2)))


def shifts(q):
    return sorted({2-i//2 for i, quota in enumerate(q) if quota > 2})


def named_entry(key, quota, digests=None):
    profile = [[1], [1, 1], [1]*23, [1]]
    right_indices = [i for i in range(1, 14) if i not in (2, 10, 12)]
    named_ports = {}
    for host, q in zip(HOSTS, quota, strict=True):
        offset = int(host[1:])+4
        index = 3+2*right_indices.index(offset)+(host[0]=="H")
        profile[2][index] = q
        named_ports[host] = f"b:2:{index}"
    identity = [profile_graph(p)[2] for p in (profile, profile[::-1])]
    if digests is not None:
        require(identity == digests, f"{key} independent frozen graph pair")
    return {"id":key, "n":sum(quota)//2, "quota":list(quota), "mark":None,
            "packet_ports":named_ports, "profile":profile, "graphs":identity}


def complete_marks(rows, n):
    outputs = reflected_masks(n)[1]
    expected = {}
    for s in STATES:
        indices = []
        for cut in range(3, n-3):
            used = {(tag[1], y) for _, tag, x, y in rows if x<cut}
            if prefix(n,s,cut,outputs)==used:
                indices.append(cut)
        if indices:
            expected[str(s)] = indices
    return expected


def verify_certificate(entry, cert, demand, archived_full=None):
    require(entry["id"] == cert["id"] or entry["id"].startswith("retained-") or
            cert["id"] == "".join(map(str,entry["quota"])), f"{entry['id']} certificate id")
    certificate(entry, cert)
    marks = complete_marks(cert["reflected"],entry["n"])
    require({str(s) for s in demand} <= marks.keys(), f"{entry['id']} simultaneous required marks")
    if archived_full is not None:
        require(marks == archived_full, f"{entry['id']} complete archived cut sets")
    TOTAL["required_marks"] += len(demand)
    TOTAL["actual_cut_instances"] += sum(map(len, marks.values()))


def independently_frozen(roster):
    masks = {}
    for n in range(6, 15):
        ins, outs = reflected_masks(n)
        by_mark={}
        for s in STATES:
            by_mark[str(s)] = {}
            for cut in range(3,n-3):
                p = prefix(n,s,cut,outs)
                if p is not None:
                    by_mark[str(s)][str(cut)] = sorted(map(list,p))
        masks[str(n)] = [sorted(map(list,ins)), sorted(map(list,outs)), by_mark]
    require(roster["masks"] == masks, "all frozen labelled masks and prefix cuts")
    groups = {}
    for q in product((1,2,3,4),repeat=8):
        if min(q)>2 or sum(q[1::2])%2 or sum((j//2-2)*v for j,v in enumerate(q))%2:
            continue
        types = tuple(sorted("".join(sorted("O" if v%2 else "E" for v in q[j:j+2])) for j in range(0,8,2)))
        if types in PARITY_WORDS:
            groups.setdefault(physical(q),set()).add("".join(map(str,q)))
    require(len(groups)==217 and sum(map(len,groups.values()))==6630, "independent normalized census")
    require(set(groups)==roster["physical"].keys()
            and all(entries==set(roster["physical"][p]) and len(entries)==len(roster["physical"][p])
                    for p,entries in groups.items()), "exact frozen grouping, all orientations")
    union = set().union(*groups.values())
    require(len(union)==6630 and union==roster["graphs"].keys(), "all frozen graph keys")
    no_tuple = set()
    count_types = Counter()
    for p, codes in groups.items():
        types = tuple(sorted("".join(sorted("O" if int(v)%2 else "E" for v in pair)) for pair in p.split(",")))
        count_types[types] += 1
        for text in codes:
            q = tuple(map(int,text))
            record=roster["graphs"][text]
            require(record["required"] == shifts(q), f"{text} exact frozen required marks")
            named_entry(text,q,record["digests"])
            if not nested(q,masks):
                no_tuple.add(text)
        TOTAL["frozen_physical_groups"]+=1
    TOTAL["frozen_ordered_placements"] += len(union)
    TOTAL["frozen_graph_digests"] += 2*len(union)
    TOTAL["frozen_absent_ordered_tuples"] += len(no_tuple)
    require(count_types==PARITY_WORDS, "exact four physical parity censuses")
    return groups, no_tuple


def nested(q, masks):
    n = sum(q)//2
    grid = masks[str(n)][2]
    choices = [[(int(cut),frozenset(map(tuple,points))) for cut,points in grid[str(s)].items()] for s in shifts(q)]
    for tuple_choice in product(*choices):
        chain=sorted(tuple_choice,key=lambda x:x[0])
        if all(a[0]<b[0] and a[1]<=b[1] for a,b in zip(chain,chain[1:])):
            return True
    return False


def verify_admission(folder, archive, freeze, originals):
    admission,_=read(folder/"admission.json")
    require(admission["mode"]==archive["mode"] and admission["freeze"]==freeze
            and admission["originals"]==originals and admission["pid"]==archive["worker_pid"]
            and admission["member"] == {"reported_assigned":1, "pids":[archive["worker_pid"]]},
            f"{folder} actual native admission and membership")


def verify_archive(path, mode, freeze, originals):
    archive, digest = read(path/"archive.json")
    require(archive["freeze"]==freeze and archive["mode"]==mode
            and archive["status"]=="PASS" and not archive["timed_out"], f"{path} exact phase archive")
    if mode=="stale":
        require(archive["exit"]!=0 and not (path/"admission.json").exists()
                and "source identity" in archive["stderr"], "stale exact preadmission refusal")
        failed,_=read(path/"failure.json")
        require(failed["status"]=="FAILED" and "source identity" in failed["error"], "sealed stale failure classification")
        return archive,digest,None
    verify_admission(path,archive,freeze,originals)
    if mode=="interrupted":
        candidate,candidate_sha=read(path/"unsealed.json")
        require(candidate=={"state":"raw-only","promoted":False} and candidate_sha==archive["candidate"]
                and archive["killed"] and archive["exit"]!=0
                and not (path/"receipt.json").exists(),"interrupted exact raw preservation without promotion")
        TOTAL["checked_seals"] += 1
        return archive,digest,None
    receipt, receipt_sha=read(path/"receipt.json")
    require(receipt_sha==archive["receipt"] and receipt["freeze"]==freeze
            and receipt["status"]=="PASS" and archive["exit"]==0 and not archive["killed"], "completed receipt binding")
    require(len(receipt["commit_bytes"])==2 and all(0<x<=512*1024**2 for x in receipt["commit_bytes"]),
            "bounded native peaks")
    TOTAL["checked_seals"] += 1
    return archive,digest,receipt


def verify_lifetime(folder, name, phase, archives, freeze):
    lifetime,_=read(folder/name)
    require(lifetime["phase"]==phase and lifetime["schema"]=="lcl.d276.lifetime.v1",
            "watchdog lifetime identity")
    commands=lifetime["commands"]
    if phase=="prepare":
        require([r["mode"] for r in commands]==["freeze","fixed","stale","interrupted","qualify"],
                "exact preparation stages")
        require(commands[0]["stdout"].strip()==freeze and commands[0]["exit"]==commands[-1]["exit"]==0,
                "actual witnessed freeze and qualifier")
    else:
        require(len(commands)==1 and commands[0]["mode"]=="science",
                "exact single recorded science worker")
    for obj in commands:
        mode=obj["mode"]
        if mode in archives:
            require(obj==archives[mode], f"{phase} archive identity")
    return {"foreground_seconds":lifetime["seconds"],"children_CPU_seconds":sum(r["cpu_seconds"] for r in commands)}


def verify_bound_source(record, repaired):
    aliases = {
        "accepted-d275": PROJECT/"evidence/validation/D275_MIXED_PACKETS/FREEZE.json",
        "accepted-d267": PROJECT/"evidence/validation/D267_EVEN_PACKETS/FREEZE_002.json",
        "registration": HERE/"REGISTRATION.md", "discovery":HERE/"DISCOVERY.md",
        "watchdog": PROJECT/"research/d276_adaptive_mixed_packets/launch.ps1",
        "constructive":HERE/"CROSSWALK.json", "four-mark":HERE/"CROSSWALK_ADDENDUM.json",
        "four-mark-mixed":HERE/"CROSSWALK_B.json", "four-mark-six-even":HERE/"CROSSWALK_D.json",
        "late":HERE/"CROSSWALK_D_LATE.json", "scope-correction":HERE/"RELEASE_SCOPE.md",
    }
    previous_names = {"launch.ps1", "run.py", "coverage.py"}
    for key, seal in record["source"].items():
        p=aliases.get(key,PROJECT/key)
        if not repaired and p.name in previous_names and p.parent.name=="d276_adaptive_mixed_packets":
            p=HERE/"preflight-sources"/p.name
        content,digest=raw_file(p)
        require(len(content)==seal["bytes"] and digest==seal["sha256"],f"bound source exact bytes {key}")
        TOTAL["source_bindings"]+=1


def verify_fixed(folder, freeze, roster, original_hash):
    qualifier,_=read(folder/"QUALIFIED.json")
    lifecycle={}
    for name, mode in (("fixed-001","fixed"),("stale-001","stale"),("interrupted-001","interrupted")):
        archive,digest,receipt=verify_archive(folder/name,mode,freeze,original_hash)
        lifecycle[mode]=archive
        require(qualifier["fixtures" if mode=="fixed" else name]==digest,"qualifier archive seal")
        TOTAL["checked_seals"]+=1
        if mode=="fixed":
            initial=TOTAL["named_allocations"]
            require(receipt["fixtures"]==(14 if folder==HERE else 6) and receipt["science_nodes"]==0,
                    "fixed-only fixture scope")
            for k, seal in receipt["records"].items():
                obj,_=read(folder/name/(k+".json"),seal)
                if k=="fixtures":
                    continue
                if k in roster["fixtures"]:
                    e=roster["fixtures"][k]
                    desired=STATES
                else:
                    code=k.split("-")[-1]
                    q=tuple(map(int,code))
                    e=named_entry(code,q,roster["graphs"][code]["digests"])
                    desired=ALTERNATE[code] if k.startswith("alternate-") else shifts(q)
                    if k.startswith("alternate-"):
                        require(physical(q) in EXCLUDED, f"{code} alternate physical identity")
                        TOTAL[f"alternate:{physical(q)}"] += 1
                verify_certificate(e,obj,desired)
            require(TOTAL["named_allocations"]-initial==receipt["named_evaluations"], "fixed recorded checker calls")
    return verify_lifetime(folder,"prepare-lifetime.json","prepare",lifecycle,freeze)


def main():
    roster, identity = read(HERE/"ORIGINALS.json")
    repaired, repaired_identity=read(REPAIR/"ORIGINALS.json")
    require(identity==repaired_identity and roster==repaired, "unchanged 6630 named originals through repair")
    first, first_sha=read(HERE/"FREEZE.json")
    second, second_sha=read(REPAIR/"FREEZE.json")
    require(first["originals"]==second["originals"]==identity and first["config"]==second["config"],
            "both exact frozen originals and unchanged configuration")
    verify_bound_source(first,False)
    verify_bound_source(second,True)
    groups, absent=independently_frozen(roster)
    timings={"first_preparation":verify_fixed(HERE,first_sha,roster,identity),
             "repair_preparation":verify_fixed(REPAIR,second_sha,roster,identity)}
    archive, _, receipt=verify_archive(SCIENCE,"science",second_sha,identity)
    _, receipt_sha=read(SCIENCE/"receipt.json")
    timings["science"]=verify_lifetime(REPAIR,"science-lifetime.json","science",{"science":archive},second_sha)
    old=PROJECT/"evidence/validation/D275_MIXED_PACKETS/science-001"
    accepted, accepted_sha=read(old/"receipt.json")
    require(accepted_sha=="454b10d0e47fc0bae0a120a6d5c83d116d63776a95c23fc2ec3aa53b9ecae866",
            "accepted D275 receipt identity")
    constructive={}
    for name in ("CROSSWALK_D_LATE.json","CROSSWALK_D.json","CROSSWALK_B.json","CROSSWALK_ADDENDUM.json","CROSSWALK.json"):
        supplied,_=read(HERE/name)
        constructive.update(supplied["physical"])
    matrix, nodes, visits, ordered, exclusions=Counter(),Counter(),Counter(),Counter(),Counter()
    require(receipt["physical"].keys()==groups.keys()
            and {case["case"] for case in receipt["physical"].values()}==receipt["records"].keys(),
            "all 217 physical dispositions bound to exact sealed cases")
    initial=TOTAL["named_allocations"]
    for key, link in receipt["physical"].items():
        stem,state=link["case"],link["status"]
        r,_=read(SCIENCE/"cases"/(stem+".json"),receipt["records"][stem])
        require(r["physical"]==key and r["status"]==state and r["ordered"].keys()==groups[key],
                f"{key} exact ordered case dispositions")
        matrix[state]+=1
        for token, entry in r["ordered"].items():
            status=entry["status"]
            ordered[status]+=1
            if status=="ABSENT_JOINT_CUT":
                require(token in absent, f"{token} independent cut obstruction")
            if status=="HIGH_COUNT":
                q=tuple(map(int,token))
                require(sum(q[1::2])<4+2*max(0,*shifts(q)),f"{token} independent high count obstruction")
            for name in ("primary","corroboration"):
                k=name+"_nodes"
                if k in entry:
                    nodes[name]+=entry[k]
                    visits[name]+=1
                    require(0<=entry[k]<=(250000 if name=="primary" else 500000),f"{token} ordered node cap")
        supplier=r["supplier"]
        if supplier is None:
            require(key in EXCLUDED and state=="MARKED_ROUTE_EXCLUDED" and groups[key] <= absent
                    and all(o["status"]=="ABSENT_JOINT_CUT" for o in r["ordered"].values())
                    and TOTAL[f"alternate:{key}"]>0,f"{key} no nested tuple, separate alternate fixed evidence")
            exclusions[key]=len(groups[key])
            continue
        q=supplier["quota"]
        token="".join(map(str,q))
        require(token in groups[key] and token not in absent,f"{key} adaptive supplied orientation")
        row,_=read(SCIENCE/"cases"/(stem+"-raw.json"),supplier["raw"])
        require(row["quota"]==q and row["provenance"]==supplier["source"],f"{key} raw identity")
        if key in constructive:
            seed=constructive[key]
            require(state=="CONSTRUCTIVE_SUPPLIED" and q==seed["quota"]
                    and supplier["source"]==seed["trace"] and row["rows"]==seed["rows"]
                    and r["ordered"][token]["status"]=="CONSTRUCTIVE_WITNESS",
                    f"{key} actual selected constructive crosswalk source")
        else:
            require(state=="DISCOVERED_SUPPLIED" and supplier["source"]==["D276-exact-primary",token]
                    and r["ordered"][token]["status"]=="POSITIVE",f"{key} exact discovery source")
        if supplier["retained_D275"] is not None:
            k=supplier["retained_D275"]
            require(supplier["source"]==["D275:"+k] and supplier["certificate"] is None,
                    "retained accepted prior certificate without new checker")
            retained,_=read(old/"cases"/(k+".json"),accepted["records"][k])
            cert=retained["certificate"]
            if "raw" in retained:
                old_rows,_=read(old/"cases"/(k+"-raw.json"),retained["raw"])
                require(old_rows["rows"]==cert["reflected"],"retained raw accepted origin")
            e=named_entry("retained-"+k,q,roster["graphs"][token]["digests"])
            TOTAL["retained_D275_certificates"]+=1
        else:
            cert=supplier["certificate"]
            e=named_entry(token,q,roster["graphs"][token]["digests"])
        require(row["rows"]==cert["reflected"],f"{key} raw-to-named certificate")
        verify_certificate(e,cert,shifts(q),supplier["marks"])
    require(exclusions.keys()==EXCLUDED,"exact four excluded joint-mark physical groups")
    TOTAL["marked_route_excluded_ordered"] += sum(exclusions.values())
    require(TOTAL["named_allocations"]-initial-2*TOTAL["retained_D275_certificates"]==receipt["named_evaluations"],
            "recorded scientific and constructive checker calls")
    require({k:nodes[k] for k in receipt["nodes"]}==receipt["nodes"] and
            {k:visits[k] for k in receipt["visits"]}==receipt["visits"],"closed exact scientific counters")
    result={"schema":"lcl.d276.archive-audit.v1","status":"PASS","counts":dict(TOTAL),
            "physical_statuses":dict(matrix),"ordered_statuses":dict(ordered),"excluded":dict(exclusions),
            "nodes":receipt["nodes"],"visits":receipt["visits"],"science_receipt_sha256":receipt_sha,
            "freeze_sha256":[first_sha,second_sha],"frozen_originals_sha256":identity,"lifetime":timings,
            "process_cpu_seconds":process_time()-START_CPU,"elapsed_wall_seconds":perf_counter()-START_WALL,
            "objective":"Independent archived arithmetic, no project checker or solver invoked"}
    require(result["process_cpu_seconds"]<=12,"archive audit final CPU reserve")
    with (HERE/"ARCHIVE_AUDIT.json").open("x",encoding="utf-8",newline="\n") as output:
        json.dump(result,output,indent=2)
        output.write("\n")
    print(json.dumps(result,separators=(",",":")))


if __name__=="__main__":
    main()