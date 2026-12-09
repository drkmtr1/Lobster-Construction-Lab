"""Source-bound capability navigation. Scientific dispositions live in their cited sources."""

from bisect import bisect_left
from collections import Counter
import json
from pathlib import PurePosixPath
import re

from .research_context import ROUTINE_BYTES, identity, read_text


LEGACY = "research/CAPABILITY_LEGACY.json"
CATALOG = "research/CAPABILITY_CATALOG.json"
REGISTERS = ("research/FINDINGS.md", "research/FAILED_HYPOTHESES.md", "research/PROOF_OBLIGATIONS.md")
SCHEMA = 1
PAGE_SIZE = 8
KINDS = (
    "standalone-supplier", "extension-supplier", "conditional-consumer", "exact-extractor",
    "reduction", "reconstruction", "continuation", "formulation", "finite-certificate",
    "obstruction", "obligation",
)
STATES = ("pending", "accepted", "conditional", "incomplete", "refuted", "open", "deferred", "superseded")
TEXT_FIELDS = ("title", "mechanism", "input", "topology", "domain", "ports", "resources", "output", "exclusion")
LIST_FIELDS = ("investigations", "aliases", "dependencies", "primary", "disposition", "navigation", "supersedes")
FIELDS = set(TEXT_FIELDS + LIST_FIELDS + ("id", "kind", "status", "compatibility"))
CLAIM_ID = re.compile(r"K-[A-Z0-9]+(?:-[A-Z0-9]+)*")
BLOCK = re.compile(r"^```lcl-capability[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
WORDS = re.compile(r"[^\W_]+")
COMMON = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "of", "on", "or", "the", "to", "with"}
SEARCH_FIELDS = ("input", "output", "mechanism", "domain", "topology", "exclusion",
                 "ports", "resources", "quota", "dependency", "compatibility")
EXACT_SEARCH_FIELDS = ("kind", "status", "source_path", "compatible_with", "compatibility_mode")
COMPATIBILITY_MODES = ("verified", "analogy")
WEIGHTS = {"title": 4, "aliases": 4, "investigations": 4, "mechanism": 3, "input": 2, "output": 2,
           "topology": 2, "domain": 2, "exclusion": 2, "ports": 1, "resources": 1, "dependency": 1,
           "compatibility": 1, "id": 4}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate metadata key: {key}")
        result[key] = value
    return result


def decode(text):
    return json.loads(text, object_pairs_hook=unique_object)


def encode(catalog):
    return json.dumps(catalog, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def text_field(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 1000 and "\n" not in value and "\r" not in value


def validate(record, origin):
    if not isinstance(record, dict) or record.keys() != FIELDS:
        raise ValueError(f"{origin}: capability fields do not match schema {SCHEMA}")
    if not isinstance(record["id"], str) or len(record["id"]) > 96 or not CLAIM_ID.fullmatch(record["id"]):
        raise ValueError(f"{origin}: invalid claim ID")
    if record["kind"] not in KINDS or record["status"] not in STATES:
        raise ValueError(f"{origin}: invalid capability kind or disposition")
    for field in TEXT_FIELDS:
        if not text_field(record[field]):
            raise ValueError(f"{origin}: invalid or missing {field}")
    for field in LIST_FIELDS:
        values = record[field]
        if not isinstance(values, list) or len(values) > 24 or not all(map(text_field, values)):
            raise ValueError(f"{origin}: invalid {field}")
        if len(set(values)) != len(values):
            raise ValueError(f"{origin}: repeated {field}")
    if not all(record[field] for field in ("investigations", "primary", "disposition")):
        raise ValueError(f"{origin}: missing investigation or source references")
    if record["id"] in record["supersedes"] or any(not CLAIM_ID.fullmatch(item) for item in record["supersedes"]):
        raise ValueError(f"{origin}: invalid supersession target")
    links = record["compatibility"]
    if not isinstance(links, list) or len(links) > 8:
        raise ValueError(f"{origin}: invalid compatibility list")
    for link in links:
        if (not isinstance(link, dict) or link.keys() != {"mode", "target", "basis"}
                or link["mode"] not in COMPATIBILITY_MODES
                or not all(text_field(link[key]) for key in ("target", "basis"))):
            raise ValueError(f"{origin}: invalid compatibility entry")


def build_catalog(project):
    sources = {}
    texts = {}
    selectable = {}
    locators = {}

    def source(path):
        if path in texts:
            return texts[path]
        candidate = PurePosixPath(path)
        if (not path or candidate.is_absolute() or ".." in candidate.parts or candidate.as_posix() != path
                or "\\" in path or ":" in path or not (project / path).resolve().is_relative_to(project.resolve())):
            raise ValueError(f"invalid repository-relative capability source: {path}")
        texts[path] = read_text(project / path)
        sources[path] = identity(texts[path])
        return texts[path]

    def locate(value):
        if value in locators:
            return locators[value]
        path, sep, selector = value.partition("::")
        text = source(path)
        if not sep:
            return value
        if path not in selectable:
            lines = text.splitlines()
            # A ledger can cite its own heading. The fenced JSON is not a source passage.
            if path in REGISTERS:
                newlines = [match.start() for match in re.finditer("\n", text)]
                for block in BLOCK.finditer(text):
                    start = bisect_left(newlines, block.start())
                    end = bisect_left(newlines, block.end()) + 1
                    lines[start:end] = [""] * (end - start)
            selectable[path] = lines
        matches = [i for i, line in enumerate(selectable[path], 1) if selector and selector in line]
        if len(matches) != 1:
            raise ValueError(f"missing or ambiguous source selector: {value}")
        locators[value] = f"{path}:{matches[0]}"
        return locators[value]

    old = decode(source(LEGACY))
    if (not isinstance(old, dict) or old.keys() != {"schema", "groups"}
            or type(old["schema"]) is not int or old["schema"] != SCHEMA
            or not isinstance(old["groups"], list) or len(old["groups"]) > 64):
        raise ValueError("invalid or oversized legacy map")
    occurrences = [(record, f"{LEGACY} group {i}") for i, record in enumerate(old["groups"], 1)]
    for path in REGISTERS:
        text = source(path)
        matches = list(BLOCK.finditer(text))
        if len(matches) != len(re.findall(r"^```lcl-capability[ \t]*$", text, re.MULTILINE)):
            raise ValueError(f"{path}: unclosed capability block")
        for block in matches:
            origin = f"{path}:{text.count(chr(10), 0, block.start()) + 1}"
            item = decode(block[1])
            if not isinstance(item, dict) or type(item.get("schema")) is not int or item["schema"] != SCHEMA:
                raise ValueError(f"{origin}: unsupported capability schema")
            occurrences.append(({key: value for key, value in item.items() if key != "schema"}, origin))

    claims = {}
    for record, origin in occurrences:
        validate(record, origin)
        key = record["id"]
        if key in claims:
            raise ValueError(f"duplicate claim ID {key}: {claims[key]['origin']} and {origin}")
        locators = {f"{field}_locators": [locate(ref) for ref in record[field]]
                    for field in ("primary", "disposition", "navigation")}
        claims[key] = record | locators | {"origin": origin}
    for key, record in claims.items():
        for prior in record["supersedes"]:
            if prior not in claims or claims[prior]["status"] != "superseded":
                raise ValueError(f"{key}: predecessor {prior} needs an explicit superseded disposition")
    return {"schema": SCHEMA, "legacy_groups": len(old["groups"]), "claims": claims, "sources": sources}


def load_catalog(project, *, direct=False):
    live = build_catalog(project)
    if direct:
        return live, "Direct scan of the legacy map and authoritative claim blocks."
    try:
        if read_text(project / CATALOG) != encode(live):
            return live, "Stored catalog inconsistent or stale. Bypassed using source-derived records."
    except (OSError, ValueError):
        return live, "Stored catalog unavailable. Bypassed using source-derived records."
    return live, ""


def tokens(text):
    return set(WORDS.findall(text.casefold())) - COMMON


def search_text(record, field):
    if field == "quota":
        return " ".join(record[key] for key in ("input", "topology", "domain", "ports", "resources", "mechanism"))
    if field == "dependency":
        return " ".join(record["dependencies"])
    if field == "compatibility":
        return " ".join(f"{link['mode']} {link['target']} {link['basis']}" for link in record["compatibility"])
    value = record[field]
    return " ".join(value) if isinstance(value, list) else value


def matches_exact_facets(record, facets):
    for field in ("kind", "status"):
        if facets.get(field) and record[field] not in facets[field]:
            return False
    path_filters = facets.get("source_path", ())
    if path_filters:
        paths = [reference.partition("::")[0].casefold()
                 for field in ("primary", "disposition", "navigation") for reference in record[field]]
        paths.append(record["origin"].partition(":")[0].casefold())
        if any(not term.strip() or not any(term.strip().casefold() in path for path in paths)
               for term in path_filters):
            return False
    if any(facets.get(key) for key in ("compatible_with", "compatibility_mode", "compatibility")):
        return any(matching_interfaces(record, facets))
    return True


def matching_interfaces(record, facets):
    targets = {value.strip().casefold() for value in facets.get("compatible_with", ())}
    modes = facets.get("compatibility_mode", ())
    required = tokens(" ".join(facets.get("compatibility", ())))
    for link in record["compatibility"]:
        if ((not targets or link["target"].casefold() in targets) and (not modes or link["mode"] in modes)
                and required <= tokens(f"{link['mode']} {link['target']} {link['basis']}")):
            yield link


def ranked(catalog, terms, facets):
    query = tokens(" ".join(terms))
    filters = {key: tokens(" ".join(facets[key])) for key in SEARCH_FIELDS
               if key != "compatibility" and facets.get(key)}
    hits = []
    for record in catalog["claims"].values():
        if not matches_exact_facets(record, facets):
            continue
        if any(not required <= tokens(search_text(record, key)) for key, required in filters.items()):
            continue
        found = set()
        score = 0
        for field, weight in WEIGHTS.items():
            overlap = query & tokens(search_text(record, field))
            found.update(overlap)
            score += weight * len(overlap)
        if query and not found:
            continue
        hits.append((len(found), score, record))
    return sorted(hits, key=lambda hit: (-hit[0], -hit[1], hit[2]["id"]))


def coverage(catalog):
    total = len(catalog["claims"])
    return (f"Partial coverage: {catalog['legacy_groups']} curated legacy groups and "
            f"{total - catalog['legacy_groups']} registered ledger claims. "
            "Treat facets as lexical navigation and check full premises and later dispositions. "
            "A miss never establishes absence.\n"
            'Direct search: git grep -ni -F -e "keyword" -- research references/upstream docs handoffs\n')


def overview(catalog, note):
    counts = Counter(record["kind"] for record in catalog["claims"].values())
    result = ("# Mathematical capability overview\n\n" + coverage(catalog) +
              ("\n" + note + "\n" if note else "") +
              "\nSearch by required input, output, topology, quota terms, ports, resources or exclusions. "
              "Use --source-path for provenance and --compatible-with with --compatibility-mode "
              "to locate recorded interface links. Use claim ID for exact premises and sources.\n\n")
    result += "\n".join(f"- {kind}: {counts[kind]}" for kind in KINDS) + "\n"
    if len(result.encode()) > 8000:
        raise ValueError("capability overview exceeds its 8,000-byte budget")
    return result


def search(catalog, note, terms, facets, page):
    if page < 1:
        raise ValueError("page must be at least 1")
    hits = ranked(catalog, terms, facets)
    pages = max(1, (len(hits) + PAGE_SIZE - 1) // PAGE_SIZE)
    if page > pages:
        raise ValueError(f"page out of range (1–{pages})")
    result = "# Mathematical capability discovery\n\n" + coverage(catalog)
    if note:
        result += "\n" + note + "\n"
    group = hits[(page - 1) * PAGE_SIZE:page * PAGE_SIZE]
    result += (f"\n{len(hits)} matching records; page {page}/{pages}; {len(hits) - len(group)} other-page matches. "
               "Repeat the same query with --page N to inspect them. "
               "Ranking uses distinct token overlap, weighted field hits, then claim ID.\n")
    for distinct, score, record in group:
        result += (f"\n- {record['id']} — {record['title']} [{record['kind']}; {record['status']}] "
                   f"(matches {distinct}; score {score})\n"
                   f"  Requires: {brief(record['input'])}\n"
                   f"  Supplies: {brief(record['output'])}\n"
                   f"  Primary: {', '.join(record['primary_locators'])}\n"
                   f"  Disposition: {', '.join(record['disposition_locators'])}\n"
                   f"  Scope limit: {brief(record['exclusion'])}\n")
        if any(facets.get(key) for key in ("compatible_with", "compatibility_mode", "compatibility")):
            result += "".join(f"  Interface [{link['mode']}]: {brief(link['target'])}\n"
                              for link in matching_interfaces(record, facets))
    if len(result.encode()) > ROUTINE_BYTES:
        result = (f"Page {page}/{pages} exceeds the routine display budget. Use claim ID for each record.\n"
                  + "\n".join(record["id"] for _, _, record in group) + "\n" + coverage(catalog)
                  + (note + "\n" if note else ""))
    return result


def brief(text, width=180):
    return text if len(text) <= width else text[:width - 1].rstrip() + "…"


def claim(catalog, note, identifier):
    identifier = identifier.upper()
    if len(identifier) > 96 or not CLAIM_ID.fullmatch(identifier):
        raise ValueError("invalid stable claim ID")
    record = catalog["claims"].get(identifier)
    if record is None:
        return ((note + "\n" if note else "") + f"No curated claim {identifier}.\n" + coverage(catalog))
    result = f"# {record['id']} — {record['title']}\n\n" + coverage(catalog)
    if note:
        result += "\n" + note + "\n"
    result += f"\nKind: {record['kind']} | Status: {record['status']} | Schema: {SCHEMA}\n"
    for key in (*TEXT_FIELDS[1:], "investigations", "aliases", "dependencies", "supersedes"):
        value = record[key]
        if isinstance(value, list):
            value = ", ".join(value) or "none recorded"
        result += f"- {key.capitalize()}: {value}\n"
    for link in record["compatibility"]:
        result += f"- Compatibility [{link['mode']}]: {link['target']} — {link['basis']}\n"
    for key in ("primary", "disposition", "navigation"):
        for source_ref, locator in zip(record[key], record[f"{key}_locators"], strict=True):
            key_path = source_ref.split("::", 1)[0]
            result += f"- {key.capitalize()}: {locator} (LF SHA-256 {catalog['sources'][key_path]['sha256_lf']})\n"
    result += f"- Metadata origin: {record['origin']}\nRead the complete proof and applicable later dispositions.\n"
    if len(result.encode()) > ROUTINE_BYTES:
        return (f"{record['id']} exceeds the routine display budget. Inspect metadata at {record['origin']} "
                "and the referenced primary and disposition passages there.\n" + coverage(catalog)
                + (note + "\n" if note else ""))
    return result
