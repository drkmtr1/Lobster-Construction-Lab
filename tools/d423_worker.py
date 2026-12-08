"""D423 contained graph worker with sealed shell, bank and frame streams."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__=="__main__" and sys.stdin.buffer.readline()!=b"contained\n":
    raise RuntimeError("Both native Jobs must contain the worker")
TOOLS=Path(__file__).resolve().parent
sys.path.insert(0,str(TOOLS))
from d423_inputs import (FIXTURE,PURPOSE,FRAME_OPS,TOPO_OPS,encode,independent_frames,
                         require,select_shells,sha,write)
from d423_engine import Cap,Meter,frame_run

def run_cell(row,out,mode):
    prefix=Path(sys.pycache_prefix)
    require(not prefix.exists(),"Isolated Python cache path was occupied")
    top=Meter(TOPO_OPS,out/"pause")
    shell_sha=None
    try:
        selected=select_shells(row["Q"],top)
        shell_sha=write(out/"SHELLS.json",selected)
        layouts=independent_frames(selected,top)
        layout_sha=write(out/"FRAMES.json",layouts)
    except Cap as err:
        return dict(planning="INCOMPLETE",reason=str(err),shell_sha=shell_sha,
                    stage="SWEEP_FREEZE" if shell_sha else "SHELL_SELECTION",
                    topology_ops=top.count,registered=0,entered=0,counts={})
    count=Counter()
    reserved=sum(len(shell["h_maps"])*len(shell["g_maps"]) for shell in layouts["selected"])
    require(reserved<=512,"Too many cross-sweep frames")
    frame_ops=0
    with (out/"BANKS.jsonl").open("xb") as banks,(out/"RESULTS.jsonl").open("xb") as results:
        for sid,shell in enumerate(layouts["selected"]):
            for hid,h in enumerate(shell["h_maps"]):
                for gid,g in enumerate(shell["g_maps"]):
                    if (out/"pause").exists():
                        break
                    meter=Meter(120 if mode=="counter" else FRAME_OPS,out/"pause")
                    ident=f"{sid:02d}/{hid}/{gid}"
                    bank_bytes=0

                    def seal_bank(bank):
                        nonlocal bank_bytes
                        payload=encode(dict(frame_id=ident,bank=bank))
                        bank_bytes=len(payload)
                        require(bank_bytes<=8*1024,"Source bank reservation")
                        banks.write(payload)
                        banks.flush()
                        return sha256(payload).hexdigest()

                    result=frame_run(row,shell,h,g,ident,meter,seal_bank)
                    payload=encode(result)
                    require(bank_bytes+len(payload)<=24*1024,"Retained frame reservation exceeded")
                    results.write(payload)
                    results.flush()
                    count["entered"]+=1
                    count["frame_caps"]+=("cap" in result)
                    count["I_positive"]+=bool(result["I_positive"])
                    count["J_positive"]+=bool(result["J_positive"])
                    count["D_positive"]+=bool(result["D_positive"])
                    count["source_positive"]+=result["source"]=="SAT"
                    count.update(result["counts"])
                    frame_ops+=result["ops"]
    require(not prefix.exists(),"Unexpected bytecode cache")
    return dict(planning="COMPLETE",shell_sha=shell_sha,layout_sha=layout_sha,
                topology_ops=top.count,frame_ops=frame_ops,registered=reserved,entered=count["entered"],
                counts=dict(count),banks_sha=sha(out/"BANKS.jsonl"),results_sha=sha(out/"RESULTS.jsonl"))

def main():
    infile,identity,dest,mode=sys.argv[1:]
    raw=Path(infile).read_bytes()
    require(sha256(raw).hexdigest()==identity,"Altered D423 row identity")
    row=json.loads(raw)
    require(row["purpose"]==(PURPOSE if mode=="science" else FIXTURE),"D423 fixture/science substitution")
    out=Path(dest)
    receipt=dict(key=row["row"]["key"],row_sha=identity)
    if mode in {"memory","guard","force","io"}:
        (out/"ready").touch(exist_ok=False)
        if mode=="memory":
            try:
                bytearray(530*2**20)
            except MemoryError:
                write(out/"FINAL.json",receipt | dict(status="MEMORY_DENIED"))
                return
            raise ValueError("Private worker commitment not enforced")
        if mode=="io":
            with (out/"io.bin").open("xb") as f:f.write(bytes(2**20))
        while not (out/"pause").exists():
            time.sleep(.020)
        write(out/"FINAL.json",receipt | dict(status="PAUSED_FIXTURE"))
        return
    write(out/"FINAL.json",receipt|dict(status="SEALED")|run_cell(row["row"],out,mode))

if __name__=="__main__":
    main()
