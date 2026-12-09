"""One D436 named original, released through the accepted native runner."""

from dataclasses import dataclass
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT)]

from d436_selector import allocate, validate_original
from research_execution import file_identity, json_bytes, require, sha, strict_json, write_new


MIB = 2**20
ORIGINAL_MAX = {'primitives': 6_000_000_000, 'states': 120_000_000, 'frames': 3_600}
FRAME_MAX = {'primitives': 200_000_000, 'states': 5_000_000}


class Cap(Exception):
    def __init__(self, scope, reason):
        self.scope, self.reason = scope, reason
        super().__init__(f'{scope}: {reason}')


@dataclass
class Meter:
    limit: dict
    spent: dict

    @classmethod
    def start(cls, limit):
        return cls(limit, dict.fromkeys(limit, 0))

    def check(self, scope, delta):
        for key, amount in delta.items():
            if self.spent[key] + amount > self.limit[key]:
                raise Cap(scope, key)

    def charge(self, delta):
        for key, amount in delta.items():
            self.spent[key] += amount


def run_row(row, allocation, pause=None, *, frame_limits=FRAME_MAX):
    """An original keeps one debit across both lanes and all frame paths."""
    require(all(type(allocation.get(k)) is int and 0 < allocation[k] <= top
                for k, top in ORIGINAL_MAX.items()) and allocation.keys() == ORIGINAL_MAX.keys(),
            'Invalid original science reservation')
    require(all(type(frame_limits.get(k)) is int and 0 < frame_limits[k] <= top
                for k, top in FRAME_MAX.items()) and frame_limits.keys() == FRAME_MAX.keys(),
            'Invalid frame science reservation')
    require(set(row['lanes']) == {'A', 'B'}, 'Invalid D436 lane roster')
    count = sum(len(frames) for frames in row['lanes'].values())
    require(count <= ORIGINAL_MAX['frames'], 'Original freeze exceeds authorized geometry count')
    cpu_start, wall_start = time.process_time(), time.monotonic()
    total = Meter.start(allocation)
    # Precharge bounded bookkeeping, lane-local status inventory and serialization.
    # Keep reserve separate from frame queries, including a complete current receipt.
    administrative = {'primitives': 80_000 + 1_000*count, 'states': 1}
    total.check('original', administrative)
    total.charge(administrative)
    validate_original(row)
    ids = {f['id'] for frames in row['lanes'].values() for f in frames}
    require(len(ids) == count, 'Duplicate exact frozen frame identity within original')
    original = row['original_graph']
    rows = {}
    original_stop = None

    def original_guard():
        if pause is not None and pause.exists():
            raise Cap('original', 'native pause')
        if time.process_time()-cpu_start >= 1195 or time.monotonic()-wall_start >= 2385:
            raise Cap('original', 'time guard')

    for lane in ('A', 'B'):
        records = []
        positive = None
        for f in row['lanes'][lane]:
            key = f['id']
            require(f['lane'] == lane, 'Frozen frame moved across lanes')
            if f['prior'] is not None:
                require(isinstance(f['prior'], dict) and isinstance(f['prior'].get('status'), str),
                        'Unbound historical classification')
                records.append({'id': key, 'status': 'CARRIED', 'prior': f['prior']})
                continue
            if positive is not None or original_stop is not None:
                reason = 'FIRST_POSITIVE' if positive is not None else original_stop
                records.append({'id': key, 'status': 'UNVISITED', 'reason': reason})
                continue

            frame = Meter.start(frame_limits)
            frame_cpu, frame_wall = time.process_time(), time.monotonic()

            def tick(ops, states=0):
                original_guard()
                if time.process_time()-frame_cpu >= 119 or time.monotonic()-frame_wall >= 237:
                    raise Cap('frame', 'time guard')
                delta = {'primitives': ops+10, 'states': states}
                frame.check('frame', delta)
                total.check('original', delta)
                frame.charge(delta)
                total.charge(delta)

            try:
                original_guard()
                total.check('original', {'frames': 1})
                total.charge({'frames': 1})
            except Cap as exc:
                original_stop = str(exc)
                records.append({'id': key, 'status': 'UNVISITED', 'reason': original_stop})
                continue
            try:
                witness, reason = allocate(original, f, tick)
                status = 'EXHAUSTED' if witness is None else 'POSITIVE'
                if witness is not None:
                    positive = key
            except Cap as exc:
                witness, reason, status = None, str(exc), 'INCOMPLETE'
                if exc.scope == 'original':
                    original_stop = reason
            elapsed = time.process_time()-frame_cpu, time.monotonic()-frame_wall
            require(elapsed[0] <= 120 and elapsed[1] <= 240, 'Frame native time ceiling exceeded')
            receipt = {'id': key, 'status': status, 'reason': reason, 'spent': frame.spent,
                       'cpu_seconds': elapsed[0], 'wall_seconds': elapsed[1]}
            if witness is not None:
                receipt['witness'] = witness
            require(len(json_bytes(receipt)) <= 2*MIB, 'Frame evidence ceiling exceeded')
            records.append(receipt)
        if positive is not None:
            disposition = 'POSITIVE'
        elif any(r['status'] in ('INCOMPLETE', 'UNVISITED') for r in records):
            disposition = 'INCOMPLETE'
        elif any(r['status'] == 'EXHAUSTED' for r in records):
            disposition = 'EXHAUSTED_CHANGED_SCOPE'
        else:
            disposition = 'NO_ENTERED_CHANGED_PREDICATE'
        rows[lane] = {'status': disposition, 'first_positive': positive, 'frames': records}
    return {'key': row['key'], 'original_digest': row['original_digest'], 'lanes': rows,
            'spent': total.spent, 'administrative_debit': administrative,
            'worker_cpu_seconds': time.process_time()-cpu_start,
            'worker_wall_seconds': time.monotonic()-wall_start, 'original_stop': original_stop}


def main():
    require(sys.flags.isolated and sys.flags.no_site, 'D436 uses the contained native bootstrap')
    path, expected = sys.argv[1:]
    ingress = strict_json(Path('INPUT.json').read_bytes())
    require(set(ingress) == {'attempt_identity', 'role', 'allocation'}, 'Malformed native ingress')
    path = Path(path)
    require(path.stat().st_size <= 64*MIB, 'Original frozen-input reservation exceeded')
    raw = path.read_bytes()
    require(sha(raw) == expected, 'Changed frozen original-row bytes')
    row = strict_json(raw)
    require(row.get('key') == ingress['role'], 'Frozen original-row identity mismatches native role')
    result = run_row(row, ingress['allocation'], Path('pause'))
    data = json_bytes(result | {'frozen_row_sha256': expected})
    require(0 < len(data) <= 32*MIB, 'Original evidence exceeds finalization reservation')
    with Path('RESULT.json').open('xb') as stream:
        stream.write(data)
    status = 'INCOMPLETE' if any(lane['status'] == 'INCOMPLETE'
                                 for lane in result['lanes'].values()) else 'SEALED'
    write_new(Path('FINAL.json'), {'attempt_identity': ingress['attempt_identity'], 'role': ingress['role'],
                                  'charges': result['spent'], 'files': {'RESULT.json': file_identity(Path('RESULT.json'))},
                                  'status': status})


if __name__ == '__main__':
    main()
