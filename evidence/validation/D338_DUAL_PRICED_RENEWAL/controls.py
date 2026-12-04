"""Fixed synthetic qualification groups without accessing target labels."""
from itertools import permutations
from pathlib import Path
import time

from priced import FIXTURE, Limit, Meter, candidates, discrepancy, named, oracle, priced, promotion, run, witness
from fiber import completion, make_case, require, save, seed_projection, setup, signal, verifier, verify_witness


def case_from_graph(name, vertices, edges):
    check = verifier()
    names = {v: "r:" + v for v in vertices}
    g = {"vertices": vertices, "edges": edges}
    r = {"vertices": list(reversed(list(names.values()))),
         "edges": [[names[y], names[x]] for x,y in reversed(edges)]}
    return make_case({"id": name, "original": g, "reverse": r, "reversal": names,
                      "digest": check.verify_graph(g)["graph_digest"],
                      "reverse_digest": check.verify_graph(r)["graph_digest"]}, check)


def path(name, order):
    names = tuple("abcdefgh"[:order])
    return case_from_graph(name, list(names), list(zip(names, names[1:])))


def expect_failure(action, expected):
    try:
        action()
    except (ValueError, FileExistsError) as error:
        require(expected in str(error), f"WRONG_REJECTION {error}")
    else:
        raise ValueError("ADVERSE_ACCEPTED " + expected)


def compare_literal(case, h, meter):
    m, free, ws = setup(case, h)
    g = case["original"]["original"]
    leaf_names = tuple(v for bank in case["leaves"] for v in bank)
    host_of = {v:i for i, bank in enumerate(case["leaves"]) for v in bank}
    seen = set()
    for values in permutations(free):
        f = dict(zip(case["core"], h, strict=True)) | dict(zip(leaf_names, values, strict=True))
        sorted_edges = sorted(abs(f[x] - f[y]) for x, y in g["edges"])
        owners = tuple(host_of[v] for v in sorted(leaf_names, key=f.__getitem__))
        cuts = tuple(sum(w <= k for w in sorted_edges) - k for k in range(1, m+1))
        phi = sum(abs(w-j) for j,w in enumerate(sorted_edges, 1))
        seen.add((phi, owners, cuts))
    actual = oracle(case, h, meter)
    low = min(seen)
    require((actual["phi"], actual["owners"], actual["D"]) == low, "LITERAL_ORACLE_MISMATCH")
    result = []
    for p in ((1,)*m, (-1,)*m, (0,)*m, tuple(1 if k%2 else -1 for k in range(m))):
        observed = priced(case, h, free, ws, p, meter)
        expected = min((sum(x*y for x,y in zip(p,d,strict=True)), o) for _,o,d in seen)
        require(observed == expected, "LITERAL_PRICE_OR_TIE_MISMATCH")
        result.append({"price":p, "cost":observed[0], "owners":observed[1]})
    return {"core":h, "minimum":actual, "allocations":len(seen), "prices":result}


def run_control(key, out):
    meter = Meter(FIXTURE, out, True)
    p4 = path(key, 4)
    if key == "oracles":
        p8 = path(key, 8)
        star = case_from_graph(key, list("abde"), [("a","b"),("a","d"),("a","e")])
        double = case_from_graph(key, list("abcdefg"),
                    [("a","b"),("a","c"),("a","d"),("b","e"),("b","f"),("b","g")])
        details = [compare_literal(p4,(0,3),meter), compare_literal(p8,(1,6,0,7,3,5),meter),
                   compare_literal(star,(0,),meter), compare_literal(double,(0,4),meter)]
        require([x["minimum"]["phi"] for x in details[:3]] == [1,2,0], "WRONG_EXACT_GAP")
        require(details[1]["prices"][2]["cost"]==0 and details[1]["minimum"]["phi"]%2==0,
                "WRONG_PARITY_RESISTANT_GAP")
        require(all(named(path(key, n), (), witness(path(key, n), (), ()))["phi"] == 0 for n in (1,2)),
                "DEGENERATE_ORIGINAL")
        for direction in (0,1):
            h = seed_projection(double, direction)
            base, raised, new = promotion(double, h)
            require(new["phi"] < base["phi"] and oracle(double, raised, meter)["phi"] == new["phi"],
                    "EXACT_PROMOTION_REGRESSION")
        h=(0,2)
        row = candidates(p4,h,(1,0,0),meter)
        require(row["lower"] == 0 and any(x["phi"] == 0 for x in row["candidates"]), "P4_ZERO_MISSING")
        details.append(row)
    elif key == "adverse":
        m, free, ws = setup(p4,(0,3))
        g = p4["original"]
        reject = [(lambda:priced(p4,(0,3),free,ws,(True,0,0),meter),"INVALID_SIGNED_PRICE"),
                  (lambda:priced(p4,(0,3),free,ws,(0,0),meter),"INVALID_SIGNED_PRICE"),
                  (lambda:priced(p4,(0,3),free,ws,(0,0,2),meter),"INVALID_SIGNED_PRICE"),
                  (lambda:priced(p4,(0,3),(0,1),ws,(0,0,0),meter),"WRONG_FIXED_FIBER"),
                  (lambda:completion(p4,(0,3),(0,0)),"INCORRECT_ACTUAL_QUOTA"),
                  (lambda:verify_witness(p4,(0,3),(0,1),(0,1,1,1)),"FALSE_FIBER_HISTOGRAM"),
                  (lambda:make_case(g|{"digest":"invalid"},verifier()),"WRONG_ORIGINAL_GRAPH"),
                  (lambda:make_case(g|{"reversal":dict.fromkeys(g["reversal"],"r:a")},verifier()),
                   "WRONG_ACTUAL_REVERSAL")]
        for action, diagnostic in reject:
            expect_failure(action, diagnostic)
        signal(out/"nonreplacement.json", {"state":"first"})
        expect_failure(lambda:signal(out/"nonreplacement.json", {"state":"second"}), "PREEXISTING_IPC_SIGNAL")
        require((out/"nonreplacement.json").read_bytes()==b'{"state":"first"}\n',"OVERWROTE_OUTPUT")
        details = [d for _,d in reject] + ["PREEXISTING_IPC_SIGNAL"]
    elif key in ("dp-cap", "oracle-cap", "interrupt", "wall"):
        h = (0,3)
        m, free, ws = setup(p4,h)
        if key in ("interrupt", "wall"):
            signal(out/"exercising.json", {"fixture": key, "operation": "price"})
            timeout = time.monotonic() + 8
            while not (out/"stop.request").exists():
                require(time.monotonic() < timeout, "MISSING_NATIVE_INTERRUPT")
                time.sleep(.01)
        name = {"dp-cap":"dp_states","oracle-cap":"oracle_nodes"}.get(key)
        if name:
            meter.limits = FIXTURE | {name:1}
        try:
            if key == "oracle-cap":
                oracle(p4,h,meter)
            else:
                priced(p4,h,free,ws,(0,)*m,meter)
        except Limit as error:
            expected = name or "interruption"
            require(error.args[0] == expected, "WRONG_BOUND_DISPOSITION")
            details = {"limit": error.args[0], "operation": error.args[1], "prefix": error.args[2]}
            require(not name or meter.count[name]==1,"BOUND_OVERRUN")
        else:
            raise ValueError("UNSTOPPED_QUALIFICATION")
    elif key == "memory":
        try:
            _ = bytearray(320 << 20)
        except MemoryError:
            details = {"320MiB_denied":True}
        else:
            raise ValueError("UNENFORCED_INDIVIDUAL_MEMORY")
    elif key == "production":
        five = case_from_graph(key, list("abcdefg"),
                               [("a","b"),("b","c"),("c","d"),("a","e"),("b","f"),("d","g")])
        core = seed_projection(five,0)
        seed = {"core":core,"psi":sum(q*a for q,a in zip(five["quota"],core,strict=True))}
        run(five,0,seed,out,meter,1)
        return
    else:
        raise ValueError("UNREGISTERED_CONTROL")
    save(out/"result.json", {"case":key,"direction":0,"status":"PASS","details":details,
                             "counts":meter.count,"trace_bytes":0})
