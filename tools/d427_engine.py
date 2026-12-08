"""D427 scoped role metering and geometry primitives."""
from dataclasses import dataclass, field
from hashlib import sha256
import json

from d423_inputs import core_path, sweeps
from d427_inputs import assert_no_historical_overlap
import d427_fixed as fixed
from lcl.verify import verify_certificate


class Cap(Exception):
    pass


@dataclass
class Meter:
    op_limit: int
    state_limit: int
    pause: object = None
    parent: object = None
    ops: int = 0
    states: int = 0
    cursor: dict = field(default_factory=dict)

    def charge(self, work, states=0):
        if self.pause is not None and self.pause.exists():
            raise Cap("native interruption")
        if self.ops + work > self.op_limit:
            raise Cap("primitive transitions")
        if self.states + states > self.state_limit:
            raise Cap("cumulative state visits")
        if self.parent is not None:
            self.parent.charge(work, states)
        self.ops += work
        self.states += states

    tick = charge

    def child(self, ops, states):
        return Meter(ops, states, parent=self)

    def report(self):
        return dict(ops=self.ops, states=self.states)


def ensure(ok, reason):
    if not ok:
        raise ValueError(reason)


def signature(g):
    return tuple(sorted(g.items()))


def identity(g):
    raw = json.dumps(g, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return sha256(raw).hexdigest()


def rooted(row):
    B, w = row["B"], row["w"]
    links = {v: [] for v in B["vertices"]}
    for u, v in B["edges"]:
        links[u].append(v)
        links[v].append(u)
    owners = {part["root"]: part["host"] for part in row["components"]}
    out = []

    def enter(parent, v, root, side):
        out.append((parent, v, root, side))
        for z in sorted(links[v]):
            if z != parent:
                enter(v, z, root, side)

    ensure(set(links[w]) == set(owners), "Missing or extra actual branch port")
    for root in sorted(owners):
        enter(w, root, root, owners[root])
    return out


def source_capacity(a, b, labels, weights, pending):
    must_place = must_pay = 0
    for d in range(1, b + 1):
        available = sum(0 <= x <= b and not labels & (1 << x) for x in (a - d, a + d))
        if weights & (1 << d):
            must_place += available
        else:
            must_place += max(0, available - 1)
            must_pay += available == 0
    return must_place <= pending and must_pay <= pending


def verify(row, witness, charge):
    charge(128 * (len(row["original"]["vertices"]) + 1) ** 2)
    ensure(verify_certificate(row["Q"], witness["source"])["valid"], "Independent quotient checker rejected witness")
    ensure(verify_certificate(row["original"], witness["target"])["valid"], "Independent original checker rejected witness")



def source_bank(row, meter):
    B, Q, w = (row[k] for k in ("B", "Q", "w"))
    b = len(Q["edges"])
    bank, seen = [], set()
    counts = dict(complete=0, duplicates=0, roots=0)
    status, reason = "EXHAUSTED", None

    def retain(labels, method):
        meter.charge(144 * (b + 1) ** 2)
        key = signature(labels)
        if key in seen:
            counts["duplicates"] += 1
            return False
        if fixed.prepare(row, labels, meter.charge)["status"] != "READY":
            return False
        exact = assert_no_historical_overlap(row, "S", labels)
        bank.append(dict(g=dict(labels), digest=identity(labels), method=method, prior_scope=exact))
        seen.add(key)
        return len(bank) == 2

    try:
        meter.charge(128 * (b + 1) ** 2)
        path = rooted(row)
        assert_no_historical_overlap(row, "S")
        for graph, method in ((B, "D290_ROOT_ZERO_B"), (Q, "D290_QUOTIENT")):
            if core_path(graph) is None:
                continue
            end = len(graph["edges"])
            for offer in sweeps(graph, meter):
                old = offer["labels"]
                if method == "D290_ROOT_ZERO_B" and old[w] not in (0, end):
                    continue
                if (method == "D290_ROOT_ZERO_B" and old[w] != 0) or (method == "D290_QUOTIENT" and old[w] > b // 2):
                    old = {v: end - x for v, x in old.items()}
                if retain({v: old[v] for v in B["vertices"]}, method):
                    return dict(status="SUPPLIED_TWO", bank=bank, counts=counts,
                                reason=None, cursor=None, **meter.report())

        labels = {}

        def visit(index, occupied, weights):
            meter.cursor = dict(a=labels[w], depth=index, prefix=dict(labels))
            meter.charge(32 * (b + 1), 1)
            if not source_capacity(labels[w], b, occupied, weights, len(path) - index):
                return False
            if index == len(path):
                counts["complete"] += 1
                return retain(labels, "PARTIAL_SOURCE_DFS")
            parent, name, _, _ = path[index]
            for x in range(b + 1):
                meter.cursor = dict(a=labels[w], depth=index, prefix=dict(labels), next_rank=x)
                meter.charge(24)
                d = abs(labels[parent] - x)
                if occupied & (1 << x) or weights & (1 << d):
                    continue
                labels[name] = x
                if visit(index + 1, occupied | (1 << x), weights | (1 << d)):
                    return True
                del labels[name]
            return False

        for a in range(min(b // 2, len(path)) + 1):
            meter.charge(32)
            counts["roots"] += 1
            labels[w] = a
            if visit(0, 1 << a, 0):
                status = "SUPPLIED_TWO"
                break
    except Cap as err:
        status, reason = "INCOMPLETE", str(err)
    return dict(status=status, bank=bank, counts=counts, reason=reason,
                cursor=meter.cursor if reason else None, **meter.report())



def fixed_bank(row, bank, role_meter, seal_frame):
    results, positive = [], False
    for source in bank:
        meter = role_meter.child(100_000_000, 1_000_000)
        g = source["g"]
        queued, records, omitted = [], [], []
        status, reason = "COMPLETE", None
        try:
            meter.charge(128 * (len(row["original"]["vertices"]) + 1) ** 2)
            assert_no_historical_overlap(row, "F", g)
            assert_no_historical_overlap(row, "J", g)
            model = fixed.prepare(row, g, meter.charge)
            ensure(model["status"] == "READY", "Sealed source-only geometry lost completion")
            for c in range(1, len(row["original"]["edges"]) + 1):
                meter.cursor = dict(c=c, stage="ANCHORS")
                cut = fixed.cut_context(model, c, meter.charge)
                meter.charge(24)
                if not cut["anchors"]:
                    omitted.append(c)
                queued.extend((c, A, cut) for A in cut["anchors"])
            ensure(len(queued) <= 48, "Fixed menu exceeded packet")
            for c, A, cut in queued:
                meter.cursor = dict(c=c, A=A, stage="FRAME")
                frame = meter.child(5_000_000, 50_000)
                progress, scope = {}, None
                try:
                    frame.charge(640 * (len(row["original"]["vertices"]) + 1) ** 2)
                    scope = {lane: assert_no_historical_overlap(row, lane, g, dict(c=c, A=A))
                             for lane in ("F", "J")}
                    result = fixed.solve_frame(cut, A, frame.charge, progress=progress)
                except Cap as err:
                    result = dict(progress, cap=str(err))
                    for lane in ("F", "J"):
                        if result.get(lane, "UNENTERED") in ("PENDING", "UNENTERED"):
                            result[lane] = "INCOMPLETE"
                    status, reason = "INCOMPLETE", str(err)
                for witness in (result.get("F_positive"), result.get("J_positive")):
                    if witness:
                        verify(row, witness, lambda *_: None)
                        positive = True
                entry = dict(c=c, A=A, result=result, prior_scope=scope, **frame.report())
                records.append(entry)
                seal_frame(source["digest"], entry)
                if reason == "native interruption" or meter.ops >= meter.op_limit or meter.states >= meter.state_limit:
                    break
        except Cap as err:
            status, reason = "INCOMPLETE", str(err)
        results.append(dict(digest=source["digest"], status=status, reason=reason, records=records,
                            anchors_empty=omitted, registered=len(queued), entered=len(records),
                            cursor=meter.cursor if reason else None, **meter.report()))
    return results, positive



def adaptive(row, meter, source, fixed_records):
    w, m = row["w"], len(row["original"]["edges"])
    b = m - 1
    u, v = row["hosts"]
    g, f, orientation = {}, {}, {}
    counts = dict(configurations=0, completed_configurations=0, duplicate_geometry=0,
                  excluded_S=0, source_feasible_placements=0)
    known = {signature(item["g"]): record for item, record in zip(source, fixed_records)}
    undecided_fixed = set()
    geometries, seen, witness = [], set(), None

    def visit(index, x_mask, d_mask, y_mask, c, A):
        nonlocal witness
        meter.cursor = dict(a=g[w], c=c, A=A, g=dict(g), target=dict(f), depth=index)
        meter.charge(32 * (b + 1), 1)
        if not source_capacity(g[w], b, x_mask, d_mask, len(path) - index):
            return False
        if index == len(path):
            meter.charge(144 * (m + 1) ** 2)
            model = fixed.prepare(row, g, meter.charge)
            if model["status"] != "READY":
                return False
            cut = fixed.cut_context(model, c, meter.charge)
            if A not in cut["anchors"] or not cut["top_two"]["J"]:
                return False
            sig = signature(g)
            if sig in known:
                meter.charge(72 + 8 * len(known[sig]["records"]))
                prior_frame = next((entry["result"] for entry in known[sig]["records"]
                                    if entry["c"] == c and entry["A"] == A), None)
                if prior_frame and prior_frame.get("J") in {"EXHAUSTED", "POSITIVE", "INHERITED_F"}:
                    counts["excluded_S"] += 1
                    return False
                cursor = (prior_frame or {}).get("cursor")
                if cursor:
                    full = tuple(orientation[root] for root in sorted(orientation))
                    prefix = tuple(cursor["choices"])
                    if cursor["action"] == "orientation_candidate":
                        prefix += (cursor["candidate"],)
                    if full[:len(prefix)] < prefix:
                        counts["excluded_S"] += 1
                        return False
                undecided_fixed.add((identity(g), c, A))
            prior = assert_no_historical_overlap(row, "A", g, dict(c=c, A=A))
            counts["source_feasible_placements"] += 1
            if sig not in seen and sig not in known:
                seen.add(sig)
                geometries.append(dict(g=dict(g), digest=identity(g), c=c, A=A, prior_scope=prior))
            else:
                counts["duplicate_geometry"] += 1
            candidate = fixed.finish(row, g, c, A, f, meter.charge, prepared=model)
            if candidate:
                verify(row, candidate, meter.charge)
                witness = dict(candidate, g=dict(g), c=c, A=A,
                               orientation=dict(orientation), prior_scope=prior)
                return True
            if len(seen) == 8:
                raise Cap("adaptive geometry ceiling after the eighth geometry")
            return False

        parent, name, root, host = path[index]
        for x in range(b + 1):
            meter.cursor = dict(a=g[w], c=c, A=A, g=dict(g), target=dict(f), depth=index, next_rank=x)
            meter.charge(24)
            d = abs(x - g[parent])
            if x_mask & (1 << x) or d_mask & (1 << d):
                continue
            shift = d + (d >= c)
            direction = shift if x > g[parent] else -shift
            offered = (-1, 1) if parent == w else (orientation[root],)
            for sign in offered:
                meter.cursor["sign"] = sign
                meter.charge(32)
                y = f[host if parent == w else parent] + sign * direction
                if not 0 <= y <= m or y_mask & (1 << y):
                    continue
                if parent == w:
                    orientation[root] = sign
                g[name], f[name] = x, y
                if visit(index + 1, x_mask | (1 << x), d_mask | (1 << d), y_mask | (1 << y), c, A):
                    return True
                del g[name], f[name]
                if parent == w:
                    del orientation[root]
        return False

    try:
        meter.charge(144 * (m + 1) ** 2)
        path = rooted(row)
        pre_scope = assert_no_historical_overlap(row, "A")
        for a in range(min(b // 2, len(path)) + 1):
            g[w] = a
            for c in range(1, m + 1):
                if c >= m - 1 and a != 0:
                    continue
                for A in range(m-c+1):
                    meter.cursor = dict(a=a, c=c, A=A, depth=0)
                    meter.charge(36)
                    if counts["configurations"] >= 15_000:
                        raise Cap("adaptive configuration entries")
                    counts["configurations"] += 1
                    f[u], f[v] = A, A+c
                    if visit(0, 1 << a, 0, (1 << A) | (1 << (A+c)), c, A):
                        return dict(status="POSITIVE", witness=witness, counts=counts, geometries=geometries,
                                    cursor=None, prior_scope=pre_scope, entered_undecided_S=sorted(undecided_fixed), **meter.report())
                    counts["completed_configurations"] += 1
        status = "EXHAUSTED_EXCLUDING_S" if known else "EXHAUSTED"
        return dict(status=status, counts=counts, geometries=geometries, witness=None, cursor=None,
                    entered_undecided_S=sorted(undecided_fixed), **meter.report())
    except Cap as err:
        return dict(status="INCOMPLETE", counts=counts, geometries=geometries, witness=None,
                    reason=str(err), cursor=meter.cursor,
                    entered_undecided_S=sorted(undecided_fixed), **meter.report())


def execute(row, role_meter, seal_source, seal_frame=lambda *_: None, fixture=None):
    limits = fixture or {}
    S = source_bank(row, role_meter.child(limits.get("source_ops", 100_000_000), 2_000_000))
    seal_source(S)
    FJ, positive = fixed_bank(row, S["bank"], role_meter, seal_frame)
    A = (dict(status="UNENTERED_FIXED_POSITIVE", ops=0, states=0) if positive else
         adaptive(row, role_meter.child(limits.get("adaptive_ops", 150_000_000), 3_000_000), S["bank"], FJ))
    return dict(S=S, FJ=FJ, A=A, key=row["key"], **role_meter.report())


