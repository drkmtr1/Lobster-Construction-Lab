"""Reconcile exact retained native accounts with the revision 9 schema 2 packet."""
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
import sys
from zipfile import ZipFile


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return sha256(data).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8",newline="\n") as out:
        json.dump(value,out,sort_keys=True,indent=2)
        out.write("\n")


def ref(path):
    return {"path":path.as_posix(),"sha256":digest(path.read_bytes())}


def account(base, scratch):
    root=Path.cwd().resolve()
    sys.path.insert(0,str(root/"tools"))
    import lcl_workflow as workflow
    state=read(scratch/"DISCOVERY_RESULT.json")
    packet=base/"PACKET.json"
    data=read(packet)
    with ZipFile(base/"PREPARATION_R1"/"ORIGINAL_R1.zip") as zipped:
        r1=json.loads(zipped.read("run/QUALIFICATION.json"))["jobs"]
    r2=read(base/"QUALIFICATION.json")["jobs"]
    dest=base/"TERMINALS"
    dest.mkdir(exist_ok=False)
    events=[]
    counter=[]
    maxima={"jobs":63,"cpu_ms":11_340_000,"wall_ms":15_120_000,"nodes":630_000_000,
            "events":630_000_000_000,"read_bytes":63*(1<<30),"write_bytes":8064*(1<<20),
            "raw_bytes":2016*(1<<20)}
    total=dict.fromkeys(maxima,0)
    offset=0
    authority=ref(packet)
    admission=ref(base/"ADMISSION.md")
    support_scope=ref(base/"RECOVERY.md")
    freeze=ref(base/"SOURCE_FREEZE.json")
    for label,jobs in (("qualification-r1",r1),("qualification-r2",r2),("scientific-initial",state["jobs"])):
        scientific=label=="scientific-initial"
        phase_support={"jobs":len(jobs),"worker_cpu_seconds":0.0,"controller_cpu_seconds":0.0,
                       "active_wall_seconds":0.0,"raw_bytes":0,"read_bytes":0,"write_bytes":0}
        for native in jobs:
            slug=native["id"]
            ended=native["end_ms"]+offset
            started=native["start_ms"]+offset
            if scientific and ended-started>240_000:
                raise ValueError("science wall receipt violates issued cap")
            controller=native["controller_seconds"]
            worker=native["worker_seconds"]
            raw=native["raw_bytes"]
            peak=native["ready"]["outer"]["job"]["peak_job_commit"]
            common={"workers":2,"cpu_ms":ceil((controller+worker)*1000),
                    "memory_bytes":peak,"output_bytes":raw,"scratch_bytes":raw,
                    "read_bytes":native["read_bytes"],"write_bytes":native["write_bytes"]}
            event={"sequence":len(events)+1,"id":f"{label}-{slug}","session":"one-integrator-session",
                   "start_ms":started,"end_ms":ended,"free_bytes":native["free_bytes"]}
            stage="allocation" if slug.startswith("alloc-") else "queries"
            final_file=dest/f"{label}-{slug}.json"
            if scientific:
                result=read(scratch/f"{slug}-DISPOSITION.json")
                config=read(scratch/(slug+".json"))
                sealed=result["status"]!="INCOMPLETE_UNSEALED"
                # Native time/byte/peak observations survive an unsealed worker.
                # Only missing worker counters take their individual maxima.
                nodes=result["counts"]["nodes"] if sealed else 10_000_000
                elementary=result["counts"]["events"] if sealed else 10_000_000_000
                named=config["operand"]["original"] if stage=="allocation" else None
                order=named["order"] if named is not None and named["graph"] is not None else 0
                status=("resource_incomplete" if result["status"]=="INCOMPLETE" else
                        "provisional" if sealed else "unsealed")
                signoff={"native":native,"result":result,
                         "config_sha256":ref(scratch/(slug+".json"))["sha256"],"question":slug}
                save(final_file,signoff)
                event.update(stage=stage,kind="science",release="initial",allocation="science",
                             question=slug,outcome=status,prior=None,repair=None,
                             charges=common|{"cases":1,"nodes":nodes,"order":order},
                             evidence={"permission":authority,"admission":admission,"freeze":freeze,
                                       "run_identity":ref(final_file),"receipt":ref(final_file)})
                batch={"jobs":1,"cpu_ms":common["cpu_ms"],"wall_ms":ended-event["start_ms"],
                       "nodes":nodes,"events":elementary,"read_bytes":common["read_bytes"],
                       "write_bytes":common["write_bytes"],"raw_bytes":common["output_bytes"]}
                for k,v in batch.items():
                    total[k]+=v
                counter.append({"job":slug,"charged":batch,"status":result["status"]})
            else:
                save(final_file,native)
                event.update(stage="queries",kind="support",operation="fixture",scope="support-only",
                             repair=None,charges=common,evidence={"receipt":ref(final_file),
                                                                 "permission_and_scope":support_scope})
                phase_support["worker_cpu_seconds"]+=worker
                phase_support["controller_cpu_seconds"]+=controller
                phase_support["active_wall_seconds"]+=native["wall_seconds"]
                for metric in ("raw_bytes","read_bytes","write_bytes"):
                    phase_support[metric]+=native[metric]
            events.append(event)
        if not scientific:
            counter.append({"phase":label,"actual_native_support":phase_support})
        offset+=max((j["end_ms"] for j in jobs),default=0)+1
    for k,t in total.items():
        if t>maxima[k]:
            raise ValueError("aggregate exceeds issued cap "+k)
    ledger={"schema":2,"task_id":data["task_id"],"packet_sha256":ref(packet)["sha256"],
            "previous":None,"events":events}
    saved=base/"SCHEMA2_LEDGER.json"
    save(saved,ledger)
    verdict=workflow.accounting(root,packet.as_posix(),saved.as_posix())
    save(base/"SCIENCE_ACCOUNT.json",{"science_initial":total,"maximums":maxima,"charges":counter,
         "schema2_result":verdict,"native_outer":state["outer"],"reruns_released":0})
    print(total)


if __name__=="__main__":
    account(Path(sys.argv[1]),Path(sys.argv[2]))
