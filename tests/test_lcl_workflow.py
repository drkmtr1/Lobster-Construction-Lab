"""Administrative synthetic controls, never scientific qualification evidence."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "tools"))
import lcl_workflow as workflow

V1_TEMPLATE = Path(__file__).parents[1] / (
    "evidence/validation/LCL_RECOVERY_POLICY_REV9/prior/handoffs/templates/packet_fields.json")


class TestWorkflow(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.fixture = json.loads((Path(__file__).parent / "fixtures/workflow_campaign.json").read_text())
        for path in workflow.SOURCES:
            dest = self.root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(f"# Synthetic {path} — revision 87\n\nExact synthetic text.\n".encode("utf-8"))
        (self.root / "STATE.md").write_bytes(
            b"# Synthetic live state\n\n## One next action\n\nHOLD: synthetic review required.\n")
        template = self.root / workflow.TEMPLATE
        template.parent.mkdir(parents=True, exist_ok=True)
        template.write_bytes(V1_TEMPLATE.read_bytes())
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "synthetic sources")
        self.commit = workflow.checkpoint(self.root)
        self.packet = copy.deepcopy(self.fixture["packet"])
        self.packet.update(source_checkpoint=self.commit, sources=workflow.source_bindings(self.root, self.commit),
                           state_action="HOLD: synthetic review required.")
        self.save_packet()
        self.ledger = {"schema": 1, "task_id": self.packet["task_id"],
                       "packet_sha256": workflow.digest((self.root / "packet.json").read_bytes()),
                       "events": copy.deepcopy(self.fixture["events"])}
        self.save_ledger()

    def git(self, *args, root=None):
        result = subprocess.run(["git", "-C", str(root or self.root), *args],
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="backslashreplace"))
        return result

    def save_packet(self):
        (self.root / "packet.json").write_text(json.dumps(self.packet), encoding="utf-8")

    def save_ledger(self):
        (self.root / "ledger.json").write_text(json.dumps(self.ledger), encoding="utf-8")

    def accounting(self):
        self.save_ledger()
        return workflow.accounting(self.root, "packet.json", "ledger.json")

    def test_status_and_exact_bundle_preserve_hold_and_committed_sources(self):
        status = workflow.status(self.root)
        self.assertEqual(status["state_next_action_verbatim"], "HOLD: synthetic review required.")
        self.assertEqual(status["modified_governing_sources"], [])
        bundle = workflow.context(self.root, "HEAD")
        for path in workflow.SOURCES:
            self.assertIn((self.root / path).read_bytes().decode("utf-8"), bundle)
        (self.root / "AGENTS.md").write_text("Uncommitted changed instructions")
        self.assertIn("AGENTS.md", workflow.status(self.root)["modified_governing_sources"])
        self.assertNotIn("Uncommitted changed instructions", workflow.context(self.root, "HEAD"))

    def test_protected_checkout_bytes_in_lf_and_crlf_repositories(self):
        attributes = (Path(__file__).parents[1] / ".gitattributes").read_bytes()
        archive = "evidence/validation/LCL_WORKFLOW_TRANSITION/"
        protected = {name: (self.root / name).read_bytes() for name in workflow.SOURCES}
        snapshots = {
            archive + "prior/STATE.md": b"Historical snapshot\r\n",
            archive + "pre-integration/STATE.md": b"Later snapshot\n",
            archive + "INTEGRATION_CHANGES.patch": b"Exact patch bytes\n",
        }
        protected.update(snapshots)
        control = "unprotected-checkout-control.txt"
        tracked = {**protected, control: b"End of line control\n", workflow.TEMPLATE: V1_TEMPLATE.read_bytes()}

        for autocrlf, ending in (("false", b"\n"), ("true", b"\r\n")):
            with self.subTest(autocrlf=autocrlf), tempfile.TemporaryDirectory() as temp:
                checkout = Path(temp).resolve()
                self.git("init", "--quiet", root=checkout)
                self.git("config", "--local", "core.autocrlf", autocrlf, root=checkout)
                (checkout / ".gitattributes").write_bytes(attributes)
                for name, contents in tracked.items():
                    path = checkout / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(contents)
                self.git("add", "--", ".gitattributes", *tracked, root=checkout)
                self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                         "commit", "-qm", "Byte-preservation fixture", root=checkout)

                # Remove only the named temporary fixture copies so Git must materialize them.
                for name in tracked:
                    (checkout / name).unlink()
                self.git("checkout-index", "--index", "--", *tracked, root=checkout)
                self.assertEqual((checkout / control).read_bytes(), b"End of line control" + ending)
                self.assertEqual(self.git("status", "--short", root=checkout).stdout, b"")
                commit = workflow.checkpoint(checkout)
                for name, expected in protected.items():
                    self.assertEqual(workflow.blob(checkout, commit, name), expected, name)
                    self.assertEqual((checkout / name).read_bytes(), expected, name)
                self.assertEqual(workflow.status(checkout)["modified_governing_sources"], [])

                packet = copy.deepcopy(self.packet)
                packet.update(source_checkpoint=commit, sources=workflow.source_bindings(checkout, commit))
                (checkout / "packet.json").write_bytes(json.dumps(packet).encode("utf-8"))
                workflow.packet_check(checkout, "packet.json")
                (checkout / "AGENTS.md").write_bytes(b"Changed operative policy\n")
                self.assertEqual(workflow.status(checkout)["modified_governing_sources"], ["AGENTS.md"])
                with self.assertRaisesRegex(workflow.InvalidRecord, "stale current source: AGENTS.md"):
                    workflow.packet_check(checkout, "packet.json")
                workflow.packet_check(checkout, "packet.json", historical=True)
                self.assertEqual(workflow.source_bindings(checkout, commit), packet["sources"])

                name = archive + "prior/STATE.md"
                for contents in (snapshots[name], b"Historical snapshot\n"):
                    (checkout / name).write_bytes(contents)
                    entry = workflow.manifest(checkout, [name])["entries"][0]
                    self.assertEqual(entry, {"path": name, "bytes": len(contents),
                                             "sha256": hashlib.sha256(contents).hexdigest()})
                (checkout / "STATE.md").unlink()
                with self.assertRaises(FileNotFoundError):
                    workflow.status(checkout)
                with self.assertRaises(FileNotFoundError):
                    workflow.packet_check(checkout, "packet.json")

    def test_draft_generation_uses_actual_headings_and_cannot_pass_lint(self):
        draft = workflow.packet_new(self.root, "HEAD", "SYNTHETIC", True)
        self.assertEqual(draft["sources"]["AGENTS.md"]["heading"], "# Synthetic AGENTS.md — revision 87")
        self.assertEqual(draft["record_state"], "DRAFT")
        (self.root / "draft.json").write_text(json.dumps(draft))
        with self.assertRaisesRegex(workflow.InvalidRecord, "DRAFT"):
            workflow.packet_check(self.root, "draft.json")

    def test_stale_current_source_blocked_but_frozen_history_preserved(self):
        workflow.packet_check(self.root, "packet.json")
        (self.root / "AGENTS.md").write_text("New operative policy")
        with self.assertRaisesRegex(workflow.InvalidRecord, "stale current source"):
            workflow.packet_check(self.root, "packet.json")
        workflow.packet_check(self.root, "packet.json", historical=True)
        self.packet["sources"]["AGENTS.md"]["sha256"] = "0" * 64
        self.save_packet()
        with self.assertRaisesRegex(workflow.InvalidRecord, "frozen source bindings"):
            workflow.packet_check(self.root, "packet.json", historical=True)

    def test_missing_fields_boolean_limits_and_reserves_fail_closed(self):
        changes = [lambda p: p.update(objective=""),
                   lambda p: p["metrics"]["workers"].update(aggregate=True),
                   lambda p: p["budget_allocations"].pop("repair-3"),
                   lambda p: p["repair_reviews"]["repair-2"].update(independent_review_required=False),
                   lambda p: p.update(invalidation_science_rerun_ceiling=2),
                   lambda p: p["budget_allocations"]["science"].update(cpu_ms=80),
                   lambda p: p.update(state_action="Release science")]
        original = copy.deepcopy(self.packet)
        for change in changes:
            with self.subTest(change=change):
                self.packet = copy.deepcopy(original)
                change(self.packet)
                self.save_packet()
                with self.assertRaises(workflow.InvalidRecord):
                    workflow.packet_check(self.root, "packet.json")

    def test_shared_accounting_uses_sum_peak_and_one_elapsed_clock(self):
        result = self.accounting()
        self.assertEqual(result["known_lower_bounds"]["cpu_ms"], 15)
        self.assertEqual(result["known_lower_bounds"]["memory_bytes"], 16)
        self.assertEqual(result["known_lower_bounds"]["wall_ms"], 30)
        self.assertEqual(result["recorded_invalidation_reruns"], 1)
        self.assertEqual(result["status"], "RECORDED_ARITHMETIC_CONSISTENT")
        self.assertNotIn("memory_bytes", result["remaining_consumable"])
        self.assertIn("no scientific acceptance", result["notice"])

    def test_unknown_actuals_are_never_zero_or_available_allowance(self):
        self.ledger["events"][0]["charges"]["cpu_ms"] = None
        result = self.accounting()
        self.assertIsNone(result["remaining_consumable"]["cpu_ms"])
        self.assertEqual(result["status"], "INCOMPLETE_ACCOUNTING")
        self.assertEqual(result["known_lower_bounds"]["cpu_ms"], 10)

    def test_no_reset_duplicate_or_extra_uncertain_rerun(self):
        original = copy.deepcopy(self.ledger)
        changes = [lambda e: e[2].update(sequence=1),
                   lambda e: e[2].update(elapsed_ms=5),
                   lambda e: e[2].update(id=e[0]["id"]),
                   lambda e: e[1].update(event="uncertain_invalidation_rerun_release", allocation="invalidation_rerun"),
                   lambda e: e[2].update(stage="unregistered")]
        for change in changes:
            with self.subTest(change=change):
                self.ledger = copy.deepcopy(original)
                change(self.ledger["events"])
                with self.assertRaises(workflow.InvalidRecord):
                    self.accounting()

    def test_per_attempt_caps_cannot_be_reset_by_splitting_charge_events(self):
        self.packet["metrics"]["cpu_ms"]["per_attempt"] = 6
        self.save_packet()
        self.ledger["packet_sha256"] = workflow.digest((self.root / "packet.json").read_bytes())
        self.ledger["events"][1].update(attempt_id="attempt-1", attempt_started_ms=0, allocation="science")
        self.ledger["events"][1]["charges"]["cpu_ms"] = 2
        with self.assertRaisesRegex(workflow.InvalidRecord, "per-attempt cap"):
            self.accounting()

    def test_independent_review_wall_deadline_and_attempt_identity_findings(self):
        self.packet["budget_allocations"]["repair-1"]["wall_ms"] = 0
        self.save_packet()
        self.ledger["packet_sha256"] = workflow.digest((self.root / "packet.json").read_bytes())
        with self.assertRaisesRegex(workflow.InvalidRecord, "allocation exceeded: repair-1.wall_ms"):
            self.accounting()
        self.packet["budget_allocations"]["repair-1"]["wall_ms"] = 2000
        self.save_packet()
        self.ledger["packet_sha256"] = workflow.digest((self.root / "packet.json").read_bytes())
        self.ledger["events"][1].update(attempt_id="attempt-1", attempt_started_ms=0)
        with self.assertRaisesRegex(workflow.InvalidRecord, "cannot change allocation or stage"):
            self.accounting()

    def test_ledger_identity_manifest_path_and_exclusive_output(self):
        self.ledger["packet_sha256"] = "0" * 64
        with self.assertRaisesRegex(workflow.InvalidRecord, "exact packet"):
            self.accounting()
        entries = workflow.manifest(self.root, ["STATE.md"])["entries"]
        self.assertEqual(entries[0]["sha256"], workflow.digest((self.root / "STATE.md").read_bytes()))
        with self.assertRaises(workflow.InvalidRecord):
            workflow.manifest(self.root, ["../outside"])
        with self.assertRaises(workflow.InvalidRecord):
            workflow.manifest(self.root, ["STATE.md", "STATE.md"])
        with self.assertRaises(FileExistsError):
            workflow.emit("replace", self.root / "STATE.md")

    def test_handoff_preserves_explicit_provisional_and_rejects_changed_source(self):
        record = copy.deepcopy(self.fixture["closeout_fields"])
        for role in ("packet", "proof_or_evidence", "accounting", "review", "disposition"):
            path = self.root / (role + ".txt")
            path.write_text("SYNTHETIC " + role)
            record["references"][role] = {"path": path.name, "sha256": workflow.digest(path.read_bytes())}
        (self.root / "closeout.json").write_text(json.dumps(record))
        rendered = workflow.metadata.render("closeout", self.root, "closeout.json")
        self.assertIn("PROVISIONAL", rendered)
        self.assertIn("not acceptance or qualification", rendered)
        (self.root / "review.txt").write_text("Changed")
        with self.assertRaises(workflow.InvalidRecord):
            workflow.metadata.render("closeout", self.root, "closeout.json")

    def test_cli_utf8_and_missing_source_fail_closed(self):
        script = Path(__file__).parents[1] / "tools/lcl_workflow.py"
        result = subprocess.run([sys.executable, "-B", str(script), "--root", str(self.root), "status"],
                                capture_output=True, check=False, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("revision 87".encode(), result.stdout)
        (self.root / "AGENTS.md").unlink()
        result = subprocess.run([sys.executable, "-B", str(script), "--root", str(self.root), "status"],
                                capture_output=True, check=False, timeout=15)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"BLOCKED", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
