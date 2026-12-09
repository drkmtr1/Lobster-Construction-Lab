"""Private, local Director transfer with offline Git lineage and payload checks."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import unicodedata
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo


MANIFEST = "TRANSFER_MANIFEST.json"
GOVERNING = frozenset({
    "STATE.md", "AGENTS.md", "research/MASTER_THEOREM_ROADMAP.md",
    "docs/RESEARCH_SELECTION.md", "docs/LCL_DIRECTOR_POLICY_BASELINE.md",
    "docs/RESEARCH_EXECUTION.md", "docs/CONTEXT_PROTOCOL.md",
    "handoffs/RESEARCH_PACKET_TEMPLATE.md", "docs/OPERATIONS.md",
    "docs/REPOSITORY_CONTINUITY.md",
})
ROLES = frozenset({"authority", "governing", "proofs", "reviews", "witnesses", "audit",
                   "admission", "accounting", "recovery", "obligations", "classifications"})
CHECKS = {"direct", "reported", "unavailable"}
SCOPE = "Private Owner-mediated Director review only"
LIMITS = {"members": 20_000, "bytes": 2**31, "manifest_bytes": 16*2**20, "commits": 2000}
_WINDOWS_RESERVED = re.compile(r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³])", re.I)
_OID = r"[0-9a-f]{40}|[0-9a-f]{64}"


class PackageError(ValueError):
    """An exact administrative dependency could not be verified."""


def _need(condition, message):
    if not condition:
        raise PackageError(message)


def wire(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def _pairs(pairs):
    value = {}
    for key, item in pairs:
        _need(key not in value, f"Duplicate JSON key: {key}")
        value[key] = item
    return value


def _json(raw, label):
    try:
        return json.loads(raw, object_pairs_hook=_pairs,
                          parse_constant=lambda s: _need(False, f"Invalid JSON constant: {s}"))
    except (ValueError, UnicodeError) as exc:
        raise PackageError(f"Invalid {label}: {exc}") from exc


def read_plan(path):
    return _json(Path(path).read_bytes(), "Director transfer plan")


def safe_path(value):
    """Accept portable literal paths with a single extraction interpretation."""
    _need(isinstance(value,str) and 0 < len(value.encode("utf-8")) <= 1024,
          "Empty, malformed or overlong archive path")
    parts = value.split("/")
    for part in parts:
        _need(part not in ("", ".", "..") and part[-1:] not in (" ", ".")
              and len(part.encode("utf-8")) <= 255
              and all(ord(c) >= 32 and ord(c) != 127 and c not in '\\<>:"|?*' for c in part)
              and not _WINDOWS_RESERVED.fullmatch(part.split(".")[0].rstrip())
              and part.casefold() != ".git",
              f"Unsafe archive path: {value}")
    return value


def _namespace(paths):
    spelling = {}
    files = set()
    for name in paths:
        safe_path(name)
        parts = name.split("/")
        for i in range(1,len(parts)+1):
            prefix = "/".join(parts[:i])
            normalized = unicodedata.normalize("NFC", prefix).casefold()
            _need(spelling.get(normalized,prefix)==prefix, f"Portable archive name collision: {name}")
            spelling[normalized] = prefix
        _need(name not in files, f"Duplicate archive member: {name}")
        files.add(name)
    for name in files:
        parts = name.split("/")
        _need(all("/".join(parts[:i]) not in files for i in range(1,len(parts))),
              f"Archive file is also a directory: {name}")


def _meta(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}


def _measure(stream, max_bytes, copy=None, blob_length=None):
    h, count = hashlib.sha256(),0
    git_hash = None
    if blob_length is not None:
        git_hash = hashlib.sha1() if blob_length==40 else hashlib.sha256()
        git_hash.update(f"blob {max_bytes}\0".encode())
    while chunk := stream.read(2**20):
        count += len(chunk)
        _need(count <= max_bytes, "Actual payload exceeds its byte reservation")
        h.update(chunk)
        if git_hash is not None:
            git_hash.update(chunk)
        if copy is not None:
            copy.write(chunk)
    meta = {"bytes":count,"sha256":h.hexdigest()}
    return meta if git_hash is None else meta|{"git_blob":git_hash.hexdigest()}


def _id(value, length=None):
    return isinstance(value,str) and re.fullmatch(_OID,value) and (length is None or len(value)==length)


def _identity(meta):
    _need(isinstance(meta,dict) and {"bytes","sha256"} <= set(meta)
          and type(meta["bytes"]) is int and meta["bytes"]>=0 and isinstance(meta["sha256"],str)
          and re.fullmatch(r"[0-9a-f]{64}",meta["sha256"]), "Missing or malformed byte identity")
    return {k:meta[k] for k in ("bytes","sha256")}


def archive_identity(path, expected=None):
    maximum = _identity(expected)["bytes"] if expected is not None else Path(path).stat().st_size
    with Path(path).open("rb") as stream:
        actual = _measure(stream,maximum)
    _need(expected is None or actual==_identity(expected), "Prior archive identity or accessibility failed")
    return actual


def _git(root,*args):
    try:
        result = subprocess.run(["git","--no-optional-locks","--no-replace-objects","-C",str(root),*args],
                                capture_output=True,timeout=30,check=False)
    except (OSError,subprocess.SubprocessError) as exc:
        raise PackageError(f"Git identity check failed: {exc}") from exc
    _need(result.returncode==0,"Git identity check failed: "+result.stderr.decode("utf-8","replace").strip())
    return result.stdout


def _obj_id(kind, raw, length):
    h = hashlib.sha1() if length==40 else hashlib.sha256()
    h.update(f"{kind} {len(raw)}\0".encode())
    h.update(raw)
    return h.hexdigest()


def _commit(raw, length):
    head = raw.split(b"\n\n",1)[0].splitlines()
    _need(bool(head) and head[0].startswith(b"tree "), "Malformed Git commit tree")
    tree = head[0][5:].decode("ascii")
    parents = [line[7:].decode("ascii") for line in head if line.startswith(b"parent ")]
    _need(_id(tree,length) and all(_id(p,length) for p in parents), "Malformed Git commit ancestor")
    return tree,parents


def _tree(raw, length):
    offset, entries = 0,{}
    size = length//2
    while offset<len(raw):
        start = raw.find(b" ",offset)
        separator = raw.find(b"\0",start+1) if start>=0 else -1
        _need(start>offset and separator>start+1 and separator+1+size<=len(raw),
              "Malformed Git tree entry")
        mode,name = raw[offset:start],raw[start+1:separator]
        _need(name not in entries and b"/" not in name
              and mode in (b"40000",b"100644",b"100755",b"120000",b"160000"),
              "Malformed or duplicate Git tree entry")
        entries[name] = mode,raw[separator+1:separator+1+size].hex()
        offset = separator+1+size
    return entries


def _resolve_tree(get, commit, path, length):
    tree,_ = _commit(get("commit",commit),length)
    parts = safe_path(path).split("/")
    for i, part in enumerate(parts):
        found = _tree(get("tree",tree),length).get(part.encode())
        _need(found is not None, f"Tracked path absent at {commit}: {path}")
        mode, tree = found
        _need(mode in ((b"100644",b"100755") if i==len(parts)-1 else (b"40000",)),
              f"Transfer path is a symlink, submodule or other non-regular file: {path}")
    return tree


def _local_file(root, name):
    current = root
    for component in safe_path(name).split("/"):
        current /= component
        st = current.lstat()
        _need(not stat.S_ISLNK(st.st_mode) and not (getattr(st,"st_file_attributes",0)&0x400),
              f"Symlinks or reparse points cannot supply custody: {name}")
    _need(stat.S_ISREG(st.st_mode), f"Custody locator is not a regular file: {name}")
    return current


def _limits(limits):
    out = LIMITS | (limits or {})
    _need(set(out)==set(LIMITS) and all(type(v) is int and v>0 for v in out.values()),
          "Malformed administrative transfer limits")
    return out


def _plan(plan):
    keys = {"schema","checkpoint","ancestry","protected_refs","tracked","custody","materials","checks"}
    _need(isinstance(plan,dict) and keys<=set(plan)<=keys|{"prior"}
          and type(plan["schema"]) is int and plan["schema"]==1 and _id(plan["checkpoint"]),
          "Incomplete or unsupported Director transfer plan")
    checkpoint = plan["checkpoint"]
    length = len(checkpoint)
    _need(isinstance(plan["ancestry"],list) and plan["ancestry"]
          and all(isinstance(pair,list) and len(pair)==2 and pair[0]!=pair[1]
                  and all(_id(x,length) for x in pair) for pair in plan["ancestry"])
          and len({tuple(p) for p in plan["ancestry"]})==len(plan["ancestry"])
          and any(pair[1]==checkpoint for pair in plan["ancestry"]), "Missing or malformed pinned checkpoint ancestry")
    refs = plan["protected_refs"]
    _need(isinstance(refs,dict) and refs and all(
        isinstance(ref,str) and ref.startswith("refs/tags/") and not ref.endswith("/")
        and isinstance(binding,dict) and set(binding)=={"object","peel"}
        and all(_id(x,length) for x in binding.values()) and binding["object"]!=binding["peel"]
        for ref,binding in refs.items()), "Missing or malformed protected annotated references")
    prior = plan.get("prior",{})
    _need(isinstance(prior,dict), "Malformed incremental transfer declarations")
    for key,item in prior.items():
        _need(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}",key) and isinstance(item,dict)
              and set(item)=={"bytes","sha256","locator","verification_receipt"}
              and isinstance(item["locator"],str) and item["locator"].strip(),
              "Missing prior archive locator or verification receipt")
        _identity(item)
        safe_path(item["verification_receipt"])
    _need(isinstance(plan["tracked"],list) and plan["tracked"] and isinstance(plan["custody"],list),
          "Missing tracked or custody inventory")
    tracked, custody, used_prior = {},{},set()
    for record in plan["tracked"]:
        _need(isinstance(record,dict) and "path" in record
              and set(record)<={"path","commit","prior"}, "Malformed tracked transfer entry")
        path, commit = safe_path(record["path"]), record.get("commit",checkpoint)
        _need(_id(commit,length) and (commit,path) not in tracked, f"Duplicate or invalid tracked path: {path}")
        if "prior" in record:
            link = record["prior"]
            _need(isinstance(link,dict) and set(link)=={"id","member"} and link["id"] in prior,
                  f"Missing exact prior reference: {path}")
            safe_path(link["member"])
            used_prior.add(link["id"])
        tracked[commit,path] = record
    for entry in plan["custody"]:
        _need(isinstance(entry,dict) and set(entry)=={"path","bytes","sha256","include","access","locator"}
              and type(entry["include"]) is bool and entry["access"] in {"LOCAL_ONLY","OWNER_MEDIATED","UNAVAILABLE"}
              and (not entry["include"] or entry["access"]=="OWNER_MEDIATED")
              and isinstance(entry["locator"],str) and entry["locator"].strip(), "Malformed private custody entry")
        path = safe_path(entry["path"])
        _need(path not in custody and not any(p==path for _,p in tracked),f"Duplicate or ambiguous custody path: {path}")
        _identity(entry)
        custody[path] = entry
    _need(used_prior==set(prior), "Unused or undeclared incremental archive")
    _need(all((checkpoint,v["verification_receipt"]) in tracked
              and "prior" not in tracked[checkpoint,v["verification_receipt"]]
              or v["verification_receipt"] in custody and custody[v["verification_receipt"]]["include"]
              for v in prior.values()), "Prior verification receipt is not available in the new package")
    review_access = {p for _,p in tracked}|{p for p,v in custody.items() if v["include"]}
    materials = plan["materials"]
    _need(isinstance(materials,dict) and set(materials)==ROLES, "Missing or unknown material dependency roles")
    essential = {"authority","governing","reviews","accounting","obligations","classifications"}
    for role,value in materials.items():
        if isinstance(value,list):
            _need(value and all(isinstance(v,str) and v in review_access for v in value)
                  and len(set(value))==len(value),
                  f"Material dependency missing, duplicate or inaccessible: {role}")
        else:
            _need(role not in essential and isinstance(value,dict) and set(value)=={"status","reason"}
                  and value["status"]=="NOT_APPLICABLE" and isinstance(value["reason"],str) and value["reason"].strip(),
                  f"Material dependency needs an explicit disposition: {role}")
    _need(GOVERNING <= set(materials["governing"])
          and all((checkpoint,p) in tracked for p in GOVERNING), "Current governing dependency absent at checkpoint")
    checks = plan["checks"]
    _need(isinstance(checks,dict) and set(checks)==CHECKS and all(isinstance(x,list) and
        all(isinstance(entry,str) and entry.strip() for entry in x) and len(set(x))==len(x) for x in checks.values()),
        "Direct, reported and unavailable checks must remain separately stated")
    all_checks = [s for items in checks.values() for s in items]
    _need(len(set(all_checks))==len(all_checks), "An identical check has multiple dispositions")
    return tracked,custody,prior


def _object_member(kind, oid):
    return f"git/{kind}s/{oid}.{kind}"


def _tracked_member(checkpoint, commit, path):
    return path if commit==checkpoint else f"git/history/{commit}/{path}"


def _ancestry(get, ancestor, descendant, length, limit):
    queued,seen = [descendant],set()
    while queued:
        current = queued.pop()
        if current in seen:
            continue
        seen.add(current)
        _need(len(seen)<=limit, "Pinned ancestry exceeds the transfer limit")
        if current==ancestor:
            return True
        raw = get(current)
        if raw is not None:
            queued.extend(_commit(raw,length)[1])
    return False


def _prior_payloads(priors, accessible, tracked, limits, length):
    links = {(v["prior"]["id"],v["prior"]["member"]) for v in tracked.values() if "prior" in v}
    result = {}
    for prior_id in sorted(priors):
        _need(prior_id in accessible, f"Prior archive is not actually accessible: {prior_id}")
        source = Path(accessible[prior_id])
        with source.open("rb") as file:
            expected = _identity(priors[prior_id])
            _need(expected["bytes"]<=limits["bytes"],"Prior archive exceeds the configured transfer byte limit")
            _need(_measure(file,expected["bytes"])==expected, "Prior archive identity or accessibility failed")
            file.seek(0)
            with ZipFile(file) as z:
                members = _inventory(z,limits)
                _need(MANIFEST in members, "Wrong prior transfer or prior payload")
                previous = _read_manifest(z,members,limits)
                _need(isinstance(previous.get("payloads"),dict), "Prior payload inventory absent")
                for _,member in sorted(link for link in links if link[0]==prior_id):
                    _need(member!=MANIFEST and member in previous["payloads"] and member in members,
                          "Recorded prior payload is absent")
                    meta = _identity(previous["payloads"][member])
                    with z.open(member) as stream:
                        identified = _measure(stream,meta["bytes"],blob_length=length)
                    _need(_identity(identified)==meta, "Referenced prior payload differs from its manifest")
                    result[prior_id,member] = identified
    return result


def _inventory(z, limits):
    entries = z.infolist()
    _need(len(entries)<=limits["members"] and sum(i.file_size for i in entries)<=limits["bytes"],
          "Archive exceeds requested member or unpacked byte limit")
    _namespace(i.filename for i in entries)
    for item in entries:
        _need(item.orig_filename==item.filename and not item.is_dir()
              and not (item.flag_bits&1) and item.compress_type in (ZIP_STORED,ZIP_DEFLATED)
              and stat.S_IFMT(item.external_attr>>16) in (0,stat.S_IFREG),
              f"Unsupported or unsafe ZIP member: {item.filename}")
    return {entry.filename:entry for entry in entries}


def _read_manifest(z,members,limits):
    _need(members[MANIFEST].file_size<=limits["manifest_bytes"], "Transfer manifest exceeds its byte limit")
    manifest = _json(z.read(MANIFEST),"transfer manifest")
    _need(isinstance(manifest,dict), "Malformed transfer manifest")
    return manifest


class _Writer:
    def __init__(self, archive, limits):
        self.archive, self.limits = archive,limits
        self.payloads, self.size = {},0

    def add(self, name, value, expected=None):
        safe_path(name)
        _need(name not in self.payloads and name!=MANIFEST, f"Duplicate transfer payload: {name}")
        _need(len(self.payloads)+2<=self.limits["members"], "Transfer member limit exceeded")
        available = self.limits["bytes"]-self.size
        known = _meta(value) if isinstance(value,bytes) else _identity(expected)
        _need(known["bytes"]<=available, "Transfer byte limit exceeded")
        item = ZipInfo(name)
        item.compress_type = ZIP_DEFLATED
        item.external_attr = (stat.S_IFREG|0o600)<<16
        if isinstance(value,bytes):
            self.archive.writestr(item,value)
        else:
            with value.open("rb") as source, self.archive.open(item,"w",force_zip64=True) as target:
                _need(_measure(source,known["bytes"],target)==known, f"Custody bytes changed while copying: {name}")
        self.size += known["bytes"]
        self.payloads[name] = known


def _repo_state(root, checkpoint):
    head = _git(root,"rev-parse","--verify","HEAD").decode("ascii").strip()
    checkout = _git(root,"worktree","list","--porcelain","-z").decode("utf-8")
    _need(Path(_git(root,"rev-parse","--show-toplevel").decode("utf-8").strip()).resolve()==root
          and head==checkpoint and len([s for s in checkout.split("\0") if s.startswith("worktree ")])==1
          and not _git(root,"status","--porcelain=v1","-z","--untracked-files=all"),
          "Private package requires the exact clean sole checkpoint checkout")
    return {"head":head,"clean":True,"sole_worktree":True}


def _read_ref(root, ref, binding):
    _git(root,"check-ref-format",ref)
    oid,peel = binding["object"],binding["peel"]
    _need(_git(root,"rev-parse","--verify","--end-of-options",ref).strip().decode("ascii")==oid
          and _git(root,"rev-parse","--verify","--end-of-options",ref+"^{}").strip().decode("ascii")==peel,
          f"Protected local reference changed: {ref}")


def _build(root, plan, output, accessible, limits):
    tracked,custody,priors = _plan(plan)
    checkpoint = plan["checkpoint"]
    length = len(checkpoint)
    root = root.resolve(strict=True)
    _need(not output.exists() and not output.is_symlink(),"Private transfer destination already exists")
    observed = _repo_state(root,checkpoint)
    _need(_git(root,"rev-parse","--show-object-format").strip()==(b"sha1" if length==40 else b"sha256"),
          "Checkpoint hash length disagrees with Git object format")
    with tempfile.TemporaryDirectory(prefix="director-transfer-",dir=output.parent) as tmp:
        staged = Path(tmp)/"package.zip"
        with ZipFile(staged,"x",compression=ZIP_DEFLATED,compresslevel=6) as z:
            writer = _Writer(z,limits)
            objects = {}

            def git_obj(kind, oid):
                _need(_id(oid,length),"Invalid Git object identifier")
                key = kind,oid
                if key not in objects:
                    size = int(_git(root,"cat-file","-s",oid).strip())
                    _need(size<=limits["manifest_bytes"], "Single transferred Git object exceeds the configured in-memory limit")
                    data = _git(root,"cat-file",kind,oid)
                    _need(_obj_id(kind,data,length)==oid, f"Git {kind} bytes do not bind {oid}")
                    if kind!="blob":
                        objects[key]=data
                        writer.add(_object_member(kind,oid),data)
                    return data
                return objects[key]

            commit_set = {checkpoint}
            for ancestor,descendant in plan["ancestry"]:
                commits = _git(root,"rev-list","--ancestry-path",f"--max-count={limits['commits']+1}",
                               f"{ancestor}..{descendant}").decode("ascii").splitlines()
                _need(0<len(commits)<=limits["commits"] and descendant in commits
                      and all(_id(c,length) for c in commits), "Gap or limit in queried Git ancestry")
                commit_set.update((ancestor,*commits))
                _need(len(commit_set)<=limits["commits"],"Total Git ancestry exceeds the configured limit")
            for commit in sorted(commit_set):
                git_obj("commit",commit)
            reachable = lambda oid: objects.get(("commit",oid))
            for ancestor,descendant in plan["ancestry"]:
                _need(_ancestry(reachable,ancestor,descendant,length,limits["commits"]), "Pinned Git ancestry fails")
            _need(all(reachable(commit) is not None for commit,_ in tracked),
                  "A tracked payload commit has no pinned ancestry binding")
            for ref,binding in sorted(plan["protected_refs"].items()):
                _read_ref(root,ref,binding)
                oid,peel = binding["object"],binding["peel"]
                tag = git_obj("tag",oid)
                _need(tag.startswith(f"object {peel}\ntype commit\n".encode()), f"Protected tag does not peel directly: {ref}")
                git_obj("commit",peel)
            bindings = []
            previous = _prior_payloads(priors,accessible,tracked,limits,length)
            for (commit,path),record in sorted(tracked.items()):
                oid = _resolve_tree(git_obj,commit,path,length)
                value = git_obj("blob",oid)
                ident = _meta(value)
                entry = {"commit":commit,"path":path,"git_blob":oid}
                if "prior" in record:
                    link = record["prior"]
                    _need(previous[link["id"],link["member"]]==ident|{"git_blob":oid},
                          f"Prior payload no longer matches Git: {path}")
                    entry.update(prior=link,identity=ident)
                else:
                    member = _tracked_member(checkpoint,commit,path)
                    writer.add(member,value)
                    entry["member"] = member
                bindings.append(entry)
            local_checks = {}
            for path,record in sorted(custody.items()):
                if record["access"]=="UNAVAILABLE":
                    local_checks[path] = "NOT_CHECKED_BY_DECLARED_ACCESS"
                    continue
                value = _local_file(root,path)
                archive_identity(value,record)
                local_checks[path] = "EXECUTOR_BYTES_VERIFIED"
                if record["include"]:
                    writer.add(path,value,record)
            _namespace([MANIFEST,*writer.payloads])
            manifest = {"format":"LCL-DIRECTOR-TRANSFER-1","scope":SCOPE,"plan":plan,
                        "checkout_observation":observed,"payloads":writer.payloads,
                        "tracked_bindings":bindings,"custody_observations":local_checks}
            raw = wire(manifest)
            _need(len(raw)<=limits["manifest_bytes"] and len(raw)+writer.size<=limits["bytes"],
                  "Transfer manifest or full package exceeds configured limits")
            z.writestr(MANIFEST,raw)
        receipt = _verify(staged,accessible,limits)
        _need(_repo_state(root,checkpoint)==observed, "Sole checkout changed during the administrative transfer")
        for ref,binding in plan["protected_refs"].items():
            _read_ref(root,ref,binding)
        # Windows rename is exclusive. On POSIX, link provides the same no-overwrite property.
        if os.name=="nt":
            os.rename(staged,output)
        else:
            os.link(staged,output)
    return receipt|{"path":str(output.resolve())}


def build(root, plan, output, *, accessible=None, limits=None):
    """Create a verified local package at one fresh destination. Performs no publication."""
    try:
        return _build(Path(root),plan,Path(output),accessible or {},_limits(limits))
    except (KeyError,IndexError,TypeError,OSError,BadZipFile,UnicodeError) as exc:
        raise PackageError(f"Cannot create exact private transfer: {exc}") from exc


def _walk(graph, start):
    pending, visited = [start],set()
    while pending:
        node = pending.pop()
        if node not in visited and node in graph:
            visited.add(node)
            pending.extend(graph[node])
    return visited


def _verify(path, accessible, limits, expected=None):
    with path.open("rb") as file:
        maximum = _identity(expected)["bytes"] if expected is not None else path.stat().st_size
        _need(maximum<=limits["bytes"],"Compressed archive exceeds configured byte limit")
        archive_meta = _measure(file,maximum)
        _need(expected is None or archive_meta==_identity(expected),"Transfer archive identity changed")
        file.seek(0)
        with ZipFile(file) as z:
            members = _inventory(z,limits)
            _need(MANIFEST in members, "Transfer manifest missing")
            manifest = _read_manifest(z,members,limits)
            _need(set(manifest)=={"format","scope","plan","checkout_observation","payloads","tracked_bindings",
                                  "custody_observations"} and manifest["format"]=="LCL-DIRECTOR-TRANSFER-1"
                  and manifest["scope"]==SCOPE,"Unknown or altered private transfer format")
            plan = manifest["plan"]
            tracked,custody,priors = _plan(plan)
            checkpoint = plan["checkpoint"]
            length = len(checkpoint)
            _need(manifest["checkout_observation"]=={"head":checkpoint,"clean":True,"sole_worktree":True},
                  "Producer checkout observation differs from the pinned package checkpoint")
            payloads = manifest["payloads"]
            _need(isinstance(payloads,dict) and set(members)=={MANIFEST,*payloads},
                  "Unlisted or missing transfer payload")
            tracked_members, bindings = {},{}
            _need(isinstance(manifest["tracked_bindings"],list),"Malformed tracked path bindings")
            for entry in manifest["tracked_bindings"]:
                commit,p = entry["commit"],entry["path"]
                key = commit,p
                _need(key in tracked and key not in bindings and _id(entry["git_blob"],length),
                      "Incorrect or duplicate tracked path or blob binding")
                record = tracked[key]
                common = {"commit","path","git_blob"}
                if "prior" in record:
                    _need(set(entry)==common|{"identity","prior"} and entry["prior"]==record["prior"],
                          f"Tracked prior indication changed: {p}")
                    _identity(entry["identity"])
                else:
                    member = _tracked_member(checkpoint,commit,p)
                    _need(set(entry)==common|{"member"} and entry["member"]==member
                          and member in payloads and member not in tracked_members, f"Tracked member missing: {p}")
                    tracked_members[member] = entry["git_blob"]
                bindings[key] = entry
            _need(set(bindings)==set(tracked),"Tracked path binding omitted")

            expected_local = {p:("NOT_CHECKED_BY_DECLARED_ACCESS" if x["access"]=="UNAVAILABLE"
                                 else "EXECUTOR_BYTES_VERIFIED") for p,x in custody.items()}
            _need(manifest["custody_observations"]==expected_local,"Private custody observation omitted or changed")
            included_custody = {p for p,x in custody.items() if x["include"]}
            _need(not included_custody.intersection(tracked_members),"Custody collides with another material")
            object_index = {}
            for member,meta in payloads.items():
                expected_meta = _identity(meta)
                _need(set(meta)=={"bytes","sha256"} and members[member].file_size==expected_meta["bytes"],
                      f"Member length or identity malformed: {member}")
                if member in included_custody:
                    _need(expected_meta==_identity(custody[member]), f"Custody member differs: {member}")
                elif member not in tracked_members:
                    match = re.fullmatch(r"git/(commit|tree|tag)s/([0-9a-f]+)\.\1",member)
                    _need(match and _id(match[2],length),f"Unregistered or unauthorized package payload: {member}")
                    object_index[match[1],match[2]] = member
                with z.open(member) as stream:
                    measured = _measure(stream,expected_meta["bytes"],
                                        blob_length=length if member in tracked_members else None)
                _need(_identity(measured)==expected_meta,"Payload bytes or SHA-256 changed: "+member)
                if member in tracked_members:
                    _need(measured["git_blob"]==tracked_members[member],f"Tracked blob identity changed: {member}")
            _need(included_custody<=set(payloads),"Declared inclusive custody member missing")

            objects = {}
            used_objects = set()

            def get(kind, oid):
                key = kind,oid
                _need(key in object_index,f"Missing Git {kind} needed by path or ancestry: {oid}")
                used_objects.add(key)
                if key not in objects:
                    member = object_index[key]
                    _need(members[member].file_size<=limits["manifest_bytes"],"Git evidence object too large to read")
                    raw = z.read(member)
                    _need(_obj_id(kind,raw,length)==oid,f"Git {kind} object identity failed: {oid}")
                    objects[key] = raw
                return objects[key]

            commits = {oid for kind,oid in object_index if kind=="commit"}
            _need(checkpoint in commits and len(commits)<=limits["commits"],"Checkpoint commit absent or excessive history")
            parent_graph = {oid:_commit(get("commit",oid),length)[1] for oid in commits}
            child_graph = {oid:[] for oid in commits}
            for child, parents in parent_graph.items():
                for parent in parents:
                    if parent in child_graph:
                        child_graph[parent].append(child)
            declared = set()
            for ancestor,descendant in plan["ancestry"]:
                relevant = _walk(parent_graph,descendant)&_walk(child_graph,ancestor)
                _need(ancestor in relevant and descendant in relevant,"Pinned ancestry not established by transferred commits")
                declared.update(relevant)
            _need(all(commit in declared for commit,_ in tracked),"Tracked commit not on a pinned path")
            peels = set()
            for ref,binding in plan["protected_refs"].items():
                oid,peel = binding["object"],binding["peel"]
                _need(get("tag",oid).startswith(f"object {peel}\ntype commit\n".encode()) and peel in commits,
                      f"Protected annotated object or peel incorrect: {ref}")
                peels.add(peel)
            _need(commits==declared|peels,"Unneeded Git commit payload, or missing declared lineage")
            proposed = _prior_payloads(priors,accessible,tracked,limits,length)
            for (commit,p),entry in bindings.items():
                oid = _resolve_tree(get,commit,p,length)
                _need(oid==entry["git_blob"], f"Git tree does not bind transferred path: {p}")
                if "prior" in entry:
                    link = entry["prior"]
                    _need(proposed[link["id"],link["member"]]==entry["identity"]|{"git_blob":oid},
                          "Referenced bytes do not bind the exact committed blob")
            for previous in priors.values():
                location = previous["verification_receipt"]
                _need(location in members and members[location].file_size<=limits["manifest_bytes"],
                      "Referenced prior verification receipt missing")
                receipt = _json(z.read(location),"prior verification receipt")
                _need(isinstance(receipt,dict) and receipt.get("verification")=="PASS"
                      and _identity(receipt)==_identity(previous),
                      "Prior verification receipt is stale or malformed")
            _need(used_objects==set(object_index),"Unclaimed Git tree or tag in private transfer")
        file.seek(0)
        _need(_measure(file,archive_meta["bytes"])==archive_meta,"Completed archive changed during verification")
    return {"path":str(path.resolve()),"terminal":checkpoint,"payloads":len(payloads),
            "verification":"PASS","scope":SCOPE,**archive_meta}


def verify(output, *, accessible=None, expected=None, limits=None):
    """Check local package bytes and represented Git proof without using the repository."""
    try:
        return _verify(Path(output),accessible or {},_limits(limits),expected)
    except (AttributeError,KeyError,IndexError,TypeError,OSError,BadZipFile,UnicodeError) as exc:
        raise PackageError(f"Cannot verify exact private transfer: {exc}") from exc
