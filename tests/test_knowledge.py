"""Focused capability navigation tests on synthetic sources only."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lcl import __main__ as cli
from lcl import knowledge as k


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        for path in k.REGISTERS:
            self.put(path, "# Synthetic register\n")
        self.put("research/proof.md", "# Synthetic complete argument\n\nExact premises here.\n")
        self.put("research/DECISIONS.md", "# Disposition\n\n## Draft\nThe synthetic claim is pending.\n")
        self.put(k.LEGACY, k.encode({"schema": 1, "groups": []}))

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def record(self, identifier="K-FIXTURE", **updates):
        fields = {
            "schema": 1, "id": identifier, "investigations": ["SYNTHETIC-001"], "status": "pending",
            "kind": "exact-extractor", "title": "Matched residual assembly", "aliases": ["mirror packing"],
            "mechanism": "reflected pairs", "input": "independent core with balanced palettes",
            "topology": "named two-host tree", "domain": "ordinary exact bounds",
            "ports": "two existing hosts", "resources": "both residual alphabets", "output": "complete attached leaves",
            "exclusion": "outside the local family", "dependencies": [], "compatibility": [],
            "primary": ["research/proof.md::# Synthetic complete argument"],
            "disposition": ["research/DECISIONS.md::## Draft"], "navigation": [], "supersedes": [],
        }
        return fields | updates

    def register(self, *records):
        blocks = "".join("\n```lcl-capability\n" + k.encode(record) + "```\n" for record in records)
        self.put(k.REGISTERS[0], "# Synthetic register\n\nOriginal pending wording stays here.\n" + blocks)

    def call(self, *args):
        output = StringIO()
        with patch.object(cli, "PROJECT", self.root), redirect_stdout(output):
            code = cli.main(args)
        return code, output.getvalue()

    def test_live_registration_and_facets_without_generated_edits(self):
        self.put(k.CATALOG, k.encode(k.build_catalog(self.root)))
        self.register(self.record())
        code, found = self.call("capabilities", "mirror", "packing", "--input", "independent core",
                                "--output", "attached leaves", "--mechanism", "reflected pairs",
                                "--domain", "ordinary", "--topology", "two-host", "--exclusion", "outside")
        self.assertEqual(code, 0)
        self.assertIn("Stored catalog inconsistent or stale", found)
        self.assertIn("K-FIXTURE", found)
        self.assertIn("Primary: research/proof.md:1", found)
        self.assertIn("No curated claim K-ABSENT", self.call("claim", "K-ABSENT")[1])

    def test_pending_acceptance_and_explicit_supersession(self):
        self.register(self.record())
        old = self.put(k.CATALOG, k.encode(k.build_catalog(self.root))).read_bytes()
        self.assertIn("Status: pending", self.call("claim", "K-FIXTURE")[1])
        self.put("research/DECISIONS.md", "# Disposition\n\n## Draft\nPending.\n\n## Acceptance\nAccepted in exact scope.\n")
        self.register(self.record(status="accepted", disposition=["research/DECISIONS.md::## Acceptance"]))
        result = self.call("claim", "K-FIXTURE")[1]
        self.assertIn("Status: accepted", result)
        self.assertIn("research/DECISIONS.md:6", result)
        self.assertEqual((self.root / k.CATALOG).read_bytes(), old)
        predecessor = self.record(status="superseded")
        successor = self.record("K-CORRECTED", status="conditional", supersedes=["K-FIXTURE"])
        self.register(predecessor, successor)
        self.assertIn("Status: superseded", self.call("claim", "K-FIXTURE")[1])
        self.assertIn("Supersedes: K-FIXTURE", self.call("claim", "K-CORRECTED")[1])
        self.register(self.record(), successor)
        self.assertEqual(self.call("claim", "K-CORRECTED")[0], 2)

    def test_quota_resource_source_and_compatible_interface_facets(self):
        self.register(
            self.record(topology="Caterpillar with two actual hosts", domain="positive quotas on all ranked hosts",
                        resources="five residual weights", status="conditional", dependencies=["D357 colored matching"],
                        compatibility=[dict(mode="verified",target="K-PORT",basis="exact terminal cut"),
                                       dict(mode="analogy",target="K-ALTERNATE",basis="related parity")]),
            self.record("K-OTHER", topology="Caterpillar with two actual hosts",
                        domain="positive quotas on all ranked hosts", resources="five residual weights",
                        status="conditional", dependencies=["D357 colored matching"],
                        compatibility=[dict(mode="analogy",target="K-PORT",basis="similar terminal cut"),
                                       dict(mode="verified",target="K-ALTERNATE",basis="related parity")]))
        code, text = self.call("capabilities","--quota","positive quotas","--resources","residual weights",
                               "--ports","existing hosts","--dependency","D357","--source-path","research/proof.md",
                               "--status","conditional","--compatible-with","k-port","--compatibility-mode","verified",
                               "--compatibility","terminal cut")
        self.assertEqual(code,0)
        self.assertIn("K-FIXTURE",text)
        self.assertNotIn("K-OTHER",text)
        self.assertIn("Requires: independent core with balanced palettes",text)
        self.assertIn("Supplies: complete attached leaves",text)
        self.assertIn("Interface [verified]: K-PORT",text)
        self.assertNotIn("K-ALTERNATE",text)
        text = self.call("capabilities","--compatible-with","K-PORT","--compatibility-mode","verified",
                         "--compatibility","related parity")[1]
        self.assertIn("0 matching records",text)

    def test_duplicate_claim_and_malformed_record(self):
        self.register(self.record(), self.record())
        self.assertIn("duplicate claim ID", self.call("capabilities")[1])
        incomplete = self.record()
        del incomplete["resources"]
        self.register(incomplete)
        self.assertIn("fields do not match", self.call("capabilities")[1])
        self.put(k.REGISTERS[0], "```lcl-capability\n{}\n")
        self.assertIn("unclosed capability block", self.call("capabilities")[1])

    def test_missing_and_ambiguous_source_locator(self):
        self.register(self.record(primary=["research/absent.md"]))
        self.assertEqual(self.call("claim", "K-FIXTURE")[0], 2)
        self.register(self.record())
        self.put("research/proof.md", "# Synthetic complete argument\n# Synthetic complete argument\n")
        self.assertIn("missing or ambiguous source selector", self.call("claim", "K-FIXTURE")[1])

    def test_disposition_in_same_ledger_ignores_metadata_self_mention(self):
        self.register(self.record(disposition=["research/FINDINGS.md::Original pending wording stays here."]))
        code, found = self.call("claim", "K-FIXTURE")
        self.assertEqual(code, 0)
        self.assertIn("Disposition: research/FINDINGS.md:3", found)

    def test_generated_integrity_with_surviving_matches(self):
        self.register(self.record(), self.record("K-OTHER"))
        baseline = k.build_catalog(self.root)
        bad = k.build_catalog(self.root)
        del bad["claims"]["K-FIXTURE"]
        self.put(k.CATALOG, k.encode(bad))
        found = self.call("capabilities", "mirror")[1]
        self.assertIn("K-FIXTURE", found)
        self.assertIn("K-OTHER", found)
        self.assertIn("Bypassed", found)
        self.assertEqual(self.call("research-catalog", "--check")[0], 2)
        self.put(k.CATALOG, "malformed {")
        self.assertIn("Bypassed", self.call("claim", "K-OTHER")[1])
        self.put(k.CATALOG, k.encode(baseline))
        self.assertEqual(self.call("research-catalog", "--check")[0], 0)

    def test_output_budgets_paging_ties_and_exclusive_export(self):
        self.register(*(self.record(f"K-FIXTURE-{n:02}") for n in range(18)))
        code, text = self.call("capabilities")
        self.assertEqual(code, 0)
        self.assertLessEqual(len(text.encode()), 8000)
        self.assertIn("registered ledger claims", text)
        first = self.call("capabilities", "mirror")[1]
        second = self.call("capabilities", "mirror", "--page", "2")[1]
        self.assertIn("page 1/3; 10 other-page matches", first)
        self.assertIn("K-FIXTURE-07", first)
        self.assertNotIn("K-FIXTURE-08", first)
        self.assertIn("K-FIXTURE-08", second)
        self.assertLessEqual(len(second.encode()), 48000)
        self.assertEqual(self.call("capabilities", "mirror", "--page", "4")[0], 2)
        target = self.root / "claim.txt"
        self.assertEqual(self.call("claim", "K-FIXTURE-00", "--out", str(target)), (0, ""))
        original = target.read_bytes()
        self.assertEqual(self.call("claim", "K-FIXTURE-01", "--out", str(target))[0], 2)
        self.assertEqual(target.read_bytes(), original)

    def test_deterministic_generation_and_index_check(self):
        first, second = self.root / "one.json", self.root / "two.json"
        self.register(self.record())
        self.put("evidence/D250/CLOSEOUT.md", "# D250 closeout\n")
        self.put("evidence/D250/D250_ACCEPTANCE.md", "# Director acceptance of D250\n")
        checkpoint = (
            "- **Latest completed:** D250. [Closeout](evidence/D250/CLOSEOUT.md)\n"
            "- **Latest Director acceptance:** D250. [Acceptance](evidence/D250/D250_ACCEPTANCE.md)\n"
        )
        self.put("STATE.md", checkpoint
                 + "- **Primary milestone closure objective:** A4. [Map](research/DECISIONS.md)\n"
                 + "\n## One next action\n\nSTOP.\n")
        self.put("research/MASTER_THEOREM_ROADMAP.md", "## Current navigation\n\n"
                 + checkpoint.replace("(evidence/", "(../evidence/")
                 + "- **Primary objective:** A4. [Map](DECISIONS.md)\n"
                 + "- **Current action:** [STATE](../STATE.md#one-next-action)\n"
                 + "\n## A. Universal objective\n")
        self.assertEqual(self.call("research-catalog", "--out", str(first))[0], 0)
        self.assertEqual(self.call("research-catalog", "--out", str(second))[0], 0)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        index = self.root / "research/INDEX.json"
        self.assertEqual(self.call("research-index", "--out", str(index))[0], 0)
        self.assertEqual(self.call("research-index", "--check")[0], 0)
        self.put(k.REGISTERS[0], "# Altered\n")
        self.assertEqual(self.call("research-index", "--check")[0], 2)


if __name__ == "__main__":
    unittest.main()
