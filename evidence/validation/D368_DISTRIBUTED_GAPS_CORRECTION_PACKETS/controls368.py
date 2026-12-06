"""Fixed qualification fixtures only. No registered discovery frame is evaluated here."""
from itertools import combinations
from pathlib import Path
import signal
from zipfile import ZipFile

from support366 import LimitReached
from lcl.model import build_graph
from lcl.verify import verify_certificate, verify_graph
from entry368 import interval_choice, nearest_interval, scalar_dp, entry, degree_extrema, ranked, parity_near
from packets368 import correction, fixed_packet


def path(order):
    names = list(map(str, range(order)))
    return {"vertices": names, "edges": [list(e) for e in zip(names, names[1:])]}


def run(native, make_meter, save, checked_zero, retained, assert_no_release, support_root):
    checks = {}
    start = native.sample()
    assert start["memory_limit"] == 1 << 30 and start["active_process_limit"] == 1
    checks["native_contained"] = True

    # Reservoir: label interval, exact extrema, internal residue hole, outside radius.
    possible = {sum(x)-sum((4,5)) for x in combinations(range(4,9),2)}
    assert possible == set(range(7))
    for shift in possible:
        chosen = interval_choice(4, 5, 2, shift)
        assert len(set(chosen)) == 2 and set(chosen) <= set(range(4,9))
        assert sum(chosen)-9 == shift
    # Nearest *absolute* deficit may be returned with a deterministic signed representative.
    assert nearest_interval(0, -6, 6) == 0
    assert nearest_interval(0, -5, 7) == -1
    assert nearest_interval(0, 2, 14) == 2
    checks["reservoir"] = "width, witness, radius and residue"

    events = []
    meter = make_meter(native)
    for target, want in ((5, True), (4, False)):
        before = len(events)
        result = scalar_dp((0,2,4), ("a","b"), (2,1), {"a": 1, "b": 3},
                           target, meter, events.append, "fixture-"+str(target))
        terminal = [x for x in events[before:] if x["event"] == "dp_layer"][-1]
        cap, bits = terminal["states"][0]
        assert list(cap) == [2,1]
        expected = {sum(abs(x-3) if x==high else abs(x-1) for x in (0,2,4)) for high in (0,2,4)}
        actual = {j for j in range(25) if int(bits,16) & (1 << j)}
        assert expected == actual == {3,5,7} and ((target in actual) == want) and ((result[1] is not None) == want)
        checks["dp_"+str(target)] = {"attainable": sorted(actual), "target_attained": want,
                                    "result": result}

    m = retained["cases"]["M4"]
    names = sorted(m["graph"]["vertices"])
    rows = m["retained"]["C-B"]["rows"]
    try:
        next(x["labels"] for x in rows if x["id"] == 0)
    except TypeError:
        checks["indexed_rows_reproduction"] = "mapping keys are not rows"
    else:
        raise AssertionError("preserved indexed-row failure no longer reproduces")
    assert all(rows[str(i)]["id"] == i for i in (0,9))
    base, end = (rows[str(i)]["labels"] for i in (0,9))
    m4_move = ((names.index("b:0:3"), names.index("l:1:0:0")),
               (names.index("b:2:3"), names.index("l:3:0:0")))
    m4 = fixed_packet(m["graph"], tuple(base), m4_move, meter)
    assert m4["class"] == "A" and m4["parent_P"] == 40 and m4["P"] == 8
    assert m4["delta_s"] == 0 and list(m4["labels"]) == end
    checks["D367_M4"] = {"before": 40, "after": 8, "paired_equal_named_endpoint": True}

    o = {"vertices": list(map(str,range(10))),
         "edges": [[str(u),str(v)] for u,v in
                   ((0,9),(9,1),(0,2),(0,6),(1,5),(1,3),(0,4),(9,7),(0,8))]}
    identity = tuple(range(10))
    first, second = (2,5),(3,6)
    p = fixed_packet(o, identity, (first,second), meter)
    assert p["parent_P"] == 4 and p["P"] == 2 and p["class"] == "A" and p["delta_s"] == 0
    assert all(fixed_packet(o,identity,(e,),meter)["P"] == 5 for e in (first,second))
    checks["D367_overlap"] = {"individual": [5,5], "joint": 2}
    p = fixed_packet(path(4),(0,1,2,3),((0,2),(1,3)),meter)
    assert p["delta_s"] == 2 and p["predicted_delta_s"] == 4
    assert p["predicted_delta_lambda"] != p["delta_lambda"]
    checks["coupled_edges"] = {"actual": 2, "additive": 4}

    fixture = build_graph([[0],[],[0]])
    found = entry(fixture,meter,events.append)
    assert all(v is None or sorted(v) == list(range(5)) for v in found.values())
    q = path(5)
    result = correction(q,[("fixture",(0,3,1,4,2))],meter,events.append,
                        lambda labels: checked_zero(q, verify_graph(q)["graph_digest"], labels, meter))
    assert result
    try:
        correction(path(4),[("wrong",(0,1,2,3))],meter,events.append,lambda _:None)
    except (AssertionError, ValueError, RuntimeError):
        checks["wrong_total_denied"] = True
    else:
        raise AssertionError("wrong-total root was accepted")

    p4 = path(4)
    digest = verify_graph(p4)["graph_digest"]
    certificate = {"0":0,"1":3,"2":1,"3":2}
    assert checked_zero(p4,digest,tuple(certificate.values()),meter)["valid"]
    corrupt = {"vertices": p4["vertices"], "edges": [["0","1"],["0","2"],["0","3"]]}
    assert not verify_certificate(corrupt, certificate, digest)["valid"]
    assert not verify_certificate(p4,dict.fromkeys(certificate,0),digest)["valid"]
    checks["unchanged_checker"] = "valid, wrong original and repeated labels"
    checks["missing_release_denied"] = assert_no_release()

    edges = (("a","b"),("b","c"),("c","d"))
    names = ("a","b","c","d")
    neighbors = {u: {v if a==u else a for a,v in edges if u in (a,v)} for u in names}
    older = {}
    archived = Path(__file__).resolve().parent/"prior"/"entry368.degree-order-pre-review.py"
    exec(compile(archived.read_bytes(), str(archived), "exec"), older)
    def total(owners):
        labels = ranked(owners)
        return sum(abs(labels[u]-labels[v]) for u,v in edges)
    failed = older["degree_extrema"](names, neighbors)
    assert (total(failed[0]),total(failed[1])) == (7,5)
    lo, hi, banks, degree = degree_extrema(names, neighbors)
    assert (total(lo),total(hi)) == (5,7)
    near = parity_near(lo,hi,banks,degree,edges,meter)
    assert sum(abs(near[u]-near[v]) for u,v in edges)==6
    checks["degree_order_regression"] = {"preserved_failed": [7,5], "corrected": [5,7], "near": 6}
    limited = make_meter(native, {"moves": 1})
    limited.charge("moves")
    try:
        limited.charge("moves")
    except LimitReached:
        assert limited.used["moves"] == 1
        checks["cap"] = 1
    else:
        raise AssertionError("candidate cap failed")
    trace_events = []
    terminal_events = []
    packet_meter = make_meter(native, {"moves": 2, "expansions": 1, "edges": 256})
    try:
        correction(q,[("stopped-fixture",(0,3,1,4,2))],packet_meter,trace_events.append,
                   lambda labels: checked_zero(q, verify_graph(q)["graph_digest"], labels, packet_meter),
                   emit_terminal=terminal_events.append)
    except LimitReached:
        assert packet_meter.used["moves"] == 2
        assert len(terminal_events) == 1 and terminal_events[0]["first"] == 0
        assert terminal_events[0]["event"] == "correction_move_block" and terminal_events[0]["count"] == 2
        checks["capped_corrector_prefix"] = 2
    else:
        raise AssertionError("corrector did not preserve a capped prefix")
    raw = support_root/"fixture-interrupted.jsonl"
    try:
        with raw.open("xb") as stream:
            stream.write(b'{"status":"PARTIAL"}\n')
            stream.flush()
            signal.raise_signal(signal.SIGINT)
    except KeyboardInterrupt:
        save(support_root/"fixture-seal.json",{"status":"INCOMPLETE"})
    else:
        raise AssertionError("interrupt did not stop fixed fixture")
    try:
        raw.open("xb").close()
    except FileExistsError:
        checks["exclusive_receipt"] = True
    else:
        raise AssertionError("existing raw evidence was not preserved")
    with ZipFile(support_root/"FIXTURE.zip","x") as archive:
        archive.write(raw, raw.name)
        archive.write(support_root/"fixture-seal.json","fixture-seal.json")
    with ZipFile(support_root/"FIXTURE.zip") as archive:
        assert archive.testzip() is None and archive.read(raw.name) == raw.read_bytes()
    checks["interruption_and_archive"] = "native signal, partial/incomplete, exclusive bytes, CRC/readback"
    save(support_root/"FIXED_TRACE.json",events)
    return checks
