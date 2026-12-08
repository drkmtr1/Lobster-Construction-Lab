"""Isolated scientific worker with a sealed source stage and bounded raw receipts."""
import gzip
import json
from pathlib import Path
import sys
import time

if __name__=="__main__" and sys.stdin.buffer.readline()!=b"contained\n":
    raise RuntimeError("Both native Job assignments are required")

tools = Path(__file__).resolve().parent
sys.path[:0] = [str(tools),str(tools.parent)]
from d419_inputs import FIXTURE, SCIENCE, Limit, Meter, budgets, digest, put, require, source_bank, wire
from d419_growth import growth
from lcl.model import graph_digest


def main():
    freeze, identity, output, key, phase, bank_path, bank_hash, mode = sys.argv[1:]
    scope_raw = Path(freeze).read_bytes()
    require(digest(scope_raw)==identity,"Changed frozen originals")
    scope = json.loads(scope_raw)
    require(scope["purpose"]==(SCIENCE if mode=="science" else FIXTURE),"Fixture/science mismatch")
    row = next(row for row in scope["roles"] if row["key"]==key)
    require(graph_digest(row["graph"])==row["digest"] and graph_digest(row["core"])==row["core_digest"],
            "Changed original named graph")
    limits = budgets(scope)[0][key]
    out = Path(output)
    meter = Meter(limits,out/"pause")

    if mode in {"guard","force","io","memory"}:
        (out/"ready").touch(exist_ok=False)
        if mode=="memory":
            try:
                bytearray(1060*2**20)
            except MemoryError:
                put(out/"RECEIPT.json",dict(key=key,phase=phase,freeze=identity,counts={},
                                            status="MEMORY_DENIED"))
                return
            raise RuntimeError("Hard Job memory limit failed")
        if mode=="io":
            with (out/"io.bin").open("xb") as stream:
                stream.write(bytes(1024*1024))
        while not (out/"pause").exists():
            time.sleep(.025)
        put(out/"RECEIPT.json",dict(key=key,phase=phase,freeze=identity,counts={},
                                    status="INCOMPLETE",reason="native_pause"))
        return

    if phase=="source":
        bank = []
        try:
            status = source_bank(row,meter,bank)
            stop = None
        except Limit as exc:
            status,stop = "INCOMPLETE",str(exc)
        input_bank = put(out/"BANK.json",dict(key=key,freeze=identity,graph=row["digest"],maps=bank,counts=meter.count,
                                               source_status=status))
        receipt = dict(status=status,count=len(bank),reason=stop,bank=input_bank)
    else:
        raw = Path(bank_path).read_bytes()
        require(digest(raw)==bank_hash,"Independent source bank identity mismatch")
        bank = json.loads(raw)
        require((bank["key"],bank["freeze"],bank["graph"])==(key,identity,row["digest"]),
                "Cross-role source bank mismatch")
        meter = Meter(limits,out/"pause",bank["counts"])
        tolerance = 24*2**20
        raw_used = 0
        summaries = []
        stop = None
        cursor = 0
        started = False
        raw_path = out/"GROWTH.jsonl.gz"
        with raw_path.open("xb") as raw_file, gzip.GzipFile(filename="",mode="wb",fileobj=raw_file,mtime=0) as tape:
            def emit(record):
                nonlocal raw_used
                line = wire(dict(map_index=cursor,event=record))
                if raw_used+len(line)>tolerance:
                    raise Limit("bounded role evidence")
                raw_used += len(line)
                tape.write(line)
            try:
                for cursor,entry in enumerate(bank["maps"]):
                    started = True
                    result = growth(row["graph"],entry["labels"],row["hosts"],meter,emit)
                    summaries.append({lane:record.get("status") for lane,record in result["lanes"].items()})
                    started = False
            except Limit as exc:
                stop = str(exc)
        unentered_first = cursor+1 if started else len(summaries)
        receipt = dict(status="INCOMPLETE" if stop else "MAP_PREFIX_COMPARISON_COMPLETE",
                       bank=bank_hash,source_status=bank["source_status"],summaries=summaries,reason=stop,
                       map_count=len(bank["maps"]),partial_map=cursor if started else None,
                       first_unentered_map=unentered_first,raw=digest(raw_path.read_bytes()))
    put(out/"RECEIPT.json",dict(receipt,key=key,phase=phase,freeze=identity,counts=meter.count))


if __name__=="__main__":
    main()
