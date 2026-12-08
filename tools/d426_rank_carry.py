"""D426 retained-only correction for exact rank prefix reuse on fresh sources."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d426_inputs import (ALLOC, DOC, D424_ARCHIVE_SHA, D424_DOC, D424_FREEZE_SHA, D424_INVENTORY_SHA,
                         D424_RUN, FROZEN, PRIOR_ARCHIVE_SHA, PRIOR_DOC, PRIOR_FREEZE_SHA, PRIOR_INVENTORY_SHA,
                         PRIOR_RUN, load, raw_sha, require, select_row, sha, verified_archive, write)

CARRY=ALLOC/"RANK_CARRY_PRIVATE.json"


def bind():
    src, refs=verified_archive(PRIOR_DOC,PRIOR_RUN,PRIOR_ARCHIVE_SHA,PRIOR_INVENTORY_SHA,PRIOR_FREEZE_SHA,760)
    ancestors,_=verified_archive(D424_DOC,D424_RUN,D424_ARCHIVE_SHA,D424_INVENTORY_SHA,D424_FREEZE_SHA,259)
    native=json.loads(src[refs["native_final"]["path"]])
    frozen=load(FROZEN)
    ranks={}
    memo={}
    for row in frozen["rows"]:
        full,count=select_row(row,native["results"][row["key"]],src,ancestors,memo,all_ranks=True)
        require(count==len(full),"Incomplete exact prior source index")
        by_digest={s["digest"]:s for s in full}
        require(all(by_digest[s["digest"]]==s for s in row["reused"]),"Carry correction changed lex source scope")
        ranks[row["key"]]={s["digest"]:{"labels":s["labels"],"prior_R":s["prior_R"]} for s in full}
    require(sum(map(len,ranks.values()))==560,"D425 literal universe changed")
    if CARRY.exists():
        require(load(CARRY)==dict(freeze=sha(FROZEN),rows=ranks),"Altered existing carry freeze")
    else:
        write(CARRY,dict(freeze=sha(FROZEN),rows=ranks))
    return ranks


def reconcile():
    ranks=bind()
    out=ALLOC/"I"
    final=load(out/"NATIVE_FINAL.json")
    require(final["status"]=="SEALED" and not final["unentered"],"Need the exact preserved I run")
    corrected=[]
    exact_replayed=0
    duplicate_positive=0
    for key,cell in final["results"].items():
        here=out/cell["path"]
        rec=cell["receipt"]
        for name,field in (("RESULTS.jsonl","results_sha"),("SOURCES.json","bank_sha"),("SEALS.jsonl","seals_sha")):
            require(sha(here/name)==rec[field],"I raw bytes differ")
        bank=load(here/"SOURCES.json")["frozen"]
        lines=(here/"RESULTS.jsonl").read_bytes().splitlines(keepends=True)
        for ordinal,(old,raw) in enumerate(zip(bank,lines,strict=True),1):
            x=json.loads(raw)
            require(x["digest"]==old["digest"],"Result/source receipt mismatch")
            if x["R_prior"] is not None:
                continue
            hit=ranks[key].get(old["digest"])
            if hit is None or not hit["prior_R"]["checked"]:
                continue
            prior=hit["prior_R"]
            require(hit["labels"]==old["labels"] and x["tapes"]["R"].startswith(prior["status"]),
                    "Actual I rank result disagrees with exact historical prefix")
            if prior["positive"] is not None:
                witness=next(w for w in x["witnesses"]["R"] if w["ordinal"]==prior["status"].index("+")+1)
                require(witness["labels"]==prior["positive"]["target"] and
                        witness["cuts"]==prior["positive"]["cuts"] and witness["order"]==prior["positive"]["hole_names"],
                        "Actual I recomputed witness differs from prior bytes")
                duplicate_positive+=1
            exact_replayed+=prior["checked"]
            corrected.append(dict(role=key,digest=old["digest"],ordinal=ordinal,result_sha=raw_sha(raw),
                                  scope=prior["scope"],checked=prior["checked"],origin=prior["origin"],
                                  prefix_sha=raw_sha(prior["status"].encode()),positive=bool(prior["positive"])))
    require(len(corrected)==18 and exact_replayed==3543 and duplicate_positive==8,"Carry audit census changed")
    record=dict(scope="Retained only. Exact historical prefixes recognized in already spent I. No candidate visited.",
                i_native=sha(out/"NATIVE_FINAL.json"),rank_carry_sha=sha(CARRY),rank_carry_bytes=CARRY.stat().st_size,
                affected=corrected,historical_cells_repeated=exact_replayed,historical_positive_repeats=duplicate_positive,
                r_cells_actual=final["charges"]["R_cells"],r_cells_new=final["charges"]["R_cells"]-exact_replayed,
                charges_reset=False,rerun=False)
    print(write(DOC/"RANK_CARRY_RECONCILIATION.json",record))


if __name__=="__main__":
    reconcile()
