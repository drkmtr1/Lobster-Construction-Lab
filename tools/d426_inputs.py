"""D426 exact inherited topology and source-first bank freeze. No target traversal."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from d422_inputs import base_graph, encode, require, sha, write
from d423_inputs import load
from lcl.verify import _check_graph

DOC = ROOT / "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION"
ALLOC = ROOT / "runs/d426-spectral-a926"
FROZEN = ALLOC / "FROZEN_PRIVATE.json"
AUTHORITY = "9bb89b07f0135a4c36f7d954466bc9634ad25250"
LIVE = "cc78bbfedc29ebf145f075632b9e89a3d72f01e8"
PURPOSE = "D426 exact inherited topology and retained source-first banks"
FIXTURE = "D426 disposable fixture"
PRIOR_DOC = ROOT / "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION"
PRIOR_RUN = "runs/d425-fullcore-a925"
PRIOR_ARCHIVE_SHA = "0a1473d4ad38d5fe06e90bfdc2d1739534d983feaad1cddc61216f4bf5b2653a"
PRIOR_INVENTORY_SHA = "f690a33afef48b130c75418d56df2452c9d4081bae46715d7398c8bc302d67c2"
PRIOR_FREEZE_SHA = "840e0ad645c01c57c881c832f14f13addaf4f0a670def2a32517cb42683c6882"
D424_DOC = ROOT / "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION"
D424_RUN = "runs/d424-rank-a924"
D424_ARCHIVE_SHA = "7b02da87812183dcfc2e56952f60a8dafbb005c65023c475f6b0e7404bf34b7b"
D424_INVENTORY_SHA = "36e8aaff609e79146e99c772e3bb37488a63ff1d1da0ab09fc54bf79ff87f818"
D424_FREEZE_SHA = "be5db5ba0f50b16cb9324235f374e8122f817fd2532aee91e98b67dec291f0f5"
EXPECTED = {"single": 11, "sibling": 18, "distinct": 21, "arm": 15}


def digest(obj):
    return sha256(encode(obj)).hexdigest()


def raw_sha(raw):
    return sha256(raw).hexdigest()


def verified_archive(doc, run, archive_sha, inventory_sha, freeze_sha, members):
    """Authenticate a local predecessor without running any predecessor code."""
    receipt = load(doc / "CUSTODY_I.json")
    bindings = (
        ("archive", f"{run}/I-retained.zip", archive_sha),
        ("inventory", f"{run}/I-retained.inventory.json", inventory_sha),
        ("freeze", f"{run}/FROZEN_PRIVATE.json", freeze_sha),
    )
    paths = {}
    for kind, path, fixed_hash in bindings:
        bound = ROOT / path
        require(sha(bound) == fixed_hash and
                receipt[kind] == dict(path=path, bytes=bound.stat().st_size, sha256=fixed_hash),
                f"Retained {kind} identity differs")
        paths[kind] = bound
    catalog = load(paths["inventory"])["files"]
    source = {}
    with ZipFile(paths["archive"]) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) == len(catalog) == members == receipt["members"]
                and set(names) == set(catalog) and z.testzip() is None,
                "Retained archive inventory, path uniqueness or CRC differs")
        for name in names:
            path = PurePosixPath(name)
            require(not path.is_absolute() and ".." not in path.parts, "Unsafe retained identity")
            raw = z.read(name)
            require(catalog[name] == dict(bytes=len(raw), sha256=raw_sha(raw))
                    and raw == (ROOT / path).read_bytes(), "Retained local payload differs")
            source[name] = raw
    for kind in ("release", "native_final", "freeze"):
        record = receipt[kind]
        b = source[record["path"]]
        require(len(b) == record["bytes"] and raw_sha(b) == record["sha256"],
                f"Accepted {kind} byte binding differs")
    return source, receipt


def topology(row):
    Q, T = row["Q"], row["original"]
    clear = row["deleted"]
    original = _check_graph(T)
    retained = _check_graph(Q)
    require(original["valid"] and retained["valid"] and original["n"] <= 25
            and retained["n"] <= 24 and clear == sorted(set(clear)) and len(clear) in (1, 2),
            "Altered or unauthorized original topology")
    names = set(T["vertices"]) - set(clear)
    expect = base_graph(names, [edge for edge in T["edges"] if names.issuperset(edge)])
    added = sorted(sorted(edge) for edge in T["edges"] if not names.issuperset(edge))
    require(expect == Q and added == row["restored"] and len(added) == len(clear),
            "D425 physical restoration log changed")
    adj = {v: set() for v in T["vertices"]}
    for u, v in T["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    if len(clear) == 1:
        kind = "single" if len(adj[clear[0]]) == 1 else None
    else:
        u, v = clear
        kind = ("sibling" if adj[u] == adj[v] else "distinct") if len(adj[u]) == len(adj[v]) == 1 else (
            "arm" if v in adj[u] and sorted((len(adj[u]), len(adj[v]))) == [1, 2] else None)
    require(kind == row["kind"] and kind in EXPECTED, "Old physical deletion kind changed")
    return original["graph_digest"], retained["graph_digest"]


def verify_labels(q, labels):
    # This is only verification of an existing retained source bank, never source search.
    require(set(labels) == set(q["vertices"]) and all(type(t) is int for t in labels.values())
            and sorted(labels.values()) == list(range(len(labels)))
            and sorted(abs(labels[u] - labels[v]) for u, v in q["edges"]) == list(range(1, len(labels))),
            "D425 retained source is not literally graceful on Q")


def cell_count(row):
    n = len(row["Q"]["vertices"])
    return n + 1 if len(row["deleted"]) == 1 else (n + 1) * (n + 2)


def old_cut(row, ordinal):
    n, removed = len(row["Q"]["vertices"]), row["deleted"]
    if len(removed) == 1:
        require(0 <= ordinal <= n, "One-cut retained cursor out of range")
        return [ordinal], removed
    for p in range(n + 1):
        block = 2 * (n + 1 - p)
        if ordinal < block:
            return [p, p + ordinal // 2], (removed[::-1] if ordinal % 2 else removed)
        ordinal -= block
    raise ValueError("Two-cut retained cursor out of range")


def check_prior(row, entry, bank, index, origin, *, inherited):
    """Project the exact traversed prefix of this map, not the entire source group's menu."""
    total = cell_count(row)
    trace = entry["tapes"].get("I", {}).get("status", "")
    prior = entry["I"]
    require(set(trace) <= {"+", "-"} and "+" not in trace[:-1]
            and (prior == "POSITIVE") == trace.endswith("+")
            and (prior != "EXHAUSTED" or len(trace) == len(bank) * total),
            "Invalid predecessor I scope")
    if prior not in ("POSITIVE", "EXHAUSTED"):
        require(prior in ("SOURCE_UNSAT", "UNENTERED", "INCOMPLETE"), "Unknown predecessor R status")
    sub = trace[total * index:total * (index + 1)]
    positive = None
    if "+" in sub:
        w = entry["I_positive"]
        require(w is not None and w["bank_index"] == index and w["source"] == bank[index]["labels"]
                and (w["cuts"], w["hole_names"]) == old_cut(row, len(sub) - 1),
                "Retained positive receipt differs from exact map or D355 ordinal")
        positive = w
    return dict(scope=("COMPLETE" if len(sub) == total else "POSITIVE_PREFIX" if positive else
                       "PARTIAL_PREFIX" if sub else "UNENTERED"),
                checked=len(sub), menu=total, status=sub, positive=positive, origin=origin,
                inherited=inherited)


def group_receipt(entry, selected_bank, selected_bank_sha, loc, ancestors, memo):
    """Recover exact inherited I rank tapes, including any explicitly authenticated D424 carry."""
    ancestry = entry["baseline"]
    if ancestry is None:
        return entry, loc, False
    key = ancestry["group"]
    if key not in memo:
        require(ancestry["archive_sha"] == D424_ARCHIVE_SHA, "Unbound inherited rank tape")
        res = ancestors[ancestry["result_file"]].splitlines(keepends=True)[ancestry["ordinal"] - 1]
        bank = ancestors[ancestry["bank_file"]].splitlines(keepends=True)[ancestry["bank_line"] - 1]
        b = json.loads(bank)
        r = json.loads(res)
        require(raw_sha(res) == ancestry["result_sha"] and
                raw_sha(bank) == ancestry["bank_sha"] == r["bank_sha"] and
                b["group"] == r["group"] == key and "cap" not in r,
                "Altered inherited exact R receipt")
        memo[key] = (r, b["bank"])
    record, old_bank = memo[key]
    require(old_bank == selected_bank and entry["bank_sha"] == selected_bank_sha
            and record["I"] == entry["I"] and record["I_positive"] == entry["I_positive"],
            "D425 inherited R evidence differs from its exact D424 bank")
    return record, loc | {"ancestor": ancestry}, True


def prior_r(row, occurrences, stream, ancestors, memo):
    candidates = []
    for rec, bank, bank_sha, origin in occurrences:
        change = rec["result_line"]
        raw = stream[change - 1]
        entry = json.loads(raw)
        require(entry["group"] == origin["group"] and entry["bank_sha"] == bank_sha,
                "Science bank and same-frame result bind different groups")
        origin = origin | dict(result_line=change, result_sha=raw_sha(raw))
        exact, origin, inherited = group_receipt(entry, bank, bank_sha, origin, ancestors, memo)
        candidates.append(check_prior(row, exact, bank, origin["bank_index"], origin,
                                      inherited=inherited))
    best = max(candidates, key=lambda rec: rec["checked"])
    for c in candidates:
        require(best["status"].startswith(c["status"]),
                "Identical source/log has contradictory retained rank prefixes")
        if c["positive"] is not None:
            require(best["positive"] is not None and
                    all(c["positive"][k] == best["positive"][k] for k in
                        ("source", "target", "cuts", "hole_names", "actual_differences")),
                    "Identical source/log has contradictory retained target receipts")
    return best, [p["origin"] for p in candidates]


def select_row(row, auth, source, ancestors, memo, *, all_ranks=False):
    key = row["key"]
    role = PRIOR_RUN + "/I/" + auth["path"] + "/"
    terminal = json.loads(source[role + "FINAL.json"])
    require(auth["authenticated"] and terminal == auth["receipt"] and
            terminal["status"] == "SEALED" and not terminal["unentered"] and
            terminal["entered"] == terminal["registered"],
            "D425 role does not carry an exact sealed bank prefix")
    results = source[role + "RESULTS.jsonl"]
    banks = source[role + "BANKS.jsonl"]
    seals = source[role + "SEALS.jsonl"]
    require(raw_sha(results) == terminal["results_sha"] and
            raw_sha(banks) == terminal["banks_sha"] and raw_sha(seals) == terminal["seals_sha"],
            "D425 immutable bank stream identities differ")
    ordinals = {}
    for i, raw in enumerate(seals.splitlines(keepends=True), 1):
        seal = json.loads(raw)
        require(seal["group"] not in ordinals, "Duplicate ordered D425 geometry receipt")
        ordinals[seal["group"]] = {"result_line": i, "sha_seal_result": seal["result"],
                                    "sha_seal_bank": seal["bank"]}
    by_map = defaultdict(list)
    names = sorted(row["Q"]["vertices"])
    bank_groups = set()
    for bank_line, raw in enumerate(banks.splitlines(keepends=True), 1):
        record = json.loads(raw)
        group, bank = record["group"], record["bank"]
        require(group not in bank_groups and group in ordinals and len(bank) <= 2,
                "D425 retained source-first bank identity changed")
        bank_groups.add(group)
        code = raw_sha(raw)
        rec = ordinals[group]
        require(code == rec["sha_seal_bank"], "D425 retained bank seal differs")
        for map_index, name_map in enumerate(bank):
            labels = name_map["labels"]
            verify_labels(row["Q"], labels)
            key_tuple = tuple(labels[v] for v in names)
            donor = dict(archive_sha=PRIOR_ARCHIVE_SHA, role=key, group=group, bank_index=map_index,
                         bank_file=role + "BANKS.jsonl", bank_line=bank_line, bank_sha=code,
                         result_file=role + "RESULTS.jsonl")
            by_map[key_tuple].append((rec, bank, code, donor))
    # Only the immutable source bank and actual source names inform this decision.
    selected = sorted(by_map) if all_ranks else sorted(by_map)[:2]
    stream = results.splitlines(keepends=True)
    require(len(stream) == len(ordinals) == terminal["entered"] and all(
        raw_sha(stream[t["result_line"] - 1]) == t["sha_seal_result"] for t in ordinals.values()),
        "D425 result stream detached from incremental seals")
    reused = []
    for ranks in selected:
        labels = dict(zip(names, ranks, strict=True))
        rank_scope, receipts = prior_r(row, by_map[ranks], stream, ancestors, memo)
        reused.append(dict(labels=labels, digest=digest(labels), origins=receipts, prior_R=rank_scope,
                           provenance="D425 source-first bank (lex actual named rank tuple)"))
    return reused, len(by_map)


def freeze():
    require(not FROZEN.exists() and not (DOC / "FROZEN_PUBLIC.json").exists(),
            "D426 output must be fresh")
    src, prior = verified_archive(PRIOR_DOC, PRIOR_RUN, PRIOR_ARCHIVE_SHA, PRIOR_INVENTORY_SHA,
                                  PRIOR_FREEZE_SHA, 760)
    ancestors, _ = verified_archive(D424_DOC, D424_RUN, D424_ARCHIVE_SHA, D424_INVENTORY_SHA,
                                     D424_FREEZE_SHA, 259)
    previous = json.loads(src[prior["freeze"]["path"]])
    native = json.loads(src[prior["native_final"]["path"]])
    require(native["status"] == "SEALED" and not native["unentered"], "D425 custody not complete")
    old_rows = [r for r in previous["rows"] if r["route"] == "IJ"]
    require(len(old_rows) == 65 and Counter(r["kind"] for r in old_rows) == EXPECTED,
            "D425 issued retained roster altered")
    fields = ("case", "key", "route", "Q", "original", "deleted", "restored", "kind")
    rows, public = [], []
    memo = {}
    for old in old_rows:
        row = {k: old[k] for k in fields}
        od, qd = topology(row)
        bank, pool_count = select_row(row, native["results"][row["key"]], src, ancestors, memo)
        rows.append(row | dict(reused=bank, prior_distinct=pool_count))
        public.append(dict(key=row["key"], case=row["case"], kind=row["kind"], order=len(row["Q"]["vertices"]),
                           original_order=len(row["original"]["vertices"]), graph_digest=qd, original_digest=od,
                           deletion_sha=digest([row["deleted"], row["restored"]]), prior_distinct=pool_count,
                           reused=[dict(digest=v["digest"], origins=v["origins"],
                                        prior_R={k: v["prior_R"][k] for k in ("scope", "checked", "menu", "inherited")}
                                        | dict(positive=bool(v["prior_R"]["positive"]))) for v in bank]))
    require(len({r["key"] for r in rows}) == 65, "Duplicate frozen role")
    counts = dict(roles=65, by_kind=EXPECTED, prior_distinct=sum(r["prior_distinct"] for r in rows),
                  reused_maps=sum(len(r["reused"]) for r in rows),
                  roles_with_reuse=sum(bool(r["reused"]) for r in rows),
                  prior_rank_status=dict(Counter(v["prior_R"]["scope"] for r in rows for v in r["reused"])),
                  prior_rank_positive=sum(bool(v["prior_R"]["positive"]) for r in rows for v in r["reused"]))
    common = dict(prior_archive_sha=PRIOR_ARCHIVE_SHA, prior_inventory_sha=PRIOR_INVENTORY_SHA,
                  prior_freeze_sha=PRIOR_FREEZE_SHA, inherited_rank_archive_sha=D424_ARCHIVE_SHA, counts=counts)
    ALLOC.mkdir(exist_ok=True)
    p = write(FROZEN, dict(purpose=PURPOSE, rows=rows) | common)
    write(DOC / "FROZEN_PUBLIC.json", dict(private=FROZEN.relative_to(ROOT).as_posix(),
                                         sha256=p, rows=public) | common)
    print(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    freeze()
