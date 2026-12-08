"""One isolated D418 job. Entry requires both native Job assignments."""
import json
from pathlib import Path
import sys
import time

if __name__=="__main__" and sys.stdin.buffer.readline()!=b"contained\n":
    raise RuntimeError("Both native Job assignments required")
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]

from d418_inputs import FIXTURE, SCIENCE, caps, digest, graph_digest, put, require
from d418_port import Limit, Meter, bank_maps, borrow, solve_geometry


def main():
    freeze,identity,output,kind,key,bank_path,bank_hash,mode=sys.argv[1:]
    raw=Path(freeze).read_bytes()
    out=Path(output)
    require(digest(raw)==identity,"Changed D418 frozen input")
    scope=json.loads(raw)
    require(scope["purpose"]==(SCIENCE if mode=="science" else FIXTURE),"Changed fixture/science kind")
    meter=Meter(caps(scope)[0][key],out/"pause")
    if mode in ("guard","memory","force","io"):
        (out/"ready").touch(exist_ok=False)
        if mode=="io":
            with (out/"io.bin").open("xb") as f: f.write(bytes(1024*1024))
        if mode=="memory":
            try:
                bytearray(1100*2**20)
            except MemoryError:
                put(out/"RECEIPT.json",dict(key=key,freeze=identity,kind=kind,counts=meter.count,status="MEMORY_DENIED"))
                return
            raise RuntimeError("D418 hard native commitment was not enforced")
        while not (out/"pause").exists():
            time.sleep(.02)
        put(out/"RECEIPT.json",dict(key=key,freeze=identity,kind=kind,counts=meter.count,status="INCOMPLETE",
                                    reason="native_pause"))
        return
    if kind=="bank":
        core=scope["banks"][key]
        require(graph_digest(core["graph"])==core["digest"],"Changed core source graph")
        winners=[]
        try:
            status=bank_maps(core,meter,winners)
        except Limit:
            status="INCOMPLETE"
        answer=dict(status=status,graph_digest=core["digest"],count=len(winners),
                    bank_sha256=put(out/"CORE_MAPS.json",winners))
    elif kind=="borrow":
        item=next(row for row in scope["borrowed"] if row["key"]==key)
        original=scope["originals"][item["case"]]
        require(graph_digest(original["graph"])==item["original_digest"] and graph_digest(item["Q1"])==item["Q1_digest"],
                "Borrowed source or actual target identity drift")
        answer=borrow(item,original["graph"],meter)
    else:
        row=next(row for row in scope[kind] if row["key"]==key)
        original=scope["originals"][row["case"]]
        core=scope["marked"][row["core"]]
        require(graph_digest(row["q"])==row["q_digest"] and graph_digest(original["graph"])==original["digest"],
                "Paired source or actual target identity drift")
        bank=Path(bank_path).read_bytes()
        require(digest(bank)==bank_hash,"Changed verified independent core bank")
        answer=solve_geometry(row,core,original,json.loads(bank),meter,out)
        answer.update(bank=bank_hash,selection_sha256=digest((out/"SELECTION.json").read_bytes()))
    put(out/"RECEIPT.json",dict(answer,key=key,kind=kind,freeze=identity,counts=meter.count))


if __name__=="__main__":
    main()
