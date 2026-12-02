"""One isolated fixed-input reproducer for the observed qualification callback error."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time

E = Path(__file__).resolve().parents[1]
ROOT = E.parents[2]
sys.path.insert(0, str(ROOT))

from research.d254_archived_donor.crosswalk import Meter
from research.d303_core_spectrum_exchange.model import Core
from research.d305_consistent_band_supply.affine import allocate, difference


def main():
    cpu, wall = process_time(), perf_counter()
    meter = Meter(dict(events=50_000, input_mib=4, output_mib=1, cpu_seconds=30,
                       wall_seconds=60, named_evaluations=0))
    spec, _, _ = meter.read(E / "qualification-001" / "ORIGINALS.json")
    [fixture] = [row for row in spec if row["key"] == "F96"]
    core = Core(fixture, meter.charge)
    h = ((0, 0), (2, 0), (0, 5), (2, -2))
    weights = tuple(difference(h[u], h[v], 48) for u, v in core.edges)
    try:
        allocate(core, h, weights, 0, 5, meter.charge)
    except TypeError as exc:
        expected = "Meter.charge() takes from 1 to 2 positional arguments but 3 were given"
        if str(exc) != expected:
            raise
        fields = dict(fixture="F96", defect="tagged fixed callback passed to amount-only meter",
                      diagnostic=str(exc), mode="isolated fixed reproducer", fixed_evaluations=1,
                      source=sha256((ROOT / "research/d305_consistent_band_supply/affine.py").read_bytes()).hexdigest(),
                      cpu_seconds=process_time() - cpu, wall_seconds=perf_counter() - wall)
        meter.write(E / "repair-01" / "REPRODUCED.json", meter.measurements() | fields)
        print(expected)
    else:
        raise ValueError("original fixed error did not reproduce")


if __name__ == "__main__":
    main()
