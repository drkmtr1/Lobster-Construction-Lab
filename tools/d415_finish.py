"""Metered union comparison on sealed actual-frame domain receipts."""
from collections import defaultdict
import hashlib
import json

from d403_signed import require,wire
from d409_aux import Limit
from d415_chambers import chambers
from d415_union import union_test
from d415_worker import FrameMeter

UNION_RESERVE=dict(rows=8_000_000,ops=600_000_000)


class UnionMeter(FrameMeter):
    def __init__(self,out,guard):
        super().__init__(out,UNION_RESERVE)
        self.guard=guard


def finish(frozen,out,receipts,guard):
    meter=UnionMeter(out,guard)
    menus=defaultdict(list)
    missing=set()
    count=0
    stopped=None
    file=out/"UNIONS.jsonl"
    with file.open("xb") as stream:
        try:
            for job in frozen["jobs"]:
                row=frozen["rows"][job["role"]]
                key=job["key"]
                if key not in receipts:
                    missing.add(job["role"])
                    continue
                raw=(out/key/"RECEIPT.json").read_bytes()
                meter.charge(ops=32*(len(raw)+1))
                require(hashlib.sha256(raw).hexdigest()==receipts[key],
                        "Sealed frame-domain bytes changed before union")
                rec=json.loads(raw)
                if rec["status"]!="COMPLETE":
                    missing.add(job["role"])
                    continue
                for a in rec["assigned"]:
                    for c in a["chambers"]:
                        block=tuple(map(tuple,c["blocks"]))
                        menus[job["role"],block].append([key,a["pi"],c["rows"]])
            for (i,b),scope in sorted(menus.items()):
                if i in missing:
                    continue
                quota=frozen["rows"][i]["quota"]
                actual=next(chambers(quota))
                anchor=None
                if b==actual and len(actual)==2:
                    lvl=[quota[g[0]] for g in actual]
                    anchor=[lvl[0]-lvl[1]-1,lvl[1]-1]
                result=union_test([v[2] for v in scope],len(b),meter,anchor)
                line=wire(dict(role=frozen["rows"][i]["role"],blocks=b,actual=b==actual,
                               domains=[[a,p] for a,p,_ in scope],result=result))
                if stream.tell()+len(line)>64*2**20:
                    raise Limit("union-evidence-guard")
                stream.write(line)
                count+=1
        except Limit as error:
            stopped=str(error)
    return dict(chambers=count,missing_role_indices=sorted(missing),reason=stopped,counters=dict(meter.total))
