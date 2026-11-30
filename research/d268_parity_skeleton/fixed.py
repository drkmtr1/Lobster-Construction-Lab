"""Fixed D268 verification, without a discovery entry point."""

from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT/"research/d268_parity_skeleton"
OUT = ROOT/"evidence/validation/D268_PARITY_SKELETON"
PRIOR = ROOT/"evidence/validation/D267_EVEN_PACKETS/FREEZE_002.json"
LIMITS = {"events":4_000_000,"input_mib":96,"output_mib":48,"named_evaluations":64,
          "cpu_seconds":180,"wall_seconds":360}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def imports():
    seen = set()
    for module in tuple(sys.modules.values()):
        location = getattr(module,"__file__",None)
        if location:
            p = Path(location).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                seen.add(p.relative_to(ROOT).as_posix())
    return seen


def checker(entry, c, meter):
    from lcl.verify import verify_certificate
    from research.d242_binary_interior_kernel.originals import original, reverse

    p = entry["profile"]
    labels,trace,folded = c.reconstruct(p,entry["spec"],meter.charge)
    result = []
    for v in (0,1):
        side = p if v==0 else p[::-1]
        lab = labels if v==0 else {reverse(n):label for n,label in labels.items()}
        graph = original(side)
        require(len(lab)<=160 and set(lab)==set(graph["vertices"]), "complete frozen named graph")
        audit = [abs(lab[f"s:{i}"]-lab[f"s:{i+1}"]) for i in range(3)]
        for s, part in enumerate(side):
            for i,q in enumerate(part):
                parent=f"b:{s}:{i}"
                audit.append(abs(lab[parent]-lab[f"s:{s}"]))
                audit.extend(abs(lab[parent]-lab[f"l:{s}:{i}:{j}"]) for j in range(q))
        require(sorted(lab.values())==list(range(len(lab))) and sorted(audit)==list(range(1,len(lab))),
                "independent named vertices and actual edge spectrum")
        folding = None
        if folded:
            outward = (3,0) if v else (0,3)
            old, restored = [], []
            folding = list(audit)
            indices = (3,3+sum(q+1 for section in side[:3] for q in section))
            for end in outward:
                idx = indices[int(end==3)]
                restored.append(audit[idx])
                old.append(abs(lab[f"b:{end}:0"]-lab[f"s:{1 if end==0 else 2}"]))
                folding[idx]=old[-1]
            x,y,_,_=trace["marks"]
            require(old==[x,len(lab)-1-y] and restored==old[::-1]
                    and sorted(folding)==list(range(1,len(lab))),
                    "exact alternate folded spectrum and literal exterior exchange")
        meter.charge(12*(len(audit)+1))
        meter.named += 1
        require(meter.named<=LIMITS["named_evaluations"],"fixed checker budget")
        digest=entry["digests"][v]
        checked=verify_certificate(graph,lab,expected_graph_digest=digest)
        require(checked["valid"] and checked["edge_differences"]==audit,
                "unchanged original-target checker matches independent audit")
        result.append({"graph_digest":digest,"labels":lab,"differences":audit,"fold":folding})
    return {"id":entry["id"],"profile":p,"spec":entry["spec"],"trace":trace,"labelings":result}


def skeleton_inventory(c, profile, ports, ends, second):
    labels = c.skeleton(profile,ports,ends)
    h,m = c.height(profile),labels["s:2"]
    weights = [abs(labels[f"s:{s}"]-labels[f"s:{s+1}"]) for s in range(3)]
    for vertex in ports.values():
        s=int(vertex.split(":")[1])
        root=1 if s<=1 else 2
        weights.append(abs(labels[vertex]-labels[f"s:{root}"]))
    stop = h if second else h-1
    want = [0,*range(1,(h+1 if second else h+2)+1),*range(m-stop,m+1)]
    high_min = m-h-(1 if second else 2)
    require(sorted(labels.values())==want and sorted(weights)==list(range(1,stop+1))+list(range(high_min,m+1)),
            "exact skeleton and separate inventory")
    if second:
        require(abs(labels["s:0"]-labels["b:0:0"])==labels["b:0:0"]==1
                and abs(labels["s:3"]-labels["b:3:0"])==m-labels["b:3:0"]==4,
                "individual exterior preservation")


def fixtures(c, native, prior, meter, attempt):
    from research.d267_even_packets.construct import registry
    from research.d253_size_six_cap.named import exact_rows

    require("BBBB" in registry()[0] and len(registry()[0])==13,"D267 distinct host census fixture")
    docs=[
        ([[2],[1]*4,[2]*13,[1]],"preservation"),
        ([[1],[2]*2,[1]*15,[2]],"preservation"),
        ([[2],[1,2],[2]*13+[1,2],[2]],"exchange"),
    ]
    tests = []
    for profile, expected in docs:
        selected, ports, ends = c.select_parity(profile)
        require((selected=="preservation")== (expected=="preservation")
                and c.parity(profile,ports,ends)==0,"parity classification fixtures")
        skeleton_inventory(c,profile,ports,ends,expected=="preservation")
        tests.append({"profile":profile,"mode":selected,"ports":ports,"ends":ends})
    for h,l in ((11,2),(13,20)):
        for t in (1,2):
            profile = [[2],[1]*l,[1]*(2*h-3-l),[t]]
            a,b=c.marked_ports(profile,3,2)
            x,y=c.marked_ports(profile,2,1)
            require(c.parity(profile,a,b)==1 and c.parity(profile,x,y)==0,
                    "same original, standard failure and alternate admission")
    ray_controls=[]
    for mark in ((2,0),(3,1)):
        for t in (1,3,5,7,101):
            rows=c.source(6,mark,t,meter.charge)
            ray_controls.append({"mark":mark,"t":t,"rows":rows})
        prior.reject("even-exterior-ray",lambda:c.ray(mark,2),"odd dominant exterior")
    reservoir = c.right_gap(c.G6B,4,2,"L5",18)[:-18]
    changes={0:("L1",4),13:("L1",17),8:("L8",5),12:("L8",9)}
    indices=Counter(h for h,*_ in reservoir)
    for i in range(18):
        role,w=changes.get(i,("H5",17-i))
        reservoir.append((role,4+i,2+w,indices[role]))
        indices[role]+=1
    exact_rows(reservoir,meter.charge,True)
    require(indices["H5"]==15 and indices["L1"]==indices["L8"]==3
            and all(((i>=13)==(w>=11))==(h[0]=="L") for h,i,w,_ in reservoir),
            "exact mixed-extreme H5 reservoir and renewed cut")
    source = Path("evidence/validation/D267_EVEN_PACKETS/FREEZE_002.json")
    try:
        with ExitStack() as stack:
            native.locked_file(stack,source)
    except RuntimeError as e:
        require("different opened object" in str(e),"precise historical relative path rejection")
    else:
        raise ValueError("relative file identity fixture was accepted")
    with ExitStack() as stack:
        native.locked_file(stack,ROOT/source)
    absent=attempt/"interruption"
    absent.mkdir()
    candidate=absent/"candidate.json"
    try:
        prior.durable_candidate(absent,"candidate",{"fixture":True},meter,True)
    except InterruptedError:
        _,digest,size=meter.read(candidate)
        try:
            prior.durable_candidate(absent,"candidate",{"bad":True},meter)
        except FileExistsError:
            meter.read(candidate,digest)
        else:
            raise ValueError("overwrote interrupted publication")
        meter.write(absent/"terminal.json",{"status":"INTERRUPTED","sha256":digest,"bytes":size,
                                           "promoted":False,"collision_rejected":True})
    else:
        raise ValueError("fixed interruption did not occur")
    meter.write(attempt/"fixtures.json",{"parity":tests,"hard_comparisons":4,"bbbb_retained":True,
                                       "absolute_path":True,"relative_rejected":True,
                                       "ray_controls":ray_controls,"reservoir":reservoir})


def main():
    first_cpu, first_wall = process_time(), perf_counter()
    require(Path.cwd().resolve()==ROOT and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "exact isolated fixed invocation")
    p=PRIOR.read_bytes()
    require(sha256(p).hexdigest()=="6f1eb7bfd9a9b58c60db52b77f9204a7e7104c222bd4d5bb2a1aaa65ba9ffdc7",
            "D267 closure reference")
    allow={rel for rel in json.loads(p)["sources"] if rel.endswith(".py")} | {
        file.relative_to(ROOT).as_posix() for file in HERE.glob("*.py")}
    for rel in allow:
        file=ROOT/rel
        require(not file.with_suffix(".pyc").exists()
                and not list((file.parent/"__pycache__").glob(file.stem+".*.pyc")), "repo cache: "+rel)
    sys.path.insert(0,str(ROOT))
    from lcl.verify import verify_certificate
    from research.d204_readiness_v4 import native
    from research.d254_archived_donor.crosswalk import Meter
    from research.d264_small_right import fixed as retained
    from research.d265_adjacent_five import fixed as prior
    from research.d268_parity_skeleton import construct as c, targets

    require(callable(verify_certificate),"actual checker closure")
    seen=imports()
    require(seen<=allow,"reviewed imported source closure: "+repr(sorted(seen-allow)))
    paths={rel:ROOT/rel for rel in sorted(seen)}
    paths.update(wrapper=HERE/"launch.ps1",registration=OUT/"REGISTRATION.md",predecessor=PRIOR)
    runtime=retained.runtime()
    opening,roster_path=OUT/"FREEZE.json",OUT/"ORIGINALS.json"
    if sys.argv[1:]==["freeze"]:
        payload=retained.write(roster_path,targets.roster())
        frozen=retained.write(opening,{"schema":"lcl.d268.fixed.v1","sources":retained.binding(paths),
                              "runtime":runtime,"limits":LIMITS,"originals":sha256(payload).hexdigest()})
        print(sha256(frozen).hexdigest())
        return
    require(len(sys.argv)==4 and sys.argv[1]=="verify" and re.fullmatch("[a-f0-9]{64}",sys.argv[2])
            and re.fullmatch("fixed-[a-z0-9-]+",sys.argv[3]),"fresh bound fixed verification identity")
    attempt=OUT/sys.argv[3]
    attempt.mkdir()
    meter=Meter(LIMITS)
    try:
        with ExitStack() as stack:
            for file in (*paths.values(),opening,roster_path):
                native.locked_file(stack,file)
            freeze,_,_=meter.read(opening,sys.argv[2])
            require(freeze["schema"]=="lcl.d268.fixed.v1" and freeze["limits"]==LIMITS
                    and freeze["sources"]==retained.binding(paths) and freeze["runtime"]==runtime,
                    "exact fixed admission binding")
            roster,_,_=meter.read(roster_path,freeze["originals"])
            require(roster==targets.roster(),"frozen original controls")
            with native.Owned(native.CreateJob(None,None)) as job:
                retained.native_job(native,job.handle)
                meter.write(attempt/"admission.json",{"freeze":sys.argv[2],"originals":freeze["originals"],
                            "discovery":False,"runtime":runtime,"commit_limit":512*1024**2})
                fixtures(c,native,prior,meter,attempt)
                certs={}
                for entry in roster:
                    certs[entry["id"]]=prior.durable_candidate(attempt,entry["id"],checker(entry,c,meter),meter)
                require(imports()==seen and freeze["sources"]==retained.binding(paths)
                        and retained.runtime()==runtime,"verified end-of-run binding")
                stats=native.accounting(job.handle)
                peak=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                require(stats["active"]==stats["lifetime"]==1 and 0<peak.peak_process<=512*1024**2
                        and 0<peak.peak_job<=512*1024**2,"observed fixed native commitment")
                report=meter.measurements()|{"status":"PASS","custody":certs,"search_nodes":0,"native":stats,
                        "peak_process":peak.peak_process,"peak_job":peak.peak_job,
                        "whole_cpu_s":process_time()-first_cpu,"whole_wall_s":perf_counter()-first_wall}
                meter.write(attempt/"receipt.json",report)
                print(json.dumps(report))
    except Exception as error:
        retained.write(attempt/"failure.json",meter.measurements()|{"error":type(error).__name__,"cause":str(error),
                       "whole_cpu_s":process_time()-first_cpu,"whole_wall_s":perf_counter()-first_wall})
        raise


if __name__=="__main__":
    main()
