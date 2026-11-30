"""Freeze original graphs and exact component names before labels."""

from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

from research.d242_binary_interior_kernel.originals import identity, original


EVIDENCE = Path("evidence/validation/D263_BALANCED_PAIR")
ROSTER = EVIDENCE/"ORIGINALS_FINAL.json"
RIGHT_HOSTS = ("H2","L2","H3","L3","H4","L5","L6")
CAP_ORDER = ("L1","L2","L4","H1","H2","H3","H4")
CAP_VECTORS = {50:[1,3,5,5,5,1,5],63:[3,1,3,1,1,1,3],49:[1,5,5,5,5,1,5],
               66:[1,1,3,1,1,1,3],44:[3,5,5,3,5,1,5]}


def claim(available, side, quota):
    for j, (label, value) in enumerate(available):
        if label.split(":")[1] == str(side) and value == quota:
            return available.pop(j)[0]
    raise ValueError("unavailable physical name of the exact quota")


def fixture(key, left, right, p, t, demands, method, packet, cap_type, *, extra=0, left_pair=False):
    if extra:
        right = [*right, *([extra]*8)]
    profile = [[p], left, right, [t]]
    free = [(f"b:{s}:{j}", q) for s in (1,2) for j,q in enumerate(profile[s])]
    further = None
    if extra:
        further = {h:f"b:2:{j}" for j,h in enumerate(
            [f"{s}{k}" for k in range(1,5) for s in "LH"],len(right)-8)}
        free = free[:-8]
    core = {"L1":claim(free,1,demands["L1"]), "L4":"b:3:0"}
    for h in RIGHT_HOSTS:
        core[h] = claim(free,1 if left_pair and h in {"H2","L2"} else 2,demands[h])
    kind, low, high = packet
    ports = {f"{s}{k}":claim(free,2,values[k-1])
             for k in range(1,5) for s,values in (("L",low),("H",high))}
    cap = {"L3":"b:0:0"}
    if cap_type:
        floor = min(q for _,q in free)
        for h,v in zip(CAP_ORDER,CAP_VECTORS[cap_type],strict=True):
            s = 1 if h == "H3" else 2
            for pos, (name, q) in enumerate(free):
                if name.split(":")[1] == str(s) and min(q-floor+1,5) == v:
                    cap[h] = free.pop(pos)[0]
                    break
            else:
                raise ValueError("unavailable exact D244 type role")
    else:
        cap["H3"] = claim(free,1,1)
        for h in ("L1","H1","L2","H2","L4","H4"):
            cap[h] = claim(free,1 if len(left)==4 and h in ("L4","H4") else 2,1)
    if free:
        raise ValueError("unmatched cap names")
    return {"id":key,"profile":profile,"identities":[identity(original(a)) for a in (profile,profile[::-1])],
            "demands":demands,"method":method,"core":core,"packet":{"kind":kind,"low":low,"high":high,"ports":ports},
            "cap":{"type":cap_type,"ports":cap},"extra":extra,"extra_ports":further}


def balanced(q,t,v,x,y):
    return {"L1":q,"L4":t,"H2":3,"H3":3,"L2":x,"L6":x,"L3":y,"L5":y,"H4":v}


def shared(q,t):
    return dict.fromkeys(RIGHT_HOSTS,1) | {"L1":q,"L4":t}


def spread(low):
    return "spread", [low,low+2,low+2,low], [low,low+2,low+2,low]


def controls():
    base = [1]+[3]*5+[5]*5+[7]*5+[9]*5
    wide = ("wide",[3,5,7,5],[3,5,7,7])
    return [
        fixture("mixed-four-block",[13,1],base,3,5,balanced(13,5,9,5,7),"balance",wide,50),
        fixture("even-a-extra-P3",[19,1],base,5,3,balanced(19,3,9,7,5),"balance",wide,50,extra=3),
        fixture("unique-large-maximum",[15,1],base[:-1]+[15],7,3,balanced(15,3,15,5,7),"balance",wide,50),
        fixture("dense-11",[13,7],[1,3,5]+[7]*6+[9]*6+[11]*6,1,1,
                shared(13,1)|{"H2":11,"H3":5,"L2":9,"L6":9,"L3":3,"L5":7},"dense",spread(7),49),
        fixture("dense-13-H4-three",[13,9],[1,3,5]+[9]*6+[11]*6+[13]*6,3,5,
                shared(13,5)|{"H2":13,"H4":3,"L2":9,"L6":9,"L3":5,"L5":13},"dense",spread(11),66),
        fixture("binary-preference-common-seven",[13,3],[1]*7+[3]*7+[5]*7,5,3,
                shared(13,3),"common",spread(3),63),
        fixture("left-four-H2-27-full-support",[27,1,3,5],[3]*5+[5]*5+[7]*4+[13]*5,5,7,
                shared(5,7)|{"H2":27,"H3":3,"H4":13,"L2":3,"L3":3,"L5":3,"L6":5},"holes",spread(5),44,left_pair=True),
        fixture("left-four-unit-right",[27,1,1,1],[1]*19,3,9,shared(27,9),"common",("unit",[1]*4,[1]*4),0),
    ]


def main():
    cpu, wall = process_time(), perf_counter()
    roster = {"schema":"lcl.d263.fixed-originals.v1","profiles":controls()}
    data = (json.dumps(roster,separators=(",",":"),allow_nan=False)+"\n").encode()
    with ROSTER.open("xb") as out:
        out.write(data)
    print(json.dumps({"profiles":len(roster["profiles"]),"bytes":len(data),"sha256":sha256(data).hexdigest(),
                      "cpu_s":process_time()-cpu,"wall_s":perf_counter()-wall}))


if __name__ == "__main__":
    main()
