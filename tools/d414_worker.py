"""Contained D414 worker. Each tape row seals one exact distinct physical frame."""
import hashlib
from itertools import islice, permutations, product
from pathlib import Path
import struct
import sys
import time

if __name__ == "__main__" and sys.stdin.buffer.readline() != b"contained\n":
    raise RuntimeError("Both native Job assignments required")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d403_signed import graph_id, require, wire
from d409_aux import Limit
from d409_worker import Meter, verified
from d414_blocks import Frame, build, canonical, vectors
from d414_freeze import FIXTURE, LIMITS, PURPOSE, frame_cost, vector_cost
from lcl.verify import verify_certificate

TAPE = struct.Struct("<IBBBB")
STRONG, FULL, EXTRA, CORRELATED = 1, 2, 4, 8


def indexed_frames(row, job):
    if job["lane"] == "A":
        f = row["frames"][job["index"]]
        yield 0, tuple(f["order"]), tuple(f["sides"])
        return
    m = len(row["quota"])
    require(job["lane"] == "B" and 0 <= job["index"] < 4 and m <= 7, "Wrong release shard")
    seen = {(tuple(f["order"]), tuple(f["sides"])) for f in row["frames"]}
    stride = 2**(m-1)
    for j, order in enumerate(islice(permutations(range(m)), job["index"], None, 4)):
        leader = order[0]
        g = row["model"]["groups"][leader]
        bit = int(g["host"] > g["mate"])
        a = (j*4 + job["index"])*stride
        for i, bits in enumerate(product((0,1), repeat=m-1)):
            sides = bits[:leader] + (bit,) + bits[leader:]
            if (order,sides) not in seen:
                yield a+i, order, sides


def exact_palette(layout, weights):
    bits = 0
    for value in weights:
        k = layout.index.get(value)
        if k is None or bits & (1 << k):
            return False
        bits |= 1 << k
    return True


def examine(frame, quotas, active, zero, meter):
    m = len(quotas)
    k = m-1
    cost = vector_cost(m)

    def compare(layout, x):
        meter.charge(vectors=1, differences=k, transitions=cost)
        return layout.payments(x)

    meter.charge(differences=k)
    base = frame.compile(zero)
    old = compare(base, zero)
    strong = exact_palette(base, old)
    pi = tuple(base.index[w] for w in old) if strong else None
    unit_mask, units = 0, []
    if strong:
        for a, u in enumerate(active):
            quota = zero[:u] + (1,) + zero[u+1:]
            meter.charge(differences=k)
            one = frame.compile(quota)
            expected = tuple(one.separators[t-1] for t in pi)
            for trial in (zero, quota):
                if compare(one, trial) == expected and not unit_mask & (1 << a):
                    unit_mask |= 1 << a
                    units.append((u,trial[u]))
    meter.charge(differences=k)
    layout = frame.compile(quotas)
    expected = tuple(layout.separators[t-1] for t in pi) if strong else None
    natural, released, x_natural, x_other, x_any = 0, 0, None, None, None
    first_pay = None
    for x in vectors(quotas):
        paid = compare(layout, x)
        if first_pay is None:
            first_pay = paid
        if paid == expected:
            natural += 1
            if x_natural is None:
                x_natural = x, paid
            released += 1
            if x_any is None:
                x_any = x, paid
        elif exact_palette(layout, paid):
            released += 1
            if x_other is None:
                x_other = x, paid
            if x_any is None:
                x_any = x, paid
    full = strong and unit_mask == (1 << len(active))-1
    flags = (STRONG if strong else 0) | (FULL if full else 0)
    flags |= EXTRA if strong and x_other is not None else 0
    flags |= CORRELATED if strong and natural and not full else 0
    require(not full or natural, "Homogeneous unit supply contradicted actual quotas")
    return dict(flags=flags, natural=natural, released=released, support=unit_mask,
                units=units, old=old, first_pay=first_pay, separators=layout.separators,
                natural_rep=x_natural, other_rep=x_other, any_rep=x_any)


def certificate(frame, row, representative, result, ordinal, meter):
    original, quotas = row["original"], row["quota"]
    n = len(original["vertices"])
    meter.charge(checks=1, differences=3*(n-1), transitions=48*n+96)
    x, payments = representative
    labels = frame.labels(quotas, x)
    weights = [abs(labels[u]-labels[v]) for u,v in frame.model["original"]["edges"]]
    check = verify_certificate(original, labels, row["original_id"])
    require(check["valid"] and len(weights) == n-1 and set(weights) == set(range(1,n)),
            "Actual named certificate failed")
    return dict(ordinal=ordinal, order=frame.order, sides=frame.sides, x=x, labels=labels,
                all_weights=weights, old=result["old"], weights=payments,
                separators=result["separators"], natural=result["natural"],
                released=result["released"], support=result["support"], units=result["units"])


def execute(row, job, out, identity, fixture):
    require(out.is_dir(), "Supervisor did not reserve exclusive output")
    limits = LIMITS if fixture!="science" else {k:min(LIMITS[k],v) for k,v in job["bounds"].items()}
    meter=Meter(out,limits | ({"vectors":0} if fixture=="cap" else {}))
    model = build(row["original"],row["matching"])
    require(graph_id(row["original"]) == row["original_id"] and wire(model) == wire(row["model"]),
            "Stale original, matching, group or incidence identity")
    require(row["quota"] == [len(g["leaves"]) for g in model["groups"]]
            and all(type(q) is int for q in row["quota"])
            and sum(row["quota"]) <= 5 and len(row["original"]["vertices"]) <= 40,
            "Altered actual quota or original order")
    m = len(row["quota"])
    active = tuple(i for i,r in enumerate(row["quota"]) if r)
    zero = (0,)*m
    witness, adverse = {}, {}
    completed, last, pending = 0, None, None
    start = hashlib.sha256()
    reason = None
    with (out/"FRAMES.bin").open("xb") as tape:
        try:
            meter.charge(transitions=10_000)
            if fixture in ("read-guard","force","memory"):
                if fixture=="read-guard":
                    (out/"guard_ready").write_bytes(b"disposable\n")
                if fixture=="force":
                    (out/"force_ready").touch(exist_ok=False)
                elif fixture=="memory":
                    try:
                        bytearray(1100*2**20)
                    except MemoryError:
                        (out/"memory_denied").touch(exist_ok=False)
                    else:
                        raise RuntimeError("Individual hard commitment unexpectedly allowed fixture")
                if fixture!="memory":
                    while True:
                        time.sleep(.02)
                        meter.guard()
            for ordinal, order, sides in indexed_frames(row,job):
                meter.charge(frames=1, transitions=frame_cost(m))
                pending = ordinal
                frame = Frame(model,order,sides)
                require(canonical(model,order,sides)==sides, "Noncanonical physical orientation")
                result = examine(frame,row["quota"],active,zero,meter)
                flags,natural,released,support = (result[k] for k in ("flags","natural","released","support"))
                if job["lane"]=="A":
                    require(flags & STRONG, "Lost frozen strong ancestry")
                cases = {}
                if natural:
                    cases["natural"] = result["natural_rep"]
                if flags & EXTRA:
                    cases["nonnatural"] = result["other_rep"]
                    if not natural:
                        cases["released-only"] = result["other_rep"]
                if released and not flags & STRONG:
                    cases["defective"] = result["any_rep"]
                if flags & FULL:
                    cases["full-support"] = result["natural_rep"]
                if flags & CORRELATED:
                    cases["correlated"] = result["natural_rep"]
                for key, representative in cases.items():
                    if key not in witness:
                        witness[key] = certificate(frame,row,representative,result,ordinal,meter)
                if not released:
                    kind = "strong-zero" if flags & STRONG else "defective-zero"
                    if kind not in adverse:
                        adverse[kind] = dict(ordinal=ordinal,order=order,sides=sides,
                            old=result["old"],payments_x0=result["first_pay"],
                            separators=result["separators"],support=support)
                record = TAPE.pack(ordinal,flags,natural,released,support)
                tape.write(record)
                start.update(record)
                completed += 1
                last, pending = ordinal, None
            require(completed == job["count"], "Registered frame coverage differs")
        except Limit as stop:
            reason = str(stop)
    require((out/"FRAMES.bin").stat().st_size==completed*TAPE.size, "Torn frame tape")
    receipt = dict(freeze=identity,key=job["key"],role=row["role"],lane=job["lane"],
                   registered=job["count"],raw=job["raw"],completed=completed,last=last,pending=pending,
                   status="COMPLETE" if reason is None else "INCOMPLETE",reason=reason,
                   counters=dict(meter.total),elapsed=meter.elapsed(),tape=start.hexdigest(),
                   witness=witness,adverse=adverse,active=active)
    with (out/"RECEIPT.json").open("xb") as handle:
        handle.write(wire(receipt))


if __name__ == "__main__":
    raw, identity, output, index, fixture = sys.argv[1:]
    f, out = Path(raw), Path(output)
    require(f.is_absolute() and out.is_absolute() and out==Path.cwd(), "Absolute immutable paths required")
    freeze = verified(f,identity)
    require(freeze["purpose"] == (PURPOSE if fixture=="science" else FIXTURE), "Fixture and science differ")
    job=freeze["jobs"][int(index)]
    execute(freeze["rows"][job["role"]],job,out,identity,fixture)
