"""Attributed, suspended Windows Job launches for one Python worker."""
from contextlib import contextmanager
from hashlib import file_digest
import ctypes as ct
import importlib.util
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEGACY = HERE.parent/"D334_POLYNOMIAL_REDUCTION_CERTIFICATION/bounded_job.py"
BINDING = ROOT/"research/d204_windows_supervisor_qualification/win32.py"
GIB = 1<<30
DETACHED = 0x0008040C
LEGACY_FLAGS = 0x08080404


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def bindings():
    need(sha(LEGACY)=="36f27c7e3cacc87eee80736f8e0d1d2fd7b50ae12bc98f4776a5bfb1148d6681"
         and sha(BINDING)=="dc1939a8085bfab9e43aca6a9f73460d985e07162bbbd1f24bdd1080db5c0f0e",
         "STALE_NATIVE_BINDINGS")
    need(not any((d/"__pycache__").exists() for d in (HERE,LEGACY.parent,BINDING.parent)),
         "UNBOUND_LOCAL_NATIVE_CACHE")
    spec=importlib.util.spec_from_file_location("d337_native_primitives",LEGACY)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.w.verify_layout()
    return module


def members(w, job):
    class Ids(ct.Structure):
        _fields_=[("assigned",w.DWORD),("count",w.DWORD),("pids",ct.c_size_t*16)]
    ids=Ids()
    w.check(w.QueryJob(job,3,w.OUT(ids),ct.sizeof(ids),None))
    need(0<=ids.count==ids.assigned<=16,"INCOMPLETE_JOB_PID_LIST")
    entries=set(ids.pids[:ids.count])
    need(len(entries)==ids.count and 0 not in entries,"INVALID_JOB_ID_LIST")
    return entries


def observed(w, job, pid, handle=None):
    def inspect(h):
        need(w.in_job(h,job),"PROCESS_NOT_BOUND_TO_JOB")
        stamp=w.sample(h)
        return {"pid":pid,"image":w.image(h),"birth_filetime":stamp["born"]}
    if handle is not None:
        return inspect(handle)
    with w.Owned(w.OpenProcess(0x101000,False,pid)) as entry:
        return inspect(entry.handle)


def snapshot(native, job, known=None):
    w=native.w
    ids=members(w,job)
    data=native.measure(job)
    children=[observed(w,job,pid,None if known is None else known.get(pid)) for pid in sorted(ids)]
    other=w.job_info(job,1,w.JobAccounting)
    return {"pids":children,"job":data,"basic":{"active":other.active,"lifetime":other.lifetime,
                                             "terminated":other.terminated}}


def outer_limits(native, stack):
    w=native.w
    handle=stack.enter_context(w.Owned(w.CreateJob(None,None))).handle
    info=w.ExtendedLimit()
    info.basic.flags=0x8|0x100|0x200
    info.basic.active_limit=2
    info.process_memory=2*GIB
    info.job_memory=4*GIB
    w.check(w.SetJob(handle,w.EXTENDED_LIMIT,w.OUT(info),ct.sizeof(info)))
    assign=w.api("AssignProcessToJobObject",w.BOOL,w.HANDLE,w.HANDLE)
    w.check(assign(handle,w.CurrentProcess()))
    actual=w.job_info(handle,w.EXTENDED_LIMIT,w.ExtendedLimit)
    need((actual.basic.flags,actual.basic.active_limit,actual.process_memory,actual.job_memory)==
         (info.basic.flags,2,2*GIB,4*GIB) and members(w,handle)=={os.getpid()},
         "OUTER_JOB_LIMIT_OR_IDENTITY")
    return handle


def launch(native, stack, job, out, args, log, flags=DETACHED):
    w=native.w
    stdin=stack.enter_context(open("NUL","rb"))
    handles=(msvcrt.get_osfhandle(stdin.fileno()),msvcrt.get_osfhandle(log.fileno()))
    environ={k:v for k,v in os.environ.items() if not k.upper().startswith(("PYTHON","LEAN_","LAKE_","ELAN_","MATHLIB_"))}
    environ.update(TEMP=str(out),TMP=str(out))
    env=ct.create_unicode_buffer("\0".join(f"{k}={environ[k]}" for k in sorted(environ,key=str.upper))+"\0\0")
    exe=Path(sys.executable)
    cmd=ct.create_unicode_buffer(subprocess.list2cmdline([str(exe),*args]))
    info=w.ProcessInfo()
    for h in handles:
        os.set_handle_inheritable(h,True)
    try:
        with w.attributes(job,*handles) as attrs:
            st=w.StartupEx()
            st.startup.length=ct.sizeof(st)
            st.startup.flags=0x100
            st.startup.stdin,st.startup.stdout=handles
            st.startup.stderr=handles[1]
            st.attributes=attrs
            w.check(w.CreateProcess(str(exe),cmd,None,None,True,flags,env,str(out),w.OUT(st),w.OUT(info)))
    finally:
        for h in handles:
            os.set_handle_inheritable(h,False)
    proc=stack.enter_context(w.Owned(info.process)).handle
    thread=stack.enter_context(w.Owned(info.thread)).handle
    need(Path(w.image(proc)).samefile(exe) and w.in_job(proc,job),"LAUNCHED_IMAGE_OR_JOB_MISMATCH")
    return info.pid,proc,thread


def resume(native, thread):
    need(native.w.ResumeThread(thread)==1,"INCORRECT_RESUME_COUNT")


def drain(native, job, process=None, stop=False):
    w=native.w
    if stop and members(w,job):
        w.check(w.TerminateJob(job,native.REJECTED_STATUS))
    deadline=time.monotonic()+8
    while members(w,job) or native.measure(job)["active"]:
        need(time.monotonic()<deadline,"UNOBSERVED_NATIVE_DRAIN")
        time.sleep(.025)
    need(process is None or w.wait(process,1000),"UNDRAINED_WORKER_HANDLE")
    return snapshot(native,job)


def write(path, report):
    with path.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(report,f,indent=2)
        f.write("\n")


def probe(root, style):
    from contextlib import ExitStack
    out=root/style
    out.mkdir(exist_ok=False)
    native=bindings()
    w=native.w
    settings={"native_user_s":30,"process_slots":2,"process_memory":2*GIB,"job_memory":4*GIB}
    body=("import os, pathlib, time\n"
          "with open('ready','x') as f: f.write(str(os.getpid()))\n"
          "until=time.monotonic()+8\n"
          "while not pathlib.Path('finish').exists():\n"
          "    if time.monotonic()>until: raise SystemExit(4)\n"
          "    time.sleep(.025)\n")
    report={"style":style,"settings":settings,"controller_pid":os.getpid()}
    with ExitStack() as stack:
        outer=outer_limits(native,stack) if style=="detached" else None
        job=stack.enter_context(w.Owned(w.CreateJob(None,None))).handle
        native.configure(job,settings)
        log=stack.enter_context((out/"child.log").open("xb",buffering=0))
        p=None
        try:
            pid,p,th=launch(native,stack,job,out,["-I","-S","-B","-c",body],log,
                            DETACHED if style=="detached" else LEGACY_FLAGS)
            report["launch_pid"]=pid
            report["before_resume"]=snapshot(native,job,{pid:p})
            if outer is not None:
                report["outer_before_resume"]=snapshot(native,outer,{pid:p,os.getpid():w.CurrentProcess()})
            resume(native,th)
            until=time.monotonic()+5
            while not (out/"ready").is_file() and time.monotonic()<until:
                time.sleep(.025)
            need((out/"ready").read_text()==str(pid),"WRONG_WORKER_HANDSHAKE")
            report["while_ready"]=snapshot(native,job,{pid:p})
            if outer is not None:
                report["outer_while_ready"]=snapshot(native,outer,{pid:p,os.getpid():w.CurrentProcess()})
            (out/"finish").open("xb").close()
            report["drain"]=drain(native,job,p)
            if outer is not None:
                report["outer_after_worker"]=snapshot(native,outer,{os.getpid():w.CurrentProcess()})
            report["returncode"]=w.exit_code(p)
        except Exception as e:
            report["error"]=f"{type(e).__name__}: {e}"
            report["drain"]=drain(native,job,p,stop=True)
        finally:
            write(out/"attribution.json",report)
    print(style,report)
    return int("error" in report or report["returncode"]!=0)


if __name__=="__main__":
    sys.exit(probe(Path(sys.argv[1]).resolve(), sys.argv[2]))
