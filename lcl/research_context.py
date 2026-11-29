"""Read-only research navigation from repository sources."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
from urllib.parse import unquote, urlsplit


ARCHIVE = "evidence/validation/LCL_CONTEXT_OPT_001/STATE_PRE_REFACTOR.md"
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


def corpus(project):
    files = [*LEDGERS, *GUIDES, ARCHIVE]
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
    if direct:
        return build_index(sources, missing), ["Direct source scan. Stored index bypassed."]
    try:
        saved = json.loads(read_text(project / INDEX))
        if not isinstance(saved, dict) or saved.get("schema") != SCHEMA:
            raise ValueError("unsupported index schema")
        if set(saved["sources"]) != sources.keys() or saved["missing_sources"] != missing:
            raise ValueError("source coverage changed")
        if set(saved["entries"]) != sources.keys():
            raise ValueError("missing or extra source entries")
        for path, text in sources.items():
            records = saved["entries"][path]
            if saved["sources"][path] != identity(text) | {"entries": len(records)}:
                raise ValueError(f"source identity or entry count changed: {path}")
            previous = 0
            lines = text.splitlines()
            for entry in records:
                start, end = entry["start"], entry["end"]
                if (type(start) is not int or type(end) is not int
                        or not start == previous + 1 <= end <= len(lines)
                        or not isinstance(entry["heading"], str)
                        or any(not isinstance(entry[key], list)
                               or any(not isinstance(item, str) for item in entry[key])
                               for key in ("identifiers", "mentions"))):
                    raise ValueError(f"invalid source range: {path}")
                previous = end
            if previous != len(lines):
                raise ValueError(f"incomplete source coverage: {path}")
        return saved, []
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return build_index(sources, missing), [
            f"Index unavailable or stale ({exc}). Scanned current sources; stored ranges were bypassed."
        ]


def local_references(project, path, body):
    references = {}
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
        relative = posixpath.normpath(posixpath.join(posixpath.dirname(path), value))
        candidates = list(dict.fromkeys((posixpath.normpath(value), relative) if inline else (relative,)))
        candidates = [candidate for candidate in candidates
                      if (project / candidate).resolve().is_relative_to(project)]
        existing = [candidate for candidate in candidates if (project / candidate).exists()]
        if len(existing) > 1:
            references[literal] = "ambiguous local reference: " + " or ".join(existing)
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


def render_match(project, path, entry, body):
    range_ = f'{path}:{entry["start"]}-{entry["end"]}'
    block = f'- {range_} — {entry["heading"]}\n'
    lines = body.splitlines()
    if lines and (lines[0].startswith("#") or lines[0].startswith("|")):
        lines = lines[1:] if lines[0].startswith("#") else lines
    found = next((line.strip() for line in lines if DISPOSITION.search(line)), "")
    if found:
        block += f"  Source excerpt: {found}\n"
    refs = local_references(project, path, body)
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
        live = build_index(sources, missing)
        matches = match_entries(live, sources, query, task)
        notes.append("No stored index match. Checked the live source corpus directly.")
    if missing:
        notes.append("Missing expected sources: " + ", ".join(missing))
    size = Counter("declaration" if rank == 0 else "mention or keyword" for rank, *_ in matches)
    heading = f"\n## Research navigation for {query}\n\n"
    heading += ("Locators are repository-relative, including when this output is exported. "
                "Excerpts require checking the complete cited passage and any later correction.\n")
    heading += "".join(f"- {note}\n" for note in notes)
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
        block, locator = render_match(project, path, entry, body)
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
        paths = (ARCHIVE, *LEDGERS)
        return "# Live and historical research context\n\n" + current + "".join(
            f"\n\n# Source: {path}\n\n{read_text(project / path)}" for path in paths
        )
    current = ("# Current handoff\n\n" + current.rstrip() +
               "\n\nUse docs/CONTEXT_PROTOCOL.md for intake and primary-source retrieval. "
               "Use context --full for the historical state and four ledgers.\n")
    if task is not None:
        return lookup(project, task, task=True, prefix=current)
    if len(current.encode("utf-8")) > ROUTINE_BYTES:
        raise ValueError("live context exceeds the routine display budget; use context --full and inspect STATE.md")
    return current
