"""Contained D426 role worker and exact source-bank seal."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__=="__main__" and sys.stdin.buffer.readline()!=b"contained\n":
    raise RuntimeError("Both Jobs must contain D426 before worker import")
sys.path.insert(0,str(Path(__file__).resolve().parent))
from d426_engine import GEN_OPS,GEN_STATES,Meter,SOURCE_OPS,SOURCE_STATES,compare
from d426_inputs import FIXTURE,PURPOSE,encode,require,sha,write
from d426_source import generate_sources


def carry_rank_prefix(source, lookup):
    """Apply a historical receipt after independent source selection."""
    prior=lookup.get(source["digest"])
    if prior is None:
        return source
    require(source["labels"]==prior["labels"],"Historical prefix literal identity mismatch")
    return source | {"prior_R":prior["prior_R"]}


def run(row,out,mode,fixture_cap,rank_carry):
    require(not Path(sys.pycache_prefix).exists(),"Isolation cache prefix occupied")
    gen=Meter(out/"pause",32 if mode=="source-cap" else GEN_OPS,GEN_STATES)
    generated=generate_sources(row["Q"],row["reused"],gen)
    require(len(generated["maps"])<=2 and len(row["reused"])<=2,"Too many exact source maps")
    bank=row["reused"]+[carry_rank_prefix(source,rank_carry) for source in generated["maps"]]
    require(len(bank)==len({x["digest"] for x in bank}),"Exact duplicate source map")
    require(all(sha256(encode(s["labels"])).hexdigest()==s["digest"] for s in bank),"Changed literal map digest")
    bank_payload=encode(dict(key=row["key"],frozen=bank,generation={k:v for k,v in generated.items() if k!="maps"}))
    require(len(bank_payload)<=2**20,"Source-generation output above reservation")
    with (out/"SOURCES.json").open("xb") as f:
        f.write(bank_payload)
    bank_sha=sha(out/"SOURCES.json")
    counts=Counter(gen.events)
    counts["source_states"]=counts.pop("states",0)
    counts["generated"]=len(generated["maps"])
    counts["reused"]=len(row["reused"])
    ops=gen.count
    with (out/"RESULTS.jsonl").open("xb") as results,(out/"SEALS.jsonl").open("xb") as seals:
        for source in bank:
            if (out/"pause").exists():
                break
            require(sha(out/"SOURCES.json")==bank_sha,"Source bank changed after seal")
            cap=8 if mode=="counter" else fixture_cap if mode=="midcell" else SOURCE_OPS
            meter=Meter(out/"pause",cap,SOURCE_STATES)
            record=compare(row,source,meter)
            payload=encode(record)
            require(len(payload)+1024<=8*2**20,"Per-source evidence above reservation")
            results.write(payload)
            results.flush()
            seals.write(encode(dict(digest=source["digest"],source_bank_sha=bank_sha,record_sha=sha256(payload).hexdigest(),
                                   ops=record["ops"],counts=record["counts"])))
            seals.flush()
            ops+=meter.count
            counts.update(record["counts"])
            counts["entered"]+=1
    require(ops<=450_000_000,"Exact role transition ceiling exceeded")
    return dict(ops=ops,counts=dict(counts),generation=generated["status"],generation_ops=gen.count,
                registered=len(bank),entered=counts["entered"],unentered=[s["digest"] for s in bank[counts["entered"]:]],
                bank_sha=bank_sha,results_sha=sha(out/"RESULTS.jsonl"),seals_sha=sha(out/"SEALS.jsonl"))


def main():
    path,digest,destination,mode=sys.argv[1:]
    raw=Path(path).read_bytes()
    require(sha256(raw).hexdigest()==digest,"Altered D426 row identity")
    scope=json.loads(raw)
    require(scope["purpose"]==(PURPOSE if mode=="science" else FIXTURE),"Fixture/science context mismatch")
    row,out=scope["row"],Path(destination)
    rec=dict(key=row["key"],row_sha=digest)
    if mode in {"memory","guard","force","io"}:
        (out/"ready").touch(exist_ok=False)
        if mode=="memory":
            try:
                bytearray(530*2**20)
            except MemoryError:
                write(out/"FINAL.json",rec | dict(status="MEMORY_DENIED"))
                return
            raise ValueError("Native private commitment was not enforced")
        if mode=="io":
            with (out/"io.bin").open("xb") as f:
                f.write(bytes(2**20))
        while not (out/"pause").exists():
            time.sleep(.020)
        write(out/"FINAL.json",rec | dict(status="PAUSED_FIXTURE"))
        return
    write(out/"FINAL.json",rec | dict(status="SEALED") |
          run(row,out,mode,scope.get("fixture_cap"),scope.get("rank_carry",{})))
    if mode=="corrupt":
        with (out/"RESULTS.jsonl").open("ab") as f:
            f.write(b"disposable altered D426 result\n")


if __name__=="__main__":
    main()
