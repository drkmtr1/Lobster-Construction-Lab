"""Shared counters with distinct per-frame and nested region limits."""
from time import perf_counter, process_time

CAP = dict(matching=8192, surplus=4, frames=4, trials=5_000_000,
           generated=10_000_000, expanded=10_000_000, allocations=500_000)
FRAME = dict(trials=1_000_000, generated=2_000_000, expanded=2_000_000, allocations=100_000)
AUDIT = dict(trials=1_000_000, generated=2_000_000, expanded=2_000_000, allocations=100_000)
SHARES = dict(L=40_000_000, W=60_000_000, audit=80_000_000)
TRIALS = dict(L=250_000, W=750_000)
RAILS = dict(L=(19, 29), W=(57, 87), audit=(126, 186))


class Capped(Exception):
    """A prospective work reservation was refused."""
    def __init__(self, key, local=False):
        super().__init__(key)
        self.local = local


def ledger():
    return dict(counts=dict.fromkeys(CAP, 0), events=0, cpu=0.0, wall=0.0)


class Budget:
    def __init__(self, meter):
        self.meter = meter
        self.counts = dict.fromkeys(CAP, 0)
        self.audit = ledger()
        self.frames = []
        self.phase = "audit"
        self.current = self.audit
        self.number = None
        self.started = process_time(), perf_counter()
        self.where = {}
        self.optional = None

    def switch(self, phase, number=None):
        now = process_time(), perf_counter()
        self.current["cpu"] += now[0] - self.started[0]
        self.current["wall"] += now[1] - self.started[1]
        self.started = now
        self.phase = phase
        self.number = number
        self.current = self.audit if phase == "audit" else self.frames[number][phase]

    def add_frame(self):
        self.charge(24, "frames")
        self.frames.append({"L": ledger(), "W": ledger()})

    def charge(self, n=1, key=None):
        cur = self.current
        phase = self.phase
        if key is not None and self.counts[key] >= CAP[key]:
            raise Capped("case_" + key)
        if self.optional is not None:
            events, trials, cpu, wall = self.optional
            if (cur["events"] + n > events or cur["counts"]["trials"] >= trials
                    or process_time() >= cpu or perf_counter() >= wall):
                raise Capped("optional_direct_audit", True)
        if phase == "audit" and key in AUDIT and cur["counts"][key] >= AUDIT[key]:
            raise Capped("audit_" + key)
        if phase != "audit":
            frame = self.frames[self.number]
            if key in FRAME and sum(frame[p]["counts"][key] for p in frame) >= FRAME[key]:
                raise Capped("frame_" + key, True)
            if key == "trials" and cur["counts"][key] >= TRIALS[phase]:
                raise Capped(phase + "_trials", True)
        if cur["events"] + n > SHARES[phase]:
            raise Capped(phase + "_events", phase != "audit")
        cpu, wall = RAILS[phase]
        if (cur["cpu"] + process_time() - self.started[0] >= cpu
                or cur["wall"] + perf_counter() - self.started[1] >= wall):
            raise Capped(phase + "_clock", phase != "audit")
        self.meter.charge(n)
        cur["events"] += n
        if key is not None:
            self.counts[key] += 1
            cur["counts"][key] += 1

    def interrupted(self):
        # Positive charge amounts make this within-region precharge position unique.
        return self.where | dict(region_events_before=self.current["events"],
                                 lifecycle_events_before=self.meter.events,
                                 region_counts_before=dict(self.current["counts"]))

    def trace(self):
        self.switch(self.phase, self.number)
        return dict(counts=self.counts, shares=self.frames, audit_share=self.audit)
