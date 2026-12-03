"""Prospective per-predicate rails for the existing D280 native supervisor."""
from time import perf_counter, process_time

LIMITS = {
    "H":dict(trials=4_000_000,generated=4_000_000,expanded=4_000_000,
             events=300_000_000,cpu_seconds=180,wall_seconds=300,input_mib=32,output_mib=8),
    "F":dict(trials=8_000_000,generated=8_000_000,expanded=8_000_000,
             events=600_000_000,cpu_seconds=360,wall_seconds=600,input_mib=64,output_mib=16),
}
RAILS = {
    "H":dict(events=297_000_000,cpu_seconds=164,wall_seconds=270),
    "F":dict(events=596_000_000,cpu_seconds=328,wall_seconds=546),
}


class Capped(Exception):
    pass


class Budget:
    def __init__(self,meter,predicate):
        self.meter = meter
        self.predicate = predicate
        self.counts = dict(trials=0,generated=0,expanded=0)
        self.events = 0
        self.start = process_time(),perf_counter()
        self.where = {}

    def charge(self,n=1,key=None):
        limit = LIMITS[self.predicate]
        rail = RAILS[self.predicate]
        fixed = getattr(self.meter,"fixed_counters",None)
        if key is not None and self.counts[key]>=limit[key]:
            raise Capped(key)
        if fixed is not None and key is not None and fixed[key]>=1_000_000:
            raise Capped("Repair 1 fixed aggregate "+key)
        if self.events+n>rail["events"]:
            raise Capped("prospective scientific event share")
        if process_time()-self.start[0]>=rail["cpu_seconds"] or perf_counter()-self.start[1]>=rail["wall_seconds"]:
            raise Capped("prospective scientific soft clock")
        self.meter.charge(n)
        self.events += n
        if key is not None:
            self.counts[key] += 1
            if fixed is not None:
                fixed[key] += 1

    def marks(self):
        return dict(counts=self.counts.copy(),events=self.events,
                    cpu_seconds=process_time()-self.start[0],wall_seconds=perf_counter()-self.start[1])
