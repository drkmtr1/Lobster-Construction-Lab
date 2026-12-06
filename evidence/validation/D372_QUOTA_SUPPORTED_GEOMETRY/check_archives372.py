"""Independent D372 archive byte and seal audit. Does not read candidate JSONL rows."""
from hashlib import sha256, file_digest
from pathlib import Path, PurePosixPath
import json
import shutil
import sys
import zipfile
from zlib import crc32

ROOT = Path.cwd()
D = ROOT / "evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY"
sys.path.insert(0, str(D.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")))
from support366 import Native

MIB = 1 << 20
RAW = ROOT/"runs"


def need(value, error):
    if not value:
        raise ValueError(error)


def digest(path):
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def actual_member(z, info):
    p = PurePosixPath(info.filename)
    need(not info.is_dir() and not p.is_absolute() and ".." not in p.parts, ("unsafe member",info.filename))
    need(info.file_size<=128*MIB and not info.flag_bits&1, ("member size or encryption",info.filename))
    h, crc, n = sha256(),0,0
    with z.open(info) as f:
        for b in iter(lambda: f.read(MIB), b""):
            n += len(b)
            need(n<=info.file_size, ("member overflow",info.filename))
            h.update(b)
            crc=crc32(b,crc)
    need(n==info.file_size and crc==info.CRC, ("member size/CRC",info.filename))
    return {"member":info.filename,"bytes":n,"crc32":f"{crc:08x}","sha256":h.hexdigest()}


def aggregate(rows):
    return {"archives":len(rows),"physical_bytes":sum(r["bytes"] for r in rows),
            "members":sum(len(r["members"]) for r in rows),
            "logical_bytes":sum(m["bytes"] for r in rows for m in r["members"])}


def main():
    need(len(sys.argv)==2 and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "expected isolated audit with a fresh receipt path")
    out=Path(sys.argv[1]).resolve()
    need(out.parent==Path(__file__).resolve().parent and not out.exists(),"exclusive review receipt path")
    need(shutil.disk_usage(ROOT).free>=8*(1<<30),"storage headroom")
    native=Native()
    start=native.sample()
    check=(D/"AUDIT.json").read_bytes()
    audit=json.loads(check)
    cases=audit["cases"]
    ix=(D/"ARCHIVE_INDEX.json").read_bytes()
    index=json.loads(ix)
    need(len(index)==7 and {r["archive"] for r in index}==
         {f"INITIAL_{k}.zip" for k in cases}|{"FIXED_V2.zip"},"indexed archive scope")
    ledger=digest(D/"CONTROLLER.jsonl")
    need(ledger==audit["ledger_sha256"],"archived controller mismatch")
    summaries={}
    for rec in index:
        archive=rec["archive"]
        path=D/archive
        need(len(PurePosixPath(archive).parts)==1 and path.stat().st_size==rec["bytes"]
             and digest(path)==rec["sha256"], ("archive SHA/size",archive))
        with zipfile.ZipFile(path) as z:
            infos=z.infolist()
            need(len(infos)==len({i.filename for i in infos})==len(rec["members"]),
                 ("archive member cardinality",archive))
            rows=[actual_member(z,i) for i in infos]
            need(rows==rec["members"], ("indexed member paths/sizes/CRC/SHA",archive))
            byname={r["member"]:r for r in rows}
            if archive.startswith("INITIAL_"):
                case=archive.removeprefix("INITIAL_").removesuffix(".zip")
                audit_rows=cases[case]["raw_artifacts"]
                need({f"{case}/{name}":h for name,h in audit_rows.items()}==
                     {n:r["sha256"] for n,r in byname.items()},
                     ("science archived bytes differ from independent raw audit",case))
                seal=json.loads(z.read(f"{case}/SEAL.json"))
                need(seal["case"]==case and
                     seal["summary_sha256"]==byname[f"{case}/SUMMARY.json"]["sha256"] and
                     seal["trace_sha256"]==byname[f"{case}/TRACE.jsonl"]["sha256"] and
                     seal["files"]=={PurePosixPath(n).name:r["bytes"] for n,r in byname.items()
                                     if not n.endswith("SEAL.json")}, ("archived seal",case))
                summaries[case]=sum(r["bytes"] for r in rows)
            else:
                control_root=RAW/"d372-controls-v2"
                root_names={f.relative_to(control_root).as_posix() for f in control_root.rglob("*") if f.is_file()}
                need(set(byname)==root_names,"fixed V2 native artifact member names")
                need(all(digest(control_root/n)==r["sha256"] for n,r in byname.items()),"fixed V2 physical artifacts")
                need(digest(D/"CONTROL_RECEIPT.json")==byname["CONTROL_RECEIPT.json"]["sha256"],
                     "fixed V2 control receipt publication")
    previous=D/"PREREVIEW_V1.zip"
    v1_sha=digest(previous)
    with zipfile.ZipFile(previous) as z:
        v1_infos=z.infolist()
        v1_rows=[actual_member(z,i) for i in v1_infos]
        v1_index={r["member"]:r for r in v1_rows}
        need(len(v1_index)==len(v1_rows),"duplicated prereview member")
        v1_root=RAW/"d372-controls-v1"
        prior_expected={f"executed/{f.relative_to(v1_root).as_posix()}" for f in v1_root.rglob("*") if f.is_file()}
        prior_expected -= {"executed/CONTROL_RECEIPT-PUBLISH-COPY.json","executed/SOURCE_FREEZE.json"}
        source_members={"source/"+n for n in ("worker372.py","controller372.py","controls372.py",
                                              "SOURCE_FREEZE.json","CONTROL_RECEIPT.json")}
        need(set(v1_index)==prior_expected|source_members,"prereview V1 member custody")
        for n in prior_expected:
            need(digest(v1_root/n.removeprefix("executed/"))==v1_index[n]["sha256"], ("prereview V1 execution",n))
        freeze=json.loads(z.read("source/SOURCE_FREEZE.json"))
        receipt_sha=v1_index["source/CONTROL_RECEIPT.json"]["sha256"]
        need(receipt_sha==v1_index["executed/CONTROL_RECEIPT.json"]["sha256"]==freeze["control"],
             "prereview V1 frozen receipt")
        need(digest(v1_root/"CONTROL_RECEIPT-PUBLISH-COPY.json")==receipt_sha and
             digest(v1_root/"SOURCE_FREEZE.json")==v1_index["source/SOURCE_FREEZE.json"]["sha256"],
             "omitted prereview V1 aliases are not byte-identical")
        for name in ("worker372.py","controller372.py","controls372.py"):
            need(freeze["sources"][D.relative_to(ROOT).as_posix()+"/"+name]==v1_index["source/"+name]["sha256"],
                 ("prereview V1 source freeze",name))
    end=native.sample()
    report={"status":"PASS_ARCHIVE_CUSTODY_ONLY","index_sha256":sha256(ix).hexdigest(),
            "retained_independent_audit_sha256":sha256(check).hexdigest(),"controller_sha256":ledger,
            "source_sha256":digest(Path(__file__)),"indexed":aggregate(index),
            "science":aggregate([r for r in index if r["archive"].startswith("INITIAL_")]),
            "fixed_v2":aggregate([r for r in index if r["archive"]=="FIXED_V2.zip"]),
            "prereview_v1":{"archive":"PREREVIEW_V1.zip","bytes":previous.stat().st_size,"sha256":v1_sha,
                            "members":v1_rows,"logical_bytes":sum(r["bytes"] for r in v1_rows)},
            "archive_raw_case_bytes":summaries,"native_start":start,
            "native_prewrite":end,"scope":"CRC, SHA-256, lengths and existing science/support custody only. No candidate replay."}
    payload=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
    with out.open("xb") as stream:
        stream.write(payload)
    print(report["status"],sha256(payload).hexdigest(),len(payload),flush=True)
    print(report["indexed"],report["science"],report["fixed_v2"],report["prereview_v1"]["logical_bytes"],flush=True)
    print(report["index_sha256"],v1_sha,report["source_sha256"],start,end,native.sample(),flush=True)


if __name__=="__main__":
    main()
