"""Read two fixed D364 witness members and verify the three issued contrasts.

No original generation, candidate proposal, labeling search or fiber counting.
"""
from pathlib import Path
from zipfile import ZipFile
from ctypes import Structure, WinDLL, POINTER, byref, c_longlong, c_size_t, sizeof
from ctypes.wintypes import BOOL, DWORD, HANDLE
import hashlib
import json
import time


class BasicLimit(Structure):
    _fields_ = [
        ("process_time", c_longlong), ("job_time", c_longlong), ("flags", DWORD),
        ("minimum_set", c_size_t), ("maximum_set", c_size_t), ("active_limit", DWORD),
        ("affinity", c_size_t), ("priority", DWORD), ("scheduling", DWORD),
    ]


class ExtendedLimit(Structure):
    _fields_ = [
        ("basic", BasicLimit), ("io", c_longlong * 6),
        ("process_limit", c_size_t), ("job_limit", c_size_t),
        ("peak_process_commit", c_size_t), ("peak_job_commit", c_size_t),
    ]


def apply_process_cap():
    k = WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = HANDLE
    k.GetCurrentProcess.restype = HANDLE
    k.SetInformationJobObject.argtypes = (HANDLE, DWORD, POINTER(ExtendedLimit), DWORD)
    k.SetInformationJobObject.restype = BOOL
    k.AssignProcessToJobObject.argtypes = (HANDLE, HANDLE)
    k.AssignProcessToJobObject.restype = BOOL
    k.QueryInformationJobObject.argtypes = (HANDLE, DWORD, POINTER(ExtendedLimit), DWORD, POINTER(DWORD))
    k.QueryInformationJobObject.restype = BOOL
    job = k.CreateJobObjectW(None, None)
    limit = ExtendedLimit()
    limit.basic.flags = 0x100  # JOB_OBJECT_LIMIT_PROCESS_MEMORY
    limit.process_limit = 1 << 30
    if not (job and k.SetInformationJobObject(job, 9, byref(limit), sizeof(limit))
            and k.AssignProcessToJobObject(job, k.GetCurrentProcess())):
        raise OSError("could not enforce the declared process memory cap")
    return k, job, limit


def member(raw_archive, row):
    info = raw_archive.getinfo(row["path"])
    assert (info.file_size, info.CRC) == (row["bytes"], row["crc32"])
    assert info.file_size <= 1 << 14
    data = raw_archive.read(info)
    assert hashlib.sha256(data).hexdigest() == row["sha256"]
    return data


def inventory(graph, labels):
    vertices = {v["id"] if isinstance(v, dict) else v for v in graph["vertices"]}
    m = len(graph["edges"])
    assert set(labels) == vertices and sorted(labels.values()) == list(range(m + 1))
    rows = [[u, v, abs(labels[u] - labels[v])] for u, v in graph["edges"]]
    assert sorted(w for _, _, w in rows) == list(range(1, m + 1))
    return rows


def examine(registered_case, record, ordinals):
    old, new = record["items"]
    assert (old["ordinal"], new["ordinal"]) == ordinals
    graph = registered_case["original"]
    for w in (old, new):
        assert [w["h"][u] for u in registered_case["path"]] == record["pin"]
        assert all(w["labels"][u] == x for u, x in w["h"].items())
        assert {registered_case["reversal_map"][u]: x for u, x in w["labels"].items()} == w["reversal_labels"]
        inventory(registered_case["reversal"], w["reversal_labels"])
    before, after = (inventory(graph, w["labels"]) for w in (old, new))
    assert old["free"] == new["free"] or old["h"] != new["h"]
    endpoints = []
    for w, edge_rows in zip((old, new), (before, after), strict=True):
        pool = {}
        for u, v, delta in edge_rows:
            if (u in w["h"]) ^ (v in w["h"]):
                host, leaf = (u, v) if u in w["h"] else (v, u)
                x = w["labels"][leaf]
                pool[x] = [host, leaf, w["h"][host], delta]
        assert [pool[x][0] for x in w["free"]] == w["word"]
        endpoints.append(sorted([x, *values] for x, values in pool.items()))
    flux = [0] * (len(before) + 1)
    affected = []
    for (u, v, w), (uu, vv, w_new) in zip(before, after, strict=True):
        assert (u, v) == (uu, vv)
        if any(old["labels"][x] != new["labels"][x] for x in (u, v)):
            affected.append([u, v, w, w_new])
        for k in range(min(w, w_new), max(w, w_new)):
            flux[k] += 1 if w_new > w else -1
    assert not any(flux)
    return {
        "original_id": registered_case["id"], "pin": record["pin"], "retained_flag": record["flag"],
        "fiber_ordinals": ordinals, "witnesses": [old, new],
        "old_and_new_pendant_records": endpoints, "old_inventory": before, "new_inventory": after,
        "changed_named_labels": [[v, old["labels"][v], new["labels"][v]] for v in sorted(old["labels"])
                                 if old["labels"][v] != new["labels"][v]],
        "affected_actual_edges": affected, "threshold_flux": flux,
    }


def run():
    wall = time.perf_counter()
    cpu = time.process_time()
    kernel, job, limit = apply_process_cap()
    here = Path(__file__).resolve().parent
    previous = here.parent / "D364_DIVIDED_POWER_SPINE_NONVANISHING"
    registration_raw = (previous / "REGISTRATION.json").read_bytes()
    index_raw = (previous / "SCIENCE_R1_RAW_INDEX.json").read_bytes()
    assert len(registration_raw) + len(index_raw) <= 1 << 18
    registration = {obj["id"]: obj for obj in json.loads(registration_raw)["originals"]}
    archive, = json.loads(index_raw)["archives"]
    archive_path = previous / Path(archive["path"]).name
    index = {r["path"]: r for r in archive["members"]}
    assert archive_path.stat().st_size == archive["bytes"] <= 1 << 20
    assert hashlib.sha256(archive_path.read_bytes()).hexdigest() == archive["sha256"]
    plans = (
        ("case-02", (0, 3), (210, 210), "positive_all_individual_graded_zero"),
        ("case-03", (9, 8), (169, 169), "positive_all_individual_graded_zero"),
        ("case-03", (0, 1), (1341, 1342), "graded_but_aggregate_zero"),
    )
    archive_members = {}
    results = []
    with ZipFile(archive_path) as z:
        for name, pin, ordinals, flag in plans:
            path = f"science-{name}/witnesses.jsonl"
            if path not in archive_members:
                archive_members[path] = member(z, index[path])
            candidates = [json.loads(line) for line in archive_members[path].splitlines()]
            row, = [r for r in candidates if tuple(r["pin"]) == pin and r["flag"] == flag]
            results.append(examine(registration[name], row, ordinals))
    assert kernel.QueryInformationJobObject(job, 9, byref(limit), sizeof(limit), None)
    assert 0 < limit.peak_process_commit <= limit.process_limit == 1 << 30
    out = {
        "scope": "Retained certificate verification and incidence arithmetic only",
        "source_sha256": {
            "registration": hashlib.sha256(registration_raw).hexdigest(),
            "index": hashlib.sha256(index_raw).hexdigest(),
            "archive": archive["sha256"],
        },
        "retained_members": [index[p] for p in archive_members],
        "examined_contrasts": results, "new_scientific_evaluations": 0,
        "native_process_commit_limit_bytes": limit.process_limit,
        "native_peak_process_commit_bytes": limit.peak_process_commit,
        "logical_input_bytes": len(registration_raw) + len(index_raw) + archive["bytes"]
                               + sum(map(len, archive_members.values())),
        "process_cpu_s_to_serialize": time.process_time() - cpu,
        "wall_s_to_serialize": time.perf_counter() - wall,
    }
    data = (json.dumps(out, indent=2) + "\n").encode("utf-8")
    assert len(data) <= 16 * (1 << 20)
    with (here / "RETAINED_CONTRASTS.json").open("xb") as f:
        f.write(data)
    for item in results:
        print(item["original_id"], item["pin"], item["fiber_ordinals"])
        print(item["changed_named_labels"])
        print(item["affected_actual_edges"])
        print(item["old_and_new_pendant_records"])
    print("native peak commit", limit.peak_process_commit, "new evidence bytes", len(data))


if __name__ == "__main__":
    run()
