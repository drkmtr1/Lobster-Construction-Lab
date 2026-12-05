"""Byte and custody checks for this specific administrative transition."""
from difflib import diff_bytes, unified_diff
from hashlib import sha1, sha256
from pathlib import Path
import json
import re
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREDECESSOR = "f84b878e62dd2d0470fcb46be8bd06f634326553"
ANCHOR = "6ef7c4ffe48aeda8ce91deb96e8ba4d968c79eb8"
BASELINE = "docs/LCL_DIRECTOR_POLICY_BASELINE.md"
MIRROR = "chatgpt_project/PROJECT_INSTRUCTIONS.md"
HANDOFF = "handoffs/CODEX-20261205-lcl-revision10-v42.md"
D357 = ROOT / "evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING"
BUNDLE = HERE / "bundle"
DRAFT = "LCL_DIRECTOR_POLICY_BASELINE_rev10_REVIEW_DRAFT.md"
V42 = "PROJECT_INSTRUCTIONS_v42_REVIEW_DRAFT.md"
H7 = b"### H.7 "
H6 = b"### H.6 "
IDS = ("M01 M02 M03 M04 M05 S01 S02 S03 S04 S05 S06 S07 H01 H02 H03 H04 H05 "
       "E01 E02 E03 C01 C02 P01 P02 P03 P04 P05").split()
ALLOWED = {
    ".gitattributes", "AGENTS.md", "STATE.md", BASELINE, MIRROR,
    "docs/CONTEXT_PROTOCOL.md", "docs/GOVERNANCE_METADATA.md", "docs/OPERATIONS.md",
    "docs/RESEARCH_EXECUTION.md", "docs/RESEARCH_SELECTION.md", "handoffs/RESEARCH_PACKET_TEMPLATE.md",
    "handoffs/templates/closeout_facts.json", "handoffs/templates/packet_fields.json",
    "research/MASTER_THEOREM_ROADMAP.md", "research/INDEX.json", "research/CAPABILITY_CATALOG.json",
    "tests/test_governance_metadata.py", "tests/test_recovery_accounting.py", "tools/lcl_workflow.py",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=30)


def at(path, commit=PREDECESSOR):
    return git("show", commit + ":" + path)


def identity(data):
    return {
        "bytes": len(data), "sha256": sha256(data).hexdigest(),
        "git_blob": sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest(),
    }


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        assert path.read_bytes() == data, "Existing archive differs: " + str(path)
        return
    with path.open("xb") as stream:
        stream.write(data)


def save_json(path, data):
    write(path, (json.dumps(data, indent=2) + "\n").encode())


def patch(prior, after, path, before_label, after_label):
    return b"".join(diff_bytes(unified_diff, prior.splitlines(keepends=True), after.splitlines(keepends=True),
                               f"{before_label}/{path}".encode(), f"{after_label}/{path}".encode()))


def section(data, first, last):
    return data.split(first, 1)[1].split(last, 1)[0]


def verify_policy(baseline, mirror):
    old = at(BASELINE)
    new = (BUNDLE / DRAFT).read_bytes()
    for source, prior, pinned in (
        (BASELINE, "PRIOR_BASELINE_rev9.md", "b96adcc04a2461b7e2a5b04ef82d3e317f9aea7b"),
        (MIRROR, "PRIOR_PROJECT_INSTRUCTIONS_v41.md", "1fcd681f61d78d61eca198bb0aff2d9fe105909b"),
    ):
        blob = at(source)
        assert blob == at(source, ANCHOR) == (BUNDLE / prior).read_bytes()
        assert identity(blob)["git_blob"] == pinned
    a, h = b"## A. Authority and source scope\n", b"## H."
    exact_before = section(old, a, h)
    exact_after = section(baseline, a, h)
    assert exact_after == section(new, a, h)
    for line in (BUNDLE / "S02_ADDITION.md").read_bytes().splitlines():
        if line:
            assert exact_after.count(line) == 1
            exact_after = exact_after.replace(line + b"\n", b"", 1)
    assert exact_after == exact_before
    found = re.findall(rb"(?m)^- \*\*([MSHECP][0-9]{2}) ", baseline)
    assert [value.decode() for value in found] == IDS
    assert baseline.split(H6, 1)[1] == old.split(H6, 1)[1]
    assert mirror == (BUNDLE / V42).read_bytes()
    assert len(mirror.decode("utf-8")) == 7928 and mirror.endswith(b"\n")
    before_mirror = at(MIRROR).splitlines(keepends=True)
    after_mirror = mirror.splitlines(keepends=True)
    def outside_selection(lines):
        first = next(i for i, line in enumerate(lines) if line.startswith(b"THEOREM SELECTION"))
        last = next(i for i, line in enumerate(lines) if line.startswith(b"METHOD, EVIDENCE"))
        return lines[1:first] + lines[last:]
    assert outside_selection(before_mirror) == outside_selection(after_mirror)
    assert patch(old, new, BASELINE, "revision9", "revision10-draft") == (BUNDLE / "BASELINE_rev9_to_rev10.diff").read_bytes()
    assert patch(at(MIRROR), mirror, MIRROR, "v41", "v42-draft") == (BUNDLE / "INSTRUCTIONS_v41_to_v42.diff").read_bytes()
    print("Canonical comparison: 27 exact IDs, A–G exact apart from two S02 additions, historical H exact, v42 Unicode 7928.")


def check_custody():
    m = json.loads((D357 / "MANIFEST.json").read_bytes())
    assert (D357 / "MANIFEST.json").read_bytes() == at((D357 / "MANIFEST.json").relative_to(ROOT).as_posix())
    assert len(m["artifacts"]) == 43
    total = 0
    for record in m["artifacts"]:
        path = ROOT / record["path"]
        assert identity(path.read_bytes()) == {key: record[key] for key in ("bytes", "sha256", "git_blob")}
        total += record["bytes"]
    assert total == 1261157
    assert (ROOT / "lcl/verify.py").read_bytes() == at("lcl/verify.py")
    assert git("rev-parse", "refs/tags/lcl-v0.1.0-baseline", "refs/tags/lcl-v0.1.0-baseline^{}").decode().splitlines() == [
        m["protected_tag"], m["protected_peel"]]
    state = (ROOT / "STATE.md").read_text(encoding="utf-8")
    assert state.split("## One next action\n", 1)[1].strip() == "**Independent Director C01/S04 review of D357.**"
    assert "Awaiting the first permissible Director selection under revision 10." in state
    print("D357: all 43 historical artifacts, 1,261,157 bytes, exact. Checker, tag/peel and sole STATE action preserved.")


def prepare():
    assert git("rev-parse", "HEAD").strip().decode() == PREDECESSOR
    modified = set(git("diff", "--name-only", "HEAD").decode().splitlines())
    assert modified <= ALLOWED and ALLOWED - modified <= {"research/CAPABILITY_CATALOG.json"}
    paths = sorted(modified | {HANDOFF})
    integrated, rows = [], []
    for path in paths:
        prior = at(path) if path in modified else b""
        candidate = (ROOT / path).read_bytes()
        if path in modified:
            write(HERE / "prior" / path, prior)
        write(HERE / "candidate" / path, candidate)
        integrated.append(patch(prior,candidate,path,PREDECESSOR,"integrated-review-draft"))
        rows.append({"path":path,"prior":identity(prior) if path in modified else None,"candidate":identity(candidate)})
    verify_policy((ROOT / BASELINE).read_bytes(), (ROOT / MIRROR).read_bytes())
    check_custody()
    write(HERE / "INTEGRATION.diff", b"".join(integrated))
    save_json(HERE / "SOURCE_IDENTITIES.json", {"predecessor": PREDECESSOR, "anchor": ANCHOR, "sources": rows})
    print(f"Archived {len(modified)} changed predecessors and {len(paths)} actual review candidate files.")


def release_check():
    sources = json.loads((HERE / "SOURCE_IDENTITIES.json").read_bytes())["sources"]
    approved = (HERE / "RELEASE_ONLY.diff").read_bytes()
    for row in sources:
        path = row["path"]
        candidate = (HERE / "candidate" / path).read_bytes()
        live = (ROOT / path).read_bytes()
        assert identity(candidate) == row["candidate"]
        if row["prior"] is not None:
            assert identity((HERE / "prior" / path).read_bytes()) == row["prior"]
        if path == BASELINE:
            assert patch(candidate,live,path,"integrated-review-draft","released") == approved
        else:
            assert live == candidate, path
        write(HERE / "released" / path, live)
    verify_policy((ROOT / BASELINE).read_bytes(), (ROOT / MIRROR).read_bytes())
    check_custody()
    print(f"Release-only exact comparison passed. Archived {len(sources)} released source texts.")


if __name__ == "__main__":
    if sys.argv[1:] == ["prepare"]:
        prepare()
    elif sys.argv[1:] == ["release-check"]:
        release_check()
    else:
        raise SystemExit("Use prepare or release-check.")
