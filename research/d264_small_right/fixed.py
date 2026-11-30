"""D264 one-worker fixed verification and exact closure binding."""

from collections import Counter
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"evidence/validation/D264_SMALL_RIGHT"
LIMITS = {"events":4_000_000,"cpu_seconds":200,"wall_seconds":420,
          "named_evaluations":64,"input_mib":80,"output_mib":36}
SOURCES = set("""
lcl/__init__.py
lcl/verify.py
research/d204_readiness_v4/native.py
research/d242_binary_interior_kernel/originals.py
research/d244_terminal_cap/audit.py
research/d244_terminal_cap/model.py
research/d253_size_six_cap/audit.py
research/d253_size_six_cap/model.py
research/d253_size_six_cap/named.py
research/d254_archived_donor/crosswalk.py
research/d259_small_return/core.py
research/d259_small_return/fixed.py
research/d259_small_return/packets.py
research/d259_small_return/targets.py
research/d260_h2_bank/bank.py
research/d261_exceptional_basis/basis.py
research/d262_common_seven/construct.py
research/d262_common_seven/joins.py
research/d262_common_seven/targets.py
research/d263_balanced_pair/fixed.py
research/d263_balanced_pair/construct.py
research/d263_balanced_pair/joins.py
research/d263_balanced_pair/targets.py
research/d264_small_right/construct.py
research/d264_small_right/reconstruction.py
research/d264_small_right/weighted.py
research/d264_small_right/fixed.py
""".split())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def binding(inputs):
    items = {}
    for key,path in inputs.items():
        size = path.stat().st_size
        require(size<=16*1024**2,"bounded frozen input")
        data = path.read_bytes()
        require(len(data)==size,"stable frozen input")
        items[key] = {"bytes":size,"sha256":sha256(data).hexdigest()}
    return items


def cache_check():
    for rel in SOURCES:
        p = ROOT/rel
        require(not p.with_suffix(".pyc").exists() and
                not list((p.parent/"__pycache__").glob(p.stem+".*.pyc")),"repository cache: "+rel)


def closure():
    observed = set()
    for mod in tuple(sys.modules.values()):
        filename = getattr(mod,"__file__",None)
        if filename:
            p = Path(filename).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                observed.add(p.relative_to(ROOT).as_posix())
    require(observed==SOURCES,"exact source closure: "+repr(sorted(observed^SOURCES)))
    cache_check()


def runtime():
    dll = ctypes.create_unicode_buffer(32768)
    fn = ctypes.windll.kernel32.GetModuleFileNameW
    fn.argtypes = (ctypes.c_void_p,ctypes.c_wchar_p,ctypes.c_ulong)
    fn.restype = ctypes.c_ulong
    size = fn(ctypes.c_void_p(sys.dllhandle),dll,len(dll))
    exe = Path(sys.executable).resolve()
    require(sys.platform=="win32" and sys.version_info[:2] in ((3,12),(3,13))
            and exe.parent.parent==ROOT/".venv" and 0<size<len(dll)
            and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual isolated venv")
    return binding({"executable":exe,"base":Path(sys._base_executable),"loaded_dll":Path(dll.value),
                    "config":exe.parent.parent/"pyvenv.cfg"})


def write(path, obj):
    raw = (json.dumps(obj,separators=(",",":"),allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    return raw


def native_job(native, job):
    native.verify_layout()
    cap = native.ExtendedLimit()
    cap.basic.flags = 0x0008 | 0x0100 | 0x0200
    cap.basic.active_limit = 1
    cap.process_memory = cap.job_memory = 512*1024**2
    native.check(native.SetJob(job,native.EXTENDED_LIMIT,native.OUT(cap),ctypes.sizeof(cap)))
    assign = native.api("AssignProcessToJobObject",native.BOOL,native.HANDLE,native.HANDLE)
    native.check(assign(job,native.CurrentProcess()))
    current = native.job_info(job,native.EXTENDED_LIMIT,native.ExtendedLimit)
    require(native.in_job(native.CurrentProcess(),job) and current.basic.active_limit==1
            and current.process_memory==current.job_memory==512*1024**2
            and current.basic.flags&cap.basic.flags==cap.basic.flags,"actual one-worker fixed Job")


def regressions(construct,reconstruction,weighted,basis,meter):
    raw,c = construct.marked_control(meter.charge)
    expected = construct.quotas(7,5,(1,1,1))
    reconstruction.audit(raw,expected,c,meter.charge)
    marked = reconstruction.indexed(raw)
    pumped = reconstruction.pump(marked,c,meter.charge)
    require(Counter(h for h,*_ in pumped)==construct.quotas(7,7,(1,1,1)),"named local pump target")
    malformed = list(raw)
    malformed[0] = (raw[0][0],raw[0][1],raw[1][2])
    wrong_index = [(*r[:3],5 if r[0]=="L4" and r[1]==2 else r[3]) for r in marked]
    bad = [lambda:reconstruction.audit(malformed,expected,c,meter.charge),
           lambda:reconstruction.audit(raw,expected,2,meter.charge),
           lambda:reconstruction.pump(wrong_index,c,meter.charge),
           lambda:reconstruction.audit(raw,expected|{"L4":3},c,meter.charge),
           lambda:construct.supply(2,0,1,meter.charge)]
    packed = []
    for u,m in ((1,0),(1,3),(3,2),(5,0),(7,3)):
        old,cut = construct.supply(u,m,161,meter.charge)
        pattern = basis.extract(old,"L4",meter.charge)
        a,small = weighted.place(pattern,weighted.threshold(pattern,3),meter.charge)
        b,tail = weighted.place(pattern,weighted.threshold(pattern,6),meter.charge,6)
        next_a = reconstruction.pump(b,tail["cut"],meter.charge)
        require(basis.extract(next_a,"L4",meter.charge)==pattern,"exact weighted/pump pattern round trip")
        bad.append(lambda p=pattern:weighted.place(p,weighted.threshold(p,3)-1,meter.charge))
        packed.append({"key":[u,m],"M_source":len(old)-1,"source_cut":cut,"pattern":pattern,
                       "source":old,"compression":a,"tail":b,"pumped":next_a,"stats":[small,tail]})
    for validate in bad:
        try:
            validate()
        except ValueError:
            continue
        raise ValueError("adverse control accepted")
    return pumped,{"marked":{"source":marked,"cut":c,"pumped":pumped},"weighted":packed,
                   "adverse_rejections":len(bad)}


def main():
    start_cpu,start_wall = process_time(),perf_counter()
    mode = sys.argv[1]
    require(mode in ("freeze","verify") and Path.cwd().resolve()==ROOT,"exact fixed entry")
    cache_check()
    sys.path.insert(0,str(ROOT))
    from research.d204_readiness_v4 import native
    from research.d254_archived_donor.crosswalk import Meter
    from research.d261_exceptional_basis import basis
    from research.d264_small_right import construct,reconstruction,weighted
    closure()
    declared = {s:ROOT/s for s in SOURCES}
    declared["registration"] = OUT/"REGISTRATION.md"
    actual_runtime = runtime()
    if mode=="freeze":
        roster = write(OUT/"ORIGINALS.json",reconstruction.freeze())
        manifest = {"schema":"lcl.d264.fixed.freeze.v1","runtime":actual_runtime,"sources":binding(declared),
                    "originals":sha256(roster).hexdigest(),"limits":LIMITS}
        raw = write(OUT/"FREEZE.json",manifest)
        print(sha256(raw).hexdigest())
        return
    require(len(sys.argv)==4,"exact fresh fixed admission")
    tag = sys.argv[3]
    require(tag.startswith("fixed-") and all(c in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in tag),"attempt ID")
    attempt = OUT/tag
    attempt.mkdir()
    with ExitStack() as stack:
        for p in (*declared.values(),OUT/"FREEZE.json",OUT/"ORIGINALS.json"):
            native.locked_file(stack,p)
        meter = Meter(LIMITS)
        freeze,_,_ = meter.read(OUT/"FREEZE.json",sys.argv[2])
        require(freeze["schema"]=="lcl.d264.fixed.freeze.v1" and freeze["limits"]==LIMITS
                and freeze["runtime"]==actual_runtime and freeze["sources"]==binding(declared),"fresh frozen admission")
        roster,_,_ = meter.read(OUT/"ORIGINALS.json",freeze["originals"])
        require(roster==reconstruction.freeze(),"literal frozen roster and all graph identities")
        with native.Owned(native.CreateJob(None,None)) as job:
            native_job(native,job.handle)
            meter.write(attempt/"admission.json",{"freeze":sys.argv[2],"originals":freeze["originals"],
                                                 "runtime":actual_runtime,"commit":512*1024**2,"discovery":False})
            try:
                pumped,fixed = regressions(construct,reconstruction,weighted,basis,meter)
                meter.write(attempt/"arithmetic.json",fixed)
                for j,e in enumerate(roster):
                    u,m = e["key"]
                    if e["variant"]=="marked":
                        rows,cut = pumped,{"local_cut":5}
                    else:
                        rows,cut = construct.supply(u,m,e["t"],meter.charge)
                    expected = construct.quotas(u,e["t"],construct.orientation(m,u))
                    reconstruction.audit([r[:3] for r in rows],expected,cut.get("local_cut") if isinstance(cut,dict) else None,meter.charge)
                    cert = reconstruction.verify_original(e,rows,meter)
                    meter.write(attempt/f"certificate-{j:02}.json",{"frozen":e,"cut":cut,"certificate":cert})
                closure()
                require(freeze["sources"]==binding(declared) and freeze["runtime"]==runtime(),"source and runtime postcheck")
                counts = native.accounting(job.handle)
                peak = native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                require(counts["active"]==counts["lifetime"]==1 and 0<peak.peak_process<=512*1024**2
                        and 0<peak.peak_job<=512*1024**2,"fixed native observations")
                result = meter.measurements() | {"peak_process":peak.peak_process,"peak_job":peak.peak_job,
                        "whole_cpu_seconds":process_time()-start_cpu,"whole_wall_seconds":perf_counter()-start_wall,
                        "runtime_hash_passes":2,"source_hash_passes":2,"search_nodes":0,
                        "cases":len(roster),"native":counts,"status":"PASS"}
                meter.write(attempt/"receipt.json",result)
                print(json.dumps(result))
            except Exception as exc:
                write(attempt/"failure.json",meter.measurements() | {"class":type(exc).__name__,"cause":str(exc),
                      "whole_cpu_seconds":process_time()-start_cpu,"whole_wall_seconds":perf_counter()-start_wall})
                raise


if __name__=="__main__":
    main()
