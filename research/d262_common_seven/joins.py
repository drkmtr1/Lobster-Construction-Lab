"""Exact fixed D230 packet and source-bound D244 cap lifts."""

from pathlib import Path

from research.d244_terminal_cap import audit as cap_audit
from research.d244_terminal_cap.model import destination
from research.d259_small_return import packets
from .construct import require


ARCHIVE = Path("evidence/runs/d244-terminal-cap-kernel-001")
PUMP = (("L2","LL",6,7),("L3","LL",5,5),("L4","LL",10,9),("L4","LL",7,6),
        ("L1","UU",1,3),("L1","UU",3,5),("L2","UU",5,6),("L3","UU",-1,-1),
        ("H2","LU",4,1),("H3","LU",0,4),("H4","LU",1,2),("H4","LU",3,0),
        ("H1","UL",6,0),("H1","UL",4,2),("H2","UL",2,3),("H3","UL",0,4))
NEUTRAL = (("L1",4,6),("L2",3,4),("L4",6,5),("H1",5,0),("H2",1,3),("H3",2,1),("H4",0,2))


def homogeneous(q, charge):
    require(type(q) is int and q >= 3 and q%2, "registered odd returning pump")
    rows, n = packets.raw_packet(3)
    for _ in range((q-3)//2):
        top = ("L3","UU",2*n-1,2*n-1)
        lower = ("L4","LL",2,1)
        require(top in rows and lower in rows, "exact Pq former anchors")
        shifted = [(h, tag, x+8, y+8) for h, tag, x, y in rows if (h, tag, x, y) not in (top, lower)]
        base = 2*n+8
        shifted.extend((h, tag, x+base*(tag[0]=="U"), y+base*(tag[1]=="U")) for h, tag, x, y in PUMP)
        n += 8
        rows = [*shifted, lower, ("L3","UU",2*n-1,2*n-1)]
        packets.checked_packet(rows, n, True, charge)
    require(n == 4*q and packets.checked_packet(rows, n, True, charge) ==
            {f"{s}{k}":q for s in "LH" for k in range(1,5)} | {"L7":1,"L8":1},
            "exact homogeneous final demands")
    return rows, n


def loop(rows, host, c, charge):
    n = (len(rows)-2)//2
    outputs = cap_audit.coordinates(n)[1]
    cap_audit.at_mark(rows, outputs, n, c, 3-int(host[1:]), charge)
    shifted = [(h, a, x+(x>=c), b, y+(x>=c)) for h, a, x, b, y in rows]
    shifted.extend((host, a, c, *destination(host, a, c)) for a in (0,1))
    return shifted


def cap76(binding, meter):
    require(binding["type"] == 76 and binding["side_mask"] == 4
            and binding["candidate"] == "candidate-0061.json", "frozen cap donor spec")
    candidate, _, _ = meter.read(ARCHIVE/binding["candidate"], binding["sha256"])
    type_doc, _, _ = meter.read(ARCHIVE/"type-076.json", binding["type_sha256"])
    require(type_doc["type"] == 76 and type_doc["side_mask"] == 4 and type_doc["candidate"] == binding["candidate"]
            and type_doc["marks"] == {"0": 6, "-1": 7}, "exact D244 type binding")
    expected = dict(zip(("L1","L2","L4","H1","H2","H3","H4"),candidate["vector"],strict=True)) | {"L3":1,"L7":1,"L8":1}
    rows = candidate["rows"]
    n, marks = cap_audit.verify(rows, expected, meter.charge)
    require(n == 12 and marks[0] == 6 and marks[-1] == 7, "recomputed archived marks")
    stages = {"donor": rows, "loops": [], "neutral": []}
    for host, c in (("H3",6),("H3",6),("L4",9),("L4",9),("H4",9),("H4",9)):
        rows = loop(rows, host, c, meter.charge)
        expected[host] += 2
        cap_audit.verify(rows, expected, meter.charge, need=False)
        stages["loops"].append({"host":host,"cut":c,"rows":rows})
    n = (len(rows)-2)//2
    raw = packets.reflected([(h,"LU"[a]+"LU"[b],x,y) for h,a,x,b,y in rows],n)
    for _ in range(2):
        base = 2*n+7
        raw = [(h, tag, x+7, y+7) for h, tag, x, y in raw]
        for h, x, y in NEUTRAL:
            for a in (0,1):
                b = a ^ h.startswith("H")
                raw.append((h,"LU"[a]+"LU"[b],x+a*base,y+b*base))
        n += 7
        packets.checked_packet(raw,n,False,meter.charge)
        stages["neutral"].append(raw.copy())
    require(packets.checked_packet(raw,n,False,meter.charge) ==
            {"L1":5,"L2":5,"L3":1,"L4":13,"H1":7,"H2":7,"H3":13,"H4":13,"L7":1,"L8":1},
            "exact literal T cap demands")
    return raw,n,stages
