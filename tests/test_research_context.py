"""Tests of research retrieval with isolated Markdown sources and CLI output."""

from contextlib import redirect_stdout
from io import BytesIO, StringIO, TextIOWrapper
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lcl import __main__ as cli
from lcl.research_context import ARCHIVE, GUIDES, INDEX, LEDGERS, ROUTINE_BYTES
from lcl.research_context import context, index_document, lookup


class ResearchContextTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.put("STATE.md", "# Live\n\nAccepted D250.\n\n## One next action\n\nDirector review of LCL-CONTEXT-OPT-001.\n")
        self.put(ARCHIVE, "# Old state\n\nD212 interrupted and remains incomplete.\n")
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
        for path in (ARCHIVE, *LEDGERS):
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
