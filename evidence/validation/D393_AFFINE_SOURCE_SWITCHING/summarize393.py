"""Compact D393 mechanism extraction from sealed D393 receipts only."""
from pathlib import Path
import sys

if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
    raise SystemExit("Use the qualified isolated support runtime")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT), str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR"))]
from collections import Counter
from hashlib import sha256
import json
from support366 import Native


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write("\n")


def digest(raw):
    return sha256(raw).hexdigest()


def main():
    native = Native()
    start = native.sample()
    group = ROOT / "runs" / "d393-initial"
    book = (group / "JOURNAL.jsonl").read_bytes()
    journal = [json.loads(row) for row in book.splitlines()]
    roster = json.loads((HERE / "FROZEN_ROSTER.json").read_bytes())
    cases = {}
    selected = {}
    manifest_science = Counter()
    logical = len(book)
    for name in "ABCDEF":
        entries = [r for r in journal if r["case"] == name]
        if not entries:
            cases[name] = {"status": "UNVISITED"}
            continue
        leaf = group / name
        if entries[-1]["event"] != "sealed":
            cases[name] = {"status": "UNSEALED", "journal": entries}
            continue
        seal_raw = (leaf / "SEAL.json").read_bytes()
        require(digest(seal_raw) == entries[-1]["seal"], "journal seal identity")
        seal = json.loads(seal_raw)
        contents = {}
        for path, meta in seal["files"].items():
            p = leaf / path
            require(p.stat().st_size == meta["bytes"] and meta["bytes"] < 64 * 2**20,
                    "bounded exact sealed read")
            raw = p.read_bytes()
            require(digest(raw) == meta["sha256"], "current seal identity")
            logical += len(raw)
            contents[path] = raw
        require(sum(map(len, contents.values())) + len(seal_raw) <= 64 * 2**20, "per-job output envelope")
        logical += len(seal_raw)
        result = json.loads(contents["OUTCOME.json"])
        details = []
        frames = {}
        active = None
        offset = 0
        for raw in contents["EVENTS.jsonl"].splitlines(keepends=True):
            row = json.loads(raw)
            event = row["event"]
            at = offset
            offset += len(raw)
            if event == "frame_start":
                i = row["index"]
                active = roster[name]["frames"][i]
                require(row["frame"] == active and i not in frames, "exact current frame binding")
                frames[i] = {"kind": active["kind"], "index": i, "baseline": active["baseline"],
                             "unknown_baseline_hosts": active["unknown_baseline_hosts"],
                             "source_provenance": active["source_provenance"],
                             "axes": [], "positives": Counter(), "host_positive": Counter(),
                             "identity_hosts": set(), "second_menus": Counter(), "first_masks": Counter()}
            elif event == "axis_start":
                if row["stage"] == "P1":
                    frames[i]["axes"].append({"axis": row["axis"], "dimension": row["source_dimension"],
                                              "pairs": len(row["pairs"]), "cycles": row["cycles"], "offset": at})
            elif event == "axis_finish" and row["stage"] == "P1":
                axis = frames[i]["axes"][-1]
                require(axis["axis"] == row["axis"] and row["complete"], "axis scope")
                axis["finish_offset"] = at
                axis["tally"] = row["tally"]
                axis["equations"] = row["equations"]
                for key, diagnostic in row["diagnostics"].items():
                    D = selected.setdefault(f"{name}:{i}:diag:{key}",
                                            {"case": name, "frame": i, "offset": at, "axis": row["axis"],
                                             "diagnostic": diagnostic})
            elif event == "P2_gate":
                frames[i]["gate"] = {"P1": row["P1"], "released": row["released"], "offset": at}
            elif event == "first_mask":
                frames[i]["first_masks"][row["status"]] += 1
            elif event == "second_menu":
                frames[i]["second_menus"][row["result"]["status"]] += 1
            elif event == "positive":
                frame = frames[i]
                w = row["witness"]
                stage, host = row["stage"], w["host"]
                count = len(w["pairs"])
                baseline = active["baseline"].get(host)
                adverse = bool(baseline is not None and not baseline["C"])
                moves_max = w["base_maximum_edge"] != w["maximum_edge"]
                frame["positives"][stage] += 1
                frame["positives"][f"{stage}-pair-count-{count}"] += 1
                frame["positives"][f"{stage}-moved-maximum"] += moves_max
                frame["positives"][f"{stage}-known-C-negative"] += adverse
                frame["positives"][f"{stage}-known-L-negative"] += baseline is not None and not baseline["L"]
                frame["positives"][f"{stage}-unknown-baseline"] += baseline is None
                frame["host_positive"][stage+":"+host] += 1
                if stage == "P1" and w["mask"] == 0:
                    frame["identity_hosts"].add(host)
                k = f"{name}:{i}:{stage}:{host}:{count}:{int(moves_max)}:{int(adverse)}"
                selected.setdefault(k, {"case": name, "frame": i, "offset": at, "bound_baseline": baseline,
                                        "source": active["labels"], "representative": active["representative"],
                                        "receipt": row})
            elif event == "frame_finish":
                frames[i]["final"] = row
        for frame in frames.values():
            base = frame["baseline"]
            if "gate" in frame:
                got = frame["identity_hosts"]
                require(all((h in got) == b["L"] for h, b in base.items()), "identity must equal exact bound L")
                if "final" in frame:
                    require(frame["positives"]["P1"] == frame["final"]["P1"]["tally"]["positive"],
                            "P1 physical witness receipt count")
            frame["identity_hosts"] = sorted(frame["identity_hosts"])
            details.append(frame)
        cases[name] = {"status": result["lanes"]["C"]["status"], "seal": seal, "outcome": result,
                       "controller": entries[-1]["controller_io"], "raw_rows": offset,
                       "row_count": contents["EVENTS.jsonl"].count(b"\n"), "frames": details}
        manifest_science["initial_sealed_jobs"] += 1
        manifest_science["retained_frame_scopes"] += len(details)
        manifest_science["complete_P1_frames"] += sum("gate" in x for x in details)
        manifest_science["P2_releases"] += sum(x.get("gate",{}).get("released",False) for x in details)
        manifest_science["retained_P1_positive_cells"] += sum(x["positives"]["P1"] for x in details)
        manifest_science["retained_P2_witnesses"] += sum(x["positives"]["P2"] for x in details)
        manifest_science["incomplete_jobs"] += result["lanes"]["C"]["status"] == "INCOMPLETE"
    finish = native.sample()
    manifest_science.update({"reruns":0,"historical_archive_traversals":0,"numerical_promotions":0,
                             "invalidations":0,"reserves_closed_unused":3})
    write(HERE / "RESULTS.json", {"cases": cases, "journal": journal, "manifest_science": manifest_science,
                                  "extraction": {"logical_input": logical, "start": start, "end": finish}})
    write(HERE / "SELECTED_RECEIPTS.json", selected)
    print(json.dumps({"manifest_science":manifest_science,"selected":len(selected),
                      "logical_input":logical,"start":start,"end":native.sample()}))


if __name__ == "__main__":
    main()
