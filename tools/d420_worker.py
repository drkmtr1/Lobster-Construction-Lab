"""Detached D420 worker on one hashed frozen source-map row."""
import gzip
import json
from pathlib import Path
import sys
import time

if __name__=="__main__" and sys.stdin.buffer.readline()!=b"contained\n":
    raise RuntimeError("Both native Job assignments required")

tools=Path(__file__).resolve().parent
sys.path[:0]=[str(tools),str(tools.parent)]
from d420_engine import compare
from d420_inputs import FIXTURE, SCIENCE, Limit, Meter, digest, put, require, reservations, wire


def main():
    row_file,expected,output,mode=sys.argv[1:]
    raw=Path(row_file).read_bytes()
    require(digest(raw)==expected,"Changed frozen row")
    packet=json.loads(raw)
    require(packet["purpose"]==(SCIENCE if mode=="science" else FIXTURE),"Fixture/science identity mismatch")
    row=packet["row"]
    limits=reservations({"roles":[row]})[0][row["key"]]
    require(limits==packet["limits"],"Map reservation changed")
    out=Path(output)
    meter=Meter(limits,out/"pause")
    receipt=dict(key=row["key"],bound_row=expected,counts=meter.count)
    if mode in {"guard","force","io","memory"}:
        (out/"ready").touch(exist_ok=False)
        if mode=="memory":
            try:
                bytearray(1060*2**20)
            except MemoryError:
                put(out/"RECEIPT.json",dict(receipt,status="MEMORY_DENIED"))
                return
            raise RuntimeError("D420 hard commitment was not enforced")
        if mode=="io":
            with (out/"io.bin").open("xb") as stream:
                stream.write(bytes(1024*1024))
        while not (out/"pause").exists():
            time.sleep(.025)
        put(out/"RECEIPT.json",dict(receipt,status="INCOMPLETE",stop_reason="native pause"))
        return
    emitted=0
    raw_bytes=0
    destination=out/"TARGETS.jsonl.gz"
    with destination.open("xb") as stream, gzip.GzipFile(filename="",mode="wb",fileobj=stream,mtime=0) as tape:
        def emit(record):
            nonlocal raw_bytes,emitted
            encoded=wire(record)
            if raw_bytes+len(encoded)>12*2**20:
                raise Limit("role evidence")
            tape.write(encoded)
            emitted+=1
            raw_bytes+=len(encoded)
        summary=compare(row,meter,emit,stop_type=Limit)
    require(summary["targets"]==emitted,"Retained target receipt count mismatch")
    put(out/"RECEIPT.json",dict(receipt,**summary,raw_sha256=digest(destination.read_bytes()),
                                uncompressed_bytes=raw_bytes))


if __name__=="__main__":
    main()
