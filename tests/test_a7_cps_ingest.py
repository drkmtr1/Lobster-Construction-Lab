"""Fixed retained-ingestion controls. No generator, solver or archive program imports."""

from io import BytesIO
from pathlib import Path
import sys
import sqlite3
import tempfile
import unittest
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from a7_cps_ingest import Index, RUN, SQL, json_data, preserve, publish_new, safe_zip
from a7_cps_math import reconstruct, step


class RetainedIngestionControls(unittest.TestCase):
    def test_bool_in_retained_target_is_rejected(self):
        g = {"vertices": ["u", "v", "w"], "edges": [["u", "v"], ["v", "w"]]}
        record = {"deleted": ["u"], "holes": [0], "source_labels": {"v": 1, "w": 0},
                  "labels": {"u": 0, "v": 2, "w": True}}
        with self.assertRaisesRegex(ValueError, "biject"):
            step(g, record)
        record["labels"]["w"] = 1
        self.assertEqual(step(g, record)["status"], "compatible")

    def test_unit_host_and_numerical_collision(self):
        source = {"a": 0, "b": 3, "c": 1, "d": 2}
        old_edges = [["a","b"],["b","c"],["c","d"]]
        g = {"vertices": [*source, "z"], "edges": old_edges + [["c", "z"]]}
        f = reconstruct(g, ["z"], [2], source, {"z": 2})
        self.assertEqual((f["status"], f["host_ranks"], f["missing"]), ("compatible", {"c": 1}, [1]))
        g["edges"][-1] = ["a", "z"]
        f = reconstruct(g, ["z"], [2], source, {"z": 2})
        self.assertEqual(f["status"], "restored_mismatch")
        source = dict(zip("abcde", (1,4,0,2,3), strict=True))
        g = {"vertices": [*source,"z"], "edges":[["a","b"],["b","c"],["c","d"],["d","e"],["a","z"]]}
        f = reconstruct(g, ["z"], [3], source, {"z": 3})
        self.assertEqual((f["status"], f["retained_repeated"]), ("retained_collision", {"2": 2}))

    def test_named_terminal_arm_and_separate_hosts(self):
        source = dict(zip("abcd", (0,3,1,2), strict=True))
        original_edges = [["a","b"],["b","c"],["c","d"]]
        target = {"vertices": [*source,"x","y"], "edges":original_edges+[["a","x"],["x","y"]]}
        f = reconstruct(target, ["x","y"], [0,5], source, {"x":5,"y":0})
        self.assertEqual((f["status"],f["attachment_kind"],f["cuts"]), ("compatible","terminal-arm",[0,4]))
        target["edges"] = original_edges+[["a","x"],["d","y"]]
        f = reconstruct(target, ["x","y"], [2,3], source, {"x":2,"y":3})
        self.assertEqual((f["status"],f["attachment_kind"],f["cuts"]), ("compatible","separate-host-leaves",[2,2]))
        with self.assertRaisesRegex(ValueError,"bind actual names"):
            reconstruct(target, ["x","y"], [2,3], source, {"x":2,"new":3})

    def test_zip_namespace_and_duplicate_entries(self):
        for names, reason in (([f"{RUN}/../x.json"], "Unsafe"),
                              (["other/config.json"], "Unsafe"),
                              ([f"{RUN}/config.json",f"{RUN}/config.json"], "Duplicate")):
            with self.subTest(names=names):
                raw = BytesIO()
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore",UserWarning)
                    with zipfile.ZipFile(raw,"w") as z:
                        for name in names:
                            z.writestr(name,b"{}")
                with zipfile.ZipFile(raw) as z, self.assertRaisesRegex(ValueError,reason):
                    safe_zip(z)

    def test_duplicate_json_and_nonfinite_values(self):
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            json_data('{"a":1,"a":0}')
        with self.assertRaisesRegex(ValueError,"Invalid JSON"):
            json_data('{"a":NaN}')

    def test_control_diagnostic_keeps_actual_case_in_query_view(self):
        with sqlite3.connect(":memory:") as db:
            db.executescript(SQL)
            index = Index(db)
            target = {"vertices": ["a","b","c"], "edges":[["a","b"],["b","c"]]}
            subject = {"vertices":["s"],"edges":[]}
            for case, graph, family in ((0,subject,"subject"),(1,target,"control")):
                digest = index.graph(graph)
                db.execute("INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                           (case,digest,str(case),str(case),family,str(case),"[]",1,0,0,0,"{}"))
            db.execute("INSERT INTO jobs VALUES(0,'refine',0,'INCOMPLETE','',0,0,'{}','{}')")
            for case in range(2):
                db.execute("INSERT INTO job_cases VALUES(0,?,?)",(case,case))
            occ = index.add_event(0,1,0,None,"refinement",None,"recorded_bounded_program","p",{})
            old = {"b":1,"c":0}
            f = reconstruct(target,["a"],[0],old,{"a":0})
            index.add_step(occ,1,"control_diagnostics:compatible",0,target,old,f,"fixture")
            self.assertEqual(db.execute("SELECT case_id,job_subject_case,family,original_order FROM lift_steps").fetchone(),
                             (1,0,"control",3))

    def test_atomic_create_only(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            src, dst, next_file = root/"first", root/"published", root/"other"
            src.write_bytes(b"sealed")
            publish_new(src,dst)
            next_file.write_bytes(b"wrong")
            with self.assertRaises(FileExistsError):
                publish_new(next_file,dst)
            self.assertEqual(dst.read_bytes(),b"sealed")
            with self.assertRaisesRegex(ValueError,"Incorrect supplied SHA"):
                preserve(next_file,dst,"0"*64)


if __name__ == "__main__":
    unittest.main()
