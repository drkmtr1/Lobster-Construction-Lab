"""Synthetic Track B controls. These fixtures perform no scientific execution."""
import copy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import lcl_workflow as workflow

ARCHIVE = ROOT / "evidence/validation/LCL_RECOVERY_POLICY_REV9"
REVISION_9_TEMPLATE = ROOT / "evidence/validation/LCL_PERSISTENT_MILESTONE_CLOSURE_REV10/prior" / workflow.TEMPLATE


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        for path in workflow.SCHEMA_2_SOURCES:
            self.write(path, f"# Synthetic {path}\n")
        self.write("STATE.md", "# Synthetic STATE\n\n## One next action\n\nHOLD.\n")
        self.write("docs/LCL_DIRECTOR_POLICY_BASELINE.md", "# LCL — Director policy baseline, revision 9\n")
        self.write(workflow.TEMPLATE, REVISION_9_TEMPLATE.read_bytes())
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "synthetic revision 9 bindings")
        self.commit = workflow.checkpoint(self.root)
        self.packet = workflow.packet_new(self.root, self.commit, "REV9-SYNTHETIC", True)
        for name in workflow.TEXT_FIELDS:
            self.packet[name] = "Actual synthetic fixture value for " + name
        self.packet.update(record_state="FILLED_FOR_REVIEW", state_action="HOLD.", mode="Mixed")
        for name, metric in self.packet["metrics"].items():
            metric.update(per_attempt=100, aggregate=400)
            if name in {"workers", "scratch_bytes", "memory_bytes", "device_memory_bytes"}:
                metric.update(per_attempt=4, aggregate=8)
            if name in {"order", "cases", "nodes", "states", "gpu_ms", "device_memory_bytes"}:
                metric.update(per_attempt=None, aggregate=None, not_applicable_reason="Out of scope for synthetic test")
        self.active = {k for k,v in self.packet["metrics"].items() if v["per_attempt"] is not None}
        for caps in self.packet["budget_allocations"].values():
            caps.update({k: (8 if k in {"workers","memory_bytes","scratch_bytes"} else 100) for k in self.active})
        support = self.packet["support_plan"]
        support.update(estimated_work="Measured by receipt", scope_and_permissions="Fixed controls only",
                       controls_and_evidence="Synthetic enforced limits and evidence references")
        support["per_job"].update({k:100 for k in support["per_job"]})
        support["per_job"].update(workers=4, memory_bytes=4, scratch_bytes=4)
        self.packet["safety_limits"].update(workers=8, memory_bytes=8, scratch_bytes=8, minimum_free_bytes=100)
        self.packet["campaign"].update(max_stages=2, max_depth=2, max_concurrency=2,
                                      terminal_conditions="Synthetic terminal", reassessment_triggers="Synthetic hold")
        spec = self.evidence("exact-question")
        spec2 = self.evidence("other-exact-question")
        self.packet["campaign"]["stages"] = [
            {"id": name, "objective": "Synthetic objective", "owner": "Fixture owner",
             "transition_predicate": "Synthetic guard", "review_and_director_dependencies": "Fixture review",
             "bridge_gap_exit": "Fixture exit", "limits": "Fixed fixture caps", "questions": {"q": spec, "r": spec2}}
            for name in ("a","b")]
        self.ledger = {"schema": 2, "task_id": self.packet["task_id"], "packet_sha256": None,
                       "previous": None, "events": []}

    def write(self, path, data):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)

    def bind_policy(self, header, template):
        self.write(workflow.BASELINE, header + "\n")
        self.write(workflow.TEMPLATE, template)
        self.git("add", "--", workflow.BASELINE, workflow.TEMPLATE)
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "synthetic policy transition")
        return workflow.checkpoint(self.root)

    def test_revision_10_packet_linkage_keeps_the_revision_9_contract(self):
        self.save_packet()
        prior = (self.root / "packet.json").read_bytes()
        workflow.packet_check(self.root, "packet.json")
        current = self.bind_policy(workflow.CLOSURE_BASELINE, (ROOT / workflow.TEMPLATE).read_bytes())
        validated = workflow.packet_check(self.root, "packet.json", historical=True)
        self.assertNotIn("closure_connection", validated)
        self.assertEqual((self.root / "packet.json").read_bytes(), prior)
        with self.assertRaisesRegex(workflow.InvalidRecord, "stale current source"):
            workflow.packet_check(self.root, "packet.json")

        draft = workflow.packet_new(self.root, current, "REV10-SYNTHETIC", True)
        self.assertEqual(draft["schema"], 2)
        self.assertEqual(draft["closure_connection"], "")
        self.assertEqual(draft["invalidation_science_rerun_ceiling"], 3)
        self.assertEqual(draft["budget_allocations"].keys(), self.packet["budget_allocations"].keys())
        new_packet = self.packet | {"task_id": draft["task_id"], "source_checkpoint": current,
                                    "sources": draft["sources"]}
        for bad in (None, "", "TBD"):
            if bad is None:
                new_packet.pop("closure_connection", None)
            else:
                new_packet["closure_connection"] = bad
            self.write("new-packet.json", json.dumps(new_packet))
            with self.assertRaisesRegex(workflow.InvalidRecord, "closure_connection"):
                workflow.packet_check(self.root, "new-packet.json")
        new_packet["closure_connection"] = "Synthetic bounded uncertainty bears on one named missing lemma."
        self.write("new-packet.json", json.dumps(new_packet))
        workflow.packet_check(self.root, "new-packet.json")
        new_packet["sources"][workflow.BASELINE]["sha256"] = "0" * 64
        self.write("new-packet.json", json.dumps(new_packet))
        with self.assertRaisesRegex(workflow.InvalidRecord, "frozen source bindings"):
            workflow.packet_check(self.root, "new-packet.json", historical=True)
        self.assertEqual((self.root / "packet.json").read_bytes(), prior)

    def test_revision_10_draft_and_cross_version_template_are_rejected(self):
        new = (ROOT / workflow.TEMPLATE).read_bytes()
        old = REVISION_9_TEMPLATE.read_bytes()
        cases = (
            (workflow.CLOSURE_BASELINE + " — REVIEW DRAFT", new, "requires a released"),
            (workflow.CLOSURE_BASELINE, old, "does not match"),
            (workflow.RECOVERY_BASELINE, new, "does not match"),
        )
        for header, template, reason in cases:
            with self.subTest(header=header):
                current = self.bind_policy(header, template)
                with self.assertRaisesRegex(workflow.InvalidRecord, reason):
                    workflow.packet_new(self.root, current, "SYNTHETIC", True)

    def test_revision_11_binding_preserves_schema_and_historical_revision_10(self):
        template = (ROOT / workflow.TEMPLATE).read_bytes()
        prior_commit = self.bind_policy(workflow.CLOSURE_BASELINE, template)
        self.packet.update(source_checkpoint=prior_commit,
                           sources=workflow.source_bindings(self.root, prior_commit, schema=2),
                           closure_connection="Synthetic closure-critical uncertainty in the worksheet.")
        self.save_packet()
        prior_bytes = (self.root / "packet.json").read_bytes()
        workflow.packet_check(self.root, "packet.json")

        draft_header = workflow.CYCLE_BASELINE + "\n\n**Status: REVIEW DRAFT.**"
        draft_commit = self.bind_policy(draft_header, template)
        with self.assertRaisesRegex(workflow.InvalidRecord, "revision 11 requires a released"):
            workflow.packet_new(self.root, draft_commit, "SYNTHETIC", True)

        release_header = workflow.CYCLE_BASELINE + "\n\n" + workflow.CYCLE_RELEASE_STATUS
        wrong_pair = self.bind_policy(release_header, REVISION_9_TEMPLATE.read_bytes())
        with self.assertRaisesRegex(workflow.InvalidRecord, "does not match"):
            workflow.packet_new(self.root, wrong_pair, "SYNTHETIC", True)

        current = self.bind_policy(release_header, template)
        draft = workflow.packet_new(self.root, current, "REV11-SYNTHETIC", True)
        self.assertEqual(draft["schema"], 2)
        self.assertEqual(draft["closure_connection"], "")
        self.assertEqual(draft["invalidation_science_rerun_ceiling"], 3)
        self.assertEqual(draft["budget_allocations"].keys(), self.packet["budget_allocations"].keys())
        workflow.packet_check(self.root, "packet.json", historical=True)
        with self.assertRaisesRegex(workflow.InvalidRecord, "stale current source"):
            workflow.packet_check(self.root, "packet.json")
        self.assertEqual((self.root / "packet.json").read_bytes(), prior_bytes)

        current_packet = self.packet | {"source_checkpoint": current, "sources": draft["sources"]}
        self.write("current-packet.json", json.dumps(current_packet))
        workflow.packet_check(self.root, "current-packet.json")
        current_packet.pop("closure_connection")
        self.write("current-packet.json", json.dumps(current_packet))
        with self.assertRaisesRegex(workflow.InvalidRecord, "closure_connection"):
            workflow.packet_check(self.root, "current-packet.json")

    def git(self, *args):
        p = subprocess.run(["git","-C",str(self.root),*args], capture_output=True, timeout=15)
        self.assertEqual(p.returncode, 0, p.stderr)

    def evidence(self, name):
        path = f"evidence/{name}.txt"
        data = ("Synthetic evidence keyed to " + name + "\n").encode()
        self.write(path, data)
        return {"path": path, "sha256": sha256(data).hexdigest()}

    def save_packet(self):
        data = json.dumps(self.packet).encode()
        self.write("packet.json", data)
        self.ledger["packet_sha256"] = sha256(data).hexdigest()

    def account(self):
        self.save_packet()
        self.write("ledger.json", json.dumps(self.ledger))
        return workflow.accounting(self.root, "packet.json", "ledger.json")

    def add(self, kind, key, **extra):
        rows = self.ledger["events"]
        e = {"sequence": len(rows)+1, "session": rows[-1]["session"] if rows else "one",
             "stage":"a", "kind":kind,"id":key} | extra
        rows.append(e)
        return e

    def timed(self, caps, start, duration=8):
        return {"start_ms":start, "end_ms":start+duration, "free_bytes":200,
                "charges":{k:(2 if k in {"workers","memory_bytes","scratch_bytes"} else 5)
                           for k in caps if k!="wall_ms"}}

    def support(self, key, start, invalidation=None):
        names = {"receipt", "permission_and_scope", "failed_bytes", "regression", "review",
                 "requalification", "refreeze", "readmission"}
        return self.add("support",key,operation="repair",scope="support-only",
                        repair={"operator":"Implementer","reviewer":"Independent reviewer",
                                "prior_invalidation":invalidation,"safe_progress":True},
                        evidence={n:self.evidence(f"{key}-{n}") for n in names},
                        **self.timed(self.packet["support_plan"]["per_job"],start,50))

    def science(self, key, start, *, repair=None, invalidation=None, slot=0,
                outcome="defect", question="q", stage="a"):
        allocation=f"invalidation-rerun-{slot}" if slot else "science"
        names={"permission","admission","freeze","run_identity","receipt"}
        data={n:self.evidence(f"{key}-{n}") for n in names}
        if repair:
            data.update(admission=repair["evidence"]["readmission"],freeze=repair["evidence"]["refreeze"])
        return self.add("science",key,allocation=allocation,
                        release="invalidation_rerun" if slot else "initial",question=question,
                        outcome=outcome,prior=invalidation,repair=repair["id"] if repair else None,
                        evidence=data,stage=stage,**self.timed(self.active,start))

    def invalidate(self, key, prior):
        return self.add("invalidate",key,prior=prior,
                        evidence={k:self.evidence(f"{key}-{k}")
                                  for k in ("failure_record","invalidation_finding")})

    def new_session(self, session):
        self.save_packet()
        raw=json.dumps(self.ledger).encode()
        path=f"prefix-{session}.json"
        self.write(path,raw)
        self.ledger["previous"]={"path":path,"sha256":sha256(raw).hexdigest()}
        return session

    def chain(self):
        start = 0
        for i in range(5):
            self.support(f"pre-{i}",start)["evidence"].pop("readmission")
            start+=50
        self.science("initial",start)
        start+=10
        previous = "initial"
        for i in range(1,4):
            session=self.new_session(f"run-{i}")
            key=f"bad-{i}"
            self.invalidate(key,previous)["session"]=session
            repair=self.support(f"fix-{i}",start,key)
            start+=50
            previous=f"rerun-{i}"
            self.science(previous,start,repair=repair,invalidation=key,slot=i,
                         stage="a" if i%2 else "b")
            start+=10
        return start, previous

    def test_separate_support_and_three_slots_across_sessions(self):
        self.chain()
        last=self.ledger["events"][-1]
        last.update(release="uncertain_invalidation_rerun",outcome="unsealed")
        result=self.account()
        self.assertEqual(result["recorded_invalidation_reruns"],3)
        self.assertEqual(result["recorded_repairs"],8)
        self.assertEqual(result["scientific_actuals"]["wall_ms"],32)
        self.assertEqual(result["scientific_actuals"]["cpu_ms"],20)
        self.assertEqual(result["support_actuals"]["wall_ms"],400)
        self.assertEqual(result["remaining_scientific_consumable"]["wall_ms"],368)

    def test_fourth_rerun_rejected_across_stage_and_session(self):
        start, previous = self.chain()
        session=self.new_session("fourth")
        self.invalidate("fourth-bad",previous)["session"]=session
        repair=self.support("fourth-fix",start,"fourth-bad")
        release=self.science("fourth-rerun",start+50,repair=repair,invalidation="fourth-bad",slot=3,stage="b")
        self.assertEqual(release["session"],"fourth")
        with self.assertRaisesRegex(workflow.InvalidRecord,"shared invalidation"):
            self.account()

    def test_no_session_reset_or_stale_prefix(self):
        self.chain()
        original=copy.deepcopy(self.ledger)
        self.ledger["events"][0]["charges"]["cpu_ms"]=0
        with self.assertRaisesRegex(workflow.InvalidRecord,"session prefix"):
            self.account()
        self.ledger=original
        self.ledger["previous"]=None
        with self.assertRaisesRegex(workflow.InvalidRecord,"previous"):
            self.account()

    def test_support_ledger_can_grow_past_legacy_format_limit(self):
        row=self.support("completed-fix",0)
        for i in range(1,140):
            receipt=copy.deepcopy(row)
            receipt.update(sequence=i+1,id=f"{i}-"+"long-session-label"*400,
                           start_ms=i*50,end_ms=(i+1)*50)
            self.ledger["events"].append(receipt)
        result=self.account()
        self.assertGreater((self.root/"ledger.json").stat().st_size,1_000_000)
        self.assertEqual(result["recorded_repairs"],140)
        self.assertEqual(result["scientific_actuals"]["wall_ms"],0)

    def test_repair_can_close_without_admission_and_cannot_relaunch(self):
        self.science("before",0)
        self.invalidate("bad","before")
        corrected=self.support("fix",10,"bad")
        admission=corrected["evidence"].pop("readmission")
        self.assertEqual(self.account()["recorded_repairs"],1)
        corrected["evidence"]["readmission"]=admission
        self.science("retry",61,repair=corrected,invalidation="bad",slot=1)
        corrected["evidence"].pop("readmission")
        with self.assertRaisesRegex(workflow.InvalidRecord,"fresh affected"):
            self.account()

    def test_same_admission_and_stale_review_or_missing_evidence_fail(self):
        before=self.science("before",0)
        self.invalidate("bad","before")
        corrected=self.support("fix",10,"bad")
        rerun=self.science("retry",61,repair=corrected,invalidation="bad",slot=1)
        stable=copy.deepcopy(self.ledger)
        for change,pattern in [
            (lambda: corrected["repair"].update(reviewer="Implementer"),"separate review"),
            (lambda: corrected["repair"].update(safe_progress=False),"safe progress"),
            (lambda: corrected["evidence"].pop("regression"),"invalid evidence"),
            (lambda: rerun["evidence"].pop("permission"),"invalid evidence"),
            (lambda: (corrected["evidence"].update(readmission=before["evidence"]["admission"]),
                      rerun["evidence"].update(admission=before["evidence"]["admission"])),"fresh affected"),
            (lambda: rerun.update(prior="No invalidation"),"documented invalidation"),
            (lambda: rerun.update(question="r"),"changes the scientific question"),
        ]:
            with self.subTest(pattern=pattern):
                self.ledger=copy.deepcopy(stable)
                before, _, corrected, rerun = self.ledger["events"]
                change()
                with self.assertRaisesRegex(workflow.InvalidRecord,pattern):
                    self.account()

    def test_valid_negative_and_real_cap_are_not_invalidations(self):
        for outcome in ("valid_negative","resource_incomplete"):
            with self.subTest(outcome=outcome):
                self.ledger["events"]=[]
                self.science("complete",0,outcome=outcome)
                self.invalidate("bad","complete")
                with self.assertRaisesRegex(workflow.InvalidRecord,"valid negative or genuine resource"):
                    self.account()

    def test_support_and_physical_caps_apply(self):
        repair=self.support("fix",0)
        self.science("before",0)
        self.ledger["events"].reverse()
        self.ledger["events"][0]["sequence"]=1
        self.ledger["events"][1]["sequence"]=2
        repair["charges"]["workers"]=5
        with self.assertRaisesRegex(workflow.InvalidRecord,"per-job cap"):
            self.account()
        repair["charges"]["workers"]=4
        self.packet["safety_limits"]["workers"]=5
        self.packet["metrics"]["workers"]["aggregate"]=5
        for cap in self.packet["budget_allocations"].values():
            cap["workers"]=5
        with self.assertRaisesRegex(workflow.InvalidRecord,"combined physical safety"):
            self.account()
        self.packet["safety_limits"]["workers"]=8
        repair["scope"]="new-research"
        with self.assertRaisesRegex(workflow.InvalidRecord,"new scientific traversal"):
            self.account()
        repair["scope"]="support-only"
        repair["free_bytes"]=99
        with self.assertRaisesRegex(workflow.InvalidRecord,"storage headroom"):
            self.account()

    def test_science_simultaneous_peak_and_cumulative_caps(self):
        self.science("one",0)["charges"]["workers"]=4
        self.science("two",1,question="r")["charges"]["workers"]=4
        self.packet["metrics"]["workers"]["aggregate"]=4
        for cap in self.packet["budget_allocations"].values():
            cap["workers"]=4
        with self.assertRaisesRegex(workflow.InvalidRecord,"shared scientific aggregate.*workers"):
            self.account()
        self.packet["metrics"]["workers"]["aggregate"]=8
        with self.assertRaisesRegex(workflow.InvalidRecord,"science allocation.*workers"):
            self.account()
        self.packet["budget_allocations"]["science"]["workers"]=8
        self.packet["budget_allocations"]["science"]["cpu_ms"]=9
        with self.assertRaisesRegex(workflow.InvalidRecord,"science allocation.*cpu_ms"):
            self.account()

    def test_checkpoint_and_first_certification_distinct(self):
        initial=self.science("before",0,outcome="provisional")
        continuation=self.science("continue",10,outcome="provisional")
        continuation.update(release="checkpoint_continuation",prior="before")
        continuation["evidence"].update(checkpoint=self.evidence("checkpoint"),remaining_scope=self.evidence("remaining"))
        with self.assertRaisesRegex(workflow.InvalidRecord,"unchanged freeze"):
            self.account()
        continuation["evidence"]["freeze"]=initial["evidence"]["freeze"]
        certified=self.science("first-cert",20,outcome="provisional")
        certified.update(release="first_certification",prior="continue")
        certified["evidence"]["certification_qualification"]=self.evidence("executed qualification")
        self.assertEqual(self.account()["recorded_first_certifications"],1)
        repeated=self.science("second-cert",30)
        repeated.update(release="first_certification",prior="first-cert")
        repeated["evidence"]["certification_qualification"]=self.evidence("executed qualification 2")
        with self.assertRaisesRegex(workflow.InvalidRecord,"first certification"):
            self.account()

    def test_exact_question_no_rebind_and_reduced_authority(self):
        stages=self.packet["campaign"]["stages"]
        stages[1]["questions"]["alias"]=stages[0]["questions"]["q"]
        with self.assertRaisesRegex(workflow.InvalidRecord,"cannot have two identities"):
            self.account()
        stages[1]["questions"].pop("alias")
        self.packet["invalidation_science_rerun_ceiling"]=2
        self.packet["budget_allocations"].pop("invalidation-rerun-3")
        with self.assertRaisesRegex(workflow.InvalidRecord,"reduced_rerun_authority"):
            self.account()
        self.packet["reduced_rerun_authority"]="Exact synthetic Owner record"
        self.assertEqual(self.account()["event_count"],0)
        self.packet["budget_allocations"].pop("invalidation-rerun-2")
        with self.assertRaisesRegex(workflow.InvalidRecord,"science allocations"):
            self.account()

    def test_stale_evidence_affected_tool_source_and_schema(self):
        self.science("before",0)
        self.write("evidence/before-permission.txt","Changed")
        with self.assertRaisesRegex(workflow.InvalidRecord,"stale evidence"):
            self.account()
        self.write("tools/recovery_accounting.py","Changed verifier")
        with self.assertRaisesRegex(workflow.InvalidRecord,"stale current source"):
            self.account()
        self.packet["schema"]=1
        self.save_packet()
        with self.assertRaisesRegex(workflow.InvalidRecord,"frozen checkpoint"):
            workflow.packet_check(self.root,"packet.json",historical=True)

    def test_schema_two_checkout_byte_identity_on_windows_and_lf(self):
        self.write(".gitattributes",(ROOT/".gitattributes").read_bytes())
        self.git("add",".gitattributes")
        self.git("-c","user.name=Fixture","-c","user.email=fixture@example.invalid",
                 "commit","-qm","synthetic byte-preservation rules")
        self.commit=workflow.checkpoint(self.root)
        self.packet["source_checkpoint"]=self.commit
        self.packet["sources"]=workflow.source_bindings(self.root,self.commit,2)
        expected={p:(self.root/p).read_bytes() for p in workflow.SCHEMA_2_SOURCES}
        for autocrlf in ("false","true"):
            with self.subTest(autocrlf=autocrlf):
                self.git("config","--local","core.autocrlf",autocrlf)
                for name in expected:
                    (self.root/name).unlink()
                self.git("checkout-index","--index","--",*expected)
                for name,data in expected.items():
                    self.assertEqual((self.root/name).read_bytes(),data,name)
                self.assertEqual(self.account()["event_count"],0)

    def test_archived_v17_and_v8_exact_distinct_contracts(self):
        v17=(ARCHIVE/"prior/docs/RESEARCH_RELIABILITY.md").read_bytes()
        baseline=(ARCHIVE/"prior/docs/LCL_DIRECTOR_POLICY_BASELINE.md").read_bytes()
        index=json.loads((ARCHIVE/"PRIOR_AND_OWNER_MANIFEST.json").read_bytes())
        for name,data in (("docs/RESEARCH_RELIABILITY.md",v17),("docs/LCL_DIRECTOR_POLICY_BASELINE.md",baseline)):
            row=next(r for r in index["artifacts"] if r["origin"]==name)
            self.assertEqual(sha256(data).hexdigest(),row["sha256"])
        self.assertIn(b"default maximum is two repair cycles and one scientific rerun",v17)
        self.assertIn(b"THREE independently reviewed, separately budgeted defect-repair reserves",baseline)
        self.assertIn(b"AT MOST ONE qualifying scientific rerun after invalidation",baseline)


if __name__ == "__main__":
    unittest.main(verbosity=2)
