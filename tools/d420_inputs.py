"""D420 retained-source freeze, named targets and exact finite reservations."""
from collections import Counter, defaultdict
from math import comb, factorial, prod
import gzip
import hashlib
import json
from pathlib import Path
from urllib.parse import quote
from zipfile import ZipFile

from d419_retained_summary import lane_option, simple_obstruction
from lcl.model import graph_digest
from lcl.verify import verify_certificate, verify_graph


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT/"evidence/validation/D420_JOINT_QUOTA_GROWTH"
PRIOR = ROOT/"evidence/validation/D419_GROWTH_CIRCULATION"
ACCEPTANCE = "cc78bbfedc29ebf145f075632b9e89a3d72f01e8"
ALLOCATION = ROOT/"runs/d420-quota-a632"
SCIENCE = "D420 sealed D419 sources and literal two/three-name originals"
FIXTURE = "D420 disposable native and mathematical fixtures"
MAX_MAP = dict(gaps=18_000,assignments=108_000,checks=1_500,operations=2_000_000_000)
AGGREGATE = dict(gaps=8_000_000,assignments=48_000_000,checks=600_000,operations=880_000_000_000)
RATES = dict(gaps=4096,assignments=4096,checks=131072)


def require(ok,message):
    if not ok:
        raise ValueError(message)


def wire(obj):
    return (json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def put(path,data):
    raw=wire(data)
    with path.open("xb") as stream:
        stream.write(raw)
    return digest(raw)


def read(path):
    return json.loads(path.read_bytes())


def target_graph(source,additions):
    names=[n for _,n in additions]
    require(len(set(names))==len(names) and not set(names)&set(source["vertices"]) and
            all(host in source["vertices"] for host,_ in additions),"Invalid literal added leaf names or hosts")
    return source | {"vertices": source["vertices"]+names,
                     "edges": source["edges"]+[[host,name] for host,name in additions]}


def targets(graph,u,v,hosts):
    quotas=[Counter([u,v]),Counter([u,u,v]),Counter([u,v,v])]
    quotas.extend(Counter([u,v,w]) for w in sorted(hosts) if w not in {u,v})
    answer=[]
    for i,quota in enumerate(quotas):
        pairs=sorted(quota.items())
        additions=[[h,f"d420:leaf:{h}:{j}"] for h,n in pairs for j in range(n)]
        original=target_graph(graph,additions)
        require(verify_graph(original)["valid"],"New quota topology differs from a legitimate original")
        answer.append(dict(id=f"T{i:02}",quota=pairs,additions=additions,digest=graph_digest(original)))
    return answer


def make_row(role,index,entry,pair,category,bank_hash,tape_hash,details):
    graph=role["graph"]
    require(graph_digest(graph)==role["digest"] and verify_certificate(
        graph,entry["labels"],role["digest"])["valid"],"Retained source identity or palette changed")
    require(len(pair)==len(set(pair))==2 and set(pair)<=set(role["hosts"]),"Wrong selected physical host")
    return dict(key=f"{role['key']}:map:{index:02}",prior_role=role["key"],prior_map_index=index,
                graph=graph,graph_digest=role["digest"],labels=entry["labels"],lineage=entry["source"],
                hosts=role["hosts"],residuals=role["retained"],pair=pair,selection=category,
                selection_record=details,source_bank_sha256=bank_hash,growth_tape_sha256=tape_hash,
                targets=targets(graph,*pair,role["hosts"]))


def freeze():
    custody=read(PRIOR/"CUSTODY_R1.json")
    original=read(PRIOR/"FROZEN.json")
    results=read(PRIOR/"RESULTS.json")
    archive=ROOT/custody["archive"]
    require(digest(archive.read_bytes())==custody["archive_sha256"] and
            archive.stat().st_size==custody["archive_bytes"],"D419 archive identity changed")
    prior_rows={r["key"]:r for r in original["roles"]}
    candidates=[]
    controls=[]
    obstruction_counts=Counter()
    with ZipFile(archive) as z:
        inventory=custody["retained_member_sha256"]
        require(len(z.namelist())==len(inventory)==686 and set(z.namelist())==set(inventory),
                "Changed D419 archive membership")
        for path,expected in inventory.items():
            require(digest(z.read(path))==expected,"Retained R1 member changed")
        native=json.loads(z.read("NATIVE.json"))
        require(digest(z.read("NATIVE.json"))==results["native_sha256"] and len(native["growth"])==68,
                "Changed sealed role accounting")
        for role_key,growth in sorted(native["growth"].items()):
            role=prior_rows[role_key]
            slug=quote(role_key,safe="")
            source_raw=z.read(f"{slug}-source/BANK.json")
            tape=z.read(f"{slug}-growth/GROWTH.jsonl.gz")
            source=json.loads(source_raw)
            require((source["key"],source["graph"])==(role_key,role["digest"]) and
                    digest(source_raw)==growth["bank"] and digest(tape)==growth["raw"],"Role capsule changed")
            require(results["roles"][role_key]["source_sha256"]==growth["bank"] and
                    results["roles"][role_key]["raw_sha256"]==growth["raw"],"Published D419 comparison identity differs")
            events=defaultdict(dict)
            for line in gzip.decompress(tape).splitlines():
                item=json.loads(line); r=item["event"]
                if r["stage"]=="local" or r.get("lane")=="L3":
                    slot=r.get("lane","local")
                    require(slot not in events[item["map_index"]],"Duplicate retained event")
                    events[item["map_index"]][slot]=r
            require(set(events)==set(range(len(source["maps"]))),"Retained map count mismatch")
            took_control=False
            for index,entry in enumerate(source["maps"]):
                local=events[index]["local"]
                l3=events[index]["L3"]
                hosts=local["hosts"]
                ranks=local["host_ranks"]
                require(hosts==role["hosts"] and ranks==[entry["labels"][h] for h in hosts],
                        "Changed physical host ordering")
                menus=[[o["gaps"] for o in opts if lane_option(o,"L3")] for opts in local["options"]]
                require((l3["status"]=="LOCAL_EMPTY")==any(not menu for menu in menus),
                        "Recorded local feasibility conflicts with tape")
                if all(menus):
                    proof=simple_obstruction(hosts,ranks,menus)
                    require(proof is not None,"Missing recorded first pair on locally complete map")
                    pair=proof["hosts"]
                    obstruction_counts[proof["kind"]]+=1
                    candidates.append(make_row(role,index,entry,pair,"obstructed_L3",growth["bank"],growth["raw"],proof))
                elif not took_control:
                    missing=min((i for i,m in enumerate(menus) if not m),key=ranks.__getitem__)
                    other=min((j for j in range(len(hosts)) if j!=missing),
                              key=lambda j:(abs(ranks[missing]-ranks[j]),hosts[j]))
                    pair=[hosts[missing],hosts[other]]
                    controls.append(make_row(role,index,entry,pair,"first_L3_local_empty",growth["bank"],growth["raw"],
                                             dict(missing=pair[0],partner=pair[1],ranks=[ranks[missing],ranks[other]])))
                    took_control=True
    published={k.removeprefix("L3 "):v for k,v in results["exact_obstructions_on_retained_menus"].items() if k.startswith("L3 ")}
    require(dict(obstruction_counts)==published and len(candidates)==372 and len(controls)==58,
            "Exact D419 selection count needs reconciliation")
    rows=sorted(candidates+controls,key=lambda r:(r["prior_role"],r["prior_map_index"]))
    require(len({r["key"] for r in rows})==430 and sum(len(r["targets"]) for r in rows)==3425,
            "Changed D420 named freeze cardinalities")
    require(len({quote(row["key"],safe="").casefold() for row in rows})==len(rows),
            "Ambiguous case-insensitive task directories")
    return dict(purpose=SCIENCE,prior_roster_sha256=digest((PRIOR/"FROZEN.json").read_bytes()),
                prior_native_sha256=results["native_sha256"],prior_archive_sha256=custody["archive_sha256"],
                prior_results_sha256=digest((PRIOR/"RESULTS.json").read_bytes()),
                selection_counts=dict(obstructed=len(candidates),controls=len(controls)),roles=rows)


def reservations(scope):
    limits={}
    total=Counter()
    vectors=0
    for row in scope["roles"]:
        expected=Counter()
        n=len(row["labels"])
        require(n<=20 and len(row["targets"])<=11,"Oversized frozen role")
        for target in row["targets"]:
            k=len(target["additions"])
            require(k in (2,3) and n+k*n<=80,"Oversized literal materialization")
            gaps=comb(n+k,k)
            expected["gaps"]+=gaps
            expected["assignments"]+=gaps*factorial(k)//prod(factorial(x) for _,x in target["quota"])
            expected["checks"]+=12*(2**k-1)+16 # unit, all proper subsets, two extra ray scales
            vectors+=1
        expected["checks"]+=1 # source
        expected["operations"]=MAX_MAP["operations"]
        require(all(expected[k]<=MAX_MAP[k] for k in MAX_MAP),"Per-map planned envelope does not fit")
        require(row["key"] not in limits,"Repeated literal role")
        limits[row["key"]]=dict(expected)
        total.update(expected)
    require(len(limits)<=440 and vectors<=4840 and all(total[k]<=AGGREGATE[k] for k in AGGREGATE),
            "Aggregate planned envelope does not fit")
    return limits,dict(total),vectors


class Limit(RuntimeError):
    """A valid resource or stop boundary."""


class Meter:
    def __init__(self,limits,stop):
        self.limits=limits
        self.stop=stop
        self.count=Counter()
        self.calls=0

    def __call__(self,event,count=1):
        require(type(count) is int and count>=0 and event in self.limits,"Invalid counter precharge")
        self.calls+=1
        if self.calls%256==1 and self.stop.exists():
            raise Limit("native pause")
        cost=RATES.get(event,0)*count
        if self.count[event]+count>self.limits[event] or self.count["operations"]+cost>self.limits["operations"]:
            raise Limit(event)
        self.count[event]+=count
        self.count["operations"]+=cost
