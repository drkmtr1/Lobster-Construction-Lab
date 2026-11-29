"""Frozen one-worker retrieval benchmark, focused tests and custody checks."""

from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter, process_time
import unittest
from unittest.mock import patch

from lcl import __main__ as cli
from lcl import knowledge
from lcl import research_context as context


ROOT = Path.cwd().resolve()
EVIDENCE = Path(__file__).resolve().parent
BASE = "c2e418c998f2649a5332179b0d8157cd98466951"
D250_HANDOFF = "handoffs/CODEX-20261129-d250-independent-pair-pattern.md"
CONTEXT_EVIDENCE = "evidence/validation/LCL_CONTEXT_OPT_001"
PRIOR_FAILURE = f"{CONTEXT_EVIDENCE}/CORRECTIVE_001/AUDIT_001_FAILED_SOURCE.txt"
CHECKER = "lcl/verify.py"
INPUT_LIMIT = 180_000_000


def rendered(*args):
    out = StringIO()
    with redirect_stdout(out):
        result = cli.main(args)
    if result:
        raise ValueError(out.getvalue())
    return out.getvalue()


def measures(text):
    return {"bytes": len(text.encode("utf-8")), "characters": len(text)}


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def custody():
    protected = [
        *context.LEDGERS, context.ARCHIVE, PRIOR_FAILURE, CHECKER, D250_HANDOFF,
        "docs/RESEARCH_RELIABILITY.md", "research/RECURRING_DEFECTS.md",
    ]
    handoff = (ROOT / D250_HANDOFF).read_bytes()
    for name, count, digest in re.findall(rb"\| \[([^\]]+)\]\(\.\./[^)]+\) \| (\d+) \| `([0-9a-f]{64})` \|", handoff):
        path = name.decode()
        actual = (ROOT / path).read_bytes()
        assert len(actual) == int(count) and sha256(actual).hexdigest() == digest.decode(), path
        protected.append(path)
    assert len(protected) == 23
    result = {}
    for path in dict.fromkeys(protected):
        raw = (ROOT / path).read_bytes()
        baseline = git("show", f"{BASE}:{path}")
        # Text checkout normalization is Git policy. Raw D250 and archive hashes
        # are checked separately, including the original LF archive identity.
        assert raw.replace(b"\r\n", b"\n") == baseline.replace(b"\r\n", b"\n"), path
        result[path] = {"bytes": len(raw), "sha256": sha256(raw).hexdigest(),
                        "working_bytes_equal_git_blob": raw == baseline}
    archive = (ROOT / context.ARCHIVE).read_bytes()
    source = git("show", f"{context.ARCHIVE_CHECKPOINT}:{context.ARCHIVE_SOURCE}")
    assert archive == source
    assert (ROOT / PRIOR_FAILURE).read_bytes() == git("show", f"{BASE}:{PRIOR_FAILURE}")
    assert result[CHECKER]["sha256"] == "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"
    return result


def benchmark():
    frozen = json.loads((EVIDENCE / "QUESTIONS.json").read_text(encoding="utf-8"))
    assert len(frozen["questions"]) == 12 and frozen["page_size"] == knowledge.PAGE_SIZE
    catalog = knowledge.build_catalog(ROOT)
    rows = []
    for fixture in frozen["questions"]:
        query = fixture["query"]
        assert not context.identifiers(query)
        expected = set(fixture["expected"])
        selected = knowledge.ranked(catalog, [query], {})[:knowledge.PAGE_SIZE]
        current = rendered("capabilities", query, "--source")
        legacy = rendered("lookup", query, "--source")
        assert len(current.encode()) <= 48_000
        legacy_paths = set(re.findall(r"(?m)^- ([^\s:]+):\d+-\d+ ", legacy))
        selected_paths = {
            ref.rsplit(":", 1)[0] for _, _, record in selected
            for key in ("primary_locators", "disposition_locators")
            for ref in record[key] if ref in current
        }
        rows.append({"question": fixture["id"], "expected": sorted(expected),
                     "legacy_matched": sorted(expected & legacy_paths),
                     "new_matched": sorted(expected & selected_paths),
                     "new_missing": sorted(expected - selected_paths),
                     "ranked": [{"id": rec["id"], "terms": distinct, "weight": weight}
                                for distinct, weight, rec in selected],
                     "legacy_display": measures(legacy), "capability_display": measures(current)})
    return rows, catalog


def main():
    started_wall = perf_counter()
    started_cpu = process_time()
    seen_paths = set()
    read_bytes = Path.read_bytes
    run = subprocess.run
    consumed = 0

    def account(count):
        nonlocal consumed
        consumed += count
        if consumed > INPUT_LIMIT:
            raise RuntimeError("validation input inspection budget reached")

    def exact_read(path):
        data = read_bytes(path)
        account(len(data))
        if path.is_relative_to(ROOT):
            seen_paths.add(path.relative_to(ROOT).as_posix())
        return data

    def decoded_read(path, encoding=None, errors=None, newline=None):
        with path.open("r", encoding=encoding, errors=errors, newline=newline) as handle:
            data = handle.read()
        account(path.stat().st_size)
        if path.is_relative_to(ROOT):
            seen_paths.add(path.relative_to(ROOT).as_posix())
        return data

    def subprocess_read(*args, **kwargs):
        completed = run(*args, **kwargs)
        for output in (completed.stdout, completed.stderr):
            if output is not None:
                account(len(output if isinstance(output, bytes) else output.encode()))
        return completed

    results = {}
    with (patch.object(Path, "read_bytes", exact_read), patch.object(Path, "read_text", decoded_read),
          patch.object(subprocess, "run", subprocess_read)):
        frozen = json.loads((EVIDENCE / "SCOPE.json").read_text(encoding="utf-8"))
        assert git("rev-parse", "HEAD").decode().strip() == BASE
        for path, identity in frozen["frozen_input_sha256"].items():
            assert sha256((ROOT / path).read_bytes()).hexdigest() == identity, path
        suite = unittest.TestSuite()
        for name in ("test_research_context.py", "test_knowledge.py"):
            suite.addTests(unittest.defaultTestLoader.discover("tests", pattern=name))
        test_result = unittest.TextTestRunner(verbosity=2).run(suite)
        results["tests"] = {"run": test_result.testsRun, "failures": len(test_result.failures),
                            "errors": len(test_result.errors), "passed": test_result.wasSuccessful()}
        if test_result.wasSuccessful():
            results["custody"] = custody()
            rows, catalog = benchmark()
            results["retrieval"] = rows
            results["coverage"] = {"groups": len(catalog["claims"]), "bound_sources": len(catalog["sources"])}
            results["views"] = {
                "live_state_raw": measures((ROOT / "STATE.md").read_bytes().decode("utf-8")),
                "routine": measures(rendered("context")),
                "full": measures(rendered("context", "--full")),
                "overview_direct": measures(rendered("capabilities", "--source")),
                "example_claim_direct": measures(rendered("claim", "K-D250-ADJACENT", "--source")),
            }
            before = git("show", f"{BASE}:STATE.md").decode("utf-8").replace("\r\n", "\n")
            results["views_before"] = {
                "live_state_git_blob": measures(before),
                "routine": measures("# Current handoff\n\n" + before.rstrip() +
                                    "\n\nUse docs/CONTEXT_PROTOCOL.md for intake and primary-source retrieval. "
                                    "Use context --full for the historical state and four ledgers.\n"),
            }
            assert results["views"]["live_state_raw"]["bytes"] <= 16_000
            assert results["views"]["routine"]["bytes"] <= 48_000
            assert results["views"]["overview_direct"]["bytes"] <= 8_000
        results["tracked_git_paths"] = len(git("ls-files", "-z").split(b"\0")) - 1
    results["meters"] = {"python_cpu_seconds": process_time() - started_cpu,
                         "worker_wall_seconds": perf_counter() - started_wall,
                         "cumulative_read_bytes": consumed, "repository_file_read_paths": len(seen_paths),
                         "boundary": "Python Path reads and captured subprocess streams; caller and Git child CPU reserved separately."}
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0 if test_result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
