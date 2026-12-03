"""Deterministic connected-packet traversal and exact witness ledger."""
from time import perf_counter, process_time

from .cohort import adjacency, bounds, need, verify_named
from .model import all_paths, augment, geometry, min_width, normalizations, ownership


PREDICATES=("E","F1","F2","I","Z","S")
RAILS={
    "G1": (109_000_000, 96_000_000_000),
    "G2": (10_000_000, 45_000_000_000),
    "G3": (109_000_000, 96_000_000_000),
    "G4": (10_000_000, 45_000_000_000),
}
SOFT_CPU=1720
SOFT_WALL=2280
FRAME_CAP=40_000_000


class Capped(Exception):
    pass


class Budget:
    def __init__(self, meter, states, events, cpu, wall, frames=FRAME_CAP):
        self.meter=meter
        self.state_cap=states
        self.event_end=meter.events+events
        self.frame_cap=frames
        self.cpu_end=process_time()+cpu
        self.wall_end=perf_counter()+wall
        self.counts=dict(anchors=0, generated=0, expanded=0, frames=0, graceful=0)
        self.calls=0

    def charge(self, count=1):
        if self.meter.events+count>self.event_end:
            raise Capped("prospective event stop")
        if self.calls % 128 == 0 and (process_time()>=self.cpu_end or perf_counter()>=self.wall_end):
            raise Capped("prospective elapsed or CPU stop")
        self.calls += 1
        self.meter.charge(count)

    def attempt(self, anchor=False, final=False):
        if self.counts["generated"]>=self.state_cap or self.counts["expanded"]>=self.state_cap:
            raise Capped("prospective generated and expanded state stop")
        if final and self.counts["frames"]>=self.frame_cap:
            raise Capped("prospective complete frame stop")
        self.charge(42)
        self.counts["generated"]+=1
        self.counts["expanded"]+=1
        self.counts["anchors"]+=anchor
        self.counts["frames"]+=final


def anchor_plan(adj, edge):
    fixed=set(edge)
    frontier={v for u in fixed for v in adj[u] if v not in fixed}
    steps=[]
    while frontier:
        v=min(frontier)
        frontier.remove(v)
        parents=[u for u in adj[v] if u in fixed]
        need(len(parents)==1,"connected order has one assigned actual parent")
        steps.append((v,parents[0]))
        fixed.add(v)
        frontier.update(u for u in adj[v] if u not in fixed)
    need(len(fixed)==len(adj),"full actual connected traversal plan")
    return tuple(steps)


def witness(row, values, budget):
    return verify_named(row,values.copy(),budget.charge,budget.meter)


class Traversal:
    def __init__(self, row, budget):
        self.row=row
        self.budget=budget
        self.adj=adjacency(row["original"])
        self.m=len(self.adj)-1
        self.values={}
        self.paths={}
        self.geometries={}
        self.records={host:{"positives":{}, "width_improvements":[], "contrasts":{}}
                      for host in row["hosts"]}
        self.cursor={"stage":"precompute"}

    def location(self, stage, **fields):
        self.cursor={"stage":stage,**fields}

    def complete(self):
        self.budget.counts["graceful"]+=1
        ordinal=self.budget.counts["graceful"]
        for host, facts in self.records.items():
            self.location("host",host=host,graceful_ordinal=ordinal)
            self.budget.charge(12)
            positives=facts["positives"]
            normalized=normalizations(self.values,host)
            if normalized[0][host]==0:
                self.location("ownership",host=host,graceful_ordinal=ordinal)
                actual=normalized[0]
                data=ownership(self.adj,host,actual,self.paths,self.geometries[host],self.budget.charge)
                width=data["max"]
                labels=["E"] + (["F2"] if width<=2 else []) + (["F1"] if width<=1 else [])
                new=[p for p in labels if p not in positives]
                previous=facts["width_improvements"]
                if new or not previous or width<previous[-1]["flow"]["max"]:
                    item=dict(flow=data,original=witness(self.row,actual,self.budget),ordinal=ordinal)
                    for name in new:
                        positives[name]=item
                    previous.append(item)
            if all(k in positives for k in ("I","Z","S")):
                continue
            for orientation,values in enumerate(normalized):
                for leaf in self.row["hosts"][host]["leaves"]:
                    self.location("selector",host=host,leaf=leaf,orientation=orientation,graceful_ordinal=ordinal)
                    geometry_=min_width(self.row,host,leaf,values,self.budget.charge)
                    moves=geometry_["pairs"]
                    pending=[p for p in moves if p not in positives]
                    contrasts=facts["contrasts"]
                    tags={}
                    if "S" in moves and "Z" not in moves:
                        tags["signed_only_signature"]="S"
                    if "Z" in moves and "I" not in moves:
                        tags["binary_without_zero_column"]="Z"
                    if "S" in moves and geometry_["a"]>0:
                        tags["nonzero_root_signature"]="S"
                    tags={k:v for k,v in tags.items() if k not in contrasts}
                    required=set(pending)|set(tags.values())
                    if not required:
                        continue
                    checked=witness(self.row,values,self.budget)
                    items={}
                    for name in sorted(required):
                        target=augment(self.row,host,leaf,values,geometry_,moves[name],self.budget.charge)
                        items[name]=dict(original=checked,
                                    augmented=witness(self.row["hosts"][host],target,self.budget),
                                    geometry=geometry_,move=moves[name],pendant=leaf,ordinal=ordinal)
                    for name in pending:
                        positives[name]=items[name]
                    contrasts.update({tag:items[name] for tag,name in tags.items()})
        return all(all(k in facts["positives"] for k in PREDICATES) for facts in self.records.values())

    def extend(self, steps, depth, unused, used_weights):
        if depth==len(steps):
            return self.complete()
        v,parent=steps[depth]
        choices=unused
        while choices:
            bit=choices & -choices
            x=bit.bit_length()-1
            self.location("assignment",vertex=v,next_label=x,depth=depth)
            self.budget.attempt(final=depth+1==len(steps))
            choices-=bit
            edge_bit=1<<abs(x-self.values[parent])
            if used_weights & edge_bit:
                continue
            self.values[v]=x
            if self.extend(steps,depth+1,unused^bit,used_weights|edge_bit):
                return True
            del self.values[v]
        return False

    def execute(self):
        terminal="PROVISIONAL_COMPLETED"
        current_anchor=None
        try:
            self.paths=all_paths(self.adj,self.budget.charge)
            for host in self.records:
                self.budget.charge(16*len(self.adj)**2)
                self.geometries[host]=geometry(self.adj,host,self.paths)
            ordered_edges=sorted(tuple(sorted(edge)) for edge in self.row["original"]["edges"])
            for current_anchor,edge in enumerate(ordered_edges):
                self.values={}
                self.location("anchor",edge=edge)
                self.budget.attempt(anchor=True)
                self.budget.charge(24*len(self.adj)**2)
                u,v=edge
                self.values.update({u:0,v:self.m})
                steps=anchor_plan(self.adj,edge)
                if self.extend(steps,0,((1<<self.m)-2),(1<<self.m)):
                    terminal="PROVISIONAL_SATURATED"
                    break
        except Capped as exc:
            terminal="INCOMPLETE"
            self.cursor.update(reason=str(exc), anchor_index=current_anchor,
                               assigned=self.values.copy(), counts=self.budget.counts.copy())
        else:
            self.cursor=None
        c=self.budget.counts
        bound=bounds(len(self.adj))
        need(c["anchors"]<=bound["anchors"] and c["frames"]<=bound["full"]
             and c["generated"]==c["expanded"]<=bound["states"],"exact traversal combinatorial rails")
        hosts=self.records
        for facts in hosts.values():
            facts["dispositions"]={key:"PROVISIONAL_POSITIVE" if key in facts["positives"] else
                                    "INCOMPLETE" if terminal=="INCOMPLETE" else
                                    "PROVISIONAL_PRIMARY_NONFINDING" for key in PREDICATES}
        return dict(id=self.row["id"],status=terminal,counts=c,cursor=self.cursor,
                    hosts=hosts,union={key:any(key in facts["positives"] for facts in hosts.values())
                                       for key in PREDICATES}, bound=bound,
                    last_anchor_index=current_anchor)


def science(row,meter):
    states,events=RAILS[row["id"]]
    budget=Budget(meter,states,events,SOFT_CPU,SOFT_WALL)
    return Traversal(row,budget).execute()

