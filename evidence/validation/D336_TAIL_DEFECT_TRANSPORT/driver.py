"""D336 Windows Job containment, executed controls, and single serial Discovery tranche."""
from contextlib import ExitStack
from datetime import datetime, timezone
import importlib.util
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import HERE, ROOT, digest, load, require, save
from worker import OUT_DIR, preflight

SCRATCH = ROOT/"runs"/OUT_DIR
NATIVE = HERE.parent/"D334_POLYNOMIAL_REDUCTION_CERTIFICATION/bounded_job.py"
WIN32 = ROOT/"research/d204_windows_supervisor_qualification/win32.py"
EXPIRY = datetime.fromisoformat("2026-12-06T05:24:31+00:00")
MIB = 1<<20
GIB = 1<<30
PHASE_STATES = 640000
PHASE_MOVES = 8000000
MAX_CASES = 32
BASE_LIMITS = {"native_user_s":280,"process_slots":1,"process_memory":2*GIB,"job_memory":4*GIB}
BASE_CAPS = {"transitions":250000,"generated":250001,"retained":20000,"expanded":20000,
             "worker_cpu_s":280,"worker_wall_s":400,"hold_for_stop":False}
FIXTURE_EXPECT = {
    "p4":("PROVISIONAL_POSITIVE",None), "algebra":("FIXTURE_PASS",None),
    "star":("PROVISIONAL_POSITIVE",None), "double":("PROVISIONAL_POSITIVE",None),
    "transition":("INCOMPLETE","transition_cap"), "generated":("INCOMPLETE","generated_cap"),
    "retained":("INCOMPLETE","retained_cap"), "expansion":("INCOMPLETE","expansion_cap"),
    "interrupt":("INCOMPLETE","interruption"), "wall":("INCOMPLETE","interruption"),
    "memory":("FIXTURE_PASS",None), "signed-b":("PROVISIONAL_POSITIVE",None),
    "reverse":("PROVISIONAL_POSITIVE",None)}


def native_binding():
    require(digest(NATIVE)=="36f27c7e3cacc87eee80736f8e0d1d2fd7b50ae12bc98f4776a5bfb1148d6681"
            and digest(WIN32)=="dc1939a8085bfab9e43aca6a9f73460d985e07162bbbd1f24bdd1080db5c0f0e",
            "NATIVE_PRIMITIVE_CHANGED")
    parents = [HERE, WIN32.parent, NATIVE.parent]
    require(not any((p/"__pycache__").exists() for p in parents), "UNVERIFIED_LOCAL_BYTECODE")
    spec = importlib.util.spec_from_file_location("d336_native_binding", NATIVE)
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    return native


def eligible_config(mode, case, direction, lane, cap):
    return {"mode":mode,"case":case,"direction":direction,"lane":lane,"caps":cap,
            "freeze":digest(HERE/"SOURCE_FREEZE.json"),
            "released":digest(HERE/"RELEASE.json") if mode=="discovery" else None}


def native_lane(native, name, config, control=None):
    require(datetime.now(timezone.utc)<EXPIRY and SCRATCH.resolve()==SCRATCH, "EXPIRED_OR_BAD_SCRATCH")
    out = SCRATCH/name
    plan = SCRATCH/f"{name}.json"
    save(plan,config)
    sha = digest(plan)
    preflight(plan,sha)
    out.mkdir(exist_ok=False)
    begin, cpu = time.monotonic(), time.process_time()
    stats = {"name":name,"config_sha256":sha,"native_drain":False,"termination":None,
             "state":"UNSTARTED","started":False}
    w = native.w
    limits = dict(BASE_LIMITS)
    cpu_trip, wall_trip = (292,415) if control is None else (85,115)
    if control == "memory":
        limits["process_memory"],limits["job_memory"] = 192*MIB,256*MIB
    if control == "wall":
        wall_trip = 1.5
    if control is not None:
        limits["native_user_s"] = 80
    with ExitStack() as stack:
        handle = stack.enter_context(w.Owned(w.CreateJob(None,None))).handle
        process = None
        terminal = None
        log = out/"worker.log"
        try:
            native.configure(handle,limits)
            log_stream = stack.enter_context(log.open("xb",buffering=0))
            process = native.launch(
                stack, handle, Path(sys.executable),
                ["-I","-S","-B",str(HERE/"worker.py"),str(plan),sha,str(out)], out,
                {"TMP":str(out),"TEMP":str(out)},log_stream)
            stats["started"] = True
            stop_time = None
            while True:
                metrics = native.measure(handle)
                now = time.monotonic()
                pressure = max(native.tree_size(out),metrics["write_bytes"])
                stats["peak_sampled_pressure_bytes"] = max(stats.get("peak_sampled_pressure_bytes",0),pressure)
                stats["peak_sampled_active"] = max(stats.get("peak_sampled_active",0),metrics["active"])
                if control == "interrupt" and (out/"ready").exists() and stats["termination"] is None:
                    stats["termination"] = "interruption"
                if (out/"stop.request").exists() and stats["termination"] is None:
                    stats["termination"] = "interruption"
                checks = [
                    (now-begin>=wall_trip,"wall"),
                    (datetime.now(timezone.utc)>=EXPIRY,"expiry"),
                    ((metrics["user_ticks"]+metrics["kernel_ticks"])/w.TICKS
                     + time.process_time()-cpu>=cpu_trip,"combined_cpu"),
                    (metrics["read_bytes"]>=64*MIB,"native_read"),
                    (metrics["write_bytes"]>=15*MIB,"native_write"),
                    (pressure>=7*MIB,"output_pressure"),
                ]
                if stats["termination"] is None:
                    stats["termination"] = next((key for condition,key in checks if condition),None)
                if metrics["active"]==0:
                    break
                if stats["termination"] is not None:
                    if stop_time is None:
                        stop_time = now
                        try:
                            with (out/"stop.request").open("xb") as marker:
                                marker.write(stats["termination"].encode("ascii"))
                        except FileExistsError:
                            pass
                    if now-stop_time>2:
                        w.check(w.TerminateJob(handle,native.REJECTED_STATUS))
                        stats["forced"] = True
                        break
                time.sleep(.025)
        except (Exception,KeyboardInterrupt) as error:
            stats["termination"] = stats["termination"] or "controller_exception"
            stats["error"] = f"{type(error).__name__}: {error}"
            traceback.print_exc()
            if native.measure(handle)["active"]:
                w.check(w.TerminateJob(handle,native.REJECTED_STATUS))
        finally:
            until = time.monotonic()+12
            while native.measure(handle)["active"]:
                require(time.monotonic()<until,"UNDRAINED_NATIVE_JOB")
                time.sleep(.025)
            if process is not None:
                require(w.wait(process,1000),"UNDRAINED_WORKER")
                stats["returncode"] = w.exit_code(process)
            stats["native"] = native.measure(handle)
            stats["native_drain"] = True
            stats["native_wall_s"] = round(time.monotonic()-begin,3)
            stats["limits"] = limits | {"cpu_trip_s":cpu_trip,"wall_trip_s":wall_trip}
            if log.exists():
                stats["worker_log_sha256"] = digest(log)
    result = out/"result.json"
    if stats.get("returncode") == 0 and result.is_file() and stats.get("error") is None:
        terminal = load(result)
        stats["state"] = "SEALED" if stats["termination"] is None else "COOPERATIVE_STOP"
        stats["result_sha256"] = digest(result)
    else:
        stats["state"] = "STOPPED_UNSEALED" if stats["termination"] else "FAILED"
    stats["controller_cpu_s"] = round(time.process_time()-cpu,4)
    save(out/"receipt.json",stats)
    return terminal,stats


def small_cap(control):
    cap = {"transitions":10000,"generated":2000,"retained":1000,"expanded":1000,
           "worker_cpu_s":75,"worker_wall_s":100,"hold_for_stop":False}
    if control in ("interrupt","wall"):
        cap["hold_for_stop"] = True
    if control == "transition":
        cap["transitions"] = 1
    if control == "generated":
        cap["generated"] = 2
    if control == "retained":
        cap["retained"] = 1
    if control == "expansion":
        cap["expanded"] = 1
    return cap


def validate_receipt(plan, out, receipt):
    require(receipt["config_sha256"]==digest(plan) and receipt["native_drain"]
            and receipt["native"]["active"]==0 and receipt["returncode"]==0
            and receipt["result_sha256"]==digest(out/"result.json"), "INVALID_TERMINAL_EVIDENCE")
    cfg, row = load(plan), load(out/"result.json")
    require(row.get("id",row.get("case"))==cfg["case"],"TERMINAL_CASE_MISMATCH")
    if "states_generated" in row:
        require(row["lane"]==cfg["lane"] and row["states_generated"]==row["attempted_transitions"]+1,
                "TERMINAL_LANE_OR_GENERATION_COUNT")
        counts = {"transitions":"attempted_transitions","generated":"states_generated",
                  "retained":"states_retained","expanded":"states_expanded"}
        for cap,key in counts.items():
            require(type(row[key]) is int and 0<=row[key]<=cfg["caps"][cap],f"INVALID_COUNTER {key}")
        require(row["states_retained"]>=row["states_expanded"]>=row["expanded_completely"],
                "INCONSISTENT_TERMINAL_COUNTERS")
    return row


def fixtures(native, group, cases):
    rows = []
    for key in cases:
        case, receipt = native_lane(native, f"{group}-{key}",
                                   eligible_config("fixture",key,0,"B" if key=="signed-b" else "A",
                                                   small_cap(key)),key)
        require(case is not None and receipt["native_drain"] and receipt["native"]["active"]==0,
                f"FIXTURE_NOT_DRAINED {key} {receipt}")
        require(case==validate_receipt(SCRATCH/f"{group}-{key}.json",SCRATCH/f"{group}-{key}",receipt),
                "FIXTURE_INVALID_RECEIPT")
        require((case["disposition"],case.get("reason")) == FIXTURE_EXPECT[key], f"FAILED_CONTROL {key} {case}")
        intended = {"interrupt":"interruption","wall":"wall"}.get(key)
        require(receipt["termination"]==intended and not receipt.get("forced"),f"WRONG_NATIVE_STOP {key}")
        rows.append({"fixture":key,"receipt":receipt,"result":case})
        print(key,case["disposition"],case.get("reason"),flush=True)
    save(SCRATCH/f"{group}-results.json",rows)


def discovery(native):
    require(shutil.disk_usage(SCRATCH).free >= 5*GIB, "INSUFFICIENT_DISK_HEADROOM")
    release=HERE/"RELEASE.json"
    require(release.is_file(),"NO_DISCOVERY_RELEASE")
    save(SCRATCH/"DISCOVERY_START.json",{"release_sha256":digest(release),"time":datetime.now(timezone.utc).isoformat()})
    overall = {"lanes_started":0,"generated":0,"retained":0,"expanded":0,"transitions":0,
               "native_starts":0,"native_cpu_s":0.0,"controller_cpu_s":0.0,
               "read_bytes":0,"write_bytes":0}
    records = []
    wall0 = time.monotonic()
    reason = None
    for case in load(HERE/"ORIGINALS.json")["rows"]:
        for direction in (0,1):
            a_goal = None
            for lane in ("A","B"):
                ident = f"science-{case['id'].lower()}-{direction}-{lane.lower()}"
                if a_goal is not None:
                    records.append({"case":case["id"],"direction":direction,"lane":lane,
                                    "disposition":"PROVISIONAL_POSITIVE_INHERITED_A","from":a_goal})
                    continue
                remaining = {
                    "transitions":PHASE_MOVES-overall["transitions"],
                    "generated":PHASE_STATES-overall["generated"],
                    "retained":PHASE_STATES-overall["retained"],"expanded":PHASE_STATES-overall["expanded"],
                }
                trips = [(min(remaining.values())<=0,"phase_state_or_transition_cap"),
                         (overall["lanes_started"]>=MAX_CASES,"phase_lane_cap"),
                         (overall["native_starts"]+overall["lanes_started"]+4>100,"phase_jobs"),
                         (overall["native_cpu_s"]+overall["controller_cpu_s"]+340>14400,"phase_cpu"),
                         (time.monotonic()-wall0+420>14400,"phase_wall"),
                         (overall["read_bytes"]+64*MIB>8*GIB,"phase_read"),
                         (overall["write_bytes"]+16*MIB>4*GIB,"phase_write"),
                         (native.tree_size(SCRATCH)+32*MIB>4*GIB,"phase_scratch")]
                reason=reason or next((key for cond,key in trips if cond),None)
                if reason:
                    records.append({"case":case["id"],"direction":direction,"lane":lane,
                                    "disposition":"UNVISITED","reason":reason})
                    continue
                cap = BASE_CAPS | {k:min(BASE_CAPS[k],avail) for k,avail in remaining.items()}
                cfg=eligible_config("discovery",case["id"],direction,lane,cap)
                result, receipt = native_lane(native,ident,cfg)
                overall["lanes_started"]+=1
                native_row=receipt["native"]
                overall["native_starts"]+=native_row["started"]
                overall["native_cpu_s"]+=(native_row["user_ticks"]+native_row["kernel_ticks"])/native.w.TICKS
                overall["controller_cpu_s"]+=receipt["controller_cpu_s"]
                for key in ("read_bytes","write_bytes"):
                    overall[key]+=native_row[key]
                if result is None:
                    reason="scientific_terminal_requires_review"
                    for key in ("generated","retained","expanded","transitions"):
                        overall[key]+=cap[key]
                    state={"disposition":"INCOMPLETE_UNSEALED","reason":receipt["termination"]}
                else:
                    require(result==validate_receipt(SCRATCH/f"{ident}.json",SCRATCH/ident,receipt),
                            "SCIENTIFIC_INVALID_RECEIPT")
                    for key, label in (("generated","states_generated"),("retained","states_retained"),
                                       ("expanded","states_expanded"),("transitions","attempted_transitions")):
                        overall[key]+=result[label]
                    state={"disposition":result["disposition"],"reason":result["reason"],
                           "result_sha256":receipt["result_sha256"],
                           "states":result["states_retained"],"moves":result["attempted_transitions"],
                           "closed_positive":result["plateaus"]["closed_positive"]}
                    if receipt["termination"] is not None:
                        reason="supervisor_stop"
                        state.update(disposition="INCOMPLETE",reason=receipt["termination"],
                                     worker_disposition=result["disposition"])
                    elif lane=="A" and state["disposition"]=="PROVISIONAL_POSITIVE":
                        a_goal=ident
                records.append({"case":case["id"],"direction":direction,"lane":lane,"run":ident,**state})
                print(records[-1],flush=True)
    save(SCRATCH/"DISCOVERY_RESULT.json",{"records":records,"totals":overall,
                                        "controller_wall_s":round(time.monotonic()-wall0,3),"reason":reason})


def main():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "UNQUALIFIED_SUPERVISOR")
    SCRATCH.mkdir(exist_ok=True)
    native=native_binding()
    if sys.argv[1:] == ["discovery"]:
        discovery(native)
    elif sys.argv[1] == "fixtures":
        group=sys.argv[2]
        require(group in ("qualification","repair1","repair2","repair3"),"BAD_FIXTURE_GROUP")
        cases=list(FIXTURE_EXPECT) if sys.argv[3:] == ["all"] else sys.argv[3:]
        require(cases and len(cases)==len(set(cases)) and set(cases)<=FIXTURE_EXPECT.keys(),"UNKNOWN_FIXTURE")
        fixtures(native,group,cases)
    else:
        raise ValueError("expected fixtures or discovery")


if __name__ == "__main__":
    main()
