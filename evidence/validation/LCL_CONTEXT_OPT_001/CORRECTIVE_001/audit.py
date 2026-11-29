"""Validate only the corrective context changes and immutable parent custody."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import posixpath
import re
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter, process_time
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

from lcl import __main__ as cli
from lcl import research_context as rc


EVIDENCE = Path(__file__).resolve().parent
ROOT = EVIDENCE.parents[3]
BASE = "9e10537b557df3d8472123f7a101de25cc3c405c"
SCIENCE = "756c74bff48d1212e14835337e849149b9c918e4"
FOLDER = EVIDENCE.relative_to(ROOT).as_posix()
HANDOFF = "handoffs/CODEX-20261129-lcl-context-opt-001-corrective.md"
MODIFIED = {"STATE.md", "docs/CONTEXT_PROTOCOL.md", "lcl/research_context.py",
            "research/INDEX.json", "tests/test_research_context.py"}
D250 = "handoffs/CODEX-20261129-d250-independent-pair-pattern.md"


def measure(raw):
    return {"utf8_bytes": len(raw), "characters": len(raw.decode("utf-8")),
            "sha256": sha256(raw).hexdigest()}


def audit():
    start_cpu, start_wall = process_time(), perf_counter()
    read_bytes, read_text, run = Path.read_bytes, Path.read_text, subprocess.run
    filesystem_bytes = git_bytes = 0

    def reserve():
        assert filesystem_bytes + git_bytes <= 75_000_000, "current audit input sub-budget"

    def read(path, original, *args, **kwargs):
        nonlocal filesystem_bytes
        filesystem_bytes += path.stat().st_size
        reserve()
        return original(path, *args, **kwargs)

    def metered_run(*args, **kwargs):
        nonlocal git_bytes
        result = run(*args, **kwargs)
        git_bytes += sum(len(data) for data in (result.stdout, result.stderr) if isinstance(data, bytes))
        reserve()
        return result

    def git(*args):
        return subprocess.check_output(("git", "-c", "core.safecrlf=false", *args), cwd=ROOT)

    with (
        patch.object(Path, "read_bytes", lambda p: read(p, read_bytes)),
        patch.object(Path, "read_text", lambda p, *a, **k: read(p, read_text, *a, **k)),
        patch.object(subprocess, "run", metered_run),
    ):
        assert git("rev-parse", "HEAD").decode().strip() == BASE
        assert git("rev-parse", "HEAD^").decode().strip() == rc.ARCHIVE_CHECKPOINT
        assert git("rev-parse", "HEAD^^").decode().strip() == SCIENCE
        assert git("rev-parse", f"{rc.ARCHIVE_CHECKPOINT}:{rc.ARCHIVE_SOURCE}").decode().strip() == rc.ARCHIVE_SOURCE_BLOB
        archived = (ROOT / rc.ARCHIVE).read_bytes()
        expected_archive = "38845e947807954e94d5e00424239317e95e62c3ad474bf4d5f46262c854aea2"
        assert len(archived) == 198516 and sha256(archived).hexdigest() == expected_archive
        assert archived == git("show", f"{rc.ARCHIVE_CHECKPOINT}:{rc.ARCHIVE_SOURCE}")
        parent = (ROOT / D250).read_bytes()
        assert len(parent) == 5713
        assert sha256(parent).hexdigest() == "8577cd4fe7b35d208ad6a68890a1389cd865e6cb9c67fa6f1550655468e7efe6"
        artifact_marks = re.findall(r"^\| \[([^\]]+)\]\(\.\./[^)]+\) \| (\d+) \| `([a-f0-9]{64})` \|$",
                                    parent.decode("utf-8"), re.MULTILINE)
        assert len(artifact_marks) == 13
        for path, length, digest in artifact_marks:
            raw = (ROOT / path).read_bytes()
            assert len(raw) == int(length) and sha256(raw).hexdigest() == digest, path
        assert sha256((ROOT / "lcl/verify.py").read_bytes()).hexdigest() == (
            "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"
        )
        tracked_changes = set(git("diff", "--name-only", "-z", BASE).decode().rstrip("\0").split("\0"))
        assert tracked_changes == MODIFIED, tracked_changes ^ MODIFIED
        untracked = set(git("ls-files", "--others", "--exclude-standard", "-z").decode().rstrip("\0").split("\0"))
        assert HANDOFF in untracked
        assert all(path.startswith(FOLDER + "/") for path in untracked - {HANDOFF})
        tracked = set(git("ls-files", "-z").decode().rstrip("\0").split("\0"))
        registered = tracked | untracked
        assert len(registered) < 12000

        # Independently derive expected resolution from original STATE's root
        # and both observed inventories, then check every production result.
        historical = rc.historical_tree(ROOT)
        assert historical is not None
        labels = Counter()
        destinations = []
        for literal in sorted(set(rc.LINK.findall(archived.decode("utf-8")))):
            url = urlsplit(literal)
            assert not url.scheme and not url.netloc and url.path and not url.path.startswith(("/", "\\"))
            path = posixpath.normpath(unquote(url.path))
            target = (ROOT / path).resolve()
            assert target.is_relative_to(ROOT), literal
            current = target.exists()
            prior = path in historical
            formerly_relocated = ((ROOT / rc.ARCHIVE).parent / path).exists()
            status = {(True, True): "historical + current", (True, False): "historical only",
                      (False, True): "current only", (False, False): "missing from checkpoint and current"}[prior, current]
            rendered = rc.local_references(ROOT, rc.ARCHIVE, f"[check]({literal})", checkpoint_paths=historical)
            assert rendered == [f"{status}: {path}" + (f"#{url.fragment}" if url.fragment else "")], literal
            labels[status] += 1
            destinations.append({"destination": literal, "root_path": path, "status": status,
                                 "old_storage_relative_exists": formerly_relocated})
        affected_paths = {row["root_path"] for row in destinations if not row["old_storage_relative_exists"]
                          and row["status"] in {"historical + current", "current only"}}
        assert len(affected_paths) == 441

        assert (ROOT / rc.INDEX).read_bytes() == rc.index_document(ROOT).encode("utf-8")
        node = json.loads((ROOT / rc.INDEX).read_bytes())
        assert HANDOFF in node["sources"] and not node["missing_sources"]
        results = {}
        with TemporaryDirectory() as temp:
            for name, args in (
                ("routine", ["context"]), ("task_D250", ["context", "--task", "D250"]),
                ("history", ["context", "--full"]),
            ):
                path = Path(temp) / (name + ".md")
                assert cli.main([*args, "--out", str(path)]) == 0
                data = path.read_bytes()
                results[name] = measure(data)
                view = data.decode("utf-8")
                if name == "history":
                    assert archived.decode("utf-8") in view and rc.archive_origin() in view
                    assert all(f"# Source: {p}" in view for p in rc.LEDGERS)
                else:
                    assert len(data) <= rc.ROUTINE_BYTES and view.count("## One next action") == 1
                    assert "Director review of LCL-CONTEXT-OPT-001 corrective closeout." in view
                if name == "task_D250":
                    assert "unavailable or stale" not in view and "historical + current:" in view
                    assert "D250 Director acceptance" in view and rc.archive_origin() in view
        state = (ROOT / "STATE.md").read_bytes()
        assert len(state) <= 16000
        pre_observations = [json.loads(line) for line in (EVIDENCE / "REPRODUCTIONS.log").read_text().splitlines()
                            if line.startswith("{")]
        test_observations = [json.loads(line) for line in (EVIDENCE / "REGRESSION_001.log").read_text().splitlines()
                             if line.startswith("{")]
        generation = json.loads((EVIDENCE / "CORPUS_001.log").read_text().splitlines()[0])
        generation_bytes = generation["source_text_bytes"] + 2 * 1_030_625 + generation["index_bytes"]
        counter_before = pre_observations[0]["inspected_bytes"] + test_observations[0]["inspected_bytes"]

    return {
        "schema": "lcl.context.corrective_validation.v1", "parent": BASE, "accepted_science": SCIENCE,
        "source_origin": {"path": rc.ARCHIVE_SOURCE, "checkpoint": rc.ARCHIVE_CHECKPOINT,
                          "blob": rc.ARCHIVE_SOURCE_BLOB, "archive": measure(archived)},
        "archive_references": {"distinct_markdown_links": len(destinations),
                               "distinct_origin_paths": len({row["root_path"] for row in destinations}),
                               "affected_current_paths": len(affected_paths), "link_status_counts": dict(labels),
                               "destinations": destinations},
        "views_before": pre_observations[0]["views"], "views_after": results, "live_state": measure(state),
        "index_source_count": len(node["sources"]),
        "parent_tracked_paths": len(tracked), "paths_registered_before_publication_records": len(registered),
        "changed_parent_paths": sorted(tracked_changes), "verified_d250_raw_artifacts": len(artifact_marks),
        "worker_cpu": process_time() - start_cpu, "worker_wall": perf_counter() - start_wall,
        "corrective_measured_input_bytes": {"earlier_test_reads": counter_before, "audit_file_reads": filesystem_bytes,
                                           "audit_git_outputs": git_bytes, "index_generation_reads": generation_bytes},
        "reserved_input_bytes": {"prior_cycle_inclusive": 80_000_000,
                                 "unmetered_corrective_intake_publication": 10_000_000},
        "remaining_input_bytes_after_reserves": (
            200_000_000 - 90_000_000 - counter_before - filesystem_bytes - git_bytes - generation_bytes
        ),
        "conservative_cpu_and_wall_seconds": {
            "original_cycle_reservation": [60, 180], "corrective_cycle_inclusive_reservation": [45, 120],
            "remaining_after_reservations": [195, 1500],
        },
        "remaining_repair_cycles": 0,
    }


if __name__ == "__main__":
    report = audit()
    with (EVIDENCE / "VALIDATION.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({key: report[key] for key in report if key != "archive_references"}, ensure_ascii=False))
    print(json.dumps({key: value for key, value in report["archive_references"].items()
                      if key != "destinations"}, ensure_ascii=False))
