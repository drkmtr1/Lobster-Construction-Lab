"""D318 prospective shared and nested work rails."""
from time import perf_counter, process_time

CAP = dict(matching=4096, maps=2, frames=4, trials=9_000_000,
           generated=7_000_000, expanded=7_000_000)
SHARES = {"Q":120_000_000,"I":50_000_000,"R":150_000_000,"audit":100_000_000}
RAILS = {"Q":(56,86),"I":(18,28),"R":(46,71),"audit":(101,153)}
SCOPES = {
    "Q":dict(trials=2_000_000,generated=1_000_000,expanded=1_000_000),
    "I":dict.fromkeys(("trials","generated","expanded"),250_000),
    "R":dict.fromkeys(("trials","generated","expanded"),750_000),
    "audit":dict.fromkeys(("trials","generated","expanded"),1_000_000),
}


class Capped(Exception):
    def __init__(self,key,local=False):
        super().__init__(key)
        self.local = local


def ledger():
    return dict(events=0,cpu=0.0,wall=0.0,counts=dict.fromkeys(CAP,0))


class Budget:
    def __init__(self,meter):
        self.meter = meter
        self.counts = dict.fromkeys(CAP,0)
        self.audit = ledger()
        self.maps = []
        self.frames = []
        self.phase = "audit"
        self.active = self.audit
        self.start = process_time(),perf_counter()
        self.where = {}

    def switch(self, phase, number=None):
        now = process_time(),perf_counter()
        self.active["cpu"] += now[0]-self.start[0]
        self.active["wall"] += now[1]-self.start[1]
        self.phase = phase
        self.start = now
        if phase == "audit":
            self.active = self.audit
        elif phase == "Q":
            self.active = self.maps[number]
        else:
            self.active = self.frames[number][phase]

    def add_map(self):
        self.charge(26,"maps")
        self.maps.append(ledger())

    def add_frame(self):
        self.charge(26,"frames")
        self.frames.append({"I":ledger(),"R":ledger()})

    def charge(self,n=1,key=None):
        here,phase = self.active,self.phase
        local = phase != "audit"
        if key is not None and self.counts[key] >= CAP[key]:
            raise Capped("case_"+key)
        if key in SCOPES[phase] and here["counts"][key] >= SCOPES[phase][key]:
            raise Capped(phase+"_"+key,local)
        if here["events"]+n > SHARES[phase]:
            raise Capped(phase+"_events",local)
        cpu,wall = RAILS[phase]
        if (here["cpu"]+process_time()-self.start[0]>=cpu
                or here["wall"]+perf_counter()-self.start[1]>=wall):
            raise Capped(phase+"_clock",local)
        self.meter.charge(n)
        here["events"] += n
        if key is not None:
            here["counts"][key] += 1
            self.counts[key] += 1

    def refusal(self,cap):
        return dict(cap=str(cap),phase=self.phase,where=self.where.copy(),
                    events_before=self.active["events"],counts_before=self.active["counts"].copy())

    def trace(self):
        self.switch("audit")
        return dict(counts=self.counts,map_shares=self.maps,frame_shares=self.frames,audit_share=self.audit)
