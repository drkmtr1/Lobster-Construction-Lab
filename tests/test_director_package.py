"""Disposable private-transfer controls. All Git writes target tiny test repos."""

from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import warnings
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import director_package as transfer


class DirectorPackage(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory(prefix="transfer-test-")
        self.addCleanup(self.scratch.cleanup)
        self.home = Path(self.scratch.name)
        self.root = self.home/"repo"
        self.root.mkdir()
        self.git("init","-q","--object-format=sha1")
        self.git("config","user.name","Fixture")
        self.git("config","user.email","fixture@example.invalid")
        self.write(".gitignore",b"runs/\n")
        for p in sorted(transfer.GOVERNING):
            self.write(p,f"# {p}\nDisposable text.\n".encode())
        self.write("review/primary.md",b"A literal proof fixture.\n")
        self.write("review/authority.md",b"Local-only disposable engineering scope.\n")
        self.write("review/independent.md",b"Independent review fixture.\n")
        self.write("review/account.md",b"Zero science. Disposable support fixture.\n")
        self.write("review/open.md",b"Open obligations and exact synthetic dispositions.\n")
        self.git("add",".")
        self.git("commit","-qm","disposable ancestor")
        self.ancestor=self.git("rev-parse","HEAD")
        self.git("tag","-am","Protected disposable reference","fixture")
        self.tag=self.git("rev-parse","refs/tags/fixture")

        self.previous=self.home/"prior.zip"
        p="review/primary.md"
        with ZipFile(self.previous,"x") as z:
            z.writestr(p,(self.root/p).read_bytes())
            z.writestr(transfer.MANIFEST,transfer.wire({"payloads":{p:transfer._meta((self.root/p).read_bytes())}}))
        self.previous_info=transfer.archive_identity(self.previous)
        self.write("review/earlier-receipt.json",transfer.wire(self.previous_info|{"verification":"PASS"}))
        self.git("add","review/earlier-receipt.json")
        self.git("commit","-qm","disposable checkpoint")
        self.checkpoint=self.git("rev-parse","HEAD")

        self.write("runs/raw-local.zip",b"exact separately held raw fixture")
        self.write("runs/audit.json",b"{\"audit\":\"independent fixture\"}\n")
        self.plan={
            "schema":1,"checkpoint":self.checkpoint,"ancestry":[[self.ancestor,self.checkpoint]],
            "protected_refs":{"refs/tags/fixture":{"object":self.tag,"peel":self.ancestor}},
            "tracked":[{"path":p} for p in sorted(transfer.GOVERNING)]+[
                {"path":p} for p in ("review/primary.md","review/authority.md","review/independent.md",
                                     "review/account.md","review/open.md","review/earlier-receipt.json")],
            "custody":[self.custody("runs/raw-local.zip","LOCAL_ONLY",False),
                       self.custody("runs/audit.json","OWNER_MEDIATED",True),
                       {"path":"runs/not-on-producer.bin","bytes":1,"sha256":"a"*64,"include":False,
                        "access":"UNAVAILABLE","locator":"Separate inaccessible disposable original"}],
            "materials":{"authority":["review/authority.md"],"governing":sorted(transfer.GOVERNING),
                         "proofs":["review/primary.md"],"reviews":["review/independent.md"],
                         "witnesses":{"status":"NOT_APPLICABLE","reason":"Synthetic transfer only."},
                         "audit":["runs/audit.json"],"admission":{"status":"NOT_APPLICABLE","reason":"No science."},
                         "accounting":["review/account.md"],"recovery":{"status":"NOT_APPLICABLE","reason":"No failures."},
                         "obligations":["review/open.md"],"classifications":["review/open.md"]},
            "checks":{"direct":["Checked disposable bytes."],"reported":["Earlier synthetic receipt."],
                      "unavailable":["Referenced fixture not on producer system."]},
        }

    def git(self,*args):
        result = subprocess.run(["git","-C",str(self.root),*args],capture_output=True,timeout=5)
        self.assertEqual(result.returncode,0,result.stderr.decode(errors="replace"))
        return result.stdout.decode().strip()

    def write(self,name,value):
        file=self.root/name
        file.parent.mkdir(parents=True,exist_ok=True)
        file.write_bytes(value)

    def custody(self,path,access,include):
        return {"path":path,**transfer.archive_identity(self.root/path),"access":access,
                "include":include,"locator":"Exact controlled disposable material"}

    def build(self,plan=None,name="new.zip",**options):
        path=self.home/name
        receipt=transfer.build(self.root,plan or self.plan,path,**options)
        self.assertEqual(receipt["verification"],"PASS")
        return path,receipt

    def mutate(self,path,transform,name):
        target=self.home/name
        with ZipFile(path) as z:
            entries=[(inf.filename,z.read(inf)) for inf in z.infolist()]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            with ZipFile(target,"x") as z:
                for p,raw in transform(entries):
                    z.writestr(p,raw)
        return target

    def test_build_and_offline_exact_git_proof_and_private_custody(self):
        # Bind both current and historical bytes to the independently pinned ancestry.
        self.plan["tracked"].append({"path":"STATE.md","commit":self.ancestor})
        path,receipt=self.build()
        self.assertEqual(receipt,transfer.verify(path,expected=receipt))
        with ZipFile(path) as z:
            manifest=transfer._json(z.read(transfer.MANIFEST), "fixture")
            self.assertIn(f"git/history/{self.ancestor}/STATE.md",z.namelist())
            self.assertIn(f"git/tags/{self.tag}.tag",z.namelist())
            self.assertIn("runs/audit.json",z.namelist())
            self.assertNotIn("runs/raw-local.zip",z.namelist())
            self.assertEqual(manifest["custody_observations"]["runs/raw-local.zip"],"EXECUTOR_BYTES_VERIFIED")
            self.assertEqual(manifest["custody_observations"]["runs/not-on-producer.bin"],"NOT_CHECKED_BY_DECLARED_ACCESS")
        with self.assertRaisesRegex(transfer.PackageError,"destination already exists"):
            transfer.build(self.root,self.plan,path)

    def test_incremental_reference_rechecks_prior_archive_and_exact_git_blob(self):
        plan=deepcopy(self.plan)
        plan["prior"]={"previous":self.previous_info|{"locator":"Owner fixture transfer",
                                                     "verification_receipt":"review/earlier-receipt.json"}}
        primary=next(r for r in plan["tracked"] if r["path"]=="review/primary.md")
        primary["prior"]={"id":"previous","member":"review/primary.md"}
        access={"previous":self.previous}
        path,receipt=self.build(plan,accessible=access)
        self.assertEqual(transfer.verify(path,accessible=access),receipt)
        with ZipFile(path) as z:
            self.assertNotIn(primary["path"],z.namelist())
        with self.assertRaisesRegex(transfer.PackageError,"not actually accessible"):
            transfer.verify(path)
        self.write("review/earlier-receipt.json",b"[]\n")
        self.git("add","review/earlier-receipt.json")
        self.git("commit","-qm","invalid incremental receipt fixture")
        head=self.git("rev-parse","HEAD")
        invalid=deepcopy(plan)
        invalid.update(checkpoint=head,ancestry=[[self.ancestor,head]])
        bad_output=self.home/"malformed-prior-receipt.zip"
        with self.assertRaisesRegex(transfer.PackageError,"receipt is stale or malformed"):
            transfer.build(self.root,invalid,bad_output,accessible=access)
        self.assertFalse(bad_output.exists())
        with self.previous.open("ab") as file:
            file.write(b"unexpected change")
        with self.assertRaisesRegex(transfer.PackageError,"identity|reservation"):
            transfer.verify(path,accessible=access)

    def test_tampered_member_tree_inventory_and_git_binding_fail(self):
        path,_=self.build()
        blobs=[("STATE.md",b"changed bytes")]
        bad = self.mutate(path,lambda es:[(p,dict(blobs).get(p,x)) for p,x in es],"changed.zip")
        with self.assertRaises(transfer.PackageError):
            transfer.verify(bad)
        for suffix,payload in [
            ("missing","STATE.md"),("missing_tree",None),("duplicate","STATE.md"),
            ("unlisted","review/unlisted.txt"),("collision","state.md"),
            ("unsafe","../escape")
        ]:
            if suffix in {"missing","missing_tree"}:
                transform=lambda es:[(p,x) for p,x in es if p!=payload and
                                       not (suffix=="missing_tree" and p.startswith("git/trees/"))]
            else:
                transform=lambda es:es+[(payload,b"changed material")]
            with self.subTest(suffix=suffix),self.assertRaises(transfer.PackageError):
                transfer.verify(self.mutate(path,transform,suffix+".zip"))

        def lie_about_exact_bytes(entries):
            raw = b"False committed content despite internally consistent SHA-256.\n"
            manifest=transfer._json(dict(entries)[transfer.MANIFEST],"fixture")
            manifest["payloads"]["STATE.md"]=transfer._meta(raw)
            return [(p,raw if p=="STATE.md" else (transfer.wire(manifest) if p==transfer.MANIFEST else x))
                    for p,x in entries]
        forged=self.mutate(path,lie_about_exact_bytes,"forged-transfer.zip")
        with self.assertRaisesRegex(transfer.PackageError,"blob identity"):
            transfer.verify(forged)

    def test_bad_scope_stale_checkout_or_custody_never_creates_output(self):
        cases = []
        plan=deepcopy(self.plan)
        del plan["materials"]["governing"]
        cases.append(plan)
        plan=deepcopy(self.plan)
        plan["ancestry"]=[["ab"*20,self.checkpoint]]
        cases.append(plan)
        plan=deepcopy(self.plan)
        plan["protected_refs"]["refs/tags/fixture"]["object"]="cd"*20
        cases.append(plan)
        plan=deepcopy(self.plan)
        plan["custody"][0]["include"]=True
        cases.append(plan)
        plan=deepcopy(self.plan)
        plan["materials"]["proofs"]=["runs/not-on-producer.bin"]
        cases.append(plan)
        for n,plan in enumerate(cases):
            path=self.home/f"unreleased-{n}.zip"
            with self.assertRaises(transfer.PackageError):
                transfer.build(self.root,plan,path)
            self.assertFalse(path.exists())
        path=self.home/"dirty.zip"
        previous=(self.root/"STATE.md").read_bytes()
        self.write("STATE.md",b"uncommitted fixture source")
        with self.assertRaisesRegex(transfer.PackageError,"clean sole"):
            transfer.build(self.root,self.plan,path)
        self.assertFalse(path.exists())
        self.write("STATE.md",previous)
        self.write("runs/raw-local.zip",b"same role, wrong local custody bytes")
        with self.assertRaises(transfer.PackageError):
            transfer.build(self.root,self.plan,path)
        self.assertFalse(path.exists())

    def test_unsafe_and_ambiguous_names_fail(self):
        for p in ("../x","C:/x","a\\x","/x","s//x","s/..","s/COM¹.txt",
                  "s/AUX","a.","x ",".git/index","x:y"):
            with self.subTest(p=p),self.assertRaises(transfer.PackageError):
                transfer.safe_path(p)
        for pair in (("A/x","a/y"),("Caf\u00e9/x","Cafe\u0301/y"),("a","a/b"),("x","x")):
            with self.subTest(pair=pair),self.assertRaises(transfer.PackageError):
                transfer._namespace(pair)


if __name__=="__main__":
    unittest.main()
