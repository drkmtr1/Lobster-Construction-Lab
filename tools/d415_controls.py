"""D415 fixed arithmetic, wrong-target and actual native disposable controls."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import require,wire
from d409_worker import verified
from d414_blocks import Frame,build
from d415_chambers import projection,chamber_rows,failure,interval,interval_union
from d415_freeze import DOC,FIXTURE,bounds
from d415_run import launch
from d415_union import union_test
from d415_worker import execute
from lcl.verify import verify_certificate


def reject(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("Adverse input accepted")


def fixtures():
    original=dict(vertices=["a","b","c","d","e"],edges=[["a","b"],["b","c"],["c","d"],["a","e"]])
    matching=[["a","b"],["c","d"]]
    model=build(original,matching)
    row=dict(role="defective",original=original,original_id=model["original_id"],
             matching=matching,model=model,quota=[1,0])
    job=dict(key="test",role=0,order=[0,1],sides=[1,0],paid=1)
    job["bounds"]=bounds(row,job)
    return row,job


def mathematical(row):
    class Meter:
        total=Counter()
        def charge(self,**v): self.total.update(v)
    p=DOC.parent/"D414_NESTED_MATCHED_STAR_BLOCKS/FROZEN_PUBLIC.json"
    public={r["role"]:r for r in json.loads(p.read_bytes())["rows"]}
    f=Frame(public["F12-L"]["model"],[0,5,2,3,4,1,6],[0,0,1,1,1,0,0])
    active=(0,1,3,5,6)
    rows=projection(f,active,(3,2,5,6,1,4))
    require(not failure(chamber_rows(rows,active,[active]))
            and not failure(chamber_rows(rows,active,[(6,),(1,),(0,),(3,5)]))
            and failure(chamber_rows(rows,active,[(1,),(6,),(0,),(3,5)])), "F12 exact quota domains")
    f=Frame(public["C2-L"]["model"],[0,3,1,5,6,2,4],[0,0,0,1,0,0,0])
    active=(0,1,6)
    rows=projection(f,active,(3,5,1,2,4,6))
    require(not failure(chamber_rows(rows,active,[(0,),(1,),(6,)])), "C2 full-support condition")
    f=Frame(row["model"],[0,1],[1,0])
    rows=projection(f,(0,1),(1,))
    for r,s in ((2,1),(4,2),(2,2),(0,0)):
        require(all(a[0]*r+a[1]*s<=b for a,b,_,_ in rows)==(r>s),"Exact strict dominance")
    require(failure([[[1,-1],0]])==[[0,0,1]],"Failure must retain the positive direction")
    require(interval([(-2,-3),(2,5)])==(2,2)
            and interval_union([(0,1),(3,None)])==2
            and interval_union([(0,1),(2,None)]) is None
            and interval_union([(1,None)])==0,"Integer interval checks")
    mt=Meter()
    covered=union_test([[[[1,-1],0]],[[[-1,1],0]]],2,mt,anchor=[1,1])
    gap=union_test([[[[1,1],2]]],2,mt,anchor=[0,0])
    strip=union_test([[[[-1,0],-1]],[[[0,-1],-1]]],2,mt,anchor=[1,1])
    require(covered["status"]=="COVERED_RECESSION_AND_STRIPS" and gap["status"]=="SEPARATED"
            and strip["z"]==[0,0],"Exact anchored 2D cover, fan gap, and strip gap")
    labels=f.labels([1,0],[0,0])
    require(verify_certificate(row["original"],labels,row["original_id"])["valid"],"Exact original fixture")
    wrong=deepcopy(row["original"])
    wrong["edges"][1]=["a","c"]
    require(not verify_certificate(wrong,labels,row["original_id"])["valid"]
            and not verify_certificate(row["original"],labels|{"d":False},row["original_id"])["valid"],
            "Wrong target or false certificate accepted")
    reject(lambda:projection(f,(False,1),(1,)))
    return dict(F12=True,full_support=True,defective=True,positive_direction_failure=True,
                interval_union=True,two_dimensional=True,unchanged_checker=True)


def native(folder,row,job):
    source=folder/"FIXTURE.json"
    source.write_bytes(wire(dict(purpose=FIXTURE,rows=[row],jobs=[job])))
    records={}
    for tag,mode,guard in (
        ("ordinary","union",None),("cap","cap",None),("read","guard",{"job_read":1}),
        ("shared-read","guard",{"read":1}),("write","guard",{"job_write":1}),("memory","memory",None),
    ):
        out=folder/tag
        rec=launch(source,out,mode,fixture_guards=guard)
        sealed=json.loads((out/job["key"]/"RECEIPT.json").read_bytes())
        require(rec["within_allocation"] and rec["measured"]["active_processes"]==0,"Fixture failed native seal")
        if mode in ("union","memory"):
            require(sealed["status"]=="COMPLETE" and len(sealed["assigned"])==1,"Fixed exact completion")
            if mode=="union":
                require(rec["union"]["chambers"]==1,"Native union finish missing")
            else:
                require((out/job["key"]/"memory_denied").exists(),"Hard commitment denial")
        else:
            reason="precharge-vectors" if mode=="cap" else "native-orderly-pause"
            require(sealed["status"]=="INCOMPLETE" and sealed["reason"]==reason
                    and sealed["cursor"]["vectors"]==0,"Exact interruption receipt")
        reject(lambda:launch(source,out,mode))
        records[tag]=rec
    wide=folder/"WIDE.json"
    wide.write_bytes(wire(dict(purpose=FIXTURE,rows=[row],jobs=[job|dict(key=f"force-{k}") for k in range(32)])))
    rec=launch(wide,folder/"force","force")
    require(rec["within_allocation"] and rec["peak_in_job"]==32 and all(x["killed"] for x in rec["roles"].values())
            and not rec["measured"]["active_processes"],"Wide native interruption/drain")
    records["force"]=rec
    reject(lambda:verified(source,"0"*64))
    bad=deepcopy(row)
    bad["quota"][0]=0
    reject(lambda:execute(bad,job,folder,"fixture","normal"))
    return records


if __name__=="__main__":
    folder=Path(sys.argv[1]).resolve()
    folder.mkdir(exist_ok=False)
    wall,cpu=time.monotonic(),time.process_time()
    row,job=fixtures()
    out=dict(mathematics=mathematical(row),native=native(folder,row,job),
             wall=time.monotonic()-wall,cpu=time.process_time()-cpu)
    (folder/"CONTROLS.json").write_bytes(wire(out))
