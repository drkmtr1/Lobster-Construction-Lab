"""Read-only engineering continuity checks, with no scientific evaluation."""
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
START="d6eab2900e55a25a50261f5e98c4552702396df1"
BEFORE="4d94f4a8f8b9aca3019bb805c7fcf43e3bb4715f"
PUBLIC="b06615f97ccc68e27c51bf8fe4c2d99d93f14776"
REF="refs/tags/lcl-v0.1.0-baseline"
TAG="fddfc1dd9541324b2ed2de2505bc750b3e3f0b9d"
PEEL="36ea1603602491bf3c1c5b81ed4c23aaa2210e70"
POLICY="docs/LCL_DIRECTOR_POLICY_BASELINE.md"
ROAD="research/MASTER_THEOREM_ROADMAP.md"
UNTOUCHED={
    POLICY,"docs/CONTEXT_PROTOCOL.md","docs/RESEARCH_EXECUTION.md","docs/REPOSITORY_CONTINUITY.md",
    "handoffs/RESEARCH_PACKET_TEMPLATE.md","handoffs/templates/packet_fields.json","lcl/verify.py",
    "tools/v5_native.py","tools/v5_release.py","tools/v5_qualification.py","tools/v5_evidence.py",
    "tools/recovery_accounting.py","tools/governance_metadata.py","chatgpt_project/PROJECT_INSTRUCTIONS.md",
}


def git(*args):
    return subprocess.check_output(["git","--no-optional-locks",*args],cwd=ROOT,timeout=30)


def text(*args):
    return git(*args).decode("utf-8").strip()


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def run():
    head=text("rev-parse","HEAD")
    require(text("merge-base",START,head)==START and text("merge-base",PUBLIC,head)==PUBLIC,
            "Engineering checkout must preserve accepted private ancestry")
    require(text("rev-parse",REF)==TAG and text("rev-parse",REF+"^{}")==PEEL,"Protected reference drift")
    require(text("worktree","list","--porcelain").count("worktree ")==1,"Sole checkout required")
    for path in UNTOUCHED:
        require((ROOT/path).read_bytes()==git("cat-file","blob",START+":"+path),f"Protected bytes changed: {path}")
    changes=git("diff","--name-status","--no-renames","-z",START).decode().strip("\0").split("\0")
    validation="evidence/validation/LCL_WORKFLOW_OPTIMIZATION_20261208/"
    for state,path in zip(changes[::2],changes[1::2],strict=True):
        forbidden=path.startswith(("evidence/","references/","chatgpt_project/")) and not path.startswith(validation)
        scientific=re.match(r"tools/d\d+_",path) is not None
        require(not (forbidden or scientific) and state!="D",f"Historical path changed: {path}")
    policy=(ROOT/POLICY).read_text(encoding="utf-8")
    ids=re.findall(r"(?m)^- \*\*([A-Z]\d{2}) —",policy)
    require(len(ids)==len(set(ids))==27 and all(f"### D.{i} —" in policy for i in range(1,5)),
            "Protected requirements or D subdivisions are absent")
    old=git("cat-file","blob",BEFORE+":"+ROAD).decode("utf-8")
    new=(ROOT/ROAD).read_text(encoding="utf-8")
    fields=lambda body:[line.split("|")[1:3] for line in body.splitlines() if re.match(r"^\| MT-\d\d\b",line)]
    require(len(fields(old))==15 and fields(old)==fields(new),"Canonical milestone scopes changed")
    def coverage(body):
        body=body.replace("\r\n","\n")
        return body[body.index("## C. Accepted coverage"):body.index("## E. Competing proof architectures")]
    require(coverage(old)==coverage(new),"Accepted coverage/complement or dependency text changed")
    registry=json.loads((ROOT/"research/CONTEXT_ARCHIVES.json").read_bytes())
    require(registry["schema"]==1 and len(registry["archives"])==6,"Incomplete exact archives")
    for row in registry["archives"]:
        raw=(ROOT/row["path"]).read_bytes()
        require(raw==git("cat-file","blob",row["checkpoint"]+":"+row["source"]) and
                len(raw)==row["bytes"] and sha256(raw).hexdigest()==row["sha256"] and
                sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==row["git_blob"],
                f"Archive origin mismatch: {row['path']}")
    print(json.dumps(dict(result="PASS",scientific_allocation=0,canonical_ids=ids,
                          unchanged_protected_files=sorted(UNTOUCHED),milestones=15,
                          exact_archives=len(registry["archives"]),history_scope="unchanged",
                          candidate_action=(ROOT/"STATE.md").read_text(encoding="utf-8").split("## One next action")[-1].strip()),
                     ensure_ascii=False,indent=2))


if __name__=="__main__":
    raise SystemExit(run())
