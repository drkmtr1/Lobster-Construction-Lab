"""Literal D375 original freeze. No labeling is generated here."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATA = {
    "A1": (6,{"b1":"p2","b2":"p2","b3":"p2"},(1,0,0,1,0,1,1,2,2)),
    "A2": (6,{"b1":"p2","b2":"p2","b3":"p2"},(2,0,0,1,0,1,1,1,2)),
    "B1": (6,{"b1":"p1","b2":"p2","b3":"p4"},(1,0,0,1,0,1,1,2,2)),
    "B2": (6,{"b1":"p1","b2":"p2","b3":"p4"},(2,0,0,1,0,1,1,1,2)),
    "C1": (5,{"b1":"p2","b2":"p2","b3":"p2","b4":"p2"},(1,0,0,0,1,1,2,1,2)),
    "D1": (5,{"b1":"p1","b2":"p1","b3":"p3","b4":"p3"},(1,0,0,0,1,1,2,1,2)),
}
REVIEWED={
    "A1":"f411ea1bbe87bd7592300e2d6be45148df33c02c99b8ad2c92de0289f231d72d",
    "A2":"5307b0cb14ea6316afbc11bf19b6102aece8591b259d4250ac71c77fc5d15214",
    "B1":"4d20d17be42627d369ecbea164c6f2fa1b283daf669e3a6aad1080155f0467bb",
    "B2":"7c8c0551485e8da02a60c48a8d8ac3daa00baa264d59ed99f1d81c15aeb31d5c",
    "C1":"97436ae8b94c99904d9f00cb35a0790bdd22eb397bbc94a15889249075974bcf",
    "D1":"abc1d74e38f0e35bc7099462476c12df1928628cdbe4a9b5e4c5dba1a1d892a1",
}


def encoded(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":")).encode("utf-8")


def edges_sorted(edges):
    return sorted(tuple(sorted(edge)) for edge in edges)


def original(case,spine,attachments,quotas):
    core_edges=edges_sorted([*zip(spine,spine[1:]),*attachments.items()])
    leaves={u:[f"l:{u}:{i}" for i in range(q)] for u,q in quotas.items()}
    edges=edges_sorted([*core_edges,*((u,x) for u,xs in leaves.items() for x in xs)])
    physical={"case":case,"spine":spine,"core_edges":core_edges,"edges":edges,"quotas":quotas}
    return {"physical":physical,"digest":hashlib.sha256(encoded(physical)).hexdigest(),
            "graph":{"schema_version":1,"vertices":sorted(set(quotas).union(*leaves.values())),
                     "edges":edges,"spine":spine},"leaves":leaves}


def records():
    result=[]
    for case,(n,attachments,counts) in DATA.items():
        spine=[f"p{i}" for i in range(n)]
        record=original(case,spine,attachments,dict(zip(spine+list(attachments),counts,strict=True)))
        assert len(record["graph"]["vertices"])==17 and len(record["physical"]["quotas"])==9
        assert sum(counts)==8 and record["digest"]==REVIEWED[case]
        result.append(record)
    return result


if __name__=="__main__":
    assert sys.argv[1:]==["freeze-roster"]
    with (HERE/"FROZEN_ROSTER.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(records(),f,sort_keys=True,indent=2)
        f.write("\n")
