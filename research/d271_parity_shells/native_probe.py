"""Current-runtime inert launch/drain checks using the accepted D270 probe."""

import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))

from research.d270_reflected_allocation.native_controls import observe


if __name__=="__main__":
    assert sys.argv[1:]==["fixtures"] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    destination=ROOT/"evidence/validation/D271_PARITY_SHELLS/NATIVE-001.json"
    with destination.open("x",encoding="utf-8",newline="\n") as out:
        json.dump([observe(False),observe(True)],out,separators=(",",":"))
        out.write("\n")
