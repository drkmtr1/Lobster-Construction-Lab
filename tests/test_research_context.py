"""Tests of research retrieval with isolated Markdown sources and CLI output."""

from contextlib import redirect_stdout
from hashlib import sha1, sha256
from io import BytesIO, StringIO, TextIOWrapper
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from subprocess import CompletedProcess
from unittest.mock import patch

from lcl import __main__ as cli
from lcl import research_context
from lcl.research_context import ARCHIVE, GUIDES, INDEX, LEDGERS, REV4_STATE_ARCHIVE, ROUTINE_BYTES, WORKFLOW_STATE_ARCHIVE, WORKFLOW_INTEGRATION_ARCHIVE
from lcl.research_context import context, index_document, lookup


class ResearchContextTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.put("STATE.md", "# Live\n\nAccepted D250.\n\n## One next action\n\nDirector review of LCL-CONTEXT-OPT-001.\n")
        self.put(ARCHIVE, "# Old state\n\nD212 interrupted and remains incomplete.\n")
        self.put(REV4_STATE_ARCHIVE, "# Pre-revision-4 state\n\nD304 awaits Director review.\n")
        self.put(WORKFLOW_STATE_ARCHIVE, "# Pre-workflow state\n\nD323 held at intake.\n")
        self.put(WORKFLOW_INTEGRATION_ARCHIVE, "# Integration state\n\nD323 pending independent review.\n")
        for path in (*LEDGERS, *GUIDES):
            self.put(path, "# Retained source\n")
        self.put("research/FINDINGS.md",
                 "# Findings\n\n## D250 proof\n\nProved with a cut at Σ₂. [Proof](D250_SAMPLE.md)\n")
        self.put("research/DECISIONS.md",
                 "# Decisions\n\n| D017 | Corrected manifest accounting |\n"
                 "| D018 | ACCEPTS review within the D017 correction scope |\n"
                 "\nThe guarded tail is a legacy detail.\n\n"
                 "## D250 decision\n\nPending at this dated checkpoint.\n\n"
                 "## D250 acceptance\n\nAccepted within its exact domain; no scope extension.\n")
        self.put("research/D250_SAMPLE.md", "# A primary proof\n\nHypothesis with reserved names.\n")
        self.put("handoffs/close-d250.md", "# Handoff\n\nD250 accepted result in stated scope.\n")
        self.make_index()

    def put(self, path, data):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(data, encoding="utf-8", newline="\n")
        return target

    def make_index(self):
        return self.put(INDEX, index_document(self.root))

    def test_roadmap_checkpoint_matches_explicit_state_and_resolves_locators(self):
        self.put("evidence/D250/CLOSEOUT.md", "# D250 closeout\n")
        self.put("evidence/D251/D249_ACCEPTANCE.md", "# Separate Director acceptance of D249\n")
        self.put("evidence/D249/DECISION.md", "# D249 closure map\n")
        state_rows = (
            "- **Latest completed:** D250. [Closeout](evidence/D250/CLOSEOUT.md)\n"
            "- **Latest Director acceptance:** D249 at `abc`. [Acceptance](evidence/D251/D249_ACCEPTANCE.md)\n"
        )
        self.put("STATE.md", state_rows
                 + "- **Primary milestone closure objective:** A4. [Map](evidence/D249/DECISION.md)\n"
                 + "\n## One next action\n\nSTOP.\n")
        roadmap = ("# Roadmap\n\n## Current navigation\n\n"
                   + state_rows.replace("(evidence/", "(../evidence/")
                   + "- **Primary objective:** A4. [Map](../evidence/D249/DECISION.md)\n"
                   + "- **Current action:** [STATE](../STATE.md#one-next-action)\n"
                   + "\n## A. Universal objective\n")
        self.put(research_context.ROADMAP, roadmap)
        self.make_index()
        self.assertEqual(self.call("research-index", "--check")[0], 0)
        for old, new, reason in (
            ("D250. [Closeout]", "D248. [Closeout]", "Latest completed disagrees"),
            ("D249 at `abc`", "D250 at `abc`", "Latest Director acceptance disagrees"),
            ("Primary objective:** A4", "Primary objective:** A5", "primary objective disagrees"),
            ("#one-next-action", "#absent-action", "unresolved fragment"),
            ("DECISION.md", "ABSENT.md", "unresolved locator"),
        ):
            with self.subTest(reason=reason):
                self.put(research_context.ROADMAP, roadmap.replace(old, new))
                self.make_index()
                with self.assertRaisesRegex(ValueError, reason):
                    research_context.check_roadmap_checkpoint(self.root)

    def call(self, *args):
        output = StringIO()
        with patch.object(cli, "PROJECT", self.root), redirect_stdout(output):
            code = cli.main(args)
        return code, output.getvalue()

    def test_compact_and_exact_task_lookup(self):
        code, text = self.call("context")
        self.assertEqual(code, 0)
        self.assertLessEqual(len(text.encode()), ROUTINE_BYTES)
        self.assertEqual(text.count("## One next action"), 1)
        self.assertIn("Director review of LCL-CONTEXT-OPT-001.", text)
        self.assertNotIn("D212 interrupted", text)
        code, task = self.call("context", "--task", "d250")
        self.assertEqual(code, 0)
        self.assertIn("D250 acceptance", task)
        self.assertIn("Accepted within its exact domain", task)
        self.assertIn("research/D250_SAMPLE.md", task)
        self.assertIn("handoffs/close-d250.md", task)
        self.assertIn("Pending at this dated checkpoint", task)
        self.assertIn("No automatic precedence", task)

    def test_historical_view(self):
        full = context(self.root, full=True)
        self.assertIn("D212 interrupted and remains incomplete.", full)
        for path in (ARCHIVE, REV4_STATE_ARCHIVE, *LEDGERS):
            self.assertIn(f"# Source: {path}", full)
            self.assertIn((self.root / path).read_text(encoding="utf-8"), full)
        self.assertIn("Corrected manifest accounting", full)

    def test_keyword_and_legacy_table_id(self):
        self.assertIn("research/D250_SAMPLE.md", lookup(self.root, "RESERVED NAMES"))
        self.assertIn("Corrected manifest accounting", lookup(self.root, "D017"))
        self.assertIn("D017 correction scope", lookup(self.root, "D018"))
        self.assertIn("Decisions.md".upper(), lookup(self.root, "guarded tail").upper())

    def test_direct_fallback_and_unknown_id(self):
        text = lookup(self.root, "absent term", direct=True)
        self.assertIn("Direct source scan", text)
        self.assertIn("not evidence of absence", text)
        self.assertIn("Checked the live source corpus directly", lookup(self.root, "D999"))

    def test_missing_and_malformed_index(self):
        path = self.root / INDEX
        path.unlink()
        self.assertIn("Index unavailable", lookup(self.root, "D250"))
        self.put(INDEX, "{")
        text = lookup(self.root, "D250")
        self.assertIn("Index unavailable", text)
        self.assertIn("D250 acceptance", text)

    def test_stale_source_and_missing_expected_source(self):
        self.put("research/D250_SAMPLE.md", "# Revised proof\n\nUpdated witness for reserved names.\n")
        self.assertIn("source identity or entry count changed", lookup(self.root, "Updated witness"))
        (self.root / LEDGERS[2]).unlink()
        self.assertIn(f"Missing expected sources: {LEDGERS[2]}", lookup(self.root, "D250"))

    def test_missing_index_range_even_with_adjusted_count(self):
        index = json.loads((self.root / INDEX).read_bytes())
        path = LEDGERS[3]
        del index["entries"][path][-2]
        index["sources"][path]["entries"] -= 1
        self.put(INDEX, json.dumps(index))
        result = lookup(self.root, "D250")
        self.assertIn("invalid source range", result)
        self.assertIn("Pending at this dated checkpoint", result)

    def test_relocated_archive_uses_original_root_and_distinguishes_views(self):
        self.put(ARCHIVE, "# D252 historical references\n\n"
                 "[Both](research/D250_SAMPLE.md#premise) [Old](research/retired.md) "
                 "[New](research/added.md) [Missing](research/absent.md)\n")
        self.put("research/added.md", "# Added after the checkpoint\n")
        self.make_index()
        checkpoint = {"research/D250_SAMPLE.md", "research/retired.md"}
        with patch.object(research_context, "historical_tree", return_value=checkpoint, create=True):
            result = lookup(self.root, "D252")
        self.assertIn("historical + current: research/D250_SAMPLE.md#premise", result)
        self.assertIn("historical only: research/retired.md", result)
        self.assertIn("current only: research/added.md", result)
        self.assertIn("missing from checkpoint and current: research/absent.md", result)
        self.assertIn("Original source: STATE.md at 61a6da1", result)
        self.assertIn("Original source: STATE.md at 61a6da1", context(self.root, full=True))
        with patch.object(research_context, "historical_tree", return_value=None, create=True):
            unresolved = lookup(self.root, "D252")
        self.assertIn("historical tree unavailable", unresolved)
        self.assertNotIn("missing from checkpoint and current:", unresolved)

    def test_partial_identifier_or_mention_omission_with_surviving_matches(self):
        self.put("research/late-correction.md", "# A later correction\n\nD250 only holds with the stated premise.\n")
        self.make_index()
        original = (self.root / INDEX).read_bytes()
        for path, heading, field, passage in (
            (LEDGERS[3], "D250 acceptance", "identifiers", "Accepted within its exact domain"),
            ("research/late-correction.md", "A later correction", "mentions", "research/late-correction.md:1-3"),
        ):
            with self.subTest(field=field):
                stored = json.loads(original)
                entry = next(row for row in stored["entries"][path] if row["heading"] == heading)
                entry[field].remove("D250")
                self.put(INDEX, json.dumps(stored))
                result = lookup(self.root, "D250")
                self.assertIn("Pending at this dated checkpoint", result)
                self.assertIn("inconsistent source-derived metadata", result)
                self.assertIn(passage, result)

    def test_archives_resolve_against_separate_checkpoints(self):
        link = "[Proof](research/archived.md#premise)"
        self.put(ARCHIVE, f"# Old D304 fixture\n\n{link}\n")
        self.put(REV4_STATE_ARCHIVE, f"# Recent D304 fixture\n\n{link}\n")
        self.put("research/archived.md", "# Premise\n")
        self.make_index()
        newer = research_context.STATE_ARCHIVES[REV4_STATE_ARCHIVE][1]
        with patch.object(research_context, "historical_tree",
                          side_effect=lambda project, rev: {"research/archived.md"} if rev == newer else set()):
            indexed = lookup(self.root, "D304")
            direct = lookup(self.root, "D304", direct=True)
        for result in (indexed, direct):
            old = result.split("— Old D304 fixture", 1)[1].split("\n- ", 1)[0]
            recent = result.split("— Recent D304 fixture", 1)[1].split("\n- ", 1)[0]
            self.assertIn("current only: research/archived.md#premise", old)
            self.assertIn("historical + current: research/archived.md#premise", recent)
            self.assertIn(f"Original source: STATE.md at {newer}", result)

    def test_missing_archive_keeps_other_context(self):
        (self.root / REV4_STATE_ARCHIVE).unlink()
        self.assertIn(f"INCOMPLETE archived retrieval. Retrieve {REV4_STATE_ARCHIVE}", context(self.root, full=True))
        self.assertIn("D212 interrupted", context(self.root, full=True))
        self.assertIn(f"Missing expected sources: {REV4_STATE_ARCHIVE}", lookup(self.root, "D212"))

    def test_workflow_archive_keeps_original_root_and_held_scope(self):
        self.put(WORKFLOW_STATE_ARCHIVE,
                 "# D323 historical intake\n\nD323 held at intake. [Evidence](research/intake.md#hold)\n")
        self.put("research/intake.md", "# Hold\n")
        self.make_index()
        with patch.object(research_context, "historical_tree", return_value={"research/intake.md"}):
            found = lookup(self.root, "D323")
        self.assertIn("D323 held at intake", context(self.root, full=True))
        self.assertIn("Original source: STATE.md at 9a923eb6f583cef04b02e6bfc484d1ec5ce6b545", found)
        self.assertIn("historical + current: research/intake.md#hold", found)
        self.assertNotIn("held at intake", context(self.root))
        self.assertIn("D323 pending independent review", context(self.root, full=True))
        self.assertIn("Original source: STATE.md at 8736107680c3a78a15d6c2cc6bc2390b214a9834", context(self.root, full=True))

    def test_stale_archive_metadata_falls_back_to_source(self):
        self.put(REV4_STATE_ARCHIVE, "# Pre-revision-4 state\n\nExact late custody note for D304.\n")
        result = lookup(self.root, "late custody note")
        self.assertIn(f"source identity or entry count changed: {REV4_STATE_ARCHIVE}", result)
        self.assertIn(f"{REV4_STATE_ARCHIVE}:1-3", result)

    def test_registered_archive_verifies_raw_bytes_and_original_relative_links(self):
        path = "evidence/validation/WORKFLOW/prior/docs/RESEARCH_SELECTION.md"
        origin = "docs/RESEARCH_SELECTION.md"
        raw = b"# Historical quota selector\r\n\r\nAccepted fixture [Proof](../research/D250_SAMPLE.md).\r\n"
        self.put(path, "").write_bytes(raw)
        self.put(origin, "# Current quota selector\n\nChanged current context for quota selector.\n")
        record = dict(path=path,source=origin,checkpoint="a"*40,
                      git_blob=sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest(),
                      bytes=len(raw),sha256=sha256(raw).hexdigest())
        self.put(research_context.ARCHIVE_REGISTRY,json.dumps(dict(schema=1,archives=[record])))

        def git(args, **kwargs):
            if "show" in args:
                self.assertIn("--no-replace-objects",args)
                self.assertEqual(args[-1], f"{record['checkpoint']}:{origin}")
                return CompletedProcess(args,0,raw,b"")
            self.assertIn("ls-tree",args)
            return CompletedProcess(args,0,b"research/D250_SAMPLE.md\0",b"")

        with patch.object(research_context.subprocess,"run",side_effect=git):
            self.make_index()
            research_context.check_archive_continuity(self.root)
            historical = self.call("lookup","quota selector","--scope","historical")[1]
            self.assertIn("Historical quota selector",historical)
            self.assertNotIn("Current quota selector",historical)
            self.assertIn("historical + current: research/D250_SAMPLE.md",historical)
            self.assertIn(f"{origin} at {record['checkpoint']}",historical)
            current = self.call("lookup","quota selector","--scope","current")[1]
            self.assertIn("Current quota selector",current)
            self.assertNotIn("Historical quota selector",current)
            self.assertIn("relocated file and pinned Git source both verified",self.call("context","--archives")[1])
            (self.root/path).write_bytes(raw.replace(b"\r\n",b"\n"))
            with self.assertRaisesRegex(ValueError,"relocated file identity mismatch"):
                research_context.check_archive_continuity(self.root)
            fallback = self.call("lookup","quota selector","--scope","historical")[1]
            self.assertIn("using verified pinned Git source bytes",fallback)
            self.assertIn("Historical quota selector",fallback)

    def test_invalid_and_unavailable_registered_archive_is_explicit(self):
        path = "evidence/validation/WORKFLOW/prior/docs/RESEARCH_SELECTION.md"
        origin = "docs/RESEARCH_SELECTION.md"
        record = dict(path=path,source=origin,checkpoint="a"*40,git_blob="b"*40,bytes=7,sha256="c"*64)
        self.put(research_context.ARCHIVE_REGISTRY,json.dumps(dict(schema=1,archives=[record])))
        with patch.object(research_context.subprocess,"run",side_effect=OSError("unavailable")):
            available = self.call("context","--archives")[1]
            self.assertIn("relocated file unavailable, pinned Git source unavailable",available)
            with self.assertRaisesRegex(ValueError,"pinned Git source unavailable"):
                research_context.check_archive_continuity(self.root)
            self.assertIn(f"Missing expected sources: {path}",self.call("lookup","old","--scope","historical")[1])
        self.put(research_context.ARCHIVE_REGISTRY,json.dumps(dict(schema=1,archives=[record,record])))
        self.assertIn("duplicate context archive path",self.call("context","--archives")[1])
        self.put(research_context.ARCHIVE_REGISTRY,json.dumps(dict(schema=1,archives=[record|dict(source="../bad.md")])))
        self.assertIn("invalid context archive provenance row",self.call("context","--archives")[1])

    def test_current_archive_registry_cannot_disappear_or_case_alias(self):
        base = research_context.OPTIMIZATION_ARCHIVE
        self.put("AGENTS.md",f"Current sources. [Historical context]({base}/ARCHIVE_LOCATORS.md)\n")
        self.assertIn("require the optimization archive origin map",self.call("context","--archives")[1])
        self.put(research_context.OPTIMIZATION_LOCATORS,"# Exact archive origins\n")
        self.assertIn("require the context archive registry",self.call("context","--archives")[1])
        self.put(research_context.ARCHIVE_REGISTRY,json.dumps(dict(schema=1,archives=[])))
        with self.assertRaisesRegex(ValueError,"omits required preserved sources"):
            research_context.check_archive_continuity(self.root)
        self.put("AGENTS.md","# Legacy without new archive links\n")
        (self.root / research_context.OPTIMIZATION_LOCATORS).unlink()
        root = "evidence/validation/ARCHIVE/prior"
        record = dict(path=f"{root}/Café.md",source="docs/FIRST.md",checkpoint="a"*40,
                      git_blob="b"*40,bytes=7,sha256="c"*64)
        alias = record | dict(path=f"{root}/CAFE\u0301.md",source="docs/SECOND.md")
        self.put(research_context.ARCHIVE_REGISTRY,json.dumps(dict(schema=1,archives=[record,alias])))
        self.assertIn("duplicate context archive path",self.call("context","--archives")[1])

    def test_index_portable_across_line_endings(self):
        original = (self.root / INDEX).read_bytes()
        source = self.root / LEDGERS[3]
        source.write_bytes(source.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(original, index_document(self.root).encode())
        self.assertNotIn("unavailable or stale", lookup(self.root, "D250"))

    def test_missing_and_ambiguous_link_destinations(self):
        self.put(LEDGERS[0], "# Findings\n\n## D250\n\n[Broken](ABSENT.md) and `shared.md`\n")
        self.put("shared.md", "# root match\n")
        self.put("research/shared.md", "# local match\n")
        self.make_index()
        result = lookup(self.root, "D250")
        self.assertIn("missing or outside repository: ABSENT.md", result)
        self.assertIn("ambiguous local reference:", result)

    def test_budget_reports_omission_without_prefix_truncation(self):
        huge = "Accepted subject to exact boundary " + "ā" * ROUTINE_BYTES
        self.put("research/D251_LONG.md", "# Large proof\n\n" + huge + "\n")
        result = lookup(self.root, "D251", direct=True)
        self.assertLessEqual(len(result.encode()), ROUTINE_BYTES)
        self.assertIn("abbreviated to source locators", result)
        self.assertIn("research/D251_LONG.md:1-3", result)
        self.assertNotIn("Accepted subject to exact boundary", result)

    def test_oversized_live_state_is_explicit(self):
        self.put("STATE.md", "λ" * ROUTINE_BYTES)
        code, result = self.call("context")
        self.assertEqual(code, 2)
        self.assertIn("routine display budget", result)
        self.assertIn("λ" * ROUTINE_BYTES, context(self.root, full=True))

    def test_create_new_export(self):
        path = self.root / "out.md"
        code, stdout = self.call("context", "--task", "D250", "--out", str(path))
        self.assertEqual((code, stdout), (0, ""))
        first = path.read_bytes()
        self.assertIn("Σ₂".encode(), first)
        self.assertNotIn(b"\r\n", first)
        code, _ = self.call("context", "--out", str(path))
        self.assertEqual(code, 2)
        self.assertEqual(path.read_bytes(), first)

    def test_utf8_pipe_and_legacy_status_checkpoint(self):
        self.put("run/checkpoint.json", '{"status":"INCOMPLETE","name":"Σ"}')
        code, text = self.call("status", "--run", str(self.root / "run"))
        self.assertEqual(code, 0)
        self.assertIn("Director review of LCL-CONTEXT-OPT-001.", text)
        self.assertTrue(text.endswith('  "status": "INCOMPLETE"\n}\n'))
        with BytesIO() as raw, TextIOWrapper(raw, encoding="ascii") as stream:
            with patch.object(cli, "PROJECT", self.root), redirect_stdout(stream):
                self.assertEqual(cli.main(("context", "--task", "D250")), 0)
            stream.flush()
            self.assertIn("Σ₂".encode(), raw.getvalue())


if __name__ == "__main__":
    unittest.main()
