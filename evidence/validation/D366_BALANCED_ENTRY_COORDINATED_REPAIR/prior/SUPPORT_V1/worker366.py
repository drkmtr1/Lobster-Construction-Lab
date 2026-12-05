"""D366 executed admission, fixed scope release, and one-case worker."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
    raise SystemExit("Use the frozen CPython with -I -S -B, no optimization")
sys.path[:0] = [str(HERE), str(ROOT)]
import argparse
import hashlib
import json
import shutil
import signal
import traceback

import engine366 as engine
from roster366 import adjacent_path, d365_seed, degree_extrema, flat_sweep, named_graph, verify_roster
from support366 import CAPS, GIB, MIB, LimitReached, Meter, Native, Sink
from lcl.verify import verify_certificate, verify_graph

RUNROOT = ROOT / "runs" / "d366-initial-v1"
SUPPORT = ROOT / "runs" / "d366-support-v1"
ROSTER = HERE / "FROZEN_ROSTER.json"
FROZEN = HERE / "SOURCE_FREEZE.json"
RELEASE = HERE / "RELEASE.json"
ACCOUNT_NAMES = ("candidates", "edges", "expansions", "raw")


def die_if(condition, message):
    if condition:
        raise RuntimeError(message)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()


def write_once(path, data):
    raw = encode(data)
    die_if(len(raw) > 256*MIB, "metadata too large")
    with path.open("xb") as file:
        file.write(raw)


def read(p, cap=2*MIB):
    die_if(p.stat().st_size > cap, "input too large")
    return json.loads(p.read_bytes())


def model_for(graph, cuts=()):
    names = tuple(sorted(graph["vertices"]))
    index = {name: i for i, name in enumerate(names)}
    edges = tuple((index[u], index[v]) for u, v in graph["edges"])
    degrees = [0] * len(names)
    for u, v in edges:
        degrees[u] += 1
        degrees[v] += 1
    leaves = tuple(i for i, d in enumerate(degrees) if d == 1)
    return engine.Model(names, edges, leaves, tuple(cuts))


def allocation(model, named):
    return tuple(named[u] for u in model.names)


def pick_entry(model, graph, meter, sink):
    low, high, banks, g = degree_extrema(model)
    lo = engine.analyze(model, low, meter)
    hi = engine.analyze(model, high, meter)
    die_if(not lo.S <= model.target <= hi.S, "extrema did not bracket K")
    sink.event({"event": "degree_bracket", "degree_gcd": g,
                "base_residue": lo.S if g == 0 else lo.S % g,
                "target_residue": model.target if g == 0 else model.target % g,
                "low": low, "low_S": lo.S, "high": high, "high_S": hi.S,
                "banks": [[model.names[u] for u in bank] for bank in banks]})
    state = lo
    if lo.S == model.target:
        return {"status": "ENTRY_HIT", "via": "bracket", "ordinal": 0, "labels": lo.labels,
                "bracket_suffix_unvisited": lo.labels != high}
    for j, move in enumerate(adjacent_path(low, high), 1):
        step = engine.evaluate(model, state, move, meter, entry=True)
        nxt = step.state
        sink.event({"event": "bracket_step", "ordinal": j, "move": move, "old_S": state.S,
                    "new_S": nxt.S, "target_crossed": state.S < model.target < nxt.S,
                    "hit": nxt.S == model.target, "affected": step.affected})
        if nxt.S == model.target:
            return {"status": "ENTRY_HIT", "via": "bracket", "ordinal": j, "labels": nxt.labels,
                    "bracket_suffix_unvisited": nxt.labels != high}
        die_if(nxt.S < state.S, "monotone degree path decreased")
        state = nxt
    die_if(state.labels != high, "degree path did not reach the upper endpoint")
    flat, _ = flat_sweep(graph)
    result = engine.run_arm(model, (low, high, allocation(model, flat)), "ENTRY", meter, sink)
    result.update(via="entry_beam", bracket_complete=True)
    return result


def repair(model, graph, graph_sha, seed, arm, meter, sink):
    result = engine.run_arm(model, (seed,), arm, meter, sink)
    if result["status"] == "ZERO":
        labels = dict(zip(model.names, result["labels"], strict=True))
        meter.charge(edges=len(model.edges))
        check = verify_certificate(graph, labels, graph_sha)
        die_if(not check["valid"], "unchanged original-target checker rejected zero")
        result["unchanged_checker"] = check
    return result


def run_lane(meter, destination, lane, operation):
    sink = None
    invalid = False
    outcome = None
    try:
        meter.begin(lane)
        sink = Sink(destination, lane, meter)
        outcome = operation(sink)
    except (LimitReached, KeyboardInterrupt) as err:
        outcome = {"status": "INCOMPLETE", "reason": type(err).__name__, "detail": str(err)}
    except Exception as err:
        invalid = True
        outcome = {"status": "INVALIDATED", "reason": type(err).__name__,
                   "detail": str(err), "traceback": traceback.format_exc()[-8192:]}
    finally:
        if sink is not None:
            sink.close()
        _, counts = meter.finish()
    if any(counts[k] > meter.caps["arm"][k] for k in ("cpu", "wall", "raw",
                                                       "candidates", "edges", "expansions")):
        invalid = True
        outcome = {"status": "INVALIDATED", "reason": "observed arm cap excess",
                   "retained_result": outcome}
    return {"lane": lane, "counts": counts, "candidate_records": sink.records if sink else 0,
            "result": outcome, "invalid": invalid}


def source_inventory():
    paths = {Path(sys.executable).resolve()}
    dll = paths.copy().pop().with_name(f"python{sys.version_info.major}{sys.version_info.minor}.dll")
    if dll.is_file():
        paths.add(dll)
    for mod in tuple(sys.modules.values()):
        p = getattr(mod, "__file__", None)
        if p and Path(p).is_file():
            paths.add(Path(p).resolve())
        p = getattr(mod, "__cached__", None)
        if p and Path(p).is_file():
            paths.add(Path(p).resolve())
    return {str(p): digest(p) for p in sorted(paths)}


def pinned_sources():
    paths = (HERE/"worker366.py", HERE/"engine366.py", HERE/"support366.py", HERE/"roster366.py",
             HERE/"controls366.py", ROSTER, ROOT/"lcl"/"verify.py", ROOT/"lcl"/"model.py")
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}


def verify_release(expected_freeze, expected_release):
    f = read(FROZEN)
    r = read(RELEASE)
    die_if(digest(RELEASE) != expected_release or digest(FROZEN) != expected_freeze,
           "stale science gate identity")
    for name, hash_ in r["links"].items():
        p = HERE / name
        die_if(p.parent != HERE or not p.is_file() or digest(p) != hash_, "bad admission binding")
    required = {"ADMISSION.md", "IMPLEMENTATION_REVIEW.md", "MATH_REVIEW.md", "SOURCE_FREEZE.json"}
    die_if(set(r["links"]) != required or r["source_freeze"] != expected_freeze
           or r["status"] != "D1_EXECUTED_INDEPENDENTLY_REVIEWED"
           or r["envelope"] != "INITIAL" or r["cases"] != list("M1 M2 M3 M4 U1 U2 U3 U4".split()),
           "incomplete or wrong release declaration")
    die_if(pinned_sources() != f["sources"] or f["python"] != sys.version
           or f["runtime_path"] != str(Path(sys.executable).resolve()) or f["caps"] != CAPS,
           "source, runtime, or caps drift")
    for name, hash_ in f["runtime_imports"].items():
        die_if(digest(Path(name)) != hash_, "frozen runtime dependency drift")
    return f


def capture_freeze(native, upstream_controls):
    import controls366
    receipt = read(upstream_controls)
    die_if(receipt["status"] != "PASS" or receipt["sources"] != pinned_sources(),
           "receipt requires actual source-matched controls")
    runtime = source_inventory()
    die_if(runtime != receipt["runtime_imports"], "control and freeze import closure differs")
    write_once(FROZEN, {"sources": pinned_sources(), "runtime_imports": runtime, "python": sys.version,
                       "runtime_path": str(Path(sys.executable).resolve()), "caps": CAPS,
                       "controls_sha256": digest(upstream_controls), "native": native.sample()})


def run_science(native, case, expected_freeze, expected_release):
    # Keep the control module imported in the same audited runtime closure. It runs only in fixtures.
    import controls366
    frozen = verify_release(expected_freeze, expected_release)
    meter = Meter(native, ROOT)
    die_if(shutil.disk_usage(ROOT).free < 32*GIB, "insufficient free storage")
    payload = read(ROSTER)
    entry, = [e for e in payload["entries"] if e["case"] == case]
    graph = entry["graph"]
    actual = verify_graph(graph)
    die_if(not actual["valid"] or actual["graph_digest"] != entry["graph_digest"]
           or entry["order"] != len(graph["vertices"]), "frozen original identity mismatch")
    directory = RUNROOT / case
    directory.mkdir()
    results = []
    launch = native.sample()
    write_once(directory/"START.json", {"case": case, "graph": entry["graph_digest"],
                                       "release": expected_release, "source_freeze": expected_freeze,
                                       "native": launch})
    try:
        model = model_for(graph)
        seed = None
        if case.startswith("M"):
            def initial(sink):
                named, cuts, log = d365_seed(case, graph)
                model_with_cuts = model_for(graph, cuts)
                state = engine.analyze(model_with_cuts, allocation(model_with_cuts, named), meter)
                die_if(state.S != model.target, "independent matched bank seed has wrong total")
                sink.event({"event": "independent_matched_seed", "labels": state.labels,
                            "S": state.S, "P": state.P, "B": state.B, "kappa": state.kappa,
                            "cuts": cuts, "lambda": state.lam, "named_bank_log": log})
                return {"status": "BALANCED_INDEPENDENT_ENTRY", "labels": state.labels,
                        "fixed_cuts": cuts, "B": state.B, "P": state.P}
            # Matched entry has no proposals beyond the single supplied map.
            result = run_lane(meter, directory, "MATCHED_SETUP", initial)
            results.append(result)
            if result["result"]["status"] == "BALANCED_INDEPENDENT_ENTRY":
                model = model_for(graph, result["result"]["fixed_cuts"])
                seed = result["result"]["labels"]
        else:
            def entry_call(sink):
                return pick_entry(model, graph, meter, sink)
            result = run_lane(meter, directory, "ENTRY", entry_call)
            results.append(result)
            if result["result"]["status"] == "ENTRY_HIT":
                seed = result["result"]["labels"]
        if seed is not None:
            for arm in ("L", "C", "C-B"):
                value = run_lane(meter, directory, arm,
                                 lambda sink: repair(model, graph, entry["graph_digest"],
                                                     seed, arm, meter, sink))
                results.append(value)
                terminal = value["result"]
                if (value["invalid"] or terminal.get("reason") == "KeyboardInterrupt"
                        or terminal.get("detail", "").startswith(("original:", "disk floor"))):
                    break
        status = "INVALIDATED" if any(s["invalid"] for s in results) else (
            "INCOMPLETE" if any(s["result"]["status"]=="INCOMPLETE" for s in results) else "PROVISIONAL")
        # Uses the same runtime files verified before launch, and binds all modules actually imported.
        for name, value in source_inventory().items():
            die_if(frozen["runtime_imports"].get(name) != value, "unqualified runtime import")
    except (LimitReached, KeyboardInterrupt) as err:
        status = "INCOMPLETE"
        results.append({"outer_stop": str(err) or type(err).__name__})
    except Exception:
        status = "INVALIDATED"
        results.append({"outer_error": traceback.format_exc()[-8192:]})
    end = native.sample()
    record = {"case": case, "status": status, "graph_digest": entry["graph_digest"], "arms": results,
              "native_launch": launch, "native_preseal": end,
              "elapsed_after_setup_s": end["wall"] - meter.start["wall"],
              "account": {k: sum(row[k] for row in meter.totals.values()) for k in ACCOUNT_NAMES}}
    write_once(directory/"SUMMARY.json", record)
    after = native.sample()
    observed = {"case": case, "native_post_summary": after, "summary_sha256": digest(directory/"SUMMARY.json"),
                "observed_excess": (after["read"] > CAPS["original"]["read"]
                                   or after["write"] > CAPS["original"]["write"]
                                   or after["cpu"] > CAPS["original"]["cpu"]
                                   or after["wall"]-meter.start["wall"] > CAPS["original"]["wall"])}
    write_once(directory/"SEAL.json", observed)
    print(case, status, record["account"], "IO-OBS", after["read"], after["write"], flush=True)
    return int(status == "INVALIDATED" or observed["observed_excess"])


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="operation", required=True)
    sub.add_parser("roster")
    sub.add_parser("controls")
    sub.add_parser("freeze")
    run = sub.add_parser("run")
    run.add_argument("case", choices=("M1","M2","M3","M4","U1","U2","U3","U4"))
    run.add_argument("freeze_sha")
    run.add_argument("release_sha")
    args = p.parse_args()
    native = Native()
    if args.operation == "roster":
        write_once(ROSTER, {"kind": "topology-only before any candidate labels", "entries": verify_roster()})
    elif args.operation == "controls":
        import controls366
        SUPPORT.mkdir(parents=True, exist_ok=False)
        results = controls366.run(native, SUPPORT)
        write_once(SUPPORT/"CONTROLS.json", {"status": "PASS", "results": results,
                                          "sources": pinned_sources(), "runtime_imports": source_inventory(),
                                          "native": native.sample()})
    elif args.operation == "freeze":
        capture_freeze(native, SUPPORT/"CONTROLS.json")
    else:
        return run_science(native, args.case, args.freeze_sha, args.release_sha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
