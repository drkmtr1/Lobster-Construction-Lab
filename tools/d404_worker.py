"""D404 bounded reconstruction comparison on frozen named chains."""
from collections import Counter
import hashlib
from itertools import permutations
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import graceful, graph_id, require, wire
from d404_core import base_labels, data, descend, graph

CAPS=dict(candidates=1_400_000, differences=100_000_000, checks=2000)


def methods(t, log):
    kind=log["kind"]
    if kind in ("terminal","pendant"):
        yield "pure",None,1
    if kind in ("internal","terminal","comparison"):
        yield "subdivision",None,1
    for host in log["merge"]:
        q=data(t)[2]
        count=len(q[host])+len(q[log["removed"]])
        require(count<=1,"Unauthorized D310 release exceeds three ranks")
        yield "release",host,6 if count else 2


def assignments(t, f, log, kind, host, cut):
    inserted=log["removed"]
    old={v:x+(x>=cut) for v,x in f.items()}
    if kind=="pure":
        if log["kind"]=="terminal":
            distal=log["neighbors"][1]
            old[inserted]=old.pop(distal)
            inserted=distal
        yield old | {inserted:cut}
    elif kind=="subdivision":
        yield old | {inserted:cut}
    else:
        q=data(t)[2]
        pendant=q[host]+q[inserted]
        released=[host,inserted,*pendant]
        pool=sorted([old[host],cut]+[old[x] for x in pendant])
        for seq in permutations(pool):
            yield old | dict(zip(released,seq,strict=True))


class Stop(Exception):
    pass


class Worker:
    def __init__(self,out,roster,mode):
        self.out=out
        self.roster=roster
        self.mode=mode
        self.journal=(out/"progress.jsonl").open("xb")
        self.start=(time.process_time(),time.monotonic())
        self.cur=self.start
        self.totals=Counter()
        self.closed=[]

    def event(self,**r):
        self.journal.write(wire(r)); self.journal.flush()

    def guard(self):
        c,w=time.process_time(),time.monotonic()
        if (c-self.cur[0]>=588 or w-self.cur[1]>=880 or c-self.start[0]>=5340 or w-self.start[1]>=3510):
            raise Stop("worker cutoff headroom")
        if (self.out/"pause").exists():
            raise Stop("orderly pause")

    def charge(self,cid,seq,**local):
        self.guard()
        if any(self.totals[k]+v>CAPS[k] for k,v in local.items()):
            raise Stop("scientific cap precharge")
        self.totals.update(local)
        self.event(event="charge",chain=cid,step=seq,**local)

    def checked(self,cid,seq,g,labels):
        self.charge(cid,seq,checks=1,differences=len(g["edges"]))
        return graceful(g,labels,graph_id(g))

    def compare(self,cid,seq,q,t,f,log,old_weights):
        x=log["removed"]
        require(set(f)==set(q["vertices"]) and set(t["vertices"])==set(f)|{x}, "Bad actual step names")
        nb=log["neighbors"]
        edges=[e for e in t["edges"] if x not in e]
        if log["kind"]!="pendant":
            edges.append(nb)
        require(q==graph(set(t["vertices"])-{x},edges), "Source graph did not bind to actual suppression")
        require(sorted(nb)==sorted(next(v for v in e if v!=x) for e in t["edges"] if x in e),
                "Bad actual restored incidences")
        self.event(event="step_begin",chain=cid,step=seq,log=log,source_id=graph_id(q),target_id=graph_id(t))
        selected=None
        summaries=[]
        for kind,host,count in methods(t,log):
            first=None
            best=None
            hits=0
            codes=[]
            for cut in range(len(t["vertices"])):
                self.charge(cid,seq,candidates=count,differences=count*len(t["edges"]))
                row=[]
                for i,labels in enumerate(assignments(t,f,log,kind,host,cut)):
                    ws=[abs(labels[a]-labels[b]) for a,b in t["edges"]]
                    defect=len(ws)-len(set(ws))
                    row.append(defect)
                    if defect==0:
                        hits+=1
                        if first is None:
                            first=dict(kind=kind,host=host,cut=cut,index=i,labels=labels)
                    elif best is None or defect<best["defect"]:
                        best=dict(cut=cut,index=i,defect=defect,weights=ws)
                require(len(row)==count,"Released palette menu count drift")
                codes.append(row)
                self.event(event="row",chain=cid,step=seq,kind=kind,host=host,cut=cut,defects=row)
            summaries.append(dict(kind=kind,host=host,hits=hits,first=first,best_adverse=best))
            if first and selected is None:
                selected=first
        new_weights=self.checked(cid,seq,t,selected["labels"]) if selected else None
        self.event(event="step_end",chain=cid,step=seq,source_labels=f,source_weights=old_weights,
                   selected=selected,new_weights=new_weights,menus=summaries)
        return (selected["labels"],new_weights) if selected else (None,None)

    def chain(self,cid,ch,original):
        self.cur=(time.process_time(),time.monotonic())
        self.event(event="chain_begin",chain=cid,cpu0=self.cur[0],wall0=self.cur[1],role="descent")
        q=ch["base"]
        f,trace=base_labels(q,ch["direction"])
        weights=self.checked(cid,-1,q,f)
        self.event(event="base",chain=cid,labels=f,weights=weights,original_id=graph_id(q),**trace)
        count=0
        for seq,step in enumerate(reversed(ch["steps"])):
            t,log=step["target"],step["log"]
            rebuilt,ql=descend(t,ch["direction"])
            require(q==rebuilt and log==ql,"Frozen literal path differs from registered selector")
            f,weights=self.compare(cid,seq,q,t,f,log,weights)
            if f is None:
                break
            q=t
            count+=1
        require(q==original if count==len(ch["steps"]) else f is None,"Wrong final original")
        self.event(event="chain_end",chain=cid,success=count==len(ch["steps"]),completed_steps=count,
                   unvisited_steps=max(0,len(ch["steps"])-count-(f is None)))

    def run(self):
        r=self.roster
        require(len(r["originals"])<=12 and len(r["controls"])<=4,"Roster cap")
        require(sum(len(row["chains"]) for row in r["originals"])<=24,"Chain cap")
        require(sum(len(ch["steps"]) for row in r["originals"] for ch in row["chains"])<=1512,"Step cap")
        require(self.mode=="fixture" or not any(row.get("corpus")=="fixture" for row in r["originals"]),
                "Fixture in research roster")
        try:
            for row in r["originals"]:
                require(graph_id(row["original"])==row["original_id"] and len(row["original"]["vertices"])<=64,
                        "Original identity or order mismatch")
                for ch in row["chains"]:
                    self.chain(ch["id"],ch,row["original"])
                    self.closed.append(ch["id"])
            for c in r["controls"]:
                cid=c["id"]
                self.cur=(time.process_time(),time.monotonic())
                self.event(event="chain_begin",chain=cid,cpu0=self.cur[0],wall0=self.cur[1],role="fixed_control")
                q,t=c["source"],c["original"]
                weights=self.checked(cid,-1,q,c["source_labels"])
                require(graph_id(t)==c["original_id"] and len(t["vertices"])<=64,"Wrong fixed control original")
                f,_=self.compare(cid,0,q,t,c["source_labels"],c["log"],weights)
                self.event(event="chain_end",chain=cid,success=f is not None,completed_steps=int(f is not None),
                           unvisited_steps=0)
                self.closed.append(cid)
        except Stop as exc:
            self.event(event="incomplete",reason=str(exc))
        finally:
            self.event(event="allocation",closed=self.closed,charges=dict(self.totals))
            self.journal.close()


def main():
    mode,roster,out,identity=sys.argv[1:]
    require(sys.stdin.buffer.readline()==b"contained\n","Missing containment handshake")
    out=Path(out)
    if mode=="stop-control":
        with (out/"prefix").open("xb") as f:
            f.write(b"Unrelated support interruption control\n");f.flush()
            time.sleep(30)
        return
    require(mode in ("fixture","initial"),"Unauthorized mode")
    raw=Path(roster).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==identity,"Frozen input digest differs")
    Worker(out,json.loads(raw),mode).run()


if __name__=="__main__":
    main()

