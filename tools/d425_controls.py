"""Affected D425 disposable native lifecycle controls."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED,ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d425_inputs import FIXTURE, base_graph, choose_shells, require, sha, write
from d425_run import launch


def fixture():
    q = base_graph(("L","U","a","b","m"),[("L",v) for v in ("U","a","b","m")])
    restored = [["m","j"],["j","k"]]
    t = base_graph([*q["vertices"],"j","k"],[*q["edges"],*restored])
    row = choose_shells(dict(key="test:role:00",Q=q,original=t,route="IJ",kind="arm",restored=restored,
                             deleted=["j","k"]))
    shell = next(s for s in row["shells"] if s["H"]["vertices"]==["L"])
    return row | dict(shells=[shell])


def first_result(out,entry):
    return json.loads((out/entry["path"]/"RESULTS.jsonl").read_bytes().splitlines()[0])


def native(root):
    row = fixture()
    scope=dict(purpose=FIXTURE,rows=[row])
    records={}
    fixture_cap=None
    for mode in ("fixture","counter","midcell","guard","force","io","memory","tamper","corrupt"):
        out=root/mode
        receipt=launch(scope,out,mode,fixture_cap=fixture_cap if mode=="midcell" else None)
        req=receipt["results"][row["key"]]
        require(receipt["peak"]==1 and not receipt["final_native"]["active_processes"],"Native control did not drain")
        expected=dict(fixture="SEALED",counter="SEALED",midcell="SEALED",guard="PAUSED_FIXTURE",io="PAUSED_FIXTURE",
                      force="UNSEALED_FULL_RESERVATION",tamper="UNSEALED_FULL_RESERVATION",memory="MEMORY_DENIED",
                      corrupt="ALTERED_SEAL_FULL_RESERVATION")[mode]
        require(req["classifier"]==expected,"Native fixture disposition")
        if mode in ("force","tamper","corrupt"):
            c=receipt["charges"]
            require(c["geometries"]==8 and c["ops"]==180_000_000,"Full maximum charge did not apply")
        if mode=="fixture":
            rec=first_result(out,req)
            require(rec["I"]=="POSITIVE" and rec["J"]=="INHERITED_I" and not rec["counts"].get("J_cuts"),
                    "True source-first positive did not eliminate joint replay")
            fixture_cap=rec["ops"]-1
        if mode=="counter":
            rec=first_result(out,req)
            require(rec["source"]=="INCOMPLETE" and rec["ops"]==0,"Precharge did not deny geometry entry")
        if mode=="midcell":
            rec=first_result(out,req)
            cursor=rec["cap"]
            require(cursor["stage"]=="I" and cursor["cursor"]["entered"] and cursor["unsealed_ops"]>0,
                    "Wrong mid-target interruption receipt")
        records[mode]=dict(classifier=expected,actual=receipt["actual"],charges=receipt["charges"],
                           sha256=sha(out/"NATIVE_FINAL.json"))
    try:
        launch(scope,root/"fixture","fixture")
    except ValueError as e:
        require("Fresh local path" in str(e),"Wrong output exclusion reason")
    else:
        raise ValueError("Existing run was accepted")
    files={p.relative_to(root).as_posix():sha(p) for p in root.rglob("*") if p.is_file()}
    pack=root/"QUALIFICATION.zip"
    with ZipFile(pack,"x",ZIP_DEFLATED) as z:
        for name in sorted(files):
            z.write(root/name,name)
    with ZipFile(pack) as z:
        require(z.testzip() is None and len(z.namelist())==len(files)
                and {n:sha256(z.read(n)).hexdigest() for n in z.namelist()}==files,"Disposable archive failed")
    return dict(records=records,pack_sha=sha(pack),members=len(files),directory=root.as_posix(),exclusive=True,
                fixture_midcell_ops=fixture_cap,status="PASS")


if __name__=="__main__":
    path=Path(sys.argv[1]).resolve()
    path.mkdir()
    write(path/"CONTROLS.json",native(path))
