"""Independent D393 retained-only audit, using no scientific producer imports."""
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "evidence/validation/D393_AFFINE_SOURCE_SWITCHING"
GROUP = ROOT / "runs/d393-initial"
SCRATCH = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from support366 import Native

CASES = "ABCDEF"
FREEZE = "5d093e05062c46a9dfe7d5d26b5d8483a6f2430077bc799fd900884735bbcff4"
RELEASE = "c564f07c4baff62fec6b32c84260c9ea2147393556468c21ae8c5ad7c500a271"
ROSTER = "cc2b02d42ef6951068c6a8fce55368cf6865dd058d198e44a123519be3efa2b9"
CHECKER = "d008f35f0843e1a5c770db3e7f42ed7d987360d7"
FILES = {"EVENTS.jsonl", "PULSE.json", "OUTCOME.json"}
PREDICATES = {"E0", "L", "E1", "R", "C"}
TALLIES = {"cells", "global_conflict", "consistent", "literal_pin", "projected_pin", "positive"}
MIB = 1 << 20
LIMITS = dict(events=510_000_000, states=127_000_000, ops=152_000_000_000,
              cpu=3780, wall=5670, read=512*MIB, write=512*MIB, raw=64*MIB)


def encode(value, newline=True):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + ("\n" if newline else "")).encode()


def digest(value, newline=True):
    return sha256(encode(value, newline)).hexdigest()


def sha(data):
    return sha256(data).hexdigest()


def git_blob(data):
    return sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def is_hex(value):
    return isinstance(value, str) and len(value) == 64 and set(value) <= set("0123456789abcdef")


class Reader:
    def __init__(self):
        self.total = 0

    def read(self, path, limit=MIB):
        n = path.stat().st_size
        assert 0 < n <= limit and self.total + n <= 64*MIB, (path, n, self.total)
        raw = path.read_bytes()
        assert len(raw) == n
        self.total += n
        return raw

    def json(self, path):
        return json.loads(self.read(path))


def weights(graph, labels):
    assert labels.keys() == set(graph["vertices"]) and all(type(x) is int for x in labels.values())
    assert sorted(labels.values()) == list(range(len(labels)))
    return [abs(labels[u]-labels[v]) for u, v in graph["edges"]]


def graceful(graph, labels, checker):
    w = weights(graph, labels)
    assert sorted(w) == list(range(1, len(labels))), (graph, labels, w)
    result = checker(graph, labels, digest(graph, newline=False))
    assert result["valid"] and result["edge_differences"] == w, result
    return w


def maximum_edge(graph, labels):
    largest = len(graph["edges"])
    hits = [e for e, d in zip(graph["edges"], weights(graph, labels)) if d == largest]
    assert len(hits) == 1
    return hits[0]


def pair_slots(labels, axis):
    owners = sorted((rank, name) for name, rank in labels.items())
    opposite = dict(owners)
    pairs = [[name, opposite[axis-rank]] for rank, name in owners if rank < axis-rank in opposite]
    assert len(pairs) <= 5
    bits = {name: 1 << i for i, pair in enumerate(pairs) for name in pair}
    return pairs, bits


def switch(labels, axis, bits, mask):
    return {name: axis-rank if bits.get(name, 0) & mask else rank for name, rank in labels.items()}


def axes_metadata(graph, labels, axis):
    pairs, bits = pair_slots(labels, axis)
    options = {}
    for u, v in graph["edges"]:
        x, y = labels[u], labels[v]
        options[abs(x-y)] = [u, v, abs(axis-x-y), bits.get(u, 0)^bits.get(v, 0)]
    successors = {old: opts[2] for old, opts in options.items()}
    # Remove vertices with no incoming edge until only directed cycles remain.
    survivors = set(successors)
    while True:
        later = survivors & {successors[d] for d in survivors}
        if later == survivors:
            break
        survivors = later
    cycles = []
    left = survivors.copy()
    while left:
        d = min(left)
        chain = []
        while d in left:
            left.remove(d)
            chain.append(d)
            d = successors[d]
        assert d == chain[0]
        cycles.append(chain)
    rows = [[options[d][-1], 0] for d in sorted(set(options)-survivors)]
    rows.extend([options[cycle[0]][-1]^options[d][-1], 0] for cycle in cycles for d in cycle[1:])
    return pairs, bits, options, cycles, rows


def readiness_rows(labels, axis, bits, options, cut, low):
    """Check only explicitly retained diagnostics via literal endpoint truth tables."""
    rows = []
    for _, (u, v, _, _) in sorted(options.items()):
        x, y = labels[u], labels[v]
        bu, bv = bits.get(u, 0), bits.get(v, 0)

        def failed(mask):
            a, b = (axis-x if bu&mask else x), (axis-y if bv&mask else y)
            return (int(a < cut) ^ int(b < cut)) ^ int(abs(a-b) > low)

        constant = failed(0)
        terms = {bit for bit in (bu, bv) if bit}
        coefficient = sum(bit for bit in terms if failed(bit) != constant)
        if len(terms) == 2:
            assert failed(bu|bv) == (constant ^ ((coefficient.bit_count()) & 1))
        rows.append([coefficient, constant])
    return rows


def xor_rows(rows, used):
    assert type(used) is int and 0 < used < 1 << len(rows)
    left, right = 0, 0
    for i, (coef, rhs) in enumerate(rows):
        if used & (1 << i):
            left ^= coef
            right ^= rhs
    return left, right


def audit_diagnostic(kind, row, labels, axis, bits, options, source_rows, hosts):
    cut, low, proof = row["cut"], row["low"], row["combination"]
    assert type(cut) is type(low) is int and 0 <= cut <= len(labels) and 0 <= low < len(labels)
    rows = source_rows + readiness_rows(labels, axis, bits, options, cut, low)
    assert row["rows"] == rows
    if kind == "global_conflict":
        assert xor_rows(rows, proof) == (0, 1)
        return
    host = row["host"]
    assert host in hosts
    rank, host_bit = labels[host], bits.get(host, 0)
    ranks = [rank, axis-rank] if host_bit else [rank]
    assert row["ranks"] == ranks
    legal = [abs(r+int(r >= cut)-cut) == low+1 for r in ranks]
    if kind == "literal_pin":
        assert proof == 0 and not any(legal)
    else:
        assert kind == "projected_pin" and host_bit and len(legal) == 2 and sum(legal) == 1
        assert proof & (1 << len(rows))
        assert xor_rows(rows+[[host_bit, int(legal[1])]], proof) == (0, 1)


class Cursor:
    def __init__(self, raw):
        self.rows = []
        offset = 0
        for line in raw.splitlines(keepends=True):
            assert line.endswith(b"\n") and len(line) <= 16384
            self.rows.append((offset, json.loads(line)))
            offset += len(line)
        assert offset == len(raw)
        self.index = 0

    def next_is(self, event):
        return self.index < len(self.rows) and self.rows[self.index][1]["event"] == event

    def take(self, event):
        if not self.next_is(event):
            raise AssertionError((event, self.index, self.rows[self.index:self.index+1]))
        offset, row = self.rows[self.index]
        self.index += 1
        return offset, row


class CaseAudit:
    def __init__(self, case, original, raw, checker):
        self.case, self.original, self.checker = case, original, checker
        self.target = original["target"]
        self.logs = {r["removed"]: r for r in original["logs"]}
        self.classes = {r["representative"]: r for r in original["classes"]}
        self.trace = Cursor(raw)
        self.stats, self.receipts = Counter(), []
        self.charge = Counter()
        self.examples = {}

    def set_frame(self, index, frame):
        self.frame_idx, self.frame = index, frame
        self.base = frame["labels"]
        self.cls = self.classes[frame["representative"]]
        self.graph = self.logs[frame["representative"]]["graph"]
        self.hosts = self.cls["hosts"]
        self.b = len(self.graph["edges"])
        self.axis_count = 2*self.b
        assert 1 <= self.b <= 10 and self.hosts == frame["eligible_hosts"]
        assert set(frame["baseline"]) <= set(self.hosts)
        assert sorted(set(self.hosts)-set(frame["baseline"])) == frame["unknown_baseline_hosts"]
        assert all(set(flags) == PREDICATES and all(type(flag) is bool for flag in flags.values())
                   for flags in frame["baseline"].values())
        assert frame["source_provenance"]["label_sha256"] == digest(self.base, newline=False)
        assert frame["source_provenance"]["graph_digest"] == digest(self.graph)
        self.maps = {h: next(m for m in self.cls["mappings"] if m["host"] == h) for h in self.hosts}
        self.stats["frozen_source_differences"] += len(graceful(self.graph, self.base, self.checker))
        self.stats["frozen_source_checks"] += 1

    def checked_positive(self, w, labels, axis, pairs, bits, space_dim):
        host, cut, low, mask = (w[k] for k in ("host", "cut", "low", "mask"))
        assert host in self.hosts and w["axis"] == axis
        assert all(type(x) is int for x in (cut, low, mask))
        assert 0 <= cut <= self.b+1 and 0 <= low <= self.b and 0 <= mask < 1 << len(pairs)
        assert w["pairs"] == [p for i, p in enumerate(pairs) if mask & (1 << i)]
        named = switch(labels, axis, bits, mask)
        assert named == w["representative_source"]
        rep_weights = graceful(self.graph, named, self.checker)
        assert w["base_maximum_edge"] == maximum_edge(self.graph, self.base)
        assert w["input_maximum_edge"] == maximum_edge(self.graph, labels)
        assert w["maximum_edge"] == maximum_edge(self.graph, named)
        for (u, v), weight in zip(self.graph["edges"], rep_weights):
            assert ((named[u]<cut) != (named[v]<cut)) == (weight > low)
        assert abs(named[host]+int(named[host] >= cut)-cut) == low+1
        d0, d1, d2 = (w[k] for k in ("source_dimension", "readiness_dimension", "pin_dimension"))
        assert all(type(x) is int for x in (d0, d1, d2))
        assert d0 == space_dim and 0 <= d2 <= d1 <= d0 and d1-d2 <= 1
        physical = self.maps[host]
        log = self.logs[physical["removed"]]
        assert w["removed"] == physical["removed"] and w["parent"] == log["host"]
        assert physical["map"][host] == w["parent"]
        literal_source = {physical["map"][v]: rank for v, rank in named.items()}
        assert literal_source == w["source"]
        source_weights = graceful(log["graph"], literal_source, self.checker)
        lifted = {u: rank+int(rank >= cut) for u, rank in literal_source.items()}
        lifted[physical["removed"]] = cut
        assert lifted == w["target"]
        target_weights = graceful(self.target, lifted, self.checker)
        raw_edges = {tuple(e) for e in self.target["edges"]}
        assert raw_edges-{tuple(e) for e in log["graph"]["edges"]} == {tuple(sorted((w["parent"],w["removed"])))}
        self.stats["positive_certificate_checks"] += 3
        self.stats["positive_literal_edge_checks"] += len(rep_weights)+len(source_weights)+len(target_weights)

    def comparison(self, stage, labels, first):
        totals, hosts = Counter(), Counter(dict.fromkeys(self.hosts, 0))
        useful, identity_hosts, checked = {}, set(), []
        for axis in range(self.axis_count):
            _, begin = self.trace.take("axis_start")
            assert begin["stage"] == stage and begin["first"] == first and begin["axis"] == axis
            pairs, bits, options, cycles, source_rows = axes_metadata(self.graph, labels, axis)
            assert begin["pairs"] == pairs and begin["cycles"] == cycles and begin["source_rows"] == source_rows
            assert begin["options"] == [[d,x] for d,x in sorted(options.items())]
            dim = begin["source_dimension"]
            assert type(dim) is int and max(0,len(pairs)-len(source_rows)) <= dim <= len(pairs)
            self.stats["retained_axis_models"] += 1
            cells = (self.b+2)*(self.b+1)
            count, ordinals = 0, []
            while self.trace.next_is("positive"):
                at, row = self.trace.take("positive")
                assert row["stage"] == stage and row["first"] == first
                w = row["witness"]
                self.checked_positive(w, labels, axis, pairs, bits, dim)
                self.stats[f"{stage}_positive_cells"] += 1
                host = w["host"]
                ordinal = (w["cut"], w["low"], host)
                assert not ordinals or ordinals[-1] < ordinal
                ordinals.append(ordinal)
                hosts[host] += 1
                count += 1
                moves = w["base_maximum_edge"] != w["maximum_edge"]
                pairs_used = len(w["pairs"])
                useful.setdefault((host,pairs_used,moves), ordinal[:2]+(axis,))
                baseline = self.frame["baseline"].get(host)
                if stage == "P1" and w["mask"] == 0:
                    identity_hosts.add(host)
                meta = dict(frame=self.frame_idx, offset=at, axis=axis, cut=w["cut"], low=w["low"], host=host,
                            mask=w["mask"], pairs=w["pairs"], old_max=w["base_maximum_edge"],
                            new_max=w["maximum_edge"], baseline=baseline, removed=w["removed"], parent=w["parent"])
                checked.append(meta)
                self.stats[f"{stage}_mask_zero"] += not w["mask"]
                self.stats[f"{stage}_maximum_edge_changed"] += moves
                self.stats[f"{stage}_unknown_baseline_positive"] += baseline is None
                self.stats[f"{stage}_known_C_negative_positive"] += baseline is not None and not baseline["C"]
                self.stats[f"{stage}_known_L_negative_positive"] += baseline is not None and not baseline["L"]
                if baseline is not None and not baseline["C"]:
                    self.examples.setdefault("exact_C_negative_host", meta)
                if moves:
                    self.examples.setdefault("changed_maximum", meta)
                if baseline is None:
                    self.examples.setdefault("unknown_baseline_host", meta)
            offset, finish = self.trace.take("axis_finish")
            assert finish["stage"] == stage and finish["axis"] == axis and finish["complete"] is True
            assert is_hex(finish["equations"])
            tallies = finish["tally"]
            assert set(tallies) == TALLIES and all(type(x) is int and x >= 0 for x in tallies.values())
            assert tallies["cells"] == cells and tallies["positive"] == count
            assert tallies["consistent"]+tallies["global_conflict"] == cells
            assert sum(tallies[k] for k in ("literal_pin","projected_pin","positive")) == tallies["consistent"]*len(self.hosts)
            keys = {k for k in ("global_conflict","literal_pin","projected_pin") if tallies[k]}
            assert keys == set(finish["diagnostics"])
            for key, detail in finish["diagnostics"].items():
                audit_diagnostic(key, detail, labels, axis, bits, options, source_rows, self.hosts)
                self.stats[f"diagnostic_{key}"] += 1
                self.examples.setdefault("diagnostic_"+key, {"offset":offset, "frame":self.frame_idx,
                                                               "axis":axis, "cut":detail["cut"], "low":detail["low"]})
            totals.update(tallies)
            self.charge["geometry_states"] += cells+1
            self.charge["pin_events"] += tallies["consistent"]*len(self.hosts)
            self.charge["positive_events"] += count
        expected = {
            "status":"COMPLETE", "tally":dict(totals), "hosts":dict(hosts),
            "useful":[[h,p,m,at[2],at[0],at[1]] for (h,p,m),at in sorted(useful.items())],
        }
        return expected, identity_hosts, checked

    def p2(self):
        seen, totals = set(), Counter()
        for axis in range(self.axis_count):
            pairs,bits,_,_,equations = axes_metadata(self.graph,self.base,axis)
            self.charge["first_axis_states"] += 1
            next_mask = 0
            # The receipt determines every processed descriptor. No first-stage mask menu is run.
            while self.trace.next_is("first_mask") and self.trace.rows[self.trace.index][1]["axis"] == axis:
                _, row = self.trace.take("first_mask")
                mask = row["mask"]
                assert type(mask) is int and mask == next_mask and mask < 1 << len(pairs)
                next_mask += 1
                assert row["source_rows"] == equations
                status = row["status"]
                assert status in {"ILLEGAL","DUPLICATE","NEW"}
                totals[status] += 1
                residuals = [((mask & coeff).bit_count() & 1) ^ rhs for coeff,rhs in row["source_rows"]]
                if status == "ILLEGAL":
                    assert any(residuals) and "labels" not in row
                    continue
                assert not any(residuals) and row["pairs"] == pairs
                physical = switch(self.base, axis, bits, mask)
                assert row["labels"] == physical
                word = tuple(physical[name] for name in self.graph["vertices"])
                assert (word in seen) == (status == "DUPLICATE")
                if word in seen:
                    continue
                seen.add(word)
                self.stats["P2_distinct_source_differences"] += len(graceful(self.graph,physical,self.checker))
                self.stats["P2_distinct_source_checks"] += 1
                first = {"axis":axis,"mask":mask,"labels":physical,"identity":digest(physical)}
                expected, _, positives = self.comparison("P2", physical, first)
                assert not positives
                _, close = self.trace.take("second_menu")
                assert close["first"] == first and close["result"] == expected
            assert next_mask == 1 << len(pairs), (axis,next_mask,pairs)
        visited = sum(totals.values())
        legal = totals["DUPLICATE"]+totals["NEW"]
        self.charge["first_mask_states"] += visited
        self.charge["new_source_events"] += len(seen)
        self.stats.update(P2_visited_first_masks=visited,P2_legal_first_occurrences=legal,P2_distinct_first_states=len(seen))
        return {"status":"COMPLETE_NONFINDING","mask_visits":visited,"legal_occurrences":legal,"distinct_states":len(seen)}

    def run(self, bindings, outcome):
        _, begin = self.trace.take("frozen_original")
        assert begin == {"event":"frozen_original", "case":self.case, "bindings":bindings}
        assert self.trace.take("attempt_start")[1] == {"event":"attempt_start","lane":"C"}
        tally = []
        for i, frame in enumerate(self.original["frames"]):
            self.set_frame(i, frame)
            _, row = self.trace.take("frame_start")
            assert row == {"event":"frame_start","index":i,"frame":frame}
            p1, identity, positives = self.comparison("P1", self.base, None)
            self.stats["P1_complete_frames"] += 1
            baseline = frame["baseline"]
            self.stats["known_baseline_hosts_checked"] += len(baseline)
            self.stats["unknown_baseline_hosts_preserved"] += len(frame["unknown_baseline_hosts"])
            assert all((host in identity) == flags["L"] for host,flags in baseline.items())
            adverse = frame["kind"] == "class_no_C"
            if adverse:
                assert set(baseline) == set(self.hosts) and all(not flags["C"] for flags in baseline.values())
            permitted = adverse and not p1["tally"]["positive"]
            _, gate = self.trace.take("P2_gate")
            assert gate == {"event":"P2_gate","frame":i,"P1":p1,"released":permitted}
            p2 = self.p2() if permitted else {"status":"UNVISITED"}
            self.stats["P2_released_frames"] += permitted
            self.stats["P2_unvisited_frames"] += not permitted
            checked = {"index":i,"kind":frame["kind"],"P1":p1,"P2":p2}
            assert self.trace.take("frame_finish")[1] == {"event":"frame_finish",**checked}
            self.receipts.append({"index":i,"kind":frame["kind"],"identity_L_hosts":sorted(identity),
                                  "first_positive_by_geometry":positives[:1],
                                  "baseline":baseline,"unknown_baseline_hosts":frame["unknown_baseline_hosts"]})
            tally.append(checked)
        _, terminal = self.trace.take("attempt_finish")
        assert self.trace.index == len(self.trace.rows)
        assert terminal == {"event":"attempt_finish","lane":"C",**outcome}
        assert outcome["status"] == "COMPLETE" and outcome["reason"] is None and outcome["tally"] == tally
        assert outcome["measurement"]["within_time"] is True and outcome["measurement"]["state_stack"] == []
        assert is_hex(outcome["measurement"]["digest"])
        c = self.charge
        states = c["geometry_states"]+c["first_axis_states"]+c["first_mask_states"]
        serialized = len(self.trace.rows)-3
        events = (1+len(tally)+serialized+2*states+c["pin_events"]+c["positive_events"]+c["new_source_events"])
        ops = (1_000_000+100_000*len(tally)+32768*serialized+4120*states+1024*c["pin_events"]
               +32768*c["positive_events"]+16384*c["new_source_events"])
        exact = {"states":states,"events":events,"ops":ops}
        assert all(outcome["measurement"][k] == n for k,n in exact.items()), (self.case,exact,outcome["measurement"])
        return exact


def capped(stats, names):
    for name in names:
        value = stats[name]
        assert type(value) in (int,float) and 0 <= value <= LIMITS[name], (name,value)


def case_receipt(case, original, values, journal, reading, checker):
    book, close = journal
    assert book == {"event":"book","case":case,**values}
    assert close["event"] == "sealed" and close["case"] == case
    folder = GROUP/case
    seal_raw = reading.read(folder/"SEAL.json")
    assert sha(seal_raw) == close["seal"]
    seal = json.loads(seal_raw)
    assert seal["case"] == case and set(seal["files"]) == FILES
    payloads = {}
    for name, meta in seal["files"].items():
        raw = reading.read(folder/name, LIMITS["raw"])
        assert meta == {"bytes":len(raw),"sha256":sha(raw)}
        payloads[name] = raw
    raw_bytes = sum(map(len,payloads.values()))+len(seal_raw)
    assert raw_bytes <= LIMITS["raw"]
    native, booked, controller = seal["native"], seal["booked"], close["controller_io"]
    for record in (native,booked):
        capped(record,("cpu","wall","read","write"))
        assert record["memory_limit"] == 1 << 30 and record["active_process_limit"] == 1
        assert 0 < record["peak_commit"] <= record["memory_limit"]
    capped(dict(raw=raw_bytes,**{k:booked[k]+controller[k] for k in ("read","write")}),("raw","read","write"))
    expected_booking = {**native, "cpu":native["cpu"]+1,"wall":native["wall"]+1,
                        "read":native["read"]+sum(map(len,payloads.values()))+MIB,"write":native["write"]+MIB}
    assert booked == expected_booking
    assert all(type(controller[k]) is int and 0 <= controller[k] <= 112*MIB for k in ("read","write"))
    assert 0 <= close["poll"]["booked_bytes"] <= 40*MIB
    scope = dict(target=original["digest"],**values,**{k:digest(original[k]) for k in ("logs","classes","frames")})
    assert scope["target"] == digest(original["target"])
    out = json.loads(payloads["OUTCOME.json"])
    run = CaseAudit(case,original,payloads["EVENTS.jsonl"],checker)
    job = out["lanes"]["C"]
    exact = run.run(scope,job)
    assert out["case"] == case and out["bindings"] == scope and out["counters"] == {"attempts":1,**exact}
    measure = job["measurement"]
    lane = out["lane_counters"]["C"]
    assert lane == {**out["counters"],"cpu":measure["cpu"],"wall":measure["wall"]}
    capped(lane,("cpu","wall","events","states","ops"))
    assert measure["cpu"] <= native["cpu"] and measure["wall"] <= native["wall"]
    pulse = json.loads(payloads["PULSE.json"])
    assert pulse["job"] == out["counters"] and pulse["mode"] is pulse["lane"] is pulse["used"] is None
    assert pulse["pending"] is None and pulse["prefix_stack"] == [] and pulse["candidate_digest"] is None
    return {"seal_sha256":close["seal"],"raw_bytes":raw_bytes,"charged":out["counters"],
            "status":job["status"],"native":native,"booked":booked,"controller_io":controller,
            "rows":len(run.trace.rows),"verified":dict(run.stats),"frames":run.receipts,"examples":run.examples}


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    output = SCRATCH/"AUDIT.json"
    assert not output.exists()
    native = Native()
    before = native.sample()
    from lcl.verify import verify_certificate
    reader = Reader()
    assert git_blob(reader.read(ROOT/"lcl/verify.py")) == CHECKER
    binding = {"freeze":FREEZE,"release":RELEASE}
    freeze_data = reader.read(DOC/"SOURCE_FREEZE.json")
    release_data = reader.read(DOC/"RELEASE.json")
    assert sha(freeze_data) == FREEZE and sha(release_data) == RELEASE
    freeze = json.loads(freeze_data)
    release = json.loads(release_data)
    assert release["group"] == freeze["group"] == GROUP.name and release["envelope"] == "I"
    assert release["status"] == "D1_EXECUTED_INDEPENDENTLY_REVIEWED" and release["cases"] == list(CASES)
    assert len(release["files"]) == 7 and release["files"]["SOURCE_FREEZE.json"] == FREEZE
    for name, saved in release["files"].items():
        assert Path(name).name == name
        if name != "SOURCE_FREEZE.json":
            assert sha(reader.read(DOC/name)) == saved, name
    for name, saved in freeze["environment"]["sources"].items():
        p = (ROOT/name).resolve()
        assert p.is_relative_to(ROOT) and sha(reader.read(p)) == saved, name
    roster_data = reader.read(DOC/"FROZEN_ROSTER.json")
    assert sha(roster_data) == ROSTER
    roster = json.loads(roster_data)
    assert list(roster) == list(CASES)
    journal_data = reader.read(GROUP/"JOURNAL.jsonl")
    journal = [json.loads(row) for row in journal_data.splitlines()]
    assert len(journal) == 2*len(CASES)
    reports = {case:case_receipt(case,roster[case],binding,journal[2*i:2*i+2],reader,verify_certificate)
               for i,case in enumerate(CASES)}
    verified, charged = Counter(), Counter()
    for r in reports.values():
        charged.update(r["charged"])
        verified.update(r["verified"])
        verified.update(raw_bytes=r["raw_bytes"],rows=r["rows"])
    assert all(charged[k] <= len(CASES)*LIMITS[k] for k in ("events","states","ops"))
    assert charged["attempts"] == len(CASES) and verified["raw_bytes"] <= len(CASES)*LIMITS["raw"]
    assert verified["P1_complete_frames"] == 11 and verified["P2_released_frames"]+verified["P2_unvisited_frames"] == 11
    assert verified["known_baseline_hosts_checked"] == 22 and verified["unknown_baseline_hosts_preserved"] == 4
    source_sha = sha(reader.read(Path(__file__)))
    receipt = {"status":"PASS_RETAINED_SCOPE","binding":binding,"reports":reports,
               "roster_sha256":ROSTER,"checker_git_blob":CHECKER,"script_sha256":source_sha,
               "journal_sha256":sha(journal_data),"verified":verified,"charged":charged,
               "scope":"Sealed retained receipts, literal named witnesses and explicitly stored diagnostic provenance. "
                       "No source/candidate traversal, elimination replay, axis digest recomputation or independent search exhaustion.",
               "native_start":before,"native_before_output":native.sample(),"logical_input_bytes":reader.total}
    data = encode(receipt)
    assert len(data) <= 1*MIB
    with output.open("xb") as stream:
        assert stream.write(data) == len(data)
    print(json.dumps({"receipt_bytes":len(data),"receipt_sha256":sha(data),"script_sha256":source_sha,
                      "verified":verified,"charged":charged,"logical":reader.total,
                      "native_before":before,"native_after":native.sample(),
                      "examples":{case:{k:v for k,v in report["examples"].items() if not k.startswith("diagnostic_")}
                                  for case,report in reports.items()},
                      "by_case":{case:{**report["verified"],"charged":report["charged"]}
                                 for case,report in reports.items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
