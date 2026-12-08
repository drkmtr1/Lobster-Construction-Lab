"""Detached D422 worker. Require the native Job handshake before any work."""
import hashlib
import json
from pathlib import Path
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("Shared and worker native Job assignments required")
TOOLS=Path(__file__).resolve().parent
sys.path.insert(0,str(TOOLS))
from d422_inputs import FIXTURE_PURPOSE,FROZEN_PURPOSE,require,encode,sha,write
from d422_engine import Meter,run_job,U_OPS,U_RANK,B_OPS,B_RANK

def main():
    input_path,identity,destination,mode=sys.argv[1:]
    out=Path(destination)
    raw=Path(input_path).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==identity,"Altered D422 input row")
    row=json.loads(raw)
    require(row["purpose"]==(FROZEN_PURPOSE if mode=="science" else FIXTURE_PURPOSE),
            "Fixture/science substitution")
    receipt=dict(key=row["key"],row_sha=identity)
    if mode in {"force","guard","io","memory"}:
        (out/"ready").touch(exist_ok=False)
        if mode=="memory":
            try:
                bytearray(530*2**20)
            except MemoryError:
                write(out/"FINAL.json",receipt | dict(status="MEMORY_DENIED",results=[]))
                return
            raise ValueError("Named worker hard commitment was not enforced")
        if mode=="io":
            with (out/"io.bin").open("xb") as fp:
                fp.write(bytes(1024*1024))
        while not (out/"pause").exists():
            time.sleep(.020)
        write(out/"FINAL.json",receipt | dict(status="PAUSED_FIXTURE",results=[]))
        return

    prefix=Path(sys.pycache_prefix)
    require(not prefix.exists(),"Existing Python bytecode cache prefix")
    results=[]
    lane=row["lane"]
    ranks,ops=(B_RANK,B_OPS) if lane=="baseline" else (U_RANK,U_OPS)
    if mode=="counter":
        ranks,ops=2,2_500_000 if lane=="baseline" else 150_000
    for cell_index,job in enumerate(row["jobs"]):
        if (out/"pause").exists():
            break
        m=Meter(ranks,ops,out/"pause")
        bank=out/f"bank-{cell_index:02d}.json"
        def freeze_bank(maps):
            binding=dict(source_bank=maps,row_sha=identity,cell=cell_index)
            require(len(encode(binding))<=16*2**10,"Source bank evidence reservation exceeded")
            return write(bank,binding)
        result=run_job(row["original"],row["log"],job["pattern"],job["cell"],lane,m,freeze_bank)
        result.update(cell_index=cell_index,row_sha=identity)
        name=f"result-{cell_index:02d}.json"
        require(len(encode(result))<=192*2**10,"Per-cell evidence reservation exceeded")
        digest=write(out/name,result)
        results.append(dict(file=name,sha256=digest,bank=bank.name,bank_sha=sha(bank)))
    write(out/"FINAL.json",receipt | dict(status="COMPLETE" if len(results)==len(row["jobs"]) else "PAUSED",
                                          results=results))
    require(not prefix.exists(),"Cache path used by isolated worker")

if __name__=="__main__":
    main()
