"""D428 exact marked transition freeze and retained-history gate. No seed traversal."""
from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from d422_inputs import base_graph, encode, require, write
from lcl.verify import _check_graph, verify_certificate

VALIDATION = ROOT / "evidence/validation"
DOC = VALIDATION / "D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE"
ALLOC = ROOT / "runs/d428-nqls-a928"
FROZEN = ALLOC / "FROZEN.json"
PUBLIC = DOC / "FROZEN.json"
AUTHORITY = "1d45d800ea79578b2ed91660bd49f4e7aa7e0bde"
LIVE = "b06615f97ccc68e27c51bf8fe4c2d99d93f14776"
PURPOSE = "D428 exact marked NQLS transition roster"
FIXTURE = "D428 disposable fixture"
D419 = "D419_GROWTH_CIRCULATION"
D420 = "D420_JOINT_QUOTA_GROWTH"
D362 = "D362_LAYERED_AFFINE_QUOTA_SELECTION"
D415 = "D415_GENERAL_JOINT_COMPATIBILITY"
R05 = "A7_CPS_R05_RETAINED_EVIDENCE"
ARCHIVES = {
    D419: (686, "70d4ec117e6933b3dcf413df6b5073518e9cc3b5334acc3e4ad3b526447916c9"),
    D420: (2581, "493b1a62b9d026711175939f3df16d509ec7b4352ce292774033304e3964820a"),
    R05: (7, "93317bf275ff60b7251d7b2312685fdc638a8b8e80dc67e38f75523328d2033d"),
}
MENU = {
    "S": "independent auxiliary seed supply before colored comparison",
    "P": "disjoint physical host pure pairs, exact current payroll and declared layers",
    "N": "disjoint colored zero-kernel subsets for actual support layers",
    "G": "physical child insertion with exact parent pullback and fixed old orders",
    "PROJECTION": "delete actual added marked host and its pendant objects from child layout",
}


def raw_sha(raw):
    return sha256(raw).hexdigest()


def sha(path):
    return raw_sha(path.read_bytes())


def digest(value):
    return raw_sha(encode(value))


def load(path):
    return json.loads(path.read_bytes())


def git(*args, data=None):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT, input=data)


def git_blob(raw):
    return sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def read_bound(paths):
    specs = [f"{AUTHORITY}:{p}" for p in paths]
    raw = git("cat-file", "--batch", data=("\n".join(specs) + "\n").encode())
    out, offset = {}, 0
    for path in paths:
        end = raw.index(b"\n", offset)
        oid, kind, size = raw[offset:end].decode().split()
        length = int(size)
        offset = end + 1
        buf = raw[offset:offset+length]
        require(kind == "blob" and git_blob(buf) == oid and raw[offset+length:offset+length+1] == b"\n",
                f"Unbound historical byte identity: {path}")
        out[path] = buf
        offset += length + 1
    require(offset == len(raw), "Unexpected trailing historical readback")
    return out


def record(path, raw):
    return dict(path=path, git_blob=git_blob(raw), sha256=raw_sha(raw), bytes=len(raw))


def path_to(directory, filename):
    return f"evidence/validation/{directory}/{filename}"


def track_manifest(directory, suffixes, extra=()):
    manifest_path = path_to(directory, "MANIFEST.json")
    selected = [path_to(directory,n) for n in suffixes]
    retrieved = read_bound([manifest_path, *selected, *extra])
    manifest = json.loads(retrieved[manifest_path])
    listing = manifest.get("files", manifest.get("artifacts"))
    if isinstance(listing, list):
        listing = {r["path"]:r for r in listing}
    artifact_records = {}
    for p in selected:
        current = record(p,retrieved[p])
        item = listing[p]
        require(all(item[k] == current[k] for k in ("sha256","git_blob","bytes")), f"Manifest bytes differ: {p}")
        artifact_records[p] = current
    for p in extra:
        artifact_records[p] = record(p,retrieved[p])
    return ({n:retrieved[path_to(directory,n)] for n in suffixes},
            dict(manifest=record(manifest_path,retrieved[manifest_path]), artifacts=artifact_records))


def literal_graph(graph):
    normalized = base_graph(graph["vertices"], graph["edges"])
    check = _check_graph(normalized)
    require(check["valid"], f"Invalid actual named tree: {check['errors']}")
    return normalized, check["graph_digest"]


def links(graph):
    adjacency = {v:set() for v in graph["vertices"]}
    for u,v in graph["edges"]:
        adjacency[u].add(v)
        adjacency[v].add(u)
    return adjacency


def colored_type(graph, colors):
    """Exact marked colored-tree comparison via all roots, small frozen cores only."""
    adjacency = links(graph)

    def rooted(v, parent):
        return colors.get(v,0), tuple(sorted(rooted(u,v) for u in adjacency[v] if u!=parent))

    return min(rooted(root,None) for root in adjacency)


def frozen_spine(core):
    adjacency = links(core)
    interior = {v for v,ns in adjacency.items() if len(ns)>1}
    if not interior:
        return core["vertices"]
    first = min(v for v in interior if len(adjacency[v]&interior)<=1)
    path = [first]
    while True:
        nexts = adjacency[path[-1]] & (interior-set(path))
        if not nexts:
            return path
        [next_vertex] = nexts
        path.append(next_vertex)


def operand(core, order, baseline, *, sheet="full", max_seeds=4):
    core, core_id = literal_graph(core)
    support = sorted(order)
    require(set(order) <= set(core["vertices"]) and len(set(order))==len(order) and
            set(baseline)==set(core["vertices"]) and {v for v in baseline if baseline[v]}>set() and
            set(support)=={v for v in baseline if baseline[v]}, "Altered marked support/order")
    a = [0]*len(order)
    if sheet == "shifted":
        require(len(order)==3,"Only the issued three-arm shifted sheet is available")
        a[0] = 1
    p = [1]*len(order)
    layers = [order[j:] for j in range(len(order))]
    directions = [{v:2*p[j]*int(v in s) for v in core["vertices"]} for j,s in enumerate(layers)]
    constant = {v:baseline[v]+2*sum(a[j] for j,s in enumerate(layers) if v in s) for v in core["vertices"]}
    payroll = {v:constant[v]+sum(d[v] for d in directions) for v in core["vertices"]}
    token_hosts = {f"leaf:{v}:{i:02}":v for v in core["vertices"] for i in range(1,payroll[v]+1)}
    graph, graph_id = literal_graph(base_graph(set(core["vertices"])|set(token_hosts),
                                              core["edges"]+[(leaf,host) for leaf,host in token_hosts.items()]))
    data = dict(core=core,core_id=core_id,spine=frozen_spine(core),original=graph,graph_id=graph_id,
                support=support,order=order,baseline=baseline,layers=layers,directions=directions,
                a=a,p=p,constant=constant,payroll=payroll,token_hosts=token_hosts,sheet=sheet,max_seeds=max_seeds)
    return data | dict(operand_sha=digest(data))


def transitions():
    P3 = [("s0","s1"),("s1","s2")]
    P4 = P3+[("s2","s3")]
    branch = ("s1","b1")
    def build(n,added=False):
        path = P3 if n==3 else P4
        edges = path+[branch] if added else path
        return base_graph({v for e in edges for v in e},edges)
    return [
        ("P3-append",build(3),"s3","s2"),
        ("P3-branch",build(3),"b1","s1"),
        ("P3b1-append",build(3,True),"s3","s2"),
        ("P3b1-branch",build(3,True),"b2","s1"),
        ("P4b1-append",build(4,True),"s4","s3"),
        ("P4b1-branch",build(4,True),"b2","s2"),
    ]


def child_pullback(parent, child, added):
    parent_layers = [set(s) for s in parent["layers"]]
    mapping = []
    for layer in child["layers"]:
        old = set(layer)-{added}
        mapping.append(parent_layers.index(old) if old else None)
    out = [dict(anchor=0,coefficients=[0]*len(mapping)) for _ in parent_layers]
    for j,i in enumerate(mapping):
        if i is not None:
            out[i]["anchor"] += child["a"][j]
            out[i]["coefficients"][j] = child["p"][j]
    return dict(child_to_parent=mapping,parent_layers=out)


def geometry_roster():
    rows, seen = [], set()
    for transition, old, added, attachment in transitions():
        new = base_graph(old["vertices"]+[added],old["edges"]+[(attachment,added)])
        adjacent = links(new)
        mandatory = sorted(v for v in adjacent if len(adjacent[v])==1)
        optional = sorted(set(new["vertices"])-set(mandatory))
        supports = [("leaf",mandatory)]
        if len(mandatory)<4 and optional:
            supports.append(("plus-internal",sorted(mandatory+[optional[0]])))
        for support_name, support in supports:
            order_without_new = sorted(set(support)-{added})
            require(added in support and set(support)<=set(new["vertices"]), "New physical host left support")
            for parity in ("odd","even","alternating"):
                baseline = dict.fromkeys(new["vertices"],0)
                for ordinal,v in enumerate(support):
                    baseline[v] = {"odd":1,"even":2,"alternating":1+ordinal%2}[parity]
                for location, index in (("first",0),("middle",len(order_without_new)//2),
                                        ("last",len(order_without_new))):
                    order = order_without_new[:index]+[added]+order_without_new[index:]
                    key = (transition, tuple(order), tuple(sorted(baseline.items())))
                    if key in seen:
                        continue
                    seen.add(key)
                    old_baseline = {v:baseline[v] for v in old["vertices"]}
                    parent = operand(old,order_without_new,old_baseline)
                    star = len(new["vertices"])==4 and sorted(len(ns) for ns in adjacent.values())==[1,1,1,3] and len(support)==3
                    children = [operand(new,order,baseline,max_seeds=2 if star else 4)]
                    if star:
                        children.append(operand(new,order,baseline,sheet="shifted",max_seeds=2))
                    for child in children:
                        child["parent_pullback"] = child_pullback(parent,child,added)
                    log = dict(transition=transition,added=added,attachment=attachment,parent=parent["core_id"],
                               children=[dict(core=s["core_id"],operand=s["operand_sha"],pullback=s["parent_pullback"])
                                         for s in children])
                    rows.append(dict(key=f"{transition}:{support_name}:{parity}:{location}",transition=transition,
                                     added=added,attachment=attachment,parent=parent,children=children,
                                     old_order_pullback=children[0]["parent_pullback"],log_sha=digest(log)))
    require(len(rows)<=108 and all(len(x["original"]["vertices"])<=34 for r in rows for x in [r["parent"],*r["children"]]),
            "Outside transaction scope")
    return rows


def verify_archive(path, expected_sha, expected_count, index=None, local=None):
    source = ROOT / path
    require(sha(source)==expected_sha, f"Immutable historical archive SHA differs: {path}")
    with ZipFile(source) as z:
        names = z.namelist()
        require(len(names)==len(set(names))==expected_count and z.testzip() is None,
                "Historical ZIP member uniqueness, count or CRC differs")
        if index is not None:
            require(set(index)==set(names),"Historical ZIP inventory differs")
        payloads = {}
        for name in names:
            child = Path(name)
            require(not child.is_absolute() and ".." not in child.parts and "\\" not in name,
                    "Unsafe historical ZIP path")
            raw = z.read(name)
            if index is not None:
                item = index[name]
                if isinstance(item,dict):
                    require(item["bytes"]==len(raw),"Historical payload length differs")
                    item = item["sha256"]
                require(raw_sha(raw)==item,"Historical payload hash differs")
            if local is not None:
                require(raw==(ROOT/local/child).read_bytes(),"Local historical tape bytes differ")
            payloads[name] = raw
    return payloads


def retained_growth():
    scope = {}
    opts = [(D419,"CUSTODY_R1.json","D419_ACCEPTANCE.md"),
            (D420,"CUSTODY_I.json","../D421_INVERSE_SPECTRAL_SOURCE_SELECTION/D420_ACCEPTANCE.md")]
    for d,custody_file,accept in opts:
        extra = ((VALIDATION/d/accept).resolve().relative_to(ROOT).as_posix(),)
        artifacts,binding = track_manifest(d,["PROOFS.md","MATH_REVIEW.md","FROZEN.json","RESULTS.json",custody_file],extra)
        custody = json.loads(artifacts[custody_file])
        archive = custody.get("local_archive",custody.get("archive"))
        index = custody.get("member_sha256",custody.get("retained_member_sha256"))
        count, expected = ARCHIVES[d]
        require(custody["archive_sha256"]==expected and (ROOT/archive).stat().st_size==custody["archive_bytes"],
                "D419/D420 accepted archive identity differs")
        raw = verify_archive(archive,expected,count,index,custody["local_run"])
        frozen = json.loads(artifacts["FROZEN.json"])
        roles = {r["key"]:r for r in frozen["roles"]}
        graph_ids, maps, targets = set(), [], []
        if d==D419:
            for name, payload in raw.items():
                if not name.endswith("/BANK.json"):
                    continue
                bank = json.loads(payload)
                row = roles[bank["key"]]
                require(row["digest"]==bank["graph"],"D419 named bank graph differs")
                graph_id = literal_graph(row["graph"])[1]
                graph_ids.add(graph_id)
                for i,item in enumerate(bank["maps"]):
                    label_map = item["labels"]
                    require(set(label_map)==set(row["graph"]["vertices"]),"D419 bank literal names differ")
                    maps.append(dict(role=row["key"],graph=graph_id,map=digest(label_map),bank=name,ordinal=i))
            count_attested = dict(original_roles=69,source_banks=len([k for k in raw if k.endswith("/BANK.json")]),maps=len(maps))
            require(len(roles)==69 and count_attested["source_banks"]==69,"D419 frozen bank census differs")
            menu = "One/two-slot, clean-cycle or bounded nonclean per-host banks on zero/one residual sources, followed by pair/global precedence"
        else:
            done = set()
            for name,payload in raw.items():
                if not name.startswith("ROWS/"):
                    continue
                bound = json.loads(payload)
                row = bound["row"]
                key = row["key"]
                slot = roles[key]
                require(all(row[field]==slot[field] for field in ("graph","graph_digest","hosts","labels","prior_role","prior_map_index","targets")),
                        "D420 science row detached from exact prior freeze")
                result_path = name.removeprefix("ROWS/").removesuffix(".json")+"/RECEIPT.json"
                result = json.loads(raw[result_path])
                require(result["key"]==key and key not in done,"D420 duplicate or unrelated sealed role")
                done.add(key)
                graph, graph_id = literal_graph(row["graph"])
                graph_ids.add(graph_id)
                maps.append(dict(role=key,graph=graph_id,map=digest(row["labels"]),prior_role=row["prior_role"],
                                 prior_map_index=row["prior_map_index"],member=name,receipt=result_path))
                for target in row["targets"]:
                    actual = base_graph(graph["vertices"]+[leaf for _,leaf in target["additions"]], graph["edges"]+target["additions"])
                    targets.append(dict(source=graph_id,graph=literal_graph(actual)[1],role=key,target=target["id"],
                                        log=digest(target["additions"]),quota=target["quota"]))
            count_attested = dict(source_maps=len(done),targets=len(targets))
            require(count_attested=={"source_maps":430,"targets":3425} and done==set(roles),"D420 frozen target scope differs")
            menu = "Finite unit / one correlated ray / independent host scaling comparisons on registered 2/3-name additions from fixed sources"
        scope[d] = dict(bindings=binding,archive=archive,archive_sha=expected,members=count,census=count_attested,
                        graph_ids=sorted(graph_ids),maps=maps,targets=targets,menu=menu)
    earlier = {(r["role"],r["ordinal"]):(r["graph"],r["map"]) for r in scope[D419]["maps"]}
    require(all(earlier[r["prior_role"],r["prior_map_index"]]==(r["graph"],r["map"])
                for r in scope[D420]["maps"]), "D420 source differs from the exact D419 bank")
    return scope


def marked_transport(old, old_support, actual, actual_support):
    """Explicit named isomorphism preserving ordered physical incidence and support."""
    oa, na = links(old), links(actual)
    if len(oa)!=len(na):
        return None

    def code(adj,support,v,parent):
        return int(v in support), tuple(sorted(code(adj,support,x,v) for x in adj[v] if x!=parent))

    a = min(oa)
    old_code = code(oa,old_support,a,None)
    roots = [v for v in sorted(na) if code(na,actual_support,v,None)==old_code]
    if not roots:
        return None
    mapping = {}

    def bind(v,u,vp,up):
        mapping[v]=u
        before = sorted((code(oa,old_support,x,v),x) for x in oa[v] if x!=vp)
        after = sorted((code(na,actual_support,x,u),x) for x in na[u] if x!=up)
        for (a,x),(b,y) in zip(before,after,strict=True):
            require(a==b,"Marked isomorphism child classes differ")
            bind(x,y,v,u)

    bind(a,roots[0],None,None)
    require(set(mapping.values())==set(na) and {mapping[u] for u in old_support}==set(actual_support)
            and {tuple(sorted((mapping[u],mapping[v]))) for u,v in old["edges"]}=={tuple(e) for e in actual["edges"]},
            "Named R05 transport does not preserve physical support and edges")
    return mapping


def retained_r05():
    artifacts,binding = track_manifest(R05,["PROOFS.md","MATH_REVIEW.md","CUSTODY.json","DOMAINS.json"],
                                      (path_to(R05,"R05_ACCEPTANCE.md"),))
    record = json.loads(artifacts["CUSTODY.json"])
    domains = json.loads(artifacts["DOMAINS.json"])
    path = record["local_archive"]
    count, expected = ARCHIVES[R05]
    require(record["sha256"]==expected and domains["archive_sha256"]==expected and
            (ROOT/path).stat().st_size==record["bytes"],"R05 accepted package identity differs")
    package = verify_archive(path,expected,count)
    manifest = json.loads(package["manifest.json"])
    require(manifest==domains["manifest"] and set(manifest)==set(package)-{"manifest.json"},
            "R05 six-payload manifest differs")
    for name,item in manifest.items():
        require(len(package[name])==item["bytes"] and raw_sha(package[name])==item["sha256"],"R05 payload identity differs")
    certs = json.loads(package["certificates.json"])
    require(certs["run_id"]==record["producer_run"] and len(certs["templates"])==21 and len(domains["domains"])==20,
            "R05 retained accepted scope differs")
    return domains, certs["templates"], dict(bindings=binding,archive=path,archive_sha=expected,payloads=manifest,
                                             domains=len(domains["domains"]),templates=len(certs["templates"]))


def r05_for(operand, domains, templates):
    rows = []
    for dom in domains["domains"]:
        old = domains["cores"][dom["core_sha256"]]
        transport = marked_transport(old,set(dom["positive_hosts"]),operand["core"],set(operand["support"]))
        if transport is None:
            continue
        entries = []
        for key in dom["template_sha256s"]:
            frame = templates[key]
            require(frame["core_sha256"]==dom["core_sha256"],"R05 template topology differs")
            entries.append(dict(sha=key,template=frame["template"]))
        rows.append(dict(job=dom["job"],transport=transport,templates=entries,
                         unit_slots=dom["independent_unit_slots"]))
    return rows


def r05_seeds(operand, charge=lambda *_:None):
    """Materialize only frozen accepted template formulas on the auxiliary unit operand."""
    payroll = operand["payroll"]
    offered = 0
    seen = set()
    for row in operand.get("r05",[]):
        transport = row["transport"]
        def whole(item):
            domain = item["template"]["domain"]
            for old, actual in transport.items():
                growth = operand["constant"][actual]-domain["base_quota"][old]
                ctrl = domain["axis_generators"].get(old)
                magnitudes = [growth]+[layer[actual] for layer in operand["directions"]]
                if growth<0 or any(x and (ctrl is None or x%ctrl["step"]) for x in magnitudes):
                    return False
            return True
        charge(192+48*len(row["templates"])*(len(transport)+1)*(len(operand["directions"])+1))
        candidates = [(whole(item),item) for item in row["templates"]]
        candidates.sort(key=lambda entry:not entry[0])
        for whole_sheet,item in candidates:
            t = item["template"]
            n = len(operand["original"]["vertices"])
            charge(64*(n+1)**2+512)
            widths = t["base"][:]
            compatible = True
            for old, actual in sorted(transport.items()):
                domain = t["domain"]
                growth = payroll[actual]-domain["base_quota"][old]
                ctrl = domain["axis_generators"].get(old)
                if growth<0 or growth and (ctrl is None or growth%ctrl["step"]):
                    compatible = False
                    break
                if growth:
                    direction = t["directions"][ctrl["direction"]]
                    widths = [w + d*(growth//ctrl["step"]) for w,d in zip(widths,direction,strict=True)]
            if not compatible:
                continue
            cursors = {v:0 for v in payroll}
            packets = {v:sorted(leaf for leaf,host in operand["token_hosts"].items() if v==host) for v in payroll}
            labels = {}
            index = 0
            for slot,width in zip(t["slots"],widths,strict=True):
                v = transport[slot["host"]]
                if slot["kind"]=="core":
                    require(width==1 and v not in labels,"R05 lost a structural singleton")
                    labels[v]=index
                else:
                    start = cursors[v]
                    for i in range(width):
                        labels[packets[v][start+i]] = index+i
                    cursors[v]+=width
                index+=width
            require(cursors==payroll and verify_certificate(operand["original"],labels)["valid"],
                    "Reviewed R05 layout did not supply both actual auxiliary palettes")
            identity = digest(labels)
            if identity not in seen:
                seen.add(identity)
                offered += 1
                yield dict(labels=labels,method="R05 accepted explicit template",template_sha=item["sha"],
                           job=row["job"],transport=transport,operand_sha=operand["operand_sha"],
                           whole_sheet=whole_sheet)
                if offered==operand["max_seeds"]:
                    return


def fixed_history():
    extra = (
        "research/D281_SIBLING_KERNEL_INFLATION.md",
        "research/D282_WEIGHTED_BLOCK_RECONSTRUCTION.md",
        "research/D283_AFFINE_STRUCTURE_ATTACHMENT.md",
        "research/D284_DORMANT_BANK_COMPATIBILITY.md",
    )
    primary = {p:record(p,raw) for p,raw in read_bound(extra).items()}
    a = path_to("D363_REFLECTION_INVOLUTION_NONVANISHING","D362_ACCEPTANCE.md")
    artifacts, d362 = track_manifest(D362,["PROOFS.md","MATH_REVIEW.md","REGISTRATION.md","OUTCOME.md"],(a,))
    registration = artifacts["REGISTRATION.md"].decode()
    require("UNVISITED" in registration and "NOT RELEASED" in registration,
            "Previously unvisited D362 menu requires exact disposition")
    _, d415 = track_manifest(D415,["PROOFS.md","MATH_REVIEW.md","SYNTHESIS.md","SYNTHESIS_REVIEW.md","RESULTS.json"],
                             (path_to("D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION","D415_ACCEPTANCE.md"),))
    return dict(D281_D284=primary,D362=dict(binding=d362,science="UNVISITED / NOT RELEASED",
                 obstruction="persistent minimum base, extremal monotone/antitone G3, unit prefix layers, actual U3"),
                D415=dict(binding=d415,menu="retained D414 positive fixed frame affine quota rows and chamber union"))


def assert_no_historical_overlap(row, operand, lane, labels=None, frame=None):
    """Fail closed before entry and after actual seed selection on this closed index."""
    require(lane in MENU and type(operand.get("historical")) is list,
            "D428 history or requested stage is unbound")
    require(not operand["historical"], "Exact named historical graph/operation needs reviewed disposition")
    if labels is not None:
        require(set(labels)==set(operand["original"]["vertices"]) and all(type(x) is int for x in labels.values()),
                "Historical post-seed comparison requires actual named integer labels")
    return dict(graph=operand["graph_id"],log=row["log_sha"],operand=operand["operand_sha"],history=row.get("history_sha"),
                seed=digest(labels) if labels is not None else None,
                menu=digest(dict(operation=MENU[lane],a=operand["a"],p=operand["p"],frame=frame)))


def freeze():
    require(not FROZEN.exists() and not PUBLIC.exists(), "D428 requires fresh freeze outputs")
    require(git("merge-base",AUTHORITY,"HEAD").decode().strip()==AUTHORITY,"Missing verified D427 acceptance ancestry")
    rows = geometry_roster()
    old = retained_growth()
    domains, templates, r05_binding = retained_r05()
    fixed = fixed_history()
    history = dict(growth=old,retained_R05=r05_binding,primary=fixed)
    history_sha = digest(history)
    overlaps = Counter()
    old_graphs = {g for r in old.values() for g in r["graph_ids"]}
    old_graphs.update(target["graph"] for target in old[D420]["targets"])
    by_transition = Counter()
    for row in rows:
        row["history_sha"] = history_sha
        by_transition[row["transition"]] += 1
        for op in [row["parent"],*row["children"]]:
            op["historical"] = [op["graph_id"]] if op["graph_id"] in old_graphs else []
            op["r05"] = r05_for(op, domains, templates)
            overlaps.update(r["job"] for r in op["r05"])
            assert_no_historical_overlap(row,op,"S")
    require(len(rows)==87 and sum(len(r["children"])==2 for r in rows)==9 and overlaps=={12:18,2:9},
            "D428 exact roles/shifted sheets/matched R05 support census changed")
    ALLOC.mkdir(exist_ok=True)
    full = dict(purpose=PURPOSE,rows=rows,history=history,history_sha=history_sha)
    frozen_sha = write(FROZEN,full)
    fields = ("core","core_id","graph_id","spine","support","order","layers","baseline","constant","payroll",
              "directions","a","p","sheet","max_seeds","operand_sha")
    def projected(op):
        out = {k:op[k] for k in fields}
        out.update(named_order=len(op["original"]["vertices"]),historical_matches=len(op["historical"]),
                   r05=[dict(job=r["job"],transport=r["transport"],templates=[t["sha"] for t in r["templates"]],
                             unit_slots=r["unit_slots"]) for r in op["r05"]])
        if "parent_pullback" in op:
            out["parent_pullback"] = op["parent_pullback"]
        return out
    compact = [dict(key=r["key"],transition=r["transition"],added=r["added"],attachment=r["attachment"],
                    parent=projected(r["parent"]),children=[projected(x) for x in r["children"]],log_sha=r["log_sha"])
               for r in rows]
    frozen_public = dict(private=FROZEN.relative_to(ROOT).as_posix(),sha256=frozen_sha,bytes=FROZEN.stat().st_size,
                         history_sha=history_sha,rows=compact,roles=len(rows),counts=dict(by_transition),
                         shifted_sheets=sum(len(r["children"])==2 for r in rows),max_seed_maps=8*len(rows),
                         r05_ordinary_transports=dict(overlaps),
                         earlier={d:dict(archive=r["archive"],sha256=r["archive_sha"],members=r["members"],
                                         census=r["census"],manifest=r["bindings"]["manifest"],menu=r["menu"])
                                  for d,r in old.items()})
    print(dict(private=frozen_sha,private_bytes=FROZEN.stat().st_size,public=write(PUBLIC,frozen_public),
               history=history_sha,roles=len(rows),r05=overlaps))


if __name__ == "__main__":
    freeze()
