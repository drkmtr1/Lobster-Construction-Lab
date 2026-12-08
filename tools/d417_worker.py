"""One sealed D417 scientific or disposable job."""
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("Both native Job assignments required")
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here),str(here.parent)]

from d417_geometry import (FIXTURE, PURPOSE, Limit, Meter, budgets, core_maps, digest,
                           graph_digest, put, require, search_role)


def main():
    freeze_name, identity, out_name, kind, key, roster_hash, mode = sys.argv[1:]
    freeze_path, out = Path(freeze_name), Path(out_name)
    raw = freeze_path.read_bytes()
    require(digest(raw)==identity,"Frozen input digest mismatch")
    scope = json.loads(raw)
    science = mode=="science"
    require(scope["purpose"]==(PURPOSE if science else FIXTURE),"Wrong science or disposable freeze")
    caps = budgets(scope)[kind][key]
    meter = Meter(caps,out/"pause")
    if mode in ("guard","force","memory","io"):
        (out/"ready").touch(exist_ok=False)
        if mode=="io":
            with (out/"io-payload.bin").open("xb") as f:
                f.write(bytes(1024*1024))
        if mode=="memory":
            try:
                bytearray(1100*2**20)
            except MemoryError:
                put(out/"RECEIPT.json",dict(key=key,freeze=identity,counts=meter.count,status="MEMORY_DENIED"))
                return
            raise RuntimeError("The native 1 GiB job did not deny hard commitment")
        while not (out/"pause").exists():
            time.sleep(.02)
        put(out/"RECEIPT.json",dict(key=key,freeze=identity,counts=meter.count,status="INCOMPLETE",
                                    reason="native_pause"))
        return
    if kind=="core":
        core = scope["cores"][key]
        require(graph_digest(core["graph"])==core["digest"],"Core identity drift")
        ranks = []
        status,reason = "COMPLETE",None
        try:
            core_maps(core,meter,ranks)
        except Limit as error:
            status,reason = "INCOMPLETE",str(error)
        answer = dict(core_digest=core["digest"],status=status,reason=reason,counts=meter.count,
                      roster_sha256=put(out/"CORE_MAPS.json",ranks),graceful_count=len(ranks))
    else:
        task = next(r for r in scope["roles"] if r["key"]==key)
        core = scope["cores"][task["core"]]
        original = scope["originals"][task["original"]]
        path = out.parent/f'core-{task["core"]}'/"CORE_MAPS.json"
        raw_roster = path.read_bytes()
        require(digest(raw_roster)==roster_hash,"Core bank differs from sealed independent roster")
        require(graph_digest(task["graph"])==task["digest"] and graph_digest(original["graph"])==original["digest"],
                "Literal graph identity drift")
        answer = search_role(task,core,original,json.loads(raw_roster),meter,out)
        answer.update(role_digest=task["digest"],original_digest=original["digest"],roster_sha256=roster_hash)
    put(out/"RECEIPT.json",dict(answer,key=key,freeze=identity,kind=kind))


if __name__=="__main__":
    main()
