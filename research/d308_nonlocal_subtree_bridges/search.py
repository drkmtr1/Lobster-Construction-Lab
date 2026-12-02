"""Fair root/count scheduling for the unchanged D307 signed-system solver."""

from array import array
from base64 import b64encode
from collections import Counter, deque
from json import dumps
from sys import byteorder

from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import CaseCap
from research.d307_structural_affine_realizability.linear import Budget, LocalCap
from research.d307_structural_affine_realizability.search import (
    Retained, SYSTEM, count_for, finish, signatures, solve_system, types,
)

MAX_LIVE = 6800
CAP_BYTES = 43 * 1024**2


class Journal:
    """One disposition byte and one uint32 yielded-step count per attempted type."""

    def __init__(self, branch):
        self.key = branch["key"]
        self.state = bytearray()
        self.steps = array("I")
        self.counts = Counter()
        need(self.steps.itemsize == 4, "explicit uint32 stream counts")
        s = len(branch["edges"])
        self.total = 2**s * 3**(branch["retained"]["b"] - s)

    def encode(self, meter):
        size = 5 * len(self.state)
        meter.charge(1 + size // 64)
        return dict(total=self.total, counts=self.counts, attempted=len(self.state),
                    state=b64encode(self.state).decode("ascii"),
                    steps=b64encode(self.steps.tobytes()).decode("ascii"))


def reconstruct(face, meter, bounds, system=SYSTEM):
    count = count_for(meter, bounds)
    ledgers = []
    patterns, live = deque(), deque()
    result = cap = pending = None
    capped = []
    sealed_size = peak = rounds = 0
    try:
        for branch in face["branches"]:
            count()
            instance = Retained(branch, count)
            journal = Journal(branch)
            ledgers.append(journal)
            patterns.append((journal, instance, types(instance, count)))
        need(len(patterns) <= 9, "one registered type lane per root/count")
        need(sum(j.total for j in ledgers) == face["total_raw_patterns"] <= 886464,
             "exact finite ordinal inventory")
        while patterns or live:
            count()
            rounds += 1
            for _ in range(len(patterns)):
                count()
                j, instance, generator = patterns.popleft()
                rank = len(j.state)
                pending = dict(branch=j.key, ordinal=rank, phase="type")
                item = next(generator, None)
                if item is not None:
                    patterns.append((j, instance, generator))
                    slope, admit = item
                    j.counts["patterns"] += 1
                    j.state.append(int(admit))
                    j.steps.append(0)
                    if admit:
                        j.counts["admitted"] += 1
                        live.append((j, rank, instance, slope, signatures(instance, slope, count)))
                pending = None
            peak = max(peak, len(live))
            need(peak <= MAX_LIVE, "proved round-robin live signature bound")
            for _ in range(len(live)):
                count()
                j, rank, instance, slope, generator = live.popleft()
                pending = dict(branch=j.key, ordinal=rank, phase="signature")
                item = next(generator, None)
                if item is None:
                    j.state[rank] = 2
                    j.counts["returned"] += 1
                    pending = None
                    continue
                live.append((j, rank, instance, slope, generator))
                j.steps[rank] += 1
                why, assignment = item
                j.counts[why] += 1
                if assignment is not None:
                    pending.update(phase="system", assignment=assignment)
                    local = Budget(count, system)
                    try:
                        offsets, info = solve_system(instance, slope, assignment, local)
                        if offsets is not None:
                            result = finish(instance, slope, assignment, offsets, info | local.stamp(), meter, count)
                            j.state[rank] = 3
                            break
                    except LocalCap as stop:
                        pending["local"] = str(stop)
                        pending.update(local.stamp())
                        entry = dumps(pending, separators=(",", ":"))
                        count(1 + len(entry))
                        size = 2 * len(entry) + 4
                        if sealed_size + size > CAP_BYTES:
                            raise CaseCap("cap-record seal space")
                        capped.append(entry)
                        sealed_size += size
                        j.counts["local cap"] += 1
                    else:
                        j.counts[info] += 1
                pending = None
            if result is not None:
                break
    except CaseCap as stop:
        cap = str(stop)
        if pending is not None and pending["phase"] == "system":
            pending.update(local.stamp())
    return dict(case=face["key"], status="PROVISIONAL_SUPPLIED" if result else "INCOMPLETE",
                scope="first formal witness" if result else "shared cap" if cap else "finite restricted traversal",
                shared_cap=cap, counters=count.record(), rounds=rounds, peak_live=peak, byteorder=byteorder,
                branches={j.key:j.encode(meter) for j in ledgers},
                capped_systems=capped, in_flight=pending if cap else None, certificate=result)

