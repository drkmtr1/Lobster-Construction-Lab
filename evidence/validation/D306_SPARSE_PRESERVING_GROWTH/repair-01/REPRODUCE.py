"""Reproduce the fixed-audit mismatch on sealed bytes, without running the allocator."""
from hashlib import sha256
from pathlib import Path
import json

here = Path(__file__).resolve().parent
evidence = here.parent
raw = (evidence / "qualification-001/fixed-001/RESULT.json").read_bytes()
assert sha256(raw).hexdigest() == "0f088e1b51230d8b2046ed771e93592390b37e446be272d624ff8a309953c0ae"
rec = json.loads(raw)["supplied"]["F112"]
original_w = {a["leaf"] for a in rec["base"]["allocation"] if a["host"] == "w"}
actual = {a["label"] for a in rec["grown"]["allocation"] if a["host"] == "w" and a["leaf"] not in original_w}
old = {38, 140}
plus = set(range(43, 53)) - {47, 48, 49}
minus = {182 - r for r in set(range(47, 57)) - {49, 50, 51}}
expected = old | plus | minus
assert actual != old and len(actual - old) == 14
assert actual == expected
with (here / "REPRODUCED.json").open("x", encoding="utf-8", newline="\n") as output:
    json.dump(dict(status="REPRODUCED", old=sorted(old), actual=sorted(actual),
                   corrected=sorted(expected), fresh_science_starts=0), output, indent=2)
    output.write("\n")
