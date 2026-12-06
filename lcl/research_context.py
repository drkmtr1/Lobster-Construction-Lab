"""Read-only research navigation from repository sources."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import PurePosixPath
import posixpath
import re
import subprocess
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
LEDGERS = tuple(f"research/{name}.md" for name in
                ("FINDINGS", "FAILED_HYPOTHESES", "PROOF_OBLIGATIONS", "DECISIONS"))
GUIDES = ("docs/MATHEMATICS.md", "docs/CONSTRUCTION_IMPLEMENTATION.md",
          "docs/RESEARCH_PLAN.md", "docs/METHOD_SELECTION.md")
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


def corpus(project):
    files = [*LEDGERS, *GUIDES, *STATE_ARCHIVES]
    for directory in ("research", "handoffs"):
        files.extend(path.relative_to(project).as_posix()
                     for path in (project / directory).rglob("*.md")
                     if path.is_file() and path.resolve().is_relative_to(project))
    missing = sorted({path for path in files if not (project / path).is_file()
                      or not (project / path).resolve().is_relative_to(project)})
    return {path: read_text(project / path) for path in sorted(set(files) - set(missing))}, missing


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


def archive_origin(path):
    source, checkpoint, blob = STATE_ARCHIVES[path]
    return (f"Archived navigation: {path}. Original source: {source} at {checkpoint} (Git blob {blob}). "
            "Relative archive links use the original source directory. Historical destinations refer to "
            "that checkpoint's tree, and current destinations refer to the checkout. "
            "This archive is not live status or authority.")


def historical_tree(project, checkpoint):
    try:
        result = subprocess.run(
            ["git", "ls-tree", "--full-tree", "-r", "-t", "-z", "--name-only", checkpoint],
            cwd=project, check=True, capture_output=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return set(result.stdout.decode("utf-8", errors="surrogateescape").rstrip("\0").split("\0"))


def local_references(project, path, body, *, checkpoint_paths=None):
    references = {}
    archived = path in STATE_ARCHIVES
    origin = STATE_ARCHIVES[path][0] if archived else path
    for literal, inline in [*((value, False) for value in LINK.findall(body)),
                            *((value, True) for value in INLINE_PATH.findall(body))]:
        try:
            url = urlsplit(literal)
        except ValueError:
            references[literal] = "malformed reference: " + literal
            continue
        value = unquote(url.path)
        if url.scheme or url.netloc or not value or value.startswith(("/", "\\")):
            continue
        relative = posixpath.normpath(posixpath.join(posixpath.dirname(origin), value))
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


def render_match(project, path, entry, body, checkpoint_paths):
    range_ = f'{path}:{entry["start"]}-{entry["end"]}'
    block = f'- {range_} — {entry["heading"]}\n'
    lines = body.splitlines()
    if lines and (lines[0].startswith("#") or lines[0].startswith("|")):
        lines = lines[1:] if lines[0].startswith("#") else lines
    found = next((line.strip() for line in lines if DISPOSITION.search(line)), "")
    if found:
        block += f"  Source excerpt: {found}\n"
    refs = local_references(project, path, body, checkpoint_paths=checkpoint_paths)
    if refs:
        block += "  References: " + "; ".join(refs[:6]) + "\n"
        if len(refs) > 6:
            block += f"  {len(refs) - 6} further references in the cited source range.\n"
    return block, f"- {range_} — full passage and links in source.\n"


def lookup(project, query, *, task=False, direct=False, prefix=""):
    query = query.strip()
    if not query or len(query) > 240 or "\n" in query or "\r" in query:
        raise ValueError("lookup requires a nonempty single-line identifier or keyword of at most 240 characters")
    sources, missing = corpus(project)
    index, notes = checked_index(project, sources, missing, direct)
    matches = match_entries(index, sources, query, task)
    if not matches and not direct and not notes:
        notes.append("No stored index match. Checked the live source corpus directly.")
    matched_paths = {path for _, path, _, _ in matches}
    archives = {path: historical_tree(project, location[1])
                for path, location in STATE_ARCHIVES.items() if path in matched_paths}
    if missing:
        notes.append("Missing expected sources: " + ", ".join(missing))
    size = Counter("declaration" if rank == 0 else "mention or keyword" for rank, *_ in matches)
    heading = f"\n## Research navigation for {query}\n\n"
    heading += ("Locators are repository-relative, including when this output is exported. "
                "Excerpts require checking the complete cited passage and any later correction.\n")
    heading += "".join(f"- {note}\n" for note in notes)
    for path in archives:
        heading += archive_origin(path) + "\n"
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
        block, locator = render_match(project, path, entry, body, archives.get(path))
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


def context(project, *, task=None, full=False):
    current = read_text(project / "STATE.md")
    if full:
        sections = ["# Live and historical research context\n\n", current]
        for path in STATE_ARCHIVES:
            sections.append(f"\n\n# Source: {path}\n\n{archive_origin(path)}\n\n")
            try:
                sections.append(read_text(project / path))
            except (OSError, UnicodeError):
                sections.append(f"INCOMPLETE archived retrieval. Retrieve {path} or the pinned original above.\n")
        for path in LEDGERS:
            sections.append(f"\n\n# Source: {path}\n\n{read_text(project / path)}")
        return "".join(sections)
    current = ("# Current handoff\n\n" + current.rstrip() +
               "\n\nUse docs/CONTEXT_PROTOCOL.md for intake and primary-source retrieval. "
               "Use context --full for both historical state archives and four ledgers.\n")
    if task is not None:
        return lookup(project, task, task=True, prefix=current)
    if len(current.encode("utf-8")) > ROUTINE_BYTES:
        raise ValueError("live context exceeds the routine display budget; use context --full and inspect STATE.md")
    return current
