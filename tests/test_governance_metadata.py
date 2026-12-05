import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("metadata", Path(__file__).parents[1] / "tools/governance_metadata.py")
md = importlib.util.module_from_spec(spec)
spec.loader.exec_module(md)

class TestMetadata(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        self.refs = {}
        for k in ("packet", "proof_or_evidence", "accounting", "review", "disposition", "source", "execution", "math_review", "implementation_review"):
            path = self.root / f"{k}.txt"
            path.write_text(f"SYNTHETIC {k}", encoding="utf-8")
            self.refs[k] = {"path": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        self.closeout = {"schema":1,"task_id":"FIXTURE", "mode":"Discovery", "observed_outcome":"PROVISIONAL synthetic observation", "limitations":"No science", "references":{k:self.refs[k] for k in ("packet","proof_or_evidence","accounting","review","disposition")}}
        self.qual = {"schema":1, **{k:"synthetic text" for k in ("record_id", "component", "scope", "environment", "identity", "executed_controls", "observed_limits", "exclusions", "invalidation_conditions")}, "mode":"Discovery", "reviewers":[{"role":"mathematical-scope", "identity":"fixture-A", "evidence_ref":"math_review"},{"role":"implementation-readiness", "identity":"fixture-B", "evidence_ref":"implementation_review"}], "references":{k:self.refs[k] for k in ("source","execution","math_review","implementation_review")}}
    def put(self, obj):
        (self.root/"record.json").write_text(json.dumps(obj), encoding="utf-8")
    def test_closeout(self):
        self.put(self.closeout); out=md.render("closeout",self.root,"record.json")
        self.assertIn("PROVISIONAL synthetic observation",out); self.assertIn("not acceptance or qualification",out)

    def test_revision_10_closeout_links_the_existing_decision_record(self):
        template = Path(__file__).parents[1] / "handoffs/templates/closeout_facts.json"
        record = json.loads(template.read_bytes())
        record.update(task_id="FIXTURE", observed_outcome="PROVISIONAL narrow observation",
                      limitations="Closure awaits an independent accepted result")
        decision = self.root / "decision.txt"
        decision.write_bytes(b"Existing synthetic closure map")
        record["references"]["decision_record"] = {
            "path": decision.name, "sha256": hashlib.sha256(decision.read_bytes()).hexdigest()}
        for key in self.closeout["references"]:
            record["references"][key] = self.refs[key]
        self.put(record)
        out = md.render("closeout", self.root, "record.json")
        self.assertIn('"decision_record": "decision.txt"', out)
        self.assertIn("PROVISIONAL", out)
        decision.write_bytes(b"Changed synthetic closure map")
        with self.assertRaisesRegex(md.InvalidRecord, "identity mismatch: decision_record"):
            md.render("closeout", self.root, "record.json")

    def test_qualification(self):
        self.put(self.qual); self.assertIn("fixture-A",md.render("qualification",self.root,"record.json"))

    def test_wrong_review_role_source(self):
        self.qual["reviewers"][0]["evidence_ref"] = "source"
        self.put(self.qual)
        with self.assertRaisesRegex(md.InvalidRecord, "reviewer evidence does not match its role"):
            md.render("qualification", self.root, "record.json")

    def test_untrusted_markdown_fields_are_literal(self):
        self.closeout["observed_outcome"] = "[link](https://example.test)\n<h1>counterfeit heading</h1>"
        self.put(self.closeout)
        output = md.render("closeout", self.root, "record.json")
        [record_line] = [line for line in output.splitlines() if "counterfeit heading" in line]
        self.assertTrue(record_line.startswith("    - observed_outcome: "))
        self.assertIn("\\n<h1>", record_line)

    def test_cli_utf8_under_ascii_stdio(self):
        self.closeout["observed_outcome"] = "Synthetic Σ₂"
        self.put(self.closeout)
        script = Path(__file__).parents[1] / "tools/governance_metadata.py"
        result = subprocess.run(
            [sys.executable, "-B", str(script), "closeout",
             "--root", str(self.root), "--record", "record.json"],
            env=os.environ | {"PYTHONIOENCODING": "ascii"},
            capture_output=True, check=False, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Synthetic Σ₂".encode(), result.stdout)
        self.assertFalse(result.stderr)
    def test_modified_source(self):
        self.put(self.closeout); (self.root/"packet.txt").write_text("changed")
        with self.assertRaises(md.InvalidRecord): md.render("closeout",self.root,"record.json")
    def test_missing_source(self):
        self.put(self.closeout); (self.root/"packet.txt").unlink()
        with self.assertRaises(OSError): md.render("closeout",self.root,"record.json")
    def test_path_escape(self):
        self.closeout["references"]["packet"]["path"]="../outside"
        self.put(self.closeout)
        with self.assertRaises(md.InvalidRecord): md.render("closeout",self.root,"record.json")
    def test_duplicate_key(self):
        (self.root/"record.json").write_text('{"schema":1,"schema":1}')
        with self.assertRaises(md.InvalidRecord): md.render("closeout",self.root,"record.json")
    def test_blank(self):
        self.closeout["task_id"]="";self.put(self.closeout)
        with self.assertRaises(md.InvalidRecord):md.render("closeout",self.root,"record.json")
    def test_duplicate_review(self):
        self.qual["reviewers"][1]["identity"]="fixture-A";self.put(self.qual)
        with self.assertRaises(md.InvalidRecord):md.render("qualification",self.root,"record.json")
    def test_bool_schema(self):
        self.closeout["schema"]=True; self.put(self.closeout)
        with self.assertRaises(md.InvalidRecord):md.render("closeout",self.root,"record.json")
    def test_nonfinite(self):
        (self.root/"record.json").write_text('{"schema":1,"bogus":NaN}')
        with self.assertRaises(md.InvalidRecord):md.render("closeout",self.root,"record.json")

    def test_nonfinite_exponent(self):
        (self.root/"record.json").write_text('{"schema":1,"bogus":1e999}')
        with self.assertRaises(md.InvalidRecord): md.render("closeout",self.root,"record.json")

if __name__ == "__main__": unittest.main(verbosity=2)
