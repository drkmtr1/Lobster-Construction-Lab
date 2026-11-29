"""Bounded read-only validation of this maintenance checkout's context and custody."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter, process_time
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

from lcl import __main__ as cli
from lcl.research_context import ARCHIVE, INDEX, LEDGERS, LINK, ROUTINE_BYTES, index_document


ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = Path(__file__).resolve().parent
BASE = "61a6da1ebb0b3b8eb2df2a379b322cd1fffc3be7"
SCIENCE = "756c74bff48d1212e14835337e849149b9c918e4"
D250 = "handoffs/CODEX-20261129-d250-independent-pair-pattern.md"
HANDOFF = "handoffs/CODEX-20261129-lcl-context-opt-001.md"
TRACKED_CHANGES = frozenset("""
.opencode/skills/lcl-bounded-research/SKILL.md
.opencode/skills/lcl-handoff/SKILL.md
AGENTS.md
README.md
START_HERE.md
STATE.md
chatgpt_project/SETUP.md
docs/CODEX_RETURN_PROMPT.md
docs/METHOD_SELECTION.md
docs/OPENCHAMBER_FIRST_PROMPT.md
docs/OPENCHAMBER_HANDOFF.md
docs/OPENCHAMBER_SETUP.md
docs/OPERATIONS.md
docs/REPOSITORY_CONTINUITY.md
docs/RESEARCH_PLAN.md
lcl/__main__.py
scripts/setup_env.py
""".split())
ADDED_REFERENCES = ("docs/CONTEXT_PROTOCOL.md", HANDOFF)
ARTIFACT = re.compile(r"^\| \[([^\]]+)\]\(\.\./[^)]+\) \| (\d+) \| `([a-f0-9]{64})` \|$", re.MULTILINE)


def measure(raw):
    return {"bytes": len(raw), "characters": len(raw.decode("utf-8")),
            "sha256": sha256(raw).hexdigest()}


def audit():
    start_cpu, start_wall = process_time(), perf_counter()
    inspected = 0
    git_payload = 0
    paths = set()
    read_text, read_bytes = Path.read_text, Path.read_bytes

    def count(path):
        nonlocal inspected
        inspected += path.stat().st_size
        if path.is_relative_to(ROOT):
            paths.add(path.relative_to(ROOT).as_posix())
        assert inspected + git_payload <= 100_000_000, "audit input sub-budget"

    def text(path, *args, **kwargs):
        count(path)
        return read_text(path, *args, **kwargs)

    def raw(path):
        count(path)
        return read_bytes(path)

    def git(*args):
        nonlocal git_payload
        output = subprocess.check_output(("git", *args), cwd=ROOT)
        git_payload += len(output)
        assert inspected + git_payload <= 100_000_000, "audit input sub-budget"
        return output

    with patch.object(Path, "read_text", text), patch.object(Path, "read_bytes", raw):
        assert git("rev-parse", "HEAD").decode().strip() == BASE
        assert git("rev-parse", "HEAD^").decode().strip() == SCIENCE
        tracked = set(git("ls-tree", "-r", "--name-only", "-z", BASE).decode().rstrip("\0").split("\0"))
        registered = set(git("ls-files", "--cached", "--others", "--exclude-standard", "-z")
                         .decode().rstrip("\0").split("\0"))
        assert len(registered) < 12_000 and tracked <= registered
        old_changes = set(git("diff", "--name-only", "-z", BASE, "--")
                          .decode().rstrip("\0").split("\0"))
        assert old_changes == TRACKED_CHANGES, old_changes ^ TRACKED_CHANGES
        assert git("diff", "--name-only", BASE, SCIENCE, "--", "lcl/verify.py",
                   "evidence/runs", "references", "upstream") == b""
        assert not any(path.startswith(("references/", "upstream/", "evidence/runs/", "research/"))
                       and path != INDEX for path in registered - tracked)

        baseline = json.loads((EVIDENCE / "BASELINE.json").read_bytes())
        archived = (ROOT / ARCHIVE).read_bytes()
        assert baseline["source_checkpoint"] == BASE
        assert archived == git("show", "--no-textconv", f"{BASE}:STATE.md")
        assert measure(archived) == {key: baseline["old_state"][key]
                                    for key in ("bytes", "characters", "sha256")}
        handoff = (ROOT / D250).read_bytes()
        assert len(handoff) == 5713
        assert sha256(handoff).hexdigest() == "8577cd4fe7b35d208ad6a68890a1389cd865e6cb9c67fa6f1550655468e7efe6"
        checked = ARTIFACT.findall(handoff.decode("utf-8"))
        assert len(checked) == 13
        for path, size, digest in checked:
            artifact = (ROOT / path).read_bytes()
            assert len(artifact) == int(size) and sha256(artifact).hexdigest() == digest, path
        checker = (ROOT / "lcl/verify.py").read_bytes()
        assert sha256(checker).hexdigest() == "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"

        new_links = []
        for path in sorted(TRACKED_CHANGES | set(ADDED_REFERENCES)):
            if not path.endswith(".md"):
                continue
            before = git("show", "--no-textconv", f"{BASE}:{path}").decode("utf-8") if path in tracked else ""
            after = (ROOT / path).read_text(encoding="utf-8")
            for link in sorted(set(LINK.findall(after)) - set(LINK.findall(before))):
                url = urlsplit(link)
                if url.scheme or not url.path or url.netloc:
                    continue
                target = (ROOT / path).parent.joinpath(unquote(url.path)).resolve()
                assert target.is_relative_to(ROOT) and target.exists(), (path, link)
                new_links.append([path, target.relative_to(ROOT).as_posix()])
        index = (ROOT / INDEX).read_bytes()
        assert index == index_document(ROOT).encode("utf-8"), "index drift from final corpus"
        decoded = json.loads(index)
        assert not decoded["missing_sources"] and HANDOFF in decoded["sources"]
        assert {ARCHIVE, *LEDGERS} <= decoded["sources"].keys()

        results = {}
        outputs = {}
        with TemporaryDirectory() as temporary:
            for identity, command in (
                ("compact", ["context"]), ("task", ["context", "--task", "D250"]),
                ("history", ["context", "--full"]), ("older_correction", ["lookup", "D018"]),
                ("keyword", ["lookup", "reserved names", "--source"]),
            ):
                out = Path(temporary) / (identity + ".md")
                assert cli.main([*command, "--out", str(out)]) == 0
                content = out.read_bytes()
                results[identity] = measure(content)
                outputs[identity] = content.decode("utf-8")
        live = (ROOT / "STATE.md").read_bytes()
        assert len(live) <= 16_000 and outputs["compact"].count("## One next action") == 1
        assert "Director review of LCL-CONTEXT-OPT-001." in outputs["compact"]
        assert SCIENCE in outputs["compact"] and BASE in outputs["compact"]
        for name in ("compact", "task", "older_correction", "keyword"):
            assert results[name]["bytes"] <= ROUTINE_BYTES, name
        assert "unavailable or stale" not in outputs["task"] and "D250 Director acceptance" in outputs["task"]
        assert "D250_INDEPENDENT_PAIR_PATTERN_SUPPLY.md" in outputs["task"]
        for path in (ARCHIVE, *LEDGERS):
            assert f"# Source: {path}" in outputs["history"]
        assert archived.decode("utf-8") in outputs["history"]
        assert "D017" in outputs["older_correction"] and "DECISIONS.md" in outputs["older_correction"]
        assert "Direct source scan" in outputs["keyword"]

    return {"schema": "lcl.context.maintenance_validation.v1", "base": BASE, "science": SCIENCE,
            "state": measure(live), "archive": measure(archived), "views": results,
            "index": measure(index) | {"sources": len(decoded["sources"]),
                                       "entries": sum(x["entries"] for x in decoded["sources"].values())},
            "before": baseline["old_cli_out"], "tracked_base_paths": len(tracked),
            "registered_paths_before_this_record": len(registered),
            "unique_repo_files_read_by_audit": len(paths), "tracked_changed_paths": sorted(old_changes),
            "d250_artifacts_raw_verified": len(checked), "new_local_references": new_links,
            "working_text_or_raw_bytes_read": inspected, "git_stdout_bytes_read": git_payload,
            "worker_cpu": process_time() - start_cpu, "worker_wall": perf_counter() - start_wall,
            "historical_custody": "Protected tracked paths unchanged; archive exact Git and raw identity; D250 raw hash audit.",
            "tokenizer": "No compatible tokenizer identity established; counts are bytes and Unicode characters."}


if __name__ == "__main__":
    result = audit()
    with (EVIDENCE / "VALIDATION.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in (
        "state", "views", "index", "worker_cpu", "worker_wall",
        "working_text_or_raw_bytes_read", "git_stdout_bytes_read", "registered_paths_before_this_record",
    )}, ensure_ascii=False))
