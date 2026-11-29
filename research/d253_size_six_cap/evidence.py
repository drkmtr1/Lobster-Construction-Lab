"""Metering and immutable evidence for one D253 attempt."""
import json
import os
from time import monotonic, process_time


class Limit(Exception):
    pass


class Budget:
    def __init__(self, qualification=False):
        self.qualification = qualification
        self.total = self.checkers = self.primary = 0
        self.start = monotonic(), process_time()
        self.limits = (290_000, 23, 55, 32) if qualification else (95_000_000, 235, 760, 8200)

    def poll(self):
        if process_time()-self.start[1] >= self.limits[1]:
            raise Limit("driver CPU reserve")
        if monotonic()-self.start[0] >= self.limits[2]:
            raise Limit("driver wall reserve")

    def charge(self, amount=1):
        self.poll()
        if self.total + amount > self.limits[0]:
            raise Limit("shared work cap")
        self.total += amount

    def check(self):
        self.poll()
        if self.checkers >= self.limits[3]:
            raise Limit("protected checker cap")
        self.checkers += 1

    def charge_primary(self, amount):
        if self.primary+amount>64_000_000:
            raise Limit("global primary charge cap")
        self.charge(amount)
        self.primary+=amount

    def stats(self):
        return {"charges":self.total, "primary_charges":self.primary, "checker_calls":self.checkers,
                "process_cpu_seconds":process_time()-self.start[1],
                "wall_seconds":monotonic()-self.start[0]}


class Local:
    def __init__(self, budget, ceiling, parent=None, *, primary=False):
        self.budget, self.ceiling, self.parent = budget, ceiling, parent
        self.count = 0
        self.meter = budget.charge_primary if primary else budget.charge

    def charge(self, amount=1):
        if self.count + amount > self.ceiling:
            raise Limit("aggregate work cap" if self.parent is None else "placement/cut work cap")
        if self.parent is None:
            self.meter(amount)
        else:
            self.parent.charge(amount)
        self.count += amount


def unique_json(path):
    def unique(items):
        parsed = {}
        for name,value in items:
            if name in parsed:
                raise ValueError("duplicate JSON key")
            parsed[name] = value
        return parsed
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


class Evidence:
    def __init__(self, path, max_raw_bytes):
        self.path = path
        path.mkdir(exist_ok=False)
        self.total = self.records = 0
        self.limit = max_raw_bytes

    def write(self, filename, record):
        final = self.path / filename
        pending = final.with_suffix(".json.tmp")
        if final.exists():
            raise FileExistsError("record already exists")
        data = (json.dumps(record, separators=(",", ":"), allow_nan=False)+"\n").encode("utf-8")
        if (len(data) > 256*1024 or self.total + len(data) > self.limit or self.records >= 4500):
            raise Limit("raw evidence reserve")
        with pending.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            # Windows rename fails if destination exists. Do not use replace.
            pending.rename(final)
        except OSError:
            pending.unlink()
            raise
        self.total += len(data)
        self.records += 1
        return filename
