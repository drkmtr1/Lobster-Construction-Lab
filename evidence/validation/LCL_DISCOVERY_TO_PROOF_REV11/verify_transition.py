"""Read-only reproduction of revision 11 transition byte and link checks."""
from difflib import unified_diff
from hashlib import sha1, sha256
from pathlib import Path
from urllib.parse import unquote
from zipfile import ZipFile
import json
import re
import subprocess
import sys

evidence = Path(__file__).resolve().parent
repo = evidence.parents[2]
source = json.loads((evidence / "SOURCE_IDENTITIES.json").read_bytes())
baseline = "docs/LCL_DIRECTOR_POLICY_BASELINE.md"
mirror = "chatgpt_project/PROJECT_INSTRUCTIONS.md"
phase = sys.argv[1] if len(sys.argv) > 1 else "draft"
assert phase in {"draft", "release", "historical"}
expected_ids = ("M01 M02 M03 M04 M05 S01 S02 S03 S04 S05 S06 S07 H01 H02 H03 H04 H05 "
                "E01 E02 E03 C01 C02 P01 P02 P03 P04 P05").split()

def git(*args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

def info(data):
    blob = b"blob " + str(len(data)).encode() + b"\0" + data
    return {"bytes": len(data), "sha256": sha256(data).hexdigest(), "git_blob": sha1(blob).hexdigest()}

def span(data, first, last):
    start = data.index(first)
    return data[start:data.index(last, start)]

def checked_ids(data):
    ids = [s.decode() for s in re.findall(rb"^- \*\*([A-Z][0-9]{2})\b", data, flags=re.M)]
    if ids != expected_ids:
        raise ValueError("protected ID sequence mismatch")

def count_mirror(data):
    text = data.decode("utf-8")
    if not text.endswith("\n") or len(text) >= 8000:
        raise ValueError("mirror must end in LF and have fewer than 8,000 Unicode characters")
    return len(text)

def negative(label, operation, data):
    try:
        operation(data)
    except ValueError:
        print(label, "rejected")
    else:
        raise AssertionError(label + " passed unexpectedly")

def change(a, b, p, q):
    old = a.decode("utf-8").splitlines(keepends=True)
    new = b.decode("utf-8").splitlines(keepends=True)
    return "".join(unified_diff(old, new, fromfile=p, tofile=q)).encode("utf-8")

prior, integrated, release = {}, {}, {}
for p, identities in source["archive_paths"].items():
    prior[p] = (evidence / "prior" / p).read_bytes()
    integrated[p] = (evidence / "candidate" / p).read_bytes()
    preview = evidence / "review-preview" / p
    release[p] = preview.read_bytes() if preview.exists() else integrated[p]
    assert git("show", f'{source["predecessor"]}:{p}') == prior[p], p
    for kind, data in (("predecessor", prior[p]), ("integrated_draft", integrated[p]), ("reviewed_release_target", release[p])):
        assert info(data) == identities[kind], (kind, p)
    if phase != "historical":
        expected = integrated[p] if phase == "draft" else release[p]
        assert (repo / p).read_bytes() == expected, p
    if phase != "draft":
        assert (evidence / "released" / p).read_bytes() == release[p], p

with ZipFile(next((evidence / "bundle").glob("*.zip"))) as pack:
    assert not pack.testzip()
    for member in pack.namelist():
        assert pack.read(member) == (evidence / "bundle" / member).read_bytes()
    for p in (baseline, mirror):
        leaf = Path(p).name
        assert pack.read(f"prior/{leaf}") == prior[p]
        assert pack.read(leaf + ".diff") == change(prior[p], pack.read("candidate/" + leaf), "prior/" + leaf, "candidate/" + leaf)

for p, start, end, old, new in (
    ("INTEGRATION.diff", "a", "b", prior, integrated),
    ("RELEASE_ONLY.diff", "candidate", "released", integrated, release),
):
    expected_diff = b"".join(change(old[name], new[name], start + "/" + name, end + "/" + name)
                             for name in source["archive_paths"])
    assert (evidence / p).read_bytes() == expected_diff
assert (evidence / "MIRROR_SPANS.diff").read_bytes() == change(prior[mirror], integrated[mirror], "prior/" + mirror, "candidate/" + mirror)

a = prior[baseline]
b = integrated[baseline]
c = release[baseline]
for document in (a, b, c):
    checked_ids(document)
headings = [
    "  **Discovery-to-proof cycle — mandatory operational emphasis.**",
    "  **Carry the actual bottleneck through exits.**",
    "  **Design for discovery and harvest before repeating.**",
]
added = []
for heading in headings:
    matches = [line for line in b.splitlines(keepends=True) if line.startswith(heading.encode())]
    assert len(matches) == 1
    added.extend(matches)
h01 = next(line for line in a.splitlines(keepends=True) if line.startswith(b"- **H01"))
assert h01 + b"".join(added) in b
remove = b"".join(added)
for data in (b, c):
    operative = span(data, b"## A.", b"## H.")
    assert operative.count(remove) == 1
    assert operative.replace(remove, b"", 1) == span(a, b"## A.", b"## H.")
    assert data[data.index(b"### H.7"):]==a[a.index(b"### H.7"):]
assert b"REVIEW DRAFT" in b.splitlines()[2]
assert b"P04 PASSED" in c.splitlines()[2]
assert len(re.findall(rb"^\| Cycle and bottleneck \|", release["docs/RESEARCH_SELECTION.md"], flags=re.M)) == 1
assert count_mirror(release[mirror]) == source["mirror_final_unicode_count"]
negative("omitted protected ID", checked_ids, c.replace(b"- **S07", b"- **X07", 1))
negative("8,000-character mirror", count_mirror, b"x" * 7999 + b"\n")
state = "STATE.md"
for data in (integrated[state], release[state]):
    restored, count = re.subn(rb"\n\*\*Prospective governance:\*\* .*\n", b"", data)
    assert count == 1 and restored == prior[state]

d = repo / "evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING"
manifest = json.loads((d / "MANIFEST.json").read_bytes())
for x in manifest["artifacts"]:
    p = x["path"]
    expected = {key:x[key] for key in ("bytes", "sha256", "git_blob")}
    assert info((repo / p).read_bytes()) == expected, p
    assert info(git("show", f'{source["predecessor"]}:{p}')) == expected, p
for p in ("research/MASTER_THEOREM_ROADMAP.md", "lcl/verify.py", "tools/recovery_accounting.py", "handoffs/templates/packet_fields.json", "handoffs/templates/closeout_facts.json"):
    assert (repo / p).read_bytes() == git("show", f'{source["predecessor"]}:{p}'), p

# Check only newly introduced Markdown links, resolved from original source paths.
link = re.compile(r"\]\(([^)]+)\)")
newlinks = 0
for p, raw in release.items():
    if not p.endswith(".md"):
        continue
    old = set(link.findall(prior[p].decode("utf-8")))
    for ref in set(link.findall(raw.decode("utf-8"))) - old:
        if "://" in ref:
            continue
        base, _, anchor = unquote(ref).partition("#")
        dest = (repo / p).parent / base if base else repo / p
        if phase == "draft" and dest.resolve() in {evidence / "P04_REVIEW.md", evidence / "README.md"}:
            continue
        assert dest.is_file(), (p, ref)
        if anchor:
            dest_relative = dest.resolve().relative_to(repo).as_posix()
            text = release.get(dest_relative, dest.read_bytes()).decode("utf-8")
            headings = re.findall(r"(?m)^#{1,6}\s+(.*)$", text)
            heading_ids = [re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-") for t in headings]
            assert f'id="{anchor}"' in text or anchor in heading_ids, (p, ref)
        newlinks += 1

print("phase", phase)
print("protected ID sequence", " ".join(expected_ids))
print("unchanged operative bytes outside three added H01 paragraphs, including D.1-D.4")
print("exact predecessor H.1-H.7 history retained; three reproducible diffs and original ZIP checked")
print("D364 immutable artifact records rehashed", len(manifest["artifacts"]), manifest["artifact_bytes"])
print("mirror Unicode characters including final LF", count_mirror(release[mirror]))
print("new local source links checked", newlinks)
print("STATE unchanged except governance locator; roadmap, checker, accounting engine and machine templates retained")
