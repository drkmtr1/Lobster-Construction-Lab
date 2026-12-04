"""One dispatch for fixed qualification and the exact frozen research lanes."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import HERE, CHECKER_SHA, Moves, checker, digest, discrepancy, energy, indexed, load, require, save, seed, validated_labels, weights, witnesses
from search import classify, run

OUT_DIR = "d336-20261204T052431Z"
P4_GRAPH = {"vertices":["A","B","C","D"],"edges":[["A","B"],["B","C"],["C","D"]]}
DOUBLE = {"vertices":["u","v","a","b","c","d","e"],
          "edges":[["u","v"],["u","a"],["u","b"],["v","c"],["v","d"],["v","e"]]}
STAR = {"vertices":["hub","a","b","c"], "edges":[["hub","a"],["hub","b"],["hub","c"]]}
CONTROLS = {"p4", "algebra", "star", "double", "transition", "generated", "retained", "expansion",
            "interrupt", "wall", "memory", "signed-b", "reverse"}


def frozen():
    manifest = load(HERE/"SOURCE_FREEZE.json")
    require(set(manifest) == {"files","python_exe","python_version","python_runtime",
                              "acceptance","checker_sha256","originals_sha256","seed_sha256"}, "BAD_SOURCE_FREEZE")
    require(manifest["acceptance"] == "f9d833a7a13d4f23a0bb8828758bfedac7700424", "BAD_ACCEPTANCE")
    require(manifest["checker_sha256"] == CHECKER_SHA, "BAD_CHECKER_BINDING")
    require(Path(manifest["python_exe"]) == Path(sys.executable) and manifest["python_version"] == sys.version,
            "WRONG_PYTHON")
    require(len(manifest["python_runtime"]) >= 5 and str(Path(sys.executable)) in manifest["python_runtime"],
            "INCOMPLETE_PYTHON_BINDING")
    require(set(manifest["files"]) == {"core.py","freeze.py","search.py","worker.py","driver.py"},
            "INCOMPLETE_SOURCE_SET")
    for name, expected in manifest["python_runtime"].items():
        require(digest(Path(name)) == expected, f"STALE_RUNTIME {name}")
    for name, sha in manifest["files"].items():
        require(Path(name).name == name and digest(HERE/name) == sha, f"STALE_SOURCE {name}")
    require(digest(HERE/"ORIGINALS.json") == manifest["originals_sha256"]
            and digest(HERE/"SEEDS.json") == manifest["seed_sha256"], "STALE_ORIGINAL_OR_SEED")
    return manifest


def caps(cfg):
    cap = cfg["caps"]
    limits = {"transitions":250000,"generated":250001,"retained":20000,"expanded":20000,
              "worker_cpu_s":290,"worker_wall_s":400}
    require(set(cap) == {*limits,"hold_for_stop"}, "BAD_CAP_SCHEMA")
    for key, ceiling in limits.items():
        val = cap[key]
        require(type(val) is int and 1 <= val <= ceiling, f"INVALID_BOUND {key}")
    require(type(cap["hold_for_stop"]) is bool, "BAD_HOLD_FLAG")
    if cfg["mode"] == "fixture":
        require(cap["transitions"]<=10000 and cap["generated"]<=2000
                and cap["retained"]<=2000 and cap["expanded"]<=2000
                and cap["worker_cpu_s"]<=80 and cap["worker_wall_s"]<=110, "FIXTURE_LIMIT")
    else:
        require(cap["hold_for_stop"] is False, "INVALID_SCIENCE_STOP_HOLD")
    return cap


def preflight(path, expected):
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "UNQUALIFIED_PYTHON_FLAGS")
    require(path == path.resolve() and digest(path) == expected, "STALE_CONFIG")
    cfg = load(path)
    require(set(cfg) == {"mode","case","direction","lane","caps","freeze","released"},"BAD_CONFIG_KEYS")
    require(cfg["freeze"] == digest(HERE/"SOURCE_FREEZE.json"), "STALE_FREEZE")
    frozen()
    caps(cfg)
    require(type(cfg["direction"]) is int and cfg["direction"] in (0,1) and cfg["lane"] in ("A","B"),
            "BAD_LANE_BINDING")
    if cfg["mode"] == "fixture":
        require(cfg["case"] in CONTROLS and cfg["released"] is None, "WRONG_FIXTURE")
    elif cfg["mode"] == "discovery":
        require(cfg["released"] == digest(HERE/"RELEASE.json"), "STALE_RELEASE")
        gate = load(HERE/"RELEASE.json")
        require(set(gate) == {"freeze","math","implementation","qualification"} and gate["freeze"] == cfg["freeze"],
                "MISBOUND_RELEASE")
        for key, filename in (("math","MATH_REVIEW.md"),("implementation","IMPLEMENTATION_REVIEW.md"),
                              ("qualification","QUALIFICATION.json")):
            require(digest(HERE/filename)==gate[key],f"STALE_GATE {key}")
        require(cfg["case"] in {"U3","U4","U5","C","P5","P6","P7","P8"}, "OUTSIDE_ROSTER")
    else:
        raise ValueError("BAD_MODE")
    return cfg


def fixture_row(key, g):
    checker_module = checker()
    same = {v: v for v in g["vertices"]}
    reflected = same | {"A":"D","B":"C","C":"B","D":"A"} if key == "reverse" else same
    verify = checker_module.verify_graph(g)
    require(verify["valid"], "BAD_FIXTURE_GRAPH")
    return {"id":key,"original":g,"reverse":g,"digest":verify["graph_digest"],
            "reverse_digest":verify["graph_digest"],"reversal":reflected}


def algebra(out):
    from itertools import permutations
    fixtures = ((P4_GRAPH,(2,0,1,3)), (DOUBLE,(0,1,2,3,4,5,6)), (STAR,(0,1,2,3)))
    compared = visited = 0
    for g, initial in fixtures:
        names, edges = indexed(g)
        candidate_rows = permutations(range(4)) if len(names)==4 else (initial,tuple(reversed(initial)))
        moves = Moves(edges,len(names))
        for row in candidate_rows:
            visited += 1
            ws = weights(edges,row)
            d = discrepancy(ws,len(edges))
            for idx,(u,v) in enumerate(moves.pairs):
                literal = list(row)
                literal[u],literal[v] = literal[v],literal[u]
                old_phi = energy(d)
                moved,new_ws,new_d = moves.swap(row,ws,d,idx)
                measured = weights(edges,literal)
                exact = tuple(sum(x<=k for x in measured)-k for k in range(1,len(edges)+1))
                sorted_oracle = sum(abs(weight-k) for k,weight in enumerate(sorted(measured),1))
                require(moved==tuple(literal) and new_ws==measured and new_d==exact
                        and energy(new_d)==sorted_oracle and old_phi>=0, "FLUX_ORACLE")
                compared += 1
    for bad in ((0,0,2,3), (True,0,2,3), (0,1,2,4)):
        try:
            validated_labels(bad,4)
        except ValueError:
            pass
        else:
            raise ValueError("INVALID_LABEL_ACCEPTED")
    for bad in ((1,0,3),(1,True,3),(1,2,4)):
        try:
            discrepancy(bad,3)
        except ValueError:
            pass
        else:
            raise ValueError("INVALID_WEIGHT_ACCEPTED")
    verify = checker()
    g = fixture_row("p4",P4_GRAPH)
    require(not verify.verify_certificate(P4_GRAPH,dict(zip("ABCD",(2,0,1,3))),g["digest"])["valid"],
            "FALSE_ENDPOINT")
    require(not verify.verify_certificate(P4_GRAPH,dict(zip("ABCD",(1,2,0,3))),"0"*64)["valid"],
            "WRONG_ORIGINAL_ACCEPTED")
    label = (2,0,1,3)
    _, edges = indexed(P4_GRAPH)
    ws = weights(edges,label)
    op = Moves(edges,4)
    d = discrepancy(ws,3)
    trials = [op.swap(label,ws,d,i)[2] for i in range(6)]
    require([energy(x) for x in trials]==[1,2,1,1,2,1], "P4_VECTOR_MISMATCH")
    require(trials[5]==(-1,0,0) and classify("B",trials[5],1) and not classify("A",trials[5],1),
            "SIGNED_LANE_MISMATCH")
    save(out/"result.json",{"case":"algebra","disposition":"FIXTURE_PASS","fixture_attempts":compared+6,
                            "fixture_states":visited,"invalid_labels":3,"invalid_weights":3})


def main():
    path, expected, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    cfg = preflight(path,expected)
    require(out == out.resolve() and out.is_dir() and path.parent==out.parent and out.parent.name==OUT_DIR,
            "OUTPUT_OUTSIDE_ISOLATION")
    cap = caps(cfg)
    if cfg["mode"] == "fixture":
        key = cfg["case"]
        if key == "algebra":
            algebra(out)
            return
        if key == "memory":
            try:
                _ = bytearray(320<<20)
            except MemoryError:
                save(out/"result.json",{"case":key,"disposition":"FIXTURE_PASS","native_allocation_denied":True})
                return
            raise ValueError("UNENFORCED_NATIVE_MEMORY")
        graph = {"star":STAR,"double":DOUBLE}.get(key,P4_GRAPH)
        row = fixture_row(key,graph)
        labels = (2,0,1,3) if graph is P4_GRAPH else seed(graph,bool(cfg["direction"]))["labels"]
        if key == "signed-b":
            labels = (2,0,3,1)
        run(row,labels,cfg["lane"],cap,out)
        return
    row = next(r for r in load(HERE/"ORIGINALS.json")["rows"] if r["id"]==cfg["case"])
    seed_record = next(r for r in load(HERE/"SEEDS.json")["rows"] if r["id"]==cfg["case"])
    source = seed(row["original"],bool(cfg["direction"]))
    bound = seed_record["directions"][cfg["direction"]]
    require(seed_record["digest"] == row["digest"] and tuple(bound["labels"])==source["labels"]
            and tuple(bound["discrepancy"])==source["discrepancy"],"FROZEN_SOURCE_SEED_MISMATCH")
    run(row,source["labels"],cfg["lane"],cap,out)


if __name__ == "__main__":
    main()
