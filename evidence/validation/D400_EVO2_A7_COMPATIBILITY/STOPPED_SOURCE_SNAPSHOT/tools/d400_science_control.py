"""D400 integrated source-freeze/cut support control inside one native Job."""

from collections import Counter
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / "tools")]

from d400_cpu import APP, GIB, RUNTIME, guarded_call, record, host_memory
from d400_science import DEVICE_CAP, source_original, cut_original
from lcl.verify import verify_graph
from v5_release import inventory, sha


def named_path_or_star(n, is_star):
    names = [f"d400-disposable-{'star' if is_star else 'path'}-v{i:03d}" for i in range(n)]
    spine = [names[0]] if is_star else names
    edges = [[names[0] if is_star else names[i-1],names[i]] for i in range(1,n)]
    return {"names":names,"edges":edges,"spine":spine}


def fixture_job(n, is_star):
    target = named_path_or_star(n,is_star)
    names,edges,spine = (target[k] for k in ("names","edges","spine"))
    actual = {"vertices":names,"edges":edges,"spine":spine}
    v = verify_graph(actual)
    if not v["valid"]:
        raise ValueError(v)
    log = {}
    for k in (1,2):
        removed = names[-k:]
        q = {"names":names[:-k],"edges":[e for e in edges if not set(removed).intersection(e)],
             "spine":[u for u in spine if u not in removed]}
        log[k] = dict(ordinal=k-1,removed=removed,source=q,
                      boundary=[e for e in edges if len(set(removed).intersection(e))==1],
                      kind="single" if k==1 else "two-leaf" if is_star else "terminal-arm")
    base = f"d400-disposable-fixture-{n}"
    job = {"job":base,"checker_graph":actual,"independent_original_graph_digest":v["graph_digest"],
           "deletion_logs":list(log.values())}
    archive = {"logs":[dict(ordinal=k-1,removed=log[k]["removed"],archived_sources=[],archived_vacancies=16,
                          eligible_archive_ranks=[]) for k in (1,2)]}
    history = {"logs":[dict(ordinal=k-1,removed=log[k]["removed"],buckets=[]) for k in (1,2)]}
    return job,archive,history


def bindings():
    paths = (REPO / "tools" / name for name in (
        "d400_science_control.py","d400_science.py","d400_sources.py","d400_cuts.py","d400_retained.py",
        "d400_gpu.py","d400_cpu.py","v5_native.py","d397_run.py"))
    return {str(p.relative_to(REPO)):sha(p.read_bytes()) for p in (*paths,REPO/"lcl/verify.py")}


def child(config):
    if sys.stdin.buffer.readline(32)!=b"contained\n":
        raise ValueError("Missing native handshake")
    d=config.parent
    spec=json.loads(config.read_bytes())
    if (not d.is_relative_to(REPO/"runs") or not d.name.startswith("d400-fused-support-")
            or spec["bindings"]!=bindings() or spec["installation"]!=inventory(APP)
            or Path.cwd()!=APP or Path(sys.executable).resolve()!=RUNTIME
            or spec["fixtures"]!=[list(fixture_job(12,True)),list(fixture_job(96,False))]):
        raise ValueError("Missing or stale disposable-only custody")
    # Both source menus complete and seal before restoration of either input.
    sources={}
    order={}
    for j,r,_ in spec["fixtures"]:
        out=d / f"{j['job']}-sources"
        out.mkdir(exist_ok=False)
        order[j["job"]]=source_original(j,r,out)
        sources[j["job"]]={str(log["ordinal"]):json.loads((out/f'log-{log["ordinal"]:02d}'/
                                               "source_inventory.json").read_bytes())
                           for log in j["deletion_logs"]}
    frozen=d/"frozen_sources.json"
    record(frozen,sources)
    exact = json.loads(frozen.read_bytes())
    if exact!=sources:
        raise ValueError("Literal source menu changed before cuts")
    restored={}
    for j,_,hist in spec["fixtures"]:
        out=d / f"{j['job']}-cuts"
        out.mkdir(exist_ok=False)
        restored[j["job"]]=cut_original(j,hist,exact[j["job"]],out)
    report={"status":"complete", "source_menu_sha256":sha(frozen.read_bytes()),"source":order,"cuts":restored}
    record(config.with_suffix(".result.json"),report)


def supervise(out):
    if not out.is_relative_to(REPO/"runs") or not out.name.startswith("d400-fused-support-"):
        raise ValueError("Choose an isolated disposable fixture path")
    out.mkdir(exist_ok=False)
    control=out/"launch.json"
    mem=host_memory()
    limits=dict(processes=12,memory_bytes=min(4*GIB,mem["physical"]*85//100,mem["available"]-8*GIB),
                cpu_ms=120000,wall_ms=100000,read_stop_bytes=2*GIB,write_stop_bytes=GIB,
                log_stop_bytes=4<<20)
    spec=dict(scope="D400 disposable, not research",
              bindings=bindings(),installation=inventory(APP),limits=limits,
              fixtures=[list(fixture_job(12,True)),list(fixture_job(96,False))])
    record(control,spec)
    result=guarded_call(control,spec,child_script=Path(__file__).resolve())
    if not result["scheduler"] or result["native"]["stop"] or result["native"]["exit_code"]:
        raise ValueError(result)
    receipts=list(out.glob("*-sources/log-*/leases/permutations-*.committed.json"))
    measurements=[json.loads(r.read_bytes())["measurement"] for r in receipts]
    usage=Counter(m["backend"] for m in measurements)
    if not usage["OpenCL"] or not all(result["scheduler"]["cuts"][j]["counts"].get("P")
                                    for j in result["scheduler"]["cuts"]):
        raise ValueError("The integrated fixture missed the real device or literal positive paths")
    result.update(backend_batches=dict(usage),
                  cumulative_device_ns=sum(m["measured_device_ns"] for m in measurements),
                  explicit_device_cap_bytes=DEVICE_CAP)
    record(out/"QUALIFICATION.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="controller"},sort_keys=True))


if __name__=="__main__":
    sys.dont_write_bytecode=True
    action,arg=sys.argv[1:]
    if action=="child":
        child(Path(arg).resolve(strict=True))
    elif action=="run":
        supervise(Path(arg).resolve())
    else:
        raise SystemExit("Specify a disposable support path")
