"""D364 retained-record audit. Imports no project or candidate evaluator."""

from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
from io import BytesIO
import json
from math import comb, factorial, perm, prod
from pathlib import Path, PurePosixPath
import re
import sys
from zipfile import ZipFile
from zlib import crc32


HERE = Path(__file__).resolve().parent
FLAGS = (
    "odd_and_aggregate_odd", "odd_but_aggregate_even", "graded_rescue",
    "graded_but_aggregate_zero", "positive_all_individual_graded_zero",
    "zero_count", "invalid_frame",
)
STREAMS = {"trace.jsonl", "fibers.jsonl", "witnesses.jsonl"}


def need(holds, message):
    if not holds:
        raise ValueError(message)


def json_object(entries):
    result = {}
    for key, value in entries:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def json_constant(value):
    raise ValueError("nonfinite JSON constant " + value)


def decode(data):
    return json.loads(data, object_pairs_hook=json_object, parse_constant=json_constant)


def records(stream, limit):
    while line := stream.readline(limit + 1):
        need(len(line) <= limit and line.endswith(b"\n"), "oversized or unsealed row")
        yield decode(line)


def plain_int(value):
    return type(value) is int


def digest(data):
    return sha256(data).hexdigest()


def identity(stream):
    sha = sha256()
    size = crc = 0
    while data := stream.read(65536):
        size += len(data)
        crc = crc32(data, crc)
        sha.update(data)
    return size, sha.hexdigest(), crc


class Archive:
    def __init__(self, index_path, stack):
        self.index_sha256 = digest(index_path.read_bytes())
        document = decode(index_path.read_bytes())
        self.members = {}
        self.parts = []
        self.scratch = document["scratch"]
        need(document["schema"] == 1 and re.fullmatch(r"d364-\d{8}-r[1-9]\d*", self.scratch)
             and index_path.name == f"SCIENCE_{self.scratch.split('-')[-1].upper()}_RAW_INDEX.json",
             "wrong science archive scope")
        need(type(document["archives"]) is list and document["archives"], "empty science archive")
        for number, part in enumerate(document["archives"], 1):
            prefix = index_path.name.removesuffix("_INDEX.json")
            need(part["path"] == f"{prefix}_{number:02d}.zip", "unexpected archive part name")
            path = index_path.parent / part["path"]
            need(path.resolve() == path, "indirect archive part")
            with path.open("rb") as stream:
                size, sha, _ = identity(stream)
            need(0 < size <= 32 << 20 and (size, sha) == (part["bytes"], part["sha256"]),
                 "archive part byte identity")
            archive = stack.enter_context(ZipFile(path))
            entries = part["members"]
            need(archive.namelist() == [i["path"] for i in entries], "archive member inventory")
            for info, item in zip(archive.infolist(), entries, strict=True):
                name = info.filename
                member = PurePosixPath(name)
                need(not info.is_dir() and not member.is_absolute() and "\\" not in name
                     and ".." not in member.parts and name == member.as_posix()
                     and name not in self.members, "unbound or duplicate archive member")
                need((info.file_size, info.CRC) == (item["bytes"], item["crc32"]),
                     "archive member size or CRC")
                with archive.open(info) as stream:
                    measured = identity(stream)
                need(measured == (item["bytes"], item["sha256"], item["crc32"]),
                     "archive member byte identity")
                self.members[name] = archive, item
            self.parts.append({"path": path.name, "bytes": size, "sha256": sha})

    def open(self, name):
        archive, _ = self.members[name]
        return archive.open(name)

    def get(self, name):
        _, item = self.members[name]
        need(item["bytes"] <= 2 << 20, "oversized metadata record")
        with self.open(name) as stream:
            return decode(stream.read())


def literal_graph(profile):
    spine = [f"s:{i}" for i in range(len(profile))]
    vertices = []
    roles = {v: {"kind": "spine", "section": i} for i, v in enumerate(spine)}
    edges = [[u, v] for u, v in zip(spine, spine[1:])]
    for i, section in enumerate(profile):
        vertices.append(spine[i])
        for j, quota in enumerate(section):
            branch = f"b:{i}:{j}"
            vertices.append(branch)
            edges.append([spine[i], branch])
            roles[branch] = {"kind": "branch", "section": i, "branch": j}
            for k in range(quota):
                leaf = f"l:{i}:{j}:{k}"
                vertices.append(leaf)
                edges.append([branch, leaf])
                roles[leaf] = {"kind": "leaf", "section": i, "branch": j, "leaf": k}
    return {"schema_version": 1, "profile": profile, "vertices": vertices, "edges": edges,
            "spine": spine, "roles": roles}


def graph_digest(graph):
    canonical = {key: graph[key] for key in ("profile", "spine", "roles")}
    canonical["vertices"] = sorted(graph["vertices"])
    canonical["edges"] = sorted(sorted(e) for e in graph["edges"])
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return digest(encoded.encode("utf-8"))


def physical(case_id, profile):
    need(type(profile) is list and bool(profile) and all(type(s) is list for s in profile)
         and all(plain_int(q) and q >= 0 for section in profile for q in section), "physical profile")
    graph = literal_graph(profile)
    reversal = literal_graph(profile[::-1])
    transport = {}
    for vertex, role in graph["roles"].items():
        tokens = vertex.split(":")
        tokens[1] = str(len(profile) - 1 - role["section"])
        transport[vertex] = ":".join(tokens)
    need(set(transport.values()) == set(reversal["vertices"])
         and {frozenset(transport[v] for v in edge) for edge in graph["edges"]}
         == set(map(frozenset, reversal["edges"])), "literal reversal")
    neighbors = {v: set() for v in graph["vertices"]}
    for u, v in graph["edges"]:
        neighbors[u].add(v)
        neighbors[v].add(u)
    core = sorted(v for v, adjacent in neighbors.items() if len(adjacent) > 1)
    core_set = set(core)
    core_edges = sorted(sorted(e) for e in graph["edges"] if set(e) <= core_set)
    path_set = {u for u in core if len(neighbors[u] & core_set) > 1}
    ends = sorted(u for u in path_set if len(neighbors[u] & path_set) <= 1)
    need(bool(ends), "missing path end")
    path, cursor = [], ends[0]
    while cursor is not None:
        path.append(cursor)
        later = (neighbors[cursor] & path_set) - set(path)
        need(len(later) <= 1, "nonlinear actual path")
        cursor = next(iter(later), None)
    need(set(path) == path_set, "induced path incomplete")
    leaves = {u: sorted(neighbors[u] - core_set) for u in core}
    quotas = {u: len(ends) for u, ends in leaves.items()}
    physical_groups = {}
    for u in sorted(core_set - path_set):
        adjacent = neighbors[u] & core_set
        need(len(adjacent) == 1 and adjacent <= path_set and quotas[u] > 0, "invalid off-path center")
        physical_groups.setdefault((next(iter(adjacent)), quotas[u]), []).append(u)
    groups = [{"parent": u, "quota": q, "centers": members}
              for (u, q), members in sorted(physical_groups.items())]
    n, k = len(neighbors), len(core)
    total = k * perm(n - 1, k - 1)
    divisor = prod(factorial(len(g["centers"])) for g in groups)
    need(total % divisor == 0 and sum(quotas.values()) == n - k, "registration count")
    expected = {"id": case_id, "profile": profile, "original": graph, "reversal": reversal,
                "original_sha256": graph_digest(graph), "reversal_sha256": graph_digest(reversal),
                "reversal_map": transport, "core": core, "core_edges": core_edges, "path": path,
                "groups": groups, "quotas": quotas, "pins": perm(n, len(path)),
                "placements": total // divisor, "raw_placements": total}
    return expected, leaves


def pin_rank(n, coords):
    need(type(coords) is list and len(set(coords)) == len(coords)
         and all(plain_int(x) and 0 <= x < n for x in coords), "path coordinate injection")
    rank = 1
    for index, x in enumerate(coords):
        smaller = x - sum(y < x for y in coords[:index])
        rank += smaller * perm(n - index - 1, len(coords) - index - 1)
    return rank


def unrank_pin(n, width, ordinal):
    """Decode one retained incomplete-boundary pin without enumerating any pins."""
    need(1 <= ordinal <= perm(n, width), "incomplete boundary beyond menu")
    labels = list(range(n))
    result = []
    zero_rank = ordinal - 1
    for i in range(width):
        choice, zero_rank = divmod(zero_rank, perm(n - i - 1, width - i - 1))
        result.append(labels.pop(choice))
    return result


def select_groups(size, widths):
    count = 1
    for width in widths:
        if size < width:
            return 0
        count *= comb(size, width)
        size -= width
    return count


def fiber_capacity(n, pin, groups):
    widths = [len(g["centers"]) for g in groups]
    size = n - len(pin)
    total = select_groups(size, widths)
    return total if 0 in pin else total - select_groups(size - 1, widths)


def fiber_rank(n, pin, h, groups):
    """Rank only a recorded h. Count lex-smaller coordinate subsets analytically.

    Each group contributes an increasing subset. At any observed coordinate,
    the number of remaining subsets whose first choice precedes that coordinate
    is the difference of two binomial coefficients. Later groups contribute
    independent cardinality factors on the reduced numerical alphabet.
    Subtract choices omitting zero while zero is still available.
    """
    available = set(range(n)) - set(pin)
    rank = 1
    for family, group in enumerate(groups):
        members = group["centers"]
        subsequent = [len(g["centers"]) for g in groups[family + 1:]]
        previous = -1
        for i, v in enumerate(members):
            x = h[v]
            need(previous < x and x in available, "noncanonical group coordinate order")
            width = len(members) - i
            above = sum(y > previous for y in available)
            at_least_x = sum(y >= x for y in available)
            after_current = len(available) - width
            rank += (comb(above, width) - comb(at_least_x, width)) * select_groups(after_current, subsequent)
            if 0 in available:
                omitted = int(previous < 0)
                at_least_omitting = at_least_x - int(x == 0)
                rank -= (comb(above - omitted, width) - comb(at_least_omitting, width)
                         ) * select_groups(after_current - 1, subsequent)
            available.remove(x)
            previous = x
    need(0 not in available, "omitted zero in normalized core")
    return rank


def valid_counts(values, length, capacity):
    need(type(values) is list and len(values) == length
         and all(plain_int(x) and x >= 0 for x in values) and sum(values) <= capacity, "grade count schema")


def check_fiber(row, case, n, coords, index, local, word_bound):
    need(type(row) is list and len(row) == 5 and all(plain_int(v) for v in row[:2])
         and row[:2] == [index, local], "fiber ordinal")
    _, _, tag, labels, counts = row
    core = case["core"]
    need(type(labels) is list and len(labels) == len(core)
         and all(plain_int(x) and 0 <= x < n for x in labels)
         and len(set(labels)) == len(core) and 0 in labels, "fiber coordinates")
    h = dict(zip(core, labels, strict=True))
    need([h[v] for v in case["path"]] == coords, "fiber does not extend path pin")
    need(fiber_rank(n, coords, h, case["groups"]) == local, "fiber canonical lexicographic rank")
    fixed = [abs(h[u] - h[v]) for u, v in case["core_edges"]]
    if len(set(fixed)) != len(fixed):
        need(tag == "R" and counts is None, "duplicate core differences classification")
        return h, None
    need(tag == "F", "admissible fiber classification")
    valid_counts(counts, n - len(core) + 1, word_bound)
    return h, counts


def literal_certificate(graph, labels):
    n = len(graph["vertices"])
    need(type(labels) is dict and set(labels) == set(graph["vertices"])
         and all(plain_int(v) for v in labels.values()) and set(labels.values()) == set(range(n)),
         "literal label inventory")
    differences = sorted(abs(labels[u] - labels[v]) for u, v in graph["edges"])
    need(differences == list(range(1, n)), "literal edge difference inventory")


def check_item(item, case, leaves, expected):
    fields = {"ordinal", "h", "free", "counts", "grade", "word", "labels", "reversal_labels"}
    need(type(item) is dict and set(item) == fields, "witness item schema")
    local, h, counts, degree = expected
    need(plain_int(item["ordinal"]) and item["ordinal"] == local, "witness fiber source ordinal")
    need(type(item["h"]) is dict and all(plain_int(x) for x in item["h"].values())
         and item["h"] == h, "witness core coordinates")
    valid_counts(item["counts"], len(counts), sum(counts))
    need(item["counts"] == counts, "witness fiber count identity")
    need(plain_int(item["grade"]) and item["grade"] == degree and counts[degree] > 0, "witness grade role")
    n = len(case["original"]["vertices"])
    free = sorted(set(range(n)) - set(h.values()))
    need(item["free"] == free and all(plain_int(x) for x in item["free"]), "witness free labels")
    word = item["word"]
    need(type(word) is list and len(word) == len(free)
         and all(type(u) is str and u in h for u in word), "witness physical host word")
    need(Counter(word) == Counter({u: len(names) for u, names in leaves.items() if names}), "witness host quotas")
    grade = sum(h[u] > 0 and x > h[u] for x, u in zip(free, word, strict=True))
    need(grade == degree, "witness literal grade")
    expected_labels = dict(h)
    for u, names in leaves.items():
        labels = [x for x, recipient in zip(free, word, strict=True) if recipient == u]
        expected_labels.update(zip(names, labels, strict=True))
    original, reverse = item["labels"], item["reversal_labels"]
    literal_certificate(case["original"], original)
    need(original == expected_labels, "witness literal label transport from host word")
    literal_certificate(case["reversal"], reverse)
    need(reverse == {case["reversal_map"][u]: x for u, x in original.items()}, "witness literal reversal")


def roles(index, coords, mask, totals, odd_fibers, contributors, first_positive, invalid):
    positive = any(totals)
    odd = bool(sum(totals) % 2)
    bits = (bool(odd_fibers) and odd, bool(odd_fibers) and not odd, bool(mask) and not odd,
            bool(contributors) and not mask, positive and not contributors, not positive and not invalid,
            invalid)
    wanted = {}
    if bits[0]:
        wanted[FLAGS[0]] = odd_fibers[:1]
    if bits[1]:
        wanted[FLAGS[1]] = odd_fibers[:2]
    if bits[2]:
        wanted[FLAGS[2]] = [contributors[r][-1] for r, total in enumerate(totals) if total & 1][:2]
    if bits[3]:
        wanted[FLAGS[3]] = contributors[min(contributors)][:2]
    if bits[4]:
        wanted[FLAGS[4]] = [first_positive, first_positive]
    for flag, items in wanted.items():
        need(len(items) == (1 if flag == FLAGS[0] else 2), "incorrect cancellation role cardinality")
    return bits, {flag: (index, coords, mask, items) for flag, items in wanted.items()}


def audit_streams(case, leaves, terminal, streams):
    n = len(case["original"]["vertices"])
    length = n - len(case["core"]) + 1
    status = terminal["status"]
    need(status in {"PROVISIONAL", "INCOMPLETE"}, "retained terminal mode")
    width = len(case["path"])
    words_max = factorial(length - 1) // prod(factorial(q) for q in case["quotas"].values())
    fibers = iter(records(streams["fibers.jsonl"], 256))
    completed = placements = admissible = extra = 0
    expected_witnesses = {}
    categories = dict.fromkeys(FLAGS, 0)
    allocation_counts = [0] * length
    odd_fiber_count = graded_fiber_count = positive_fiber_count = 0
    for index, row in enumerate(records(streams["trace.jsonl"], 256), 1):
        need(type(row) is list and len(row) == 8, "pin row shape")
        ordinal, coords, invalid, count, usable, totals, mask, bits = row
        need(plain_int(ordinal) and index == ordinal and len(coords) == width
             and pin_rank(n, coords) == index, "pin ordinal or lexicographic rank")
        capacity = fiber_capacity(n, coords, case["groups"])
        invalid_path = len({abs(x-y) for x, y in zip(coords, coords[1:])}) < width-1
        need(type(invalid) is bool and invalid == invalid_path and plain_int(count) and count == capacity,
             "pin status or canonical fiber capacity")
        found = 0
        independently_added = [0] * length
        first_positive = None
        contributors, odd_fibers = {}, []
        for local in range(1, capacity + 1):
            fiber_row = next(fibers, None)
            need(fiber_row is not None, "completed pin missing its fiber row")
            h, counts = check_fiber(fiber_row, case, n, coords, index, local, words_max)
            if counts is None:
                continue
            found += 1
            for i, value in enumerate(counts):
                independently_added[i] += value
            if any(counts):
                positive_fiber_count += 1
                if first_positive is None:
                    degree = next(i for i, value in enumerate(counts) if value)
                    first_positive = (local, h, counts, degree)
            grades = [i for i, value in enumerate(counts) if value % 2]
            graded_fiber_count += bool(grades)
            if len(grades) % 2:
                odd_fiber_count += 1
                if len(odd_fibers) < 2:
                    odd_fibers.append((local, h, counts, grades[0]))
            for degree in grades:
                item = (local, h, counts, degree)
                collected = contributors.setdefault(degree, [])
                if len(collected) < 3:
                    collected.append(item)
                else:
                    collected[-1] = item
        valid_counts(totals, length, words_max * capacity)
        need(plain_int(usable) and usable == found and totals == independently_added, "pin aggregate count")
        calculated_mask = sum((value % 2) << i for i, value in enumerate(independently_added))
        need(plain_int(mask) and mask == calculated_mask, "pin aggregate parity mask")
        flags, wanted = roles(index, coords, mask, totals, odd_fibers, contributors, first_positive, invalid)
        need(plain_int(bits) and bits == sum(flag << i for i, flag in enumerate(flags)), "overlapping pin categories")
        for flag, value in zip(FLAGS, flags, strict=True):
            categories[flag] += value
        for flag in wanted:
            expected_witnesses.setdefault(flag, wanted[flag])
        for i, value in enumerate(totals):
            allocation_counts[i] += value
        completed += 1
        placements += count
        admissible += usable

    unjoined = next(fibers, None)
    boundary = None
    if unjoined is not None:
        need(status == "INCOMPLETE", "unjoined fiber in complete result")
        boundary = unrank_pin(n, width, completed + 1)
        capacity = fiber_capacity(n, boundary, case["groups"])
        while unjoined is not None:
            extra += 1
            need(extra <= capacity, "unjoined fibers beyond one next pin")
            check_fiber(unjoined, case, n, boundary, completed + 1, extra, words_max)
            unjoined = next(fibers, None)

    expected_order = list(expected_witnesses)
    witnessed_flags = []
    checked_items = 0
    for group in records(streams["witnesses.jsonl"], 16 << 10):
        need(type(group) is dict and set(group) == {"pin_ordinal", "pin", "flag", "aggregate_mask", "items"},
             "witness group shape")
        flag = group["flag"]
        position = len(witnessed_flags)
        need(position < len(expected_order) and flag == expected_order[position], "witness first category order")
        index, coords, mask, wanted = expected_witnesses[flag]
        need(plain_int(group["pin_ordinal"]) and group["pin_ordinal"] == index
             and type(group["pin"]) is list and all(plain_int(x) for x in group["pin"])
             and group["pin"] == coords
             and plain_int(group["aggregate_mask"]) and group["aggregate_mask"] == mask, "witness first pin binding")
        items = group["items"]
        need(type(items) is list and len(items) == len(wanted), "witness cancellation pair size")
        for item, role in zip(items, wanted, strict=True):
            check_item(item, case, leaves, role)
            checked_items += 1
        if flag == FLAGS[4]:
            need(items[0]["word"] < items[1]["word"], "within-fiber pair must contain distinct ordered host words")
        witnessed_flags.append(flag)

    missing = expected_order[len(witnessed_flags):]
    need(not missing or status == "INCOMPLETE" and all(expected_witnesses[f][0] == completed for f in missing),
         "missing category first witness before terminal boundary")
    need(0 <= completed <= case["pins"] and placements + extra <= case["placements"], "menu accounting")
    summary = {"pins_completed": completed, "placements": placements, "admissible": admissible,
               "witnesses": len(witnessed_flags), "categories": categories}
    if status == "PROVISIONAL":
        need(completed == case["pins"] and placements == case["placements"] and not extra,
             "provisional completion must cover complete menus")
    if status == "PROVISIONAL" or "summary" in terminal:
        need(terminal["summary"] == summary, "terminal summary disagreement")
    return summary | {"status": status, "unjoined_fibers": extra, "partial_pin": boundary,
                      "first_flags": witnessed_flags, "missing_boundary_flags": missing,
                      "witness_items": checked_items, "exact_grade_totals_completed_pins": allocation_counts,
                      "odd_fibers": odd_fiber_count, "graded_fibers": graded_fiber_count,
                      "positive_fibers": positive_fiber_count,
                      "pins_without_complete_row": case["pins"] - completed,
                      "placements_without_completed_pin": case["placements"] - placements,
                      "unrecorded_fibers": case["placements"] - placements - extra}


def registered(profiles, registration):
    ids = [f"case-{i:02d}" for i in range(1, 5)]
    need(profiles["task"] == registration["task"] == "D364"
         and [row["id"] for row in registration["originals"]] == ids, "registered scope")
    checked = []
    for i, case_id in enumerate(ids):
        case, leaves = physical(case_id, profiles["profiles"][i])
        need(case == registration["originals"][i]
             and case["pins"] == profiles["pins"][i] and case["placements"] == profiles["placements"][i],
             "actual graph, path, core, grouped ownership or capacity mismatch: " + case_id)
        checked.append((case, leaves))
    return checked


def registration_fixture():
    """Reproduce the old ordering defect on frozen topology bytes only."""
    profiles = decode((HERE / "ISSUED_ROSTER.json").read_bytes())
    registration = decode((HERE / "REGISTRATION.json").read_bytes())
    checked = registered(profiles, registration)
    case, _ = checked[1]
    orders = {}
    for orientation in ("original", "reversal"):
        graph = case[orientation]
        # The previous independent reconstruction placed the entire spine first.
        before = graph["spine"] + [v for v in graph["vertices"] if v not in graph["spine"]]
        old_graph = graph | {"vertices": before}
        expected = registration["originals"][1][orientation]
        need(old_graph != expected and graph == expected
             and graph_digest(old_graph) == case[orientation + "_sha256"], "unreproduced old graph ordering")
        orders[orientation] = {"before": before, "registered": expected["vertices"]}
    print(json.dumps({"operation": "fixed D364 frozen registration readback", "status": "PASS",
                      "cases": [row["id"] for row, _ in checked], "reproducer": case["id"],
                      "old_ordering_rejected": True, "graph_digest_unchanged": True, "orders": orders,
                      "candidate_evaluations": 0}, sort_keys=True))


def archive_readback(index_path):
    with ExitStack() as stack:
        archive = Archive(index_path, stack)
        release_path = HERE / "RELEASE.json"
        release_bytes = release_path.read_bytes()
        release = decode(release_bytes)
        release_sha = digest(release_bytes)
        need(release["task"] == "D364" and release["initial_jobs"] == 4, "wrong science release")
        for name, sha in release["bindings"].items():
            need(Path(name).name == name and digest((HERE / name).read_bytes()) == sha, "changed release binding")
        freeze_path = HERE / "SOURCE_FREEZE.json"
        freeze = decode(freeze_path.read_bytes())
        need(freeze["acceptance"] == release["identity"]
             and Path(freeze["scratch"]).name == archive.scratch, "archive is from another frozen runtime")

        start = archive.get("DISCOVERY_START.json")
        outcome = archive.get("DISCOVERY_RESULT.json")
        profiles = decode((HERE / "ISSUED_ROSTER.json").read_bytes())
        registration = decode((HERE / "REGISTRATION.json").read_bytes())
        checked = registered(profiles, registration)
        ids = [row["id"] for row, _ in checked]
        jobs = ["science-" + key for key in ids]
        need(start["release"] == outcome["release"] == release_sha
             and start["registry"] == release["bindings"]["REGISTRATION.json"]
             and start["originals"] == ids, "bound roster and release identity")
        need(start["max_frame_and_fiber_bytes"] == 256
             and start["custody_reserve_per_started_case_bytes_each_direction"] == 2 << 20,
             "frozen row or custody ceiling")
        booked = outcome["booked"]
        need(booked == jobs[:len(booked)] and outcome["qualifying_reruns"] == 0
             and outcome["unvisited"] == [key for key in ids if "science-" + key not in booked],
             "booked campaign or preserved unvisited boundaries")
        settlements = {row["job"]: row for row in outcome["rows"]}
        need(list(settlements) == booked[:len(settlements)] and len(settlements) == len(outcome["rows"])
             and outcome["uncertain_booked"] == [key for key in booked if key not in settlements],
             "sealed or uncertain menu")
        receipts = {row["id"]: row for row in outcome["jobs"]}
        need(list(receipts) == booked[:len(receipts)] and len(receipts) == len(outcome["jobs"]), "native receipt scope")
        expected_reserve = len(booked) * (2 << 20)
        telescopes = {}
        for field, cap in (("read_bytes", 32 << 30), ("write_bytes", 8 << 30)):
            accounted = outcome["outer_aggregate_io"][field]
            local_base = 0
            observed_windows = 0
            gaps = []
            for row in outcome["jobs"]:
                before, after = row["outer_before"][field], row["outer_after"][field]
                need(0 <= local_base <= before <= after and row[field] == after - before, "native window telescope")
                gaps.append({"job": row["id"], "before": before-local_base})
                observed_windows += after-before
                local_base = after
            native = outcome["outer"][field]
            tail = native-local_base
            expected = {"native": native, "job_windows": observed_windows, "gaps": gaps, "tail": tail,
                        "reserved": expected_reserve, "charge": native+expected_reserve}
            need(tail >= 0 and accounted == expected, "aggregate read or write telescope")
            need(expected["charge"] <= cap or outcome["outer_cap_failure"] is not None,
                 "unreported aggregate native cap")
            telescopes[field] = expected

        audits = []
        for i, (case, leaves) in enumerate(checked):
            case_id = case["id"]
            job = jobs[i]
            if job not in booked:
                audits.append({"case": case_id, "status": "UNVISITED"})
                continue
            if job not in settlements:
                audits.append({"case": case_id, "status": "UNCERTAIN_BOOKED"})
                continue
            row = settlements[job]
            need(row["original"] == case_id and row == archive.get(job+"-DISPOSITION.json"),
                 "native disposition custody")
            terminal = row["result"]
            if terminal["status"] == "INCOMPLETE_UNSEALED":
                audits.append({"case": case_id, "status": terminal["status"], "reason": terminal["reason"],
                               "audit_scope": "archive custody only, no numerical inference"})
                continue
            receipt = receipts[job]
            need(receipt == archive.get(job + "/receipt.json") and receipt["release"] == release_sha
                 and receipt["allocation"] == "initial-" + case_id.removeprefix("case-")
                 and receipt["returned"] == 0 and receipt["drain"]["job"]["active"] == 0
                 and receipt["drain"]["job"]["started"] == 1 and not receipt["drain"]["pids"]
                 and not receipt["observed_cap_violation"] and "terminal_rejection" not in receipt,
                 "native process result is not sealed")
            plan = archive.get(job + ".json")
            plan_sha = archive.members[job + ".json"][1]["sha256"]
            need(plan["id"] == job and plan["mode"] == "science" and plan["operand"] == case_id
                 and plan["release"] == release_sha and plan["freeze"] == digest(freeze_path.read_bytes())
                 and plan_sha == receipt["config_sha256"] == terminal["config_sha256"]
                 and terminal["id"] == job and terminal == archive.get(job + "/result.json")
                 and receipt["result_sha256"] == archive.members[job + "/result.json"][1]["sha256"],
                 "sealed result, plan or frozen-source identity")
            need(archive.get(job + "/ready.json") == archive.get(job + "/go.json") == receipt["ready_identity"],
                 "ready and go receipt binding")
            if receipt["termination"] is not None or job + "/stop.request" in archive.members:
                need(terminal["status"] == "INCOMPLETE", "sticky stop receipt")
            names = {name for name in STREAMS if job + "/" + name in archive.members}
            need(names == set(terminal["streams"]) and (names == STREAMS
                 or terminal["status"] == "INCOMPLETE" and not names), "terminal streams are incomplete")
            need(plain_int(terminal["peak_live_states"]) and 0 <= terminal["peak_live_states"] <= 1_048_576
                 and receipt["attempts"] == terminal["counts"]["attempts"]
                 and receipt["events"] == terminal["counts"]["events"] + receipt["trace_audit"]["trace_controller_events"],
                 "bounded receipt counters")
            need(receipt["attempts"] <= 10_000_000_000 and receipt["events"] <= 12_000_000_000_000
                 and receipt["raw_bytes_before_receipt"] + (128 << 10) <= 256 << 20
                 and receipt["free_bytes"] >= 16 << 30 and receipt["wall_seconds"] + .5 <= 10800
                 and receipt["controller_seconds"] + receipt["worker_seconds"] + .25 <= 7200
                 and receipt["read_bytes"] + (2 << 20) <= 8 << 30
                 and receipt["write_bytes"] + (2 << 20) <= 2 << 30, "individual science ceilings")
            if not names:
                audits.append({"case": case_id, "status": "INCOMPLETE", "recorded_fibers": 0,
                               "unrecorded_fibers": case["placements"]})
                continue
            for name in names:
                binding = terminal["streams"][name]
                meta = archive.members[job + "/" + name][1]
                need(binding == {key: meta[key] for key in ("bytes", "sha256")}, "raw stream byte identity")
            with ExitStack() as streams:
                audit = audit_streams(case, leaves, terminal,
                                      {name: streams.enter_context(archive.open(job + "/" + name))
                                       for name in STREAMS})
            audits.append({"case": case_id, **audit})
        return {"task": "D364", "release_sha256": release_sha, "archive_index_sha256": archive.index_sha256,
                "parts": archive.parts, "indexed_members": len(archive.members), "cases": audits,
                "retained_disposition_sha256": archive.members["DISCOVERY_RESULT.json"][1]["sha256"],
                "outer_io": telescopes, "science_searches": 0, "pool_counts_recomputed": 0,
                "scope": "literal retained records, aggregate reconstruction and physical certificates only"}


def fixture():
    """The only permitted pre-science action uses a hand-specified retained P5."""
    case, leaves = physical("fixed-p5", [[1, 1]])
    fibers = [
        [1, 1, "F", [1, 2, 0], [0, 0, 0]], [1, 2, "F", [1, 3, 0], [0, 0, 0]],
        [1, 3, "F", [1, 4, 0], [0, 0, 0]], [1, 4, "F", [2, 3, 0], [0, 0, 0]],
        [1, 5, "F", [2, 4, 0], [0, 1, 0]], [1, 6, "F", [3, 4, 0], [0, 0, 0]],
    ]
    h = {"b:0:0": 2, "b:0:1": 4, "s:0": 0}
    labels = h | {"l:0:0:0": 3, "l:0:1:0": 1}
    item = {"ordinal": 5, "h": h, "free": [1, 3], "counts": [0, 1, 0], "grade": 1,
            "word": ["b:0:1", "b:0:0"], "labels": labels, "reversal_labels": dict(labels)}
    witness = {"pin_ordinal": 1, "pin": [0], "flag": FLAGS[0], "aggregate_mask": 2, "items": [item]}
    pin = [1, [0], False, 6, 6, [0, 1, 0], 2, 1]

    def encoded(rows):
        return BytesIO(b"".join((json.dumps(row, separators=(",", ":")) + "\n").encode("ascii") for row in rows))

    def review(fiber_rows, item_record, pin_row=pin, status="INCOMPLETE"):
        return audit_streams(case, leaves, {"status": status},
                             {"trace.jsonl": encoded([pin_row]), "fibers.jsonl": encoded(fiber_rows),
                              "witnesses.jsonl": encoded([witness | {"items": [item_record]}])})

    good = review(fibers, item)
    need(good["pins_completed"] == 1 and good["placements"] == 6 and good["witness_items"] == 1
         and good["positive_fibers"] == good["graded_fibers"] == good["odd_fibers"] == 1
         and good["exact_grade_totals_completed_pins"] == [0, 1, 0]
         and good["unrecorded_fibers"] == 12, "fixed retained P5 expectation")
    for name, callback in (
        ("fiber canonical lexicographic rank", lambda: review([[1, 1, "F", [1, 3, 0], [0, 0, 0]],
                                                               *fibers[1:]], item)),
        ("witness fiber source ordinal", lambda: review(fibers, item | {"ordinal": 6})),
        ("witness fiber count identity", lambda: review(fibers, item | {"counts": [1, 0, 0]})),
        ("witness grade role", lambda: review(fibers, item | {"grade": 0})),
        ("pin aggregate count", lambda: review(fibers, item, pin[:5] + [[0, 0, 0], 0, 0])),
        ("provisional completion must cover complete menus", lambda: review(fibers, item, status="PROVISIONAL")),
    ):
        try:
            callback()
        except ValueError as error:
            need(str(error) == name, "fixed adverse rejected for wrong reason: " + str(error))
        else:
            raise ValueError("fixed adverse accepted: " + name)
    print(json.dumps({"operation": "fixed P5 retained receipt audit", "status": "PASS",
                      "adverse_cases": 6, "candidate_evaluations": 0, "prefix": good}, sort_keys=True))


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "auditor requires isolated standard-library runtime")
    if sys.argv[1:] == ["fixed"]:
        fixture()
        return
    if sys.argv[1:] == ["registration"]:
        registration_fixture()
        return
    need(len(sys.argv) == 3 and sys.argv[1] == "archive"
         and re.fullmatch(r"SCIENCE_R[1-9]\d*_RAW_INDEX\.json", sys.argv[2]), "unregistered audit scope")
    report = archive_readback(HERE / sys.argv[2])
    with (HERE / "AUDIT.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(report, out, indent=2)
        out.write("\n")
    print(json.dumps({"operation": "D364 retained archive audit", "indexed_members": report["indexed_members"],
                      "cases": [row["status"] for row in report["cases"]]}, sort_keys=True))


if __name__ == "__main__":
    main()
