"""Read-only research navigation from repository sources."""

from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import PurePosixPath
import posixpath
import re
import subprocess
import unicodedata
from urllib.parse import unquote, urlsplit


ARCHIVE = "evidence/validation/LCL_CONTEXT_OPT_001/STATE_PRE_REFACTOR.md"
ARCHIVE_SOURCE = "STATE.md"
ARCHIVE_CHECKPOINT = "61a6da1ebb0b3b8eb2df2a379b322cd1fffc3be7"
ARCHIVE_SOURCE_BLOB = "529140f706e5138e2bbfedadc06aca0d81f0da5e"
REV4_STATE_ARCHIVE = "evidence/validation/LCL_GOVERNANCE_REV4/pre-edit/STATE.md"
WORKFLOW_STATE_ARCHIVE = "evidence/validation/LCL_WORKFLOW_TRANSITION/prior/STATE.md"
WORKFLOW_INTEGRATION_ARCHIVE = "evidence/validation/LCL_WORKFLOW_TRANSITION/pre-integration/STATE.md"
STATE_ARCHIVES = {
    ARCHIVE: (ARCHIVE_SOURCE, ARCHIVE_CHECKPOINT, ARCHIVE_SOURCE_BLOB),
    REV4_STATE_ARCHIVE: (
        "STATE.md", "b7cb86283a63aba5ea003837a47390532915615d",
        "692c6f417e3c837fd86aab2b669e315cf24d372c",
    ),
    WORKFLOW_STATE_ARCHIVE: (
        "STATE.md", "9a923eb6f583cef04b02e6bfc484d1ec5ce6b545",
        "51a3c5e42b4321c563da15170b082d260415b501",
    ),
    WORKFLOW_INTEGRATION_ARCHIVE: (
        "STATE.md", "8736107680c3a78a15d6c2cc6bc2390b214a9834",
        "94778ea998229db7d4af46a5f296a722d051791c",
    ),
}
INDEX = "research/INDEX.json"
ARCHIVE_REGISTRY = "research/CONTEXT_ARCHIVES.json"
OPTIMIZATION_ARCHIVE = "evidence/validation/LCL_WORKFLOW_OPTIMIZATION_20261208"
OPTIMIZATION_LOCATORS = f"{OPTIMIZATION_ARCHIVE}/ARCHIVE_LOCATORS.md"
LEDGERS = tuple(f"research/{name}.md" for name in
                ("FINDINGS", "FAILED_HYPOTHESES", "PROOF_OBLIGATIONS", "DECISIONS"))
GUIDES = ("docs/MATHEMATICS.md", "docs/CONSTRUCTION_IMPLEMENTATION.md",
          "docs/RESEARCH_PLAN.md", "docs/METHOD_SELECTION.md")
LIVE_DOCUMENTS = ("STATE.md", "AGENTS.md", "docs/RESEARCH_SELECTION.md", "docs/OPERATIONS.md",
                  "docs/QUALIFICATION_REGISTER.md")
SCHEMA = 1
ROUTINE_BYTES = 48_000
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
IDENTIFIER = re.compile(
    r"(?<![A-Z0-9])(?:[DPNRLCH]\d+|F-[A-Z0-9-]+|LCL(?:-[A-Z0-9]+){2,}|"
    r"B[2-4](?:-[A-Z0-9]+)+)(?![A-Z0-9])"
)
LINK = re.compile(r"\]\(([^\s()]+)\)")
INLINE_PATH = re.compile(r"`([\w./-]+\.md)`")
DISPOSITION = re.compile(
    r"\b(accept\w*|adopt\w*|blocked|complete|correct\w*|deferred|disposition|"
    r"exclu\w*|fail\w*|incomplete|pending|proved|refut\w*|reject\w*|"
    r"revis\w*|status|supersed\w*|unresolved)\b", re.IGNORECASE
)
GIT_ID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
SHA256_ID = re.compile(r"[0-9a-f]{64}")


def read_text(path):
    # Universal newline handling is intentional. Index identities are portable
    # across checkouts. Immutable evidence uses separate hashes of raw bytes.
    return path.read_text(encoding="utf-8")


def identity(text):
    raw = text.encode("utf-8")
    return {"sha256_lf": sha256(raw).hexdigest(), "utf8_lf_bytes": len(raw)}

ROADMAP = "research/MASTER_THEOREM_ROADMAP.md"
CHECKPOINT_FIELDS = ("Latest completed", "Latest Director acceptance")


def check_roadmap_checkpoint(project):
    """Compare roadmap navigation to explicit STATE references, without adjudicating them."""
    state = read_text(project / "STATE.md")
    roadmap = read_text(project / ROADMAP)
    opening, boundary, _ = roadmap.partition("\n## A. Universal objective\n")
    if not boundary or "## Current navigation\n" not in opening:
        raise ValueError("roadmap checkpoint: missing current navigation block")

    def field(body, name):
        rows = re.findall(rf"^- \*\*{re.escape(name)}:\*\* (.+)$", body, re.MULTILINE)
        if len(rows) != 1:
            raise ValueError(f"roadmap checkpoint: expected one {name} line")
        return rows[0]

    def target(path, literal):
        url = urlsplit(literal)
        if url.scheme or url.netloc or url.query or not url.path:
            raise ValueError(f"roadmap checkpoint: expected local locator: {literal}")
        resolved = (project / PurePosixPath(path).parent / unquote(url.path)).resolve()
        if not resolved.is_relative_to(project.resolve()) or not resolved.is_file():
            raise ValueError(f"roadmap checkpoint: unresolved locator: {literal}")
        if url.fragment:
            anchor = unquote(url.fragment)
            body = read_text(resolved)
            headings = (match[1].lower() for line in body.splitlines()
                        if (match := HEADING.fullmatch(line)))
            slugs = (re.sub(r"[^\w -]", "", heading).replace(" ", "-") for heading in headings)
            if anchor not in slugs and f'id="{anchor}"' not in body:
                raise ValueError(f"roadmap checkpoint: unresolved fragment: {literal}")
        return resolved, unquote(url.fragment)

    for name in CHECKPOINT_FIELDS:
        expected = field(state, name)
        recorded = field(opening, name)
        left = LINK.findall(expected)
        right = LINK.findall(recorded)
        if (expected.split(" [", 1)[0] != recorded.split(" [", 1)[0] or len(left) != 1 or len(right) != 1
                or target("STATE.md", left[0]) != target(ROADMAP, right[0])):
            raise ValueError(f"roadmap checkpoint: {name} disagrees with STATE")
        investigation = re.match(r"D\d+\b", expected)
        record, _ = target("STATE.md", left[0])
        if investigation is None:
            raise ValueError(f"roadmap checkpoint: missing investigation for {name}")
        record_name = ("CLOSEOUT.md" if name == "Latest completed"
                       else f"{investigation[0]}_ACCEPTANCE.md")
        if record.name != record_name or not re.search(
                rf"\b{investigation[0]}\b", read_text(record).split("\n", 1)[0]):
            raise ValueError(f"roadmap checkpoint: wrong {name} record")

    action_links = LINK.findall(field(opening, "Current action"))
    if len(action_links) != 1 or target(ROADMAP, action_links[0]) != (
            (project / "STATE.md").resolve(), "one-next-action"):
        raise ValueError("roadmap checkpoint: current action must link to STATE's one next action")
    objective_row = field(opening, "Primary objective")
    source_row = field(state, "Primary milestone closure objective")
    if re.findall(r"\bA\d+\b", objective_row.split(" [", 1)[0]) != re.findall(
            r"\bA\d+\b", source_row.split(" [", 1)[0]):
        raise ValueError("roadmap checkpoint: primary objective disagrees with STATE")
    objective = LINK.findall(objective_row)
    source = LINK.findall(source_row)
    if not objective or not source or target(ROADMAP, objective[0]) != target("STATE.md", source[0]):
        raise ValueError("roadmap checkpoint: primary objective locator disagrees with STATE")
    for literal in objective[1:]:
        target(ROADMAP, literal)


def unique_archive_metadata(pairs):
    values = {}
    for name, value in pairs:
        if name in values:
            raise ValueError(f"duplicate context archive metadata key: {name}")
        values[name] = value
    return values


def valid_archive_path(path):
    if not isinstance(path, str) or not path or any(c in path for c in ("\\", ":", "\n", "\r", "\0")):
        return False
    normalized = PurePosixPath(path)
    return (not normalized.is_absolute() and normalized.as_posix() == path
            and not {".", ".."}.intersection(normalized.parts) and normalized.suffix == ".md")


def archive_path_key(path):
    return unicodedata.normalize("NFC", path).casefold()


def required_optimization_archives(project):
    sources = (*LIVE_DOCUMENTS, ROADMAP)
    origin_map = project / OPTIMIZATION_LOCATORS
    root = project.resolve()
    live_paths = (project / source for source in sources)
    linked = any(path.resolve().is_relative_to(root) and path.is_file() and OPTIMIZATION_ARCHIVE in read_text(path)
                 for path in live_paths)
    if not linked and not origin_map.is_file():
        return set()
    if not origin_map.resolve().is_relative_to(root) or not origin_map.is_file():
        raise ValueError("current context links require the optimization archive origin map")
    return {f"{OPTIMIZATION_ARCHIVE}/prior/{source}" for source in sources}


def registered_archives(project):
    path = project / ARCHIVE_REGISTRY
    required = required_optimization_archives(project)
    if not path.resolve().is_relative_to(project.resolve()):
        raise ValueError("context archive registry is outside the repository")
    try:
        registry = json.loads(read_text(path), object_pairs_hook=unique_archive_metadata)
    except FileNotFoundError:
        if required:
            raise ValueError("current context links require the context archive registry") from None
        return {}
    if (not isinstance(registry, dict) or registry.keys() != {"schema", "archives"}
            or type(registry["schema"]) is not int or registry["schema"] != 1
            or not isinstance(registry["archives"], list)):
        raise ValueError("invalid context archive registry")
    locations = {}
    seen = {archive_path_key(path) for path in STATE_ARCHIVES}
    origins = {(value[1], archive_path_key(value[0])) for value in STATE_ARCHIVES.values()}
    for row in registry["archives"]:
        if (not isinstance(row, dict)
                or row.keys() != {"path", "source", "checkpoint", "git_blob", "bytes", "sha256"}
                or not valid_archive_path(row["path"]) or not row["path"].startswith("evidence/validation/")
                or not valid_archive_path(row["source"]) or row["path"] == row["source"]
                or not all(isinstance(row[key], str) and GIT_ID.fullmatch(row[key])
                           for key in ("checkpoint", "git_blob"))
                or len(row["checkpoint"]) != len(row["git_blob"])
                or type(row["bytes"]) is not int or row["bytes"] < 0
                or not isinstance(row["sha256"], str) or not SHA256_ID.fullmatch(row["sha256"])):
            raise ValueError("invalid context archive provenance row")
        key = archive_path_key(row["path"])
        origin = row["checkpoint"], archive_path_key(row["source"])
        if key in seen:
            raise ValueError(f"duplicate context archive path: {row['path']}")
        if origin in origins:
            raise ValueError(f"duplicate context archive source at checkpoint: {row['source']}")
        seen.add(key)
        origins.add(origin)
        locations[row["path"]] = row
    if required - locations.keys():
        missing = ", ".join(sorted(required - locations.keys()))
        raise ValueError(f"context archive registry omits required preserved sources: {missing}")
    return locations


def archive_matches(data, record):
    if len(data) != record["bytes"] or sha256(data).hexdigest() != record["sha256"]:
        return False
    header = f"blob {len(data)}\0".encode("ascii")
    git_hash = sha1 if len(record["git_blob"]) == 40 else sha256
    return git_hash(header + data).hexdigest() == record["git_blob"]


def archive_bytes(project, record):
    copy = project / record["path"]
    local = None
    copy_status = "relocated file unavailable"
    if not copy.resolve().is_relative_to(project.resolve()):
        copy_status = "relocated file outside repository"
    else:
        try:
            raw = copy.read_bytes()
            if archive_matches(raw, record):
                local = raw
                copy_status = "relocated file identity verified"
            else:
                copy_status = "relocated file identity mismatch"
        except OSError:
            pass
    try:
        ref = f"{record['checkpoint']}:{record['source']}"
        pinned = subprocess.run(["git", "--no-optional-locks", "--no-replace-objects", "show", ref],
                                cwd=project, check=True, capture_output=True,
                                timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return local, copy_status + ", pinned Git source unavailable", False
    if not archive_matches(pinned, record):
        return local, copy_status + ", pinned Git source identity mismatch", False
    if local is None:
        return pinned, copy_status + ", using verified pinned Git source bytes", False
    return local, "relocated file and pinned Git source both verified", True


def registered_archive_contents(project):
    archives = {}
    for path, record in registered_archives(project).items():
        raw, status, verified = archive_bytes(project, record)
        body = None
        if raw is not None:
            try:
                body = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
            except UnicodeDecodeError:
                status += ", archived Markdown is not UTF-8"
                verified = False
        archives[path] = (record, body, status, verified)
    return archives


def check_archive_continuity(project):
    for path, (_, _, status, verified) in registered_archive_contents(project).items():
        if not verified:
            raise ValueError(f"context archive continuity: {path}: {status}")


def corpus(project, registered=None):
    if registered is None:
        registered = registered_archive_contents(project)
    files = [*LEDGERS, *GUIDES, *STATE_ARCHIVES]
    files.extend(path for path in LIVE_DOCUMENTS if (project / path).is_file())
    for directory in ("research", "handoffs"):
        files.extend(path.relative_to(project).as_posix()
                     for path in (project / directory).rglob("*.md")
                     if path.is_file() and path.resolve().is_relative_to(project))
    missing = sorted({path for path in files if not (project / path).is_file()
                      or not (project / path).resolve().is_relative_to(project)})
    sources = {path: read_text(project / path) for path in sorted(set(files) - set(missing))}
    for path, (_, body, _, _) in registered.items():
        if body is None:
            missing.append(path)
        else:
            sources[path] = body
    return sources, sorted(missing)


def identifiers(value):
    return set(IDENTIFIER.findall(value.upper()))


def entries_for(path, text):
    lines = text.splitlines()
    file_ids = identifiers(PurePosixPath(path).stem)
    marks = []
    in_fence = ""
    for number, line in enumerate(lines, 1):
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            marker = stripped[:3]
            if not in_fence:
                in_fence = marker
            elif in_fence == marker:
                in_fence = ""
            continue
        if in_fence:
            continue
        heading = HEADING.fullmatch(line)
        if heading:
            marks.append((number, heading[1]))
        elif path in LEDGERS and line.startswith("|") and identifiers(line.split("|")[1]):
            marks.append((number, line.split("|")[1].strip()))
    if not marks or marks[0][0] > 1:
        marks.insert(0, (1, PurePosixPath(path).stem))
    for j, (start, title) in enumerate(marks):
        end = marks[j + 1][0] - 1 if j + 1 < len(marks) else len(lines)
        if not end:
            continue
        body = "\n".join(lines[start - 1:end])
        declared = identifiers(title) | file_ids
        yield {"start": start, "end": end, "heading": title,
               "identifiers": sorted(declared), "mentions": sorted(identifiers(body) - declared)}


def build_index(sources, missing):
    by_source = {path: list(entries_for(path, text)) for path, text in sources.items()}
    return {"schema": SCHEMA, "missing_sources": missing,
            "sources": {path: identity(text) | {"entries": len(by_source[path])}
                        for path, text in sources.items()},
            "entries": by_source}


def index_document(project):
    return json.dumps(build_index(*corpus(project)), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def checked_index(project, sources, missing, direct):
    live = build_index(sources, missing)
    if direct:
        return live, ["Direct source scan. Stored index bypassed."]
    try:
        saved = json.loads(read_text(project / INDEX))
        if not isinstance(saved, dict) or saved.get("schema") != SCHEMA:
            raise ValueError("unsupported index schema")
        if set(saved["sources"]) != sources.keys() or saved["missing_sources"] != missing:
            raise ValueError("source coverage changed")
        if set(saved["entries"]) != sources.keys():
            raise ValueError("missing or extra source entries")
        for path, expected in live["entries"].items():
            stored = saved["entries"][path]
            if saved["sources"][path] != live["sources"][path] | {"entries": len(stored)}:
                raise ValueError(f"source identity or entry count changed: {path}")
            # Serialize both so JSON types also agree (e.g. true and 1).
            if json.dumps(stored, sort_keys=True) != json.dumps(expected, sort_keys=True):
                raise ValueError(f"invalid source range or inconsistent source-derived metadata: {path}")
        return live, []
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return live, [
            f"Index unavailable or stale ({exc}). Scanned current sources; stored ranges were bypassed."
        ]


def archive_origin(path, location=None):
    source, checkpoint, blob = location if location is not None else STATE_ARCHIVES[path]
    return (f"Archived navigation: {path}. Original source: {source} at {checkpoint} (Git blob {blob}). "
            "Relative archive links use the original source directory. Historical destinations refer to "
            "that checkpoint's tree, and current destinations refer to the checkout. "
            "This archive is not live status or authority.")


def historical_tree(project, checkpoint):
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "--no-replace-objects", "ls-tree",
             "--full-tree", "-r", "-t", "-z", "--name-only", checkpoint],
            cwd=project, check=True, capture_output=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return set(result.stdout.decode("utf-8", errors="surrogateescape").rstrip("\0").split("\0"))


def local_references(project, path, body, *, checkpoint_paths=None, original_source=None):
    references = {}
    if original_source is None and path in STATE_ARCHIVES:
        original_source = STATE_ARCHIVES[path][0]
    archived = original_source is not None
    origin = original_source if archived else path
    for literal, inline in [*((value, False) for value in LINK.findall(body)),
                            *((value, True) for value in INLINE_PATH.findall(body))]:
        try:
            url = urlsplit(literal)
        except ValueError:
            references[literal] = "malformed reference: " + literal
            continue
        value = unquote(url.path)
        if url.scheme or url.netloc or (not value and not url.fragment) or value.startswith(("/", "\\")):
            continue
        relative = posixpath.normpath(posixpath.join(posixpath.dirname(origin), value)) if value else origin
        candidates = list(dict.fromkeys((posixpath.normpath(value), relative) if inline else (relative,)))
        current = [candidate for candidate in candidates
                   if (project / candidate).resolve().is_relative_to(project)
                   and (project / candidate).exists()]
        historical = [candidate for candidate in candidates
                      if checkpoint_paths is not None and candidate in checkpoint_paths] if archived else []
        existing = list(dict.fromkeys([*historical, *current]))
        if len(existing) > 1:
            references[literal] = "ambiguous local reference: " + " or ".join(existing)
        elif archived:
            target = (existing or candidates)[0] + (f"#{url.fragment}" if url.fragment else "")
            if checkpoint_paths is None:
                label = "current, historical tree unavailable" if current else "historical tree unavailable"
            elif current and historical:
                label = "historical + current"
            elif historical:
                label = "historical only"
            elif current:
                label = "current only"
            else:
                label = "missing from checkpoint and current"
            references[literal] = f"{label}: {target}"
        elif not existing:
            references[literal] = "missing or outside repository: " + literal
        else:
            references[literal] = existing[0] + (f"#{url.fragment}" if url.fragment else "")
    return sorted(set(references.values()))


def match_entries(index, sources, query, task):
    needle = query.casefold()
    identifier = query.upper()
    exact = task or IDENTIFIER.fullmatch(identifier)
    matches = []
    for path, entries in index["entries"].items():
        lines = sources[path].splitlines()
        for entry in entries:
            start, end = entry["start"], entry["end"]
            body = "\n".join(lines[start - 1:end])
            if identifier in entry["identifiers"]:
                rank = 0
            elif identifier in entry["mentions"]:
                rank = 1
            elif not exact and needle in f"{path}\n{body}".casefold():
                rank = 2
            else:
                continue
            matches.append((rank, path, entry, body))
    return sorted(matches, key=lambda row: (row[0], row[1] not in LEDGERS, row[1], row[2]["start"]))


def render_match(project, path, entry, body, checkpoint_paths, original_source=None):
    range_ = f'{path}:{entry["start"]}-{entry["end"]}'
    block = f'- {range_} — {entry["heading"]}\n'
    lines = body.splitlines()
    if lines and (lines[0].startswith("#") or lines[0].startswith("|")):
        lines = lines[1:] if lines[0].startswith("#") else lines
    found = next((line.strip() for line in lines if DISPOSITION.search(line)), "")
    if found:
        block += f"  Source excerpt: {found}\n"
    refs = local_references(project, path, body, checkpoint_paths=checkpoint_paths,
                            original_source=original_source)
    if refs:
        block += "  References: " + "; ".join(refs[:6]) + "\n"
        if len(refs) > 6:
            block += f"  {len(refs) - 6} further references in the cited source range.\n"
    return block, f"- {range_} — full passage and links in source.\n"


def lookup(project, query, *, task=False, direct=False, prefix="", scope="all"):
    query = query.strip()
    if not query or len(query) > 240 or "\n" in query or "\r" in query:
        raise ValueError("lookup requires a nonempty single-line identifier or keyword of at most 240 characters")
    if scope not in {"all", "current", "historical"}:
        raise ValueError("invalid research navigation scope")
    registered = registered_archive_contents(project) if scope != "current" else {}
    locations = STATE_ARCHIVES | {
        path: (record["source"], record["checkpoint"], record["git_blob"])
        for path, (record, _, _, _) in registered.items()
    }
    sources, missing = corpus(project, registered)
    if scope != "all":
        historic = scope == "historical"
        sources = {path: text for path, text in sources.items() if (path in locations) == historic}
        missing = [path for path in missing if (path in locations) == historic]
    index, notes = checked_index(project, sources, missing, direct or scope != "all")
    matches = match_entries(index, sources, query, task)
    if not matches and not direct and not notes:
        notes.append("No stored index match. Checked the live source corpus directly.")
    matched_paths = {path for _, path, _, _ in matches}
    checkpoints = {locations[path][1] for path in locations.keys() & matched_paths}
    checkpoint_paths = {checkpoint: historical_tree(project, checkpoint) for checkpoint in checkpoints}
    archives = {path: checkpoint_paths[locations[path][1]] for path in sorted(locations.keys() & matched_paths)}
    if missing:
        notes.append("Missing expected sources: " + ", ".join(missing))
    size = Counter("declaration" if rank == 0 else "mention or keyword" for rank, *_ in matches)
    heading = f"\n## Research navigation for {query}\n\n"
    if scope != "all":
        heading += f"Source scope: {scope}.\n"
    heading += ("Locators are repository-relative, including when this output is exported. "
                "Excerpts require checking the complete cited passage and any later correction.\n")
    heading += "".join(f"- {note}\n" for note in notes)
    for path, (_, _, status, verified) in registered.items():
        if not verified:
            heading += f"- Archived source availability for {path}: {status}.\n"
    for path in archives:
        heading += archive_origin(path, locations[path]) + "\n"
    if len(matches) > 1:
        heading += (f"{len(matches)} matches ({size['declaration']} identifier headings/files and "
                    f"{size['mention or keyword']} other references). Multiple records may be historical "
                    "or corrective. No automatic precedence is inferred.\n")
    if not matches:
        heading += ("No match in the indexed corpus. This is not evidence of absence. "
                    "Try a keyword or direct Git source search.\n")
    fallback = ('\nDirect search: python -m lcl lookup "identifier or keyword" --source; '
                'git grep -ni -F -e "keyword" -- research handoffs docs. '
                "For the complete historical state and ledgers use python -m lcl context --full.\n")
    result = prefix + heading
    budget = ROUTINE_BYTES - len(result.encode("utf-8")) - len(fallback.encode("utf-8")) - 360
    if budget < 0:
        raise ValueError("live context exceeds the routine display budget; use context --full and inspect STATE.md")
    shown = omitted_details = 0
    blocks = []
    for _, path, entry, body in matches:
        block, locator = render_match(project, path, entry, body, archives.get(path),
                                      locations[path][0] if path in locations else None)
        if len(block.encode("utf-8")) > budget:
            block = locator
            if len(block.encode("utf-8")) > budget:
                break
            omitted_details += 1
        blocks.append(block)
        shown += 1
        budget -= len(block.encode("utf-8"))
    result += "".join(blocks)
    if omitted_details or shown != len(matches):
        result += (f"\nRoutine output budget: {omitted_details} abbreviated to source locators, "
                   f"{len(matches) - shown} additional matches omitted. Use the direct source search below "
                   "and inspect the complete primary passages.\n")
    return result + fallback


def context(project, *, task=None, full=False, archives=False):
    if archives:
        result = ["# Historical context archive locators\n\n"]
        for path, location in STATE_ARCHIVES.items():
            result.append(archive_origin(path, location) + "\n\n")
        for path, (record, _, status, _) in registered_archive_contents(project).items():
            location = record["source"], record["checkpoint"], record["git_blob"]
            result.append(f"{archive_origin(path, location)} {status}.\n\n")
        result.append('Use python -m lcl lookup "keyword" --scope historical for source passages.\n')
        return "".join(result)
    current = read_text(project / "STATE.md")
    if full:
        sections = ["# Live and historical research context\n\n", current]
        for path in STATE_ARCHIVES:
            sections.append(f"\n\n# Source: {path}\n\n{archive_origin(path)}\n\n")
            try:
                sections.append(read_text(project / path))
            except (OSError, UnicodeError):
                sections.append(f"INCOMPLETE archived retrieval. Retrieve {path} or the pinned original above.\n")
        for path, (record, body, status, _) in registered_archive_contents(project).items():
            location = record["source"], record["checkpoint"], record["git_blob"]
            sections.append(f"\n\n# Source: {path}\n\n{archive_origin(path, location)}\n\n{status}.\n\n")
            sections.append(body if body is not None else "INCOMPLETE archived retrieval.\n")
        for path in LEDGERS:
            sections.append(f"\n\n# Source: {path}\n\n{read_text(project / path)}")
        return "".join(sections)
    current = ("# Current handoff\n\n" + current.rstrip() +
               "\n\nUse docs/CONTEXT_PROTOCOL.md for intake and primary-source retrieval. "
               "Use context --archives for historical source locators and context --full for complete archives and ledgers.\n")
    if task is not None:
        return lookup(project, task, task=True, prefix=current)
    if len(current.encode("utf-8")) > ROUTINE_BYTES:
        raise ValueError("live context exceeds the routine display budget; use context --full and inspect STATE.md")
    return current
