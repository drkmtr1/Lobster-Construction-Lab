"""Fixed qualification controls only. Importing this module never runs a test."""
from copy import deepcopy
import signal
from pathlib import Path
import __main__ as w

import engine366 as e
from roster366 import d365_seed, degree_extrema, named_graph
from support366 import CAPS, Meter, RECORD
from lcl.model import build_graph
from lcl.verify import verify_certificate, verify_graph


def raw_tree(n, edges):
    return {"vertices": [str(x) for x in range(n)],
            "edges": [[str(x), str(y)] for x, y in edges]}


def literal(model, labels):
    weights = [abs(labels[u]-labels[v]) for u, v in model.edges]
    counts = [weights.count(j) for j in range(len(labels))]
    lam = [sum((k-j)*(counts[j]-1) for j in range(1, k))
           for k in range(len(labels))]
    return weights, counts, sum(weights), lam


def require_exact(model, state):
    weights, counts, S, lam = literal(model, state.labels)
    assert tuple(weights) == state.weights and tuple(counts) == state.counts
    assert S == state.S and tuple(lam) == state.lam
    assert sum(map(abs, lam)) == state.P and sum(abs(lam[k]) for k in model.cuts) == state.B
    assert sum(x == 0 for x in counts[1:]) == state.kappa


def run(native, folder):
    proof = []
    parent = folder
    # Named P4: same final balance, nonadditive lambda on coupled edges.
    p4 = raw_tree(4, [(0,1),(1,2),(2,3)])
    pmodel = w.model_for(p4, (2,))
    start = e.analyze(pmodel, (0,3,1,2))
    s1 = e.evaluate(pmodel, start, (0,0,2)).state
    s2 = e.evaluate(pmodel, start, (0,3,1)).state
    comp = e.evaluate(pmodel, start, (3,0,2,3,1))
    for state in (start, s1, s2, comp.state):
        require_exact(pmodel, state)
    assert [s1.S-start.S,s2.S-start.S,comp.state.S-start.S] == [1,-1,0]
    assert [s1.lam[2],s2.lam[2],comp.state.lam[2]] == [-1,0,0]
    assert len(comp.affected) == 3
    proof.append("adjacent rank pair correct on shared incidences, independent threshold ramp")
    # D365 fixed path obstruction and one wider repair. Not a roster member.
    p6 = raw_tree(6, [(4,0),(0,5),(5,1),(1,2),(2,3)])
    model = w.model_for(p6, (2,3))
    identity = tuple(range(6))
    bad = e.analyze(model, identity)
    assert (bad.S, bad.P, bad.B, bad.kappa)==(15,2,2,2)
    solution = e.evaluate(model, bad, (0,3,4)).state
    require_exact(model, solution)
    assert solution.S==15 and solution.P==0
    check = verify_graph(p6)
    assert check["valid"]
    assert verify_certificate(p6, dict(zip(model.names,solution.labels)), check["graph_digest"])["valid"]
    assert not verify_certificate(p6, dict(zip(model.names,bad.labels)), check["graph_digest"])["valid"]
    proof.append("D365 balanced path and wider repair, unchanged checker positive/adverse")
    # Distinct fixed matched profile, only one analytical seed verified.
    graph = named_graph([[1,1]+[0]*4,[2]+[0]*3])
    z, cuts, _ = d365_seed("fixture_pair", graph)
    pm = w.model_for(graph, cuts)
    balanced = e.analyze(pm, w.allocation(pm,z))
    require_exact(pm, balanced)
    assert balanced.S == pm.target and balanced.B == 4
    proof.append("D365 independent balanced pair and fixed-cut charge")
    # Degree parity on a fixed subdivided claw, without a bracket traversal.
    claw = raw_tree(7, [(0,1),(0,2),(0,3),(1,4),(2,5),(3,6)])
    cmodel = w.model_for(claw)
    lo, hi, _, g = degree_extrema(cmodel)
    assert g == 2 and cmodel.target == 21
    assert [literal(cmodel, x)[2] for x in (lo,hi)] == [18,24]
    damaged = deepcopy(claw)
    damaged["edges"][0] = ["0","0"]
    assert not verify_graph(damaged)["valid"]
    proof.append("fixed separated claw parity and original corruption rejection")
    # Small non-roster entry through the same service that exposes an exact bracket seed.
    p5 = raw_tree(5, [(0,1),(1,2),(2,3),(3,4)])
    p5model = w.model_for(p5)
    m = Meter(native, w.ROOT)
    bridge_hit = w.run_lane(m, folder, "ENTRY", lambda sink: w.pick_entry(p5model,p5,m,sink))
    d = bridge_hit["result"]
    assert d["status"]=="ENTRY_HIT" and d["via"]=="bracket" and d["ordinal"]==1
    assert e.analyze(p5model,d["labels"]).S == p5model.target == 10
    assert bridge_hit["candidate_records"]==0
    proof.append("bracket exact hit yields original seed with charged observations")
    # Two candidates give a root and one raw row, then prospective cap prevents the next.
    rename = (0,2,3,1,4,5)
    cap_graph = raw_tree(6, [(rename[int(u)],rename[int(v)]) for u,v in p6["edges"]])
    cap_model = w.model_for(cap_graph)
    cap_labels = tuple(rename.index(j) for j in range(6))
    # First literal swap now exchanges old vertices 0 and 3, with resultant S=10.
    assert e.evaluate(cap_model,e.analyze(cap_model,cap_labels),(0,0,1)).state.S == 10
    caps = deepcopy(CAPS)
    caps["arm"]["candidates"] = 2
    m = Meter(native, w.ROOT, caps)
    prefix = w.run_lane(m, folder, "C", lambda sink: e.run_arm(cap_model,(cap_labels,),"C",m,sink))
    assert prefix["result"]["status"]=="INCOMPLETE" and prefix["candidate_records"]==1
    assert (folder/"C.bin").stat().st_size == RECORD.size and prefix["counts"]["candidates"]==2
    proof.append("prospective candidate cap seals a counted raw prefix")
    # Real Python SIGINT in a held lane, after an exclusive evidence write.
    m = Meter(native, w.ROOT)
    def interrupt(sink):
        sink.event({"event": "fixed interruption control"})
        signal.raise_signal(signal.SIGINT)
    stopped = w.run_lane(m, folder, "C-B", interrupt)
    assert stopped["result"]["reason"]=="KeyboardInterrupt"
    assert (folder/"C-B.jsonl").is_file() and (folder/"C-B.bin").exists()
    proof.append("SIGINT seals incomplete receipt and preserves both output streams")
    # Wrong total goes through actual repair-arm gate on fixed P4.
    m = Meter(native, w.ROOT)
    denied = w.run_lane(m, folder, "L", lambda sink: e.run_arm(pmodel,(s1.labels,),"L",m,sink))
    assert denied["invalid"] and denied["candidate_records"]==0
    proof.append("wrong-total repair denied before any move")
    assert parent == Path(folder)
    return {"passed": proof, "metered_bracket": bridge_hit,
            "metered_candidate_cap": prefix, "metered_SIGINT": stopped,
            "metered_wrong_total": denied}
