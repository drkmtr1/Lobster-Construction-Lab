"""Literal D429 baseline and auxiliary operands, known sheets, and retained overlap."""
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
from d428_inputs import (colored_type, digest, fixed_history, literal_graph, links, marked_transport,
                         retained_growth, retained_r05, r05_for, verify_archive)
from lcl.verify import verify_certificate

DOC = ROOT / "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS"
ALLOC = ROOT / "runs/d429-nqls-a929"
FROZEN = ALLOC / "FROZEN.json"
PUBLIC = DOC / "FROZEN.json"
AUTHORITY = "844e0413d696a6f3971a98287a4cd39a2c8df18c"
LIVE = "b06615f97ccc68e27c51bf8fe4c2d99d93f14776"
PURPOSE = "D429 exact NQLS base-first affine sheet roster"
FIXTURE = "D429 disposable fixture"
D428 = "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE"
D428_ARCHIVE = "runs/d428-nqls-a928/I-retained.zip"
D428_ARCHIVE_SHA = "2e4484b6edd399f231a4c51ad3a21eacd4e5662950a260977186a97df4be8e36"
MENU = {
    "S": "independent graceful anchored constant baseline supply",
    "BASE": "independent graceful anchored constant baseline supply",
    "LOCAL": "two-token-per-physical-host colored dormant-gap signature, exact new rows",
    "JOINT": "matched multi-color dormant-gap interleaving and reconstruction",
    "P": "D428 disjoint physical host pure pairs on the exact auxiliary seed and declared quota rows",
    "RENEWAL": "retained certificate structural interface analysis",
    "G": "retained certificate structural interface analysis",
    "ACCEPTED": "materialization of inherited exact whole-sheet supplier",
}


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT)


def graph(edges):
    return base_graph({v for e in edges for v in e},edges)


def roster_cores():
    a = graph([("c",f"x{i}") for i in range(3)])
    b = graph([("c",f"x{i}") for i in range(4)])
    c = graph([("c0","c1")]+[(f"c{i}",f"x{i}{j}") for i in range(2) for j in range(2)])
    d = graph([("s0","s1"),("s1","s2"),("s2","s3"),("s1","b1"),("s2","b2")])
    return [("A3",a,["x0","x1","x2"],["x0","c","x1"]),
            ("A4",a,["c","x0","x1","x2"],["x0","c","x1"]),
            ("B",b,["x0","x1","x2","x3"],["x0","c","x1"]),
            ("C",c,["x00","x01","x10","x11"],["x00","c0","c1","x10"]),
            ("D",d,["b1","b2","s0","s3"],["s0","s1","s2","s3"])]


def tree_from_quota(core, quota):
    host_of = {f"leaf:{h}:{i:02}":h for h,q in quota.items() for i in range(1,q+1)}
    tree, ident = literal_graph(base_graph(set(core["vertices"])|set(host_of),core["edges"]+list(host_of.items())))
    return tree, ident, host_of


def make_sheet(case,core,support,spine,parity,order_name,sheet):
    core, ci = literal_graph(core)
    rank_hosts = sorted(support,reverse=order_name=="reverse")
    k = len(rank_hosts)
    baseline = dict.fromkeys(core["vertices"],0)
    for i,h in enumerate(sorted(support)):
        baseline[h] = {"odd":1,"even":2,"alternating":2-i%2}[parity]
    a = [1]+[0]*(k-1) if sheet=="shifted" else [0]*k
    p = [1]*k
    layers = [rank_hosts[i:] for i in range(k)]
    directions = [{v:2*p[j]*int(v in s) for v in core["vertices"]} for j,s in enumerate(layers)]
    constant = {v:baseline[v]+2*sum(a[j] for j,s in enumerate(layers) if v in s) for v in core["vertices"]}
    payroll = {v:constant[v]+sum(d[v] for d in directions) for v in core["vertices"]}
    base, base_id, old_hosts = tree_from_quota(core,constant)
    unit, unit_id, token_hosts = tree_from_quota(core,payroll)
    require(set(old_hosts)<=set(token_hosts) and all(token_hosts[z]==h for z,h in old_hosts.items()),"Baseline physical owner changed")
    key = f"{case}:{parity}:{order_name}:{sheet}"
    out = dict(key=key,case=case,parity=parity,order_name=order_name,sheet=sheet,a=a,p=p,
               core=core,core_id=ci,spine=spine,support=sorted(support),order=rank_hosts,baseline=baseline,
               constant=constant,layers=layers,directions=directions,payroll=payroll,base=base,base_hosts=old_hosts,
               original=unit,token_hosts=token_hosts,base_graph_id=base_id,graph_id=unit_id,max_seeds=4)
    return out|dict(operand_sha=digest(out))


def geometry_roster():
    rows, seen = [], set()
    for case,core,support,spine in roster_cores():
        for parity in ("odd","even","alternating"):
            for order in ("lexical","reverse"):
                for sheet in (("full","shifted") if case=="A3" else ("full",)):
                    op = make_sheet(case,core,support,spine,parity,order,sheet)
                    sig = digest({k:op[k] for k in ("core","support","order","baseline","a","p")})
                    if sig not in seen:
                        rows.append(op)
                        seen.add(sig)
    require(len(rows)==36 and max(len(r["base"]["vertices"]) for r in rows)==16 and
            max(len(r["original"]["vertices"]) for r in rows)==34,"Issued D429 topology/payroll differs")
    return rows


def d282_supplier(row):
    if row["case"] not in ("A3","A4","B"):
        return None
    leaves = set(row["core"]["vertices"])-{"c"}
    odd = sorted(v for v in leaves if row["constant"][v]%2)
    if len(odd)<2:
        return None
    b,c = odd[:2]
    a,*extra = sorted(leaves-{b,c})
    source = "D282 explicit nonalpha three-arm formula and root direct tail"
    if extra:
        source += "; D283 actual extreme-root branch append"
    return dict(source=source, arms=dict(A=a,B=b,C=c), extra=extra, scopes="entire declared parity sheet",intrinsic=True)


def exact_affine_certificate(row, slots, charge):
    """Refine a retained positive affine slot formula into the actual unit tokens."""
    import d428_kernel as kernel

    k = len(row["directions"])
    const = (1,)+(0,)*k
    old = {v:iter(sorted(z for z,h in row["base_hosts"].items() if h==v)) for v in row["core"]["vertices"]}
    dormant = {v:iter(sorted(z for z,h in row["token_hosts"].items() if h==v and z not in row["base_hosts"]))
               for v in row["core"]["vertices"]}
    widths, order, colors = {}, [], {}
    for kind,v,w in slots:
        if kind=="core":
            require(tuple(w)==const,"Marked structural singleton changed")
            order.append(v)
            widths[v]=const
            continue
        require(len(w)==k+1 and all(type(x) is int and x>=0 for x in w),"Invalid inherited affine width")
        for j,q in enumerate(w):
            for _ in range(q):
                z = next(old[v] if j==0 else dormant[v])
                order.append(z)
                widths[z]=tuple(int(i==j) for i in range(k+1))
                if j:
                    colors[z]=j-1
    require(len(order)==len(set(order)) and set(order)==set(row["original"]["vertices"]),"Whole-sheet token inventory changed")
    f = dict(zip(order,range(len(order)),strict=True))
    edges = sorted((tuple(e) for e in row["original"]["edges"]),key=lambda e:abs(f[e[0]]-f[e[1]]))
    bnames = [v for v in order if v not in colors]
    base = dict(zip(bnames,range(len(bnames)),strict=True))
    checks = kernel.check_affine(row["original"],row["core"],row["token_hosts"],order,edges,widths,
                                  row["constant"],row["directions"],charge)
    require(verify_certificate(row["base"],base)["valid"] and verify_certificate(row["original"],f)["valid"]
            and checks["valid"],"Inherited whole-sheet palettes or coefficients changed")
    cert = dict(graph=row["original"],core=row["core"]["vertices"],host_of=row["token_hosts"],object_order=order,
                edge_order=edges,widths=widths,baseline=row["constant"],directions=row["directions"],labels=f,unit_labels=f,
                token_layers=colors,layers=[[v for v in order if colors.get(v)==j] for j in range(k)],checks=checks)
    return cert,base


def known_certificate(row, charge=lambda *_:None):
    """Reconstruct an already supplied complete sheet directly, with no search."""
    for donor in row.get("suppliers",[]):
        if "arms" not in donor:
            continue
        a,b,c = (donor["arms"][v] for v in ("A","B","C"))
        slope = lambda v:[d[v] for d in row["directions"]]
        rank_unit = [1]+[0]*len(row["directions"])
        def leaf(v, amount):
            return ("leaf",v,amount)
        def half(v, more):
            return [(row["constant"][v]-1)//2+more]+[x//2 for x in slope(v)]
        charge(144*(len(row["original"]["vertices"])+1)**2)
        slots = [("core","c",rank_unit),("core",b,rank_unit),leaf(c,half(c,1)),leaf(b,half(b,0)),
                 leaf(a,[row["constant"][a],*slope(a)]),leaf(b,half(b,1)),leaf(c,half(c,0)),
                 ("core",a,rank_unit),("core",c,rank_unit),leaf("c",[row["constant"]["c"],*slope("c")])]
        for extra in donor["extra"]:
            slots = [leaf(extra,[row["constant"][extra],*slope(extra)])]+slots+[("core",extra,rank_unit)]
        cert,base = exact_affine_certificate(row,slots,charge)
        return dict(labels=cert["labels"],base_labels=base,certificate=cert,origin=donor,
                    scope=guard(row,"ACCEPTED",cert["labels"]))
    return None


def git_blob(data):
    return sha1(f"blob {len(data)}\0".encode()+data).hexdigest()


def tracked(paths):
    raw = subprocess.check_output(["git","--no-optional-locks","cat-file","--batch"],cwd=ROOT,
                                  input=("\n".join(f"{AUTHORITY}:{p}" for p in paths)+"\n").encode())
    result, start = {}, 0
    for path in paths:
        end = raw.index(b"\n",start)
        oid, kind, size = raw[start:end].decode().split()
        size=int(size)
        data=raw[end+1:end+1+size]
        require(kind=="blob" and git_blob(data)==oid and raw[end+1+size:end+2+size]==b"\n",
                f"Historical exact byte read failed: {path}")
        result[path]=data
        start=end+2+size
    require(start==len(raw),"Unexpected trailing Git historical bytes")
    return result


def file_record(path,data):
    return dict(path=path,bytes=len(data),git_blob=git_blob(data),sha256=sha256(data).hexdigest())


def tracked_evidence(directory, names):
    mp=f"{directory}/MANIFEST.json"
    paths=[mp]+[f"{directory}/{n}" for n in names]
    raw=tracked(paths)
    manifest=json.loads(raw[mp]); index=manifest.get("files",manifest.get("artifacts"))
    if isinstance(index,list):
        index={r["path"]:r for r in index}
    bindings={}
    for n,p in zip(names,paths[1:],strict=True):
        item=file_record(p,raw[p])
        require(all(index[p][k]==item[k] for k in ("bytes","git_blob","sha256")),f"Historical manifest mismatch: {p}")
        bindings[n]=item
    return ({n:raw[p] for n,p in zip(names,paths[1:],strict=True)},
            dict(manifest=file_record(mp,raw[mp]),bindings=bindings))


def exact_d428():
    keys=["PROOFS.md","SYMBOLIC_SYNTHESIS.md","MATH_REVIEW.md","FROZEN.json","CUSTODY_I.json","RESULTS.json"]
    files,binding=tracked_evidence(D428,keys)
    custody=json.loads(files["CUSTODY_I.json"])
    rec=custody["archive"]
    require(rec["sha256"]==D428_ARCHIVE_SHA and rec["path"]==D428_ARCHIVE and custody["members"]==699,
            "Accepted D428 archive pointer changed")
    for key in ("archive","inventory","private_freeze","native_final","release"):
        item=custody[key]
        p=ROOT/item["path"]
        require(p.stat().st_size==item["bytes"] and sha(p)==item["sha256"],f"D428 {key} differs")
    catalog=load(ROOT/custody["inventory"]["path"])["files"]
    raw=verify_archive(D428_ARCHIVE,D428_ARCHIVE_SHA,699,catalog,".")
    frame=json.loads(raw[custody["private_freeze"]["path"]])
    terminal=json.loads(raw[custody["native_final"]["path"]])
    require(terminal["status"]=="SEALED" and not terminal["unentered"] and len(frame["rows"])==87,
            "D428 sealed operand coverage differs")
    retained=[]
    collect_control=None
    for row in frame["rows"]:
        owner=terminal["results"][row["key"]]
        prefix=f"runs/d428-nqls-a928/I/{owner['path']}"
        final=json.loads(raw[f"{prefix}/FINAL.json"])
        payload=raw[f"{prefix}/RESULT.json"]
        result=json.loads(payload)
        require(owner["authenticated"] and final==owner["receipt"] and
                sha256(payload).hexdigest()==final["files"]["RESULT.json"],"Unbound exact D428 role")
        raw_cells=[(sha256(line).hexdigest(),json.loads(line)) for line in raw[f"{prefix}/CELLS.jsonl"].splitlines(keepends=True)]
        bank=json.loads(raw[f"{prefix}/SOURCES.json"])
        require(result["banks"]==bank,"D428 retained source bank changed")
        for i,(op,comparison) in enumerate(zip([row["parent"],*row["children"]], result["comparisons"],strict=True)):
            scope=dict(role=row["key"],operand=i,graph=op["graph_id"],tree=op["original"],
                       constant=op["constant"],directions=op["directions"],seed_cells={},positive=0)
            for j,(seed,cell) in enumerate(zip(bank[i]["maps"],comparison,strict=True)):
                require(seed["digest"]==cell["seed"],"D428 exact seed/lane receipt join differs")
                [sealed]=[(h,record) for h,record in raw_cells if record["kind"]=="MATCHED" and
                          record["cell"]["operand"]==i and record["cell"]["ordinal"]==j]
                require(sealed[1]["cell"]["cell"]==cell,"D428 exact retained cell bytes differ")
                P=cell["result"]["P"]
                if P in ("POSITIVE","EXHAUSTED"):
                    labels=seed["labels"]
                    cell_scope=dict(origin="D428 exact completed pure-pair outcome",role=row["key"],operand=i,
                                    ordinal=j,labels=labels,P=P,details=cell["result"].get("P_details"),
                                    archive=D428_ARCHIVE_SHA,member=f"{prefix}/CELLS.jsonl",cell_sha=sealed[0])
                    if P=="POSITIVE":
                        cell_scope["certificate"]=cell["result"]["P_certificate"]
                    scope["seed_cells"][digest(labels)]=cell_scope
                scope["positive"]+=cell["result"].get("N") in ("POSITIVE","INHERITED_P")
                if row["key"]=="P4b1-append:leaf:alternating:first" and i==0 and j==1:
                    require(P=="EXHAUSTED" and cell["result"]["N"]=="POSITIVE","Required exact D428 strict control changed")
                    collect_control=dict(operand=op,seed=seed,certificate=cell["result"]["N_certificate"],
                                         role=row["key"],ordinal=j,cell_sha=sealed[0],member=f"{prefix}/CELLS.jsonl")
            retained.append(scope)
    require(len(retained)==183 and sum(len(r["seed_cells"]) for r in retained)==314 and
            collect_control is not None,"D428 accepted retained scopes changed")
    return retained,collect_control,dict(archive=D428_ARCHIVE,archive_sha=D428_ARCHIVE_SHA,members=699,binding=binding,
                                         roles=87,operands=len(retained),compared=314)


def prior_p(row,labels):
    """Carry only a previously completed result on the identical actual auxiliary label map."""
    item=row.get("prior_p",{}).get(digest(labels))
    if item is None:
        return None
    require(item["labels"]==labels and item["P"] in ("POSITIVE","EXHAUSTED"),"Unbound carry element")
    return item


def guard(row,lane,labels=None,frame=None):
    """Refuse unresolved prior operations and bind an actual baseline or unit seed to its menu."""
    require(lane in MENU and isinstance(row.get("historical"),list),"Missing exact D429 history/readiness locator")
    require(not row["historical"],"Potential prior closed operation requires exact reviewed disposition")
    base_lane = lane in {"BASE","S","LOCAL","JOINT"}
    if labels is not None:
        names=row["base" if base_lane else "original"]["vertices"]
        require(set(labels)==set(names) and all(type(x) is int for x in labels.values()),"Wrong actual named history seed")
    return dict(original=row["base_graph_id" if base_lane else "graph_id"],operand=row["operand_sha"],
                history=row.get("history_sha"),seed=digest(labels) if labels is not None else None,
                menu=digest(dict(operation=MENU[lane],constant=row["constant"],layers=row["directions"],frame=frame)))


def earlier_registry(rows):
    from lcl.model import build_graph

    paths = {
        "D281_SIBLING_INFLATION":["release-002/ORIGINALS.json"],
        "D282_WEIGHTED_BLOCKS":["release-001/ORIGINALS.json","release-001/science-001/NAMED_CERTIFICATES.json"],
        "D283_AFFINE_ATTACHMENTS":["release-001/ORIGINALS.json","release-001/science-001/DISPOSITIONS.json"],
        "D284_DORMANT_BANKS":["release-002/ORIGINALS.json","release-002/science-001/DISPOSITIONS.json"],
    }
    raw, manifest = {}, {}
    for d,p in paths.items():
        files, manifest[d] = tracked_evidence(f"evidence/validation/{d}",p)
        raw[d] = [json.loads(files[n]) for n in p]

    def core_quota(profile):
        original = build_graph(profile)
        adj = links(original)
        actual = {v for v,ns in adj.items() if len(ns)>1}
        core = base_graph(actual,[e for e in original["edges"] if actual.issuperset(e)])
        quota = {v:len(adj[v]-actual) for v in actual}
        return core,quota

    types = {r["case"]:colored_type(r["core"],dict.fromkeys(r["support"],1)) for r in rows}

    def matching(profile):
        core,q = core_quota(profile)
        xy = colored_type(core,{v:int(y>0) for v,y in q.items()})
        return sorted(c for c,sig in types.items() if xy==sig),core,q

    scope = {d:[] for d in paths}
    [d281] = raw["D281_SIBLING_INFLATION"]
    d282, certs = raw["D282_WEIGHTED_BLOCKS"]
    d283, results = raw["D283_AFFINE_ATTACHMENTS"]
    d284, bank_results = raw["D284_DORMANT_BANKS"]
    require(len(d281["cases"])==324 and len(d282["classes"])==13 and len(certs)==75 and len(d284["cases"])==44,
            "Exact historical registered source-count changed")
    for r in d281["cases"]:
        hits,_,q=matching(r["profile"])
        if hits:
            scope["D281_SIBLING_INFLATION"].append(dict(cases=hits,prior=r["key"],profile=r["profile"],quota=q))
    for group in d282["classes"]:
        rep=group["rep"]
        hits,_,q=matching(rep["base"])
        if hits:
            require(rep["key"] in certs,"Missing D282 actual certificate")
            scope["D282_WEIGHTED_BLOCKS"].append(dict(cases=hits,prior=rep["key"],quota=q,certificate=digest(certs[rep["key"]])))
    for r in d283["positions"]:
        if r["id"] not in results:
            continue
        for member in r["members"]:
            for ext in member["named"]:
                item=results[r["id"]]["chambers"].get(ext["chamber"],{})
                if item.get("status")!="SUPPLIED":
                    continue
                hits,_,q=matching(ext["base"])
                if hits:
                    source=r["representative"]
                    retracted=[]
                    for group,direction in zip((g for g in source["groups"] if g[2]),r["program"]["vectors"],strict=True):
                        _,slots,_=group
                        start=[source["widths"][i] for i in slots]
                        dv=[direction[i] for i in slots]
                        count=min(a//b for a,b in zip(start,dv) if b)
                        retracted.append(sum(start)-count*sum(dv))
                    scope["D283_AFFINE_ATTACHMENTS"].append(dict(cases=hits,prior=r["id"],chamber=ext["chamber"],
                                                                  quota=q,source=row_id(item),whole_step_lower=retracted))
    for r in d284["cases"]:
        result=bank_results[r["id"]]
        variant=r["variants"][result["variant"]]
        for m in variant["members"]:
            hits,core,q=matching(m["base"])
            if hits:
                hostbank={m["retained"][i]:len(b) for i,b in zip(variant["hosts"],result["witness"]["banks"],strict=True)}
                residual=base_graph(m["retained"],[[m["retained"][a],m["retained"][b]] for a,b in variant["edges"]])
                ra=links(residual)
                scope["D284_DORMANT_BANKS"].append(dict(cases=hits,prior=r["id"],member=m["key"],quota=q,
                                                           hosts={v:dict(slots=count,residual=len(ra[v]-set(core["vertices"])))
                                                                  for v,count in hostbank.items()}))
    return dict(manifests=manifest,matched_marked_family_records=scope)


def row_id(data):
    return digest(data)


def verify_strict(control):
    """Retained-only literal reconstruction of the prescribed D428 baseline and columns."""
    import d428_kernel as kernel

    operand,cert=control["operand"],control["certificate"]
    parameters=[0]*len(operand["directions"])
    baseline=kernel.materialize(cert,parameters,lambda *_:None)
    f=baseline["labels"]
    require(verify_certificate(baseline["graph"],f)["valid"],"D428 prescribed projected baseline is defective")
    marks={v:f[v] for v in operand["core"]["vertices"]}
    require(marks=={"s0":7,"s1":2,"s2":4,"s3":5,"b1":6},"D429 issued retained marked baseline changed")
    hosts=operand["token_hosts"]
    leaf_positions={h:sorted(f[v] for v in f if hosts.get(v)==h) for h in ("b1","s0")}
    require(leaf_positions=={"b1":[3],"s0":[0,1]},"D429 actual retained baseline leaf ownership changed")
    old_edges=sorted((sorted((f[u],f[v])) for u,v in baseline["graph"]["edges"]),key=lambda x:x[1]-x[0])
    p=0
    locations=[[] for _ in operand["directions"]]
    for v in cert["object_order"]:
        if v in cert["token_layers"]:
            j=cert["token_layers"][v]
            h=hosts[v]; rank=f[h]
            D=rank-p+1 if p<=rank else p-rank
            column=[int(a<p<=b)-int(b-a>=D) for a,b in old_edges]
            locations[j].append(dict(token=v,host=h,gap=p,start=D,column=column))
        else:
            p+=1
    require(sorted((x["host"],x["gap"],x["column"][:2]) for x in locations[0])==
            [("b1",3,[0,1]),("b1",6,[-1,-1]),("s0",0,[0,0]),("s0",5,[1,0])]
            and all(not any(x["column"][2:]) for x in locations[0]) and
            sorted((x["host"],x["gap"],any(x["column"])) for x in locations[1])==[("s0",0,False),("s0",0,False)],
            "D428 retained old-row compensation differs")
    checks=kernel.check_affine(operand["original"],operand["core"],hosts,cert["object_order"],cert["edge_order"],
                               cert["widths"],operand["constant"],operand["directions"],lambda *_:None)
    require(checks["valid"],"D428 retained complete colored rows differ")
    return dict(baseline=baseline,marks=marks,leaf_positions=leaf_positions,locations=locations,check=checks)


def freeze():
    require(not FROZEN.exists() and not PUBLIC.exists(),"D429 requires fresh freeze outputs")
    require(git("merge-base",AUTHORITY,"HEAD").decode().strip()==AUTHORITY,"Missing D428 acceptance ancestry")
    rows=geometry_roster()
    old=retained_growth()
    domains,templates,r05=retained_r05()
    fixed=fixed_history()
    earlier=earlier_registry(rows)
    exact,control,prev=exact_d428()
    strict=verify_strict(control)
    history=dict(earlier=earlier,fixed=fixed,growth=old,r05=r05,d428=prev,
                 d428_strict_control=control|dict(reconstruction=strict))
    hist=digest(history)
    distinct_old={g for r in old.values() for g in r["graph_ids"]}
    distinct_old.update(t["graph"] for h in old.values() for t in h["targets"])
    whole,comparisons=Counter(),[]
    known={}
    compact=[]
    for row in rows:
        row["history_sha"]=hist
        row["historical"]=[g for g in (row["base_graph_id"],row["graph_id"]) if g in distinct_old]
        require(row["base_graph_id"] not in {r["graph"] for r in exact},"Prior D428 unit source equals a D429 baseline")
        row["prior_p"]={}
        row["prior_auxiliary"]=[dict(role=r["role"],operand=r["operand"],completed_P=len(r["seed_cells"]),
                                    N_positive=r["positive"],identical_menu=(row["constant"],row["directions"])==(r["constant"],r["directions"]))
                                for r in exact if row["graph_id"]==r["graph"] and row["original"]==r["tree"]]
        for r in exact:
            if (row["graph_id"],row["original"],row["constant"],row["directions"])==(r["graph"],r["tree"],r["constant"],r["directions"]):
                require(all(seed not in row["prior_p"] or row["prior_p"][seed]["P"]==value["P"] for seed,value in r["seed_cells"].items()),
                        "Two historical literal maps disagree on matched P")
                row["prior_p"].update(r["seed_cells"])
        row["suppliers"]=[new for new in (d282_supplier(row),) if new is not None]
        require(not r05_for(row,domains,templates),"A prior R05 marked support match needs exact whole-sheet application")
        guard(row,"BASE")
        guard(row,"P")
        materialized=known_certificate(row)
        if materialized:
            known[row["key"]]=materialized
            whole[row["case"]]+=1
        comparisons.extend(dict(D429=row["key"],**a) for a in row["prior_auxiliary"])
        projected={k:row[k] for k in ("key","case","parity","order_name","sheet","a","p","core","spine","support",
                                      "order","baseline","constant","layers","directions","payroll","operand_sha",
                                      "base_graph_id","graph_id","suppliers","prior_auxiliary")}
        compact.append(projected|dict(base_order=len(row["base"]["vertices"]),auxiliary_order=len(row["original"]["vertices"]),
                                      prior_completed_P=len(row["prior_p"])))
    require(whole=={"A3":4,"A4":4,"B":4} and sum(p["identical_menu"] for p in comparisons)==2 and
            sum(len(r["prior_p"]) for r in rows)==0,"Expected exact whole-sheet or prior P comparison changed")
    ALLOC.mkdir(exist_ok=True)
    supplier_file=ALLOC/"KNOWN_SHEETS.json"
    supplier_identity=write(supplier_file,dict(suppliers=known,history=hist))
    frozen=dict(purpose=PURPOSE,rows=rows,history=history,history_sha=hist,
                known_sheets=dict(path=supplier_file.relative_to(ROOT).as_posix(),sha256=supplier_identity))
    identity=write(FROZEN,frozen)
    public=dict(private=FROZEN.relative_to(ROOT).as_posix(),bytes=FROZEN.stat().st_size,sha256=identity,history_sha=hist,
                prior_d428=prev,prior_auxiliary_matches=comparisons,rows=compact,roles=len(rows),known_count=len(known),
                known_by_case=dict(whole),known_sheets=frozen["known_sheets"])
    print(dict(private=identity,public=write(PUBLIC,public),history=hist,known=supplier_identity,roles=len(rows)))


if __name__=="__main__":
    freeze()
