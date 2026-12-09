"""Fixed administrative controls for the workflow integration."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import lcl_workflow as workflow


class TestWorkflowOptimization(unittest.TestCase):
    def test_growth_preserves_raw_utf8_and_targets_are_advisory(self):
        early = b"old\r\n"
        candidate = "λ\n".encode()
        with patch.object(workflow, "GROWTH_DOCUMENTS", {"STATE.md": 1}), \
             patch.object(workflow, "checkpoint", side_effect=["old", "new"]), \
             patch.object(workflow, "blob", side_effect=[early, candidate]):
            result = workflow.document_growth(Path("."), "old", "new")["documents"]["STATE.md"]
        self.assertEqual((result["before_bytes"], result["after_bytes"], result["after_characters"]), (5,3,2))
        self.assertTrue(result["above_advisory"])
        self.assertEqual(result["byte_change"], -2)

    def test_overhead_comparison_keeps_unknown_and_uses_existing_accounts(self):
        support_events = [
            dict(kind="support", operation="review", start_ms=0, end_ms=7),
            dict(kind="support", operation="review", start_ms=2, end_ms=9),
        ]
        packet = dict(schema=2, source_checkpoint="old")
        ledger = dict(schema=2, events=support_events)
        with patch.object(workflow, "accounting", return_value={"task_id":"Test", "support_actuals":{"wall_ms":9}}) as account, \
             patch.object(workflow.metadata, "load", side_effect=[packet, ledger]), \
             patch.object(workflow, "source_bindings", return_value={"STATE.md":{"bytes":41}}), \
             patch.object(workflow, "manifest", return_value={"entries":[{"sha256":"example"}]}):
            outcome = workflow.overhead_comparison(Path("."), [("p.json","a.json")], "same fixture scope")
        account.assert_called_once_with(Path("."), "p.json", "a.json", historical=True)
        sample = outcome["samples"][0]
        self.assertEqual(sample["recorded_support_phases"]["review"], {"recorded_jobs":2, "union_wall_ms":9})
        self.assertEqual(sample["governing_text_bytes"], 41)
        self.assertIsNone(sample["owner_interventions"])
        self.assertIsNone(sample["version_drift_or_duplicate_incidents"])

    def test_compare_rejects_more_than_three_samples(self):
        with self.assertRaises(workflow.InvalidRecord):
            workflow.overhead_comparison(Path("."), [("p","q")] * 4, "synthetic")

    def test_capture_cli_and_applicability_never_assert_qualification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.py"
            source.write_bytes(b"pass\n")
            spec = root / "spec.json"
            spec.write_text(json.dumps({
                "schema":1,"files":{"worker":"sample.py"},"import_roots":{},"environment":{}
            }), encoding="utf-8")
            capture = root / "capture.json"
            self.assertEqual(workflow.main(["--root",str(root),"--out",str(capture),
                                           "execution-identity","--spec","spec.json"]),0)
            actual = json.loads(capture.read_bytes())
            self.assertEqual(actual["capture"]["identity"]["worker"]["sha256"],workflow.digest(b"pass\n"))
            self.assertEqual(actual["capture"]["identity"]["worker"]["bytes"],5)
            self.assertEqual(workflow.main(["--root",str(root),"--out",str(capture),
                                           "execution-identity","--spec","spec.json"]),2)

    def test_prior_locator_requires_unique_explicit_names(self):
        self.assertEqual(workflow.prior_archives(["origin=a.zip"]), {"origin":Path("a.zip")})
        for entries in (["archive.zip"], ["origin=a.zip","origin=b.zip"], ["=archive.zip"]):
            with self.assertRaises(workflow.InvalidRecord):
                workflow.prior_archives(entries)

    def test_isolated_entrypoint_lists_review_commands(self):
        entry = Path(workflow.__file__).resolve()
        result = subprocess.run([sys.executable, "-I", "-B", str(entry), "--help"],
                                capture_output=True, timeout=10, check=True)
        self.assertIn(b"director-package", result.stdout)
        self.assertIn(b"qualification-applicability", result.stdout)
