"""Metering and immutable evidence for one D256 attempt."""
import json
import os


class Limit(Exception):
    pass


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
