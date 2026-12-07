"""Import one pinned A7-CPS run as retained evidence, using only the standard library."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import sys
from tempfile import NamedTemporaryFile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from a7_cps_math import (compact, graceful, graph_check, identity, induced, label_check,
                         named, reconstruct, require, step)
from lcl.model import build_graph

RUN = "4349cfc7-c015-4f22-b7f7-ceccb63a7cac"
ARCHIVE_SHA = "7b3121493f04dd2fe048c567c207d61aa65d48f046af0cde2d2cab24ffd44fda"
SUMMARY_SHA = "68202e881e4aa5b89f870b838f6106537fc264cdcdbcd0e9445fcf279e130863"
AUDIT_SHA = "d327559f274d9f515e28c13400a92179a3f38e34dba44f476553b0314bce37e0"
SOURCE_FILES = ((f"A7-CPS-results-{RUN}.zip", ARCHIVE_SHA),
                ("A7-CPS-summary.json", SUMMARY_SHA),
                ("A7-CPS-retained-evidence-audit.json", AUDIT_SHA))
LOCAL = ROOT / "runs/retained-evidence/a7-cps" / ARCHIVE_SHA
DB = "index.sqlite"
SCHEMA = 2
PROVENANCE_SOURCES = {
    "a7cps/relationships.py":"dee3699957e51fb961753eb83ba2984ce588127892d7aa276da242fd1b0ad670",
    "a7cps/intelligence.py":"0021c5022c00d6dbde7ca7cd0b3409fd48bcbeb56bb03058d351fe30ea6d2125",
    "a7cps/structured_gpu.py":"4c3a02298e27e5be6e63841ee2663476ff025b323f0ac0da0ba108b8e0aaa51c",
    "a7cps/collect.py":"539cc14fde3cc592af3538d03c5b153ccaf1e3fcd34a2631719bc49e8d581013",
    "a7cps/worker.py":"ebc098584aff5003267f520ed9028dd06d64c0b0e6dc923c85cca7843b06f618",
}
MIN_FREE = 2 << 30
SINGLETONS = {"audit.json", "collection-summary.json", "collection.csv", "config.json",
              "initial-state.json", "plan.json", "relationships.json", "relationships.md",
              "source-identities.json", "summary.json", "manifest.json"}
EXPECTED = SINGLETONS | {f"{stem}-{n}.{ext}" for n in range(1792)
                        for stem, ext in (("events","jsonl"), ("input","json"), ("originals","json"),
                                          ("result","json"), ("started","json"))}

SQL = """
PRAGMA user_version = 2;
PRAGMA foreign_keys = ON;
CREATE TABLE metadata(key TEXT PRIMARY KEY, json TEXT NOT NULL);
CREATE TABLE members(name TEXT PRIMARY KEY, bytes INTEGER NOT NULL, sha256 TEXT NOT NULL);
CREATE TABLE graphs(id TEXT PRIMARY KEY, vertices INTEGER NOT NULL, named_graph TEXT NOT NULL);
CREATE TABLE cases(id INTEGER PRIMARY KEY, graph_id TEXT NOT NULL REFERENCES graphs,
  cps_sha TEXT NOT NULL UNIQUE, profile_sha TEXT NOT NULL, family TEXT NOT NULL,
  topology_sha TEXT NOT NULL, profile TEXT NOT NULL, spine_length INTEGER NOT NULL,
  branch_centers INTEGER NOT NULL, direct_leaves INTEGER NOT NULL,
  max_section_branches INTEGER NOT NULL, quota_distribution TEXT NOT NULL);
CREATE TABLE jobs(id INTEGER PRIMARY KEY, mode TEXT NOT NULL, shard INTEGER NOT NULL,
  status TEXT NOT NULL, detail TEXT NOT NULL, nodes INTEGER NOT NULL, seconds REAL NOT NULL,
  config TEXT NOT NULL, result_summary TEXT NOT NULL);
CREATE TABLE job_cases(job INTEGER NOT NULL REFERENCES jobs, slot INTEGER NOT NULL,
  case_id INTEGER NOT NULL REFERENCES cases, PRIMARY KEY(job,slot));
CREATE TABLE labelings(id INTEGER PRIMARY KEY, graph_id TEXT NOT NULL REFERENCES graphs,
  label_sha TEXT NOT NULL, complement_key TEXT NOT NULL, labels TEXT NOT NULL,
  weights TEXT NOT NULL, missing TEXT NOT NULL, repeated TEXT NOT NULL, defect INTEGER NOT NULL,
  UNIQUE(graph_id,label_sha));
CREATE INDEX label_defect ON labelings(defect,graph_id);
CREATE INDEX label_complement ON labelings(graph_id,complement_key);
CREATE TABLE occurrences(id INTEGER PRIMARY KEY, job INTEGER NOT NULL REFERENCES jobs,
  line INTEGER NOT NULL, case_id INTEGER NOT NULL REFERENCES cases, labeling INTEGER REFERENCES labelings,
  kind TEXT NOT NULL, method TEXT, provenance TEXT NOT NULL, rule TEXT, context TEXT NOT NULL,
  UNIQUE(job,line));
CREATE INDEX occurrence_kind_case ON occurrences(kind,case_id,method);
CREATE INDEX occurrence_labels ON occurrences(labeling,case_id);
CREATE TABLE steps(id INTEGER PRIMARY KEY, occurrence INTEGER NOT NULL REFERENCES occurrences,
  case_id INTEGER NOT NULL REFERENCES cases, relation TEXT NOT NULL, depth INTEGER NOT NULL, source INTEGER NOT NULL REFERENCES labelings,
  target INTEGER NOT NULL REFERENCES labelings, k INTEGER NOT NULL, separation INTEGER,
  hosts INTEGER NOT NULL, extremal INTEGER NOT NULL, verdict TEXT NOT NULL, features TEXT NOT NULL,
  UNIQUE(occurrence,relation,depth));
CREATE INDEX step_features ON steps(relation,k,verdict,extremal,separation,hosts);
CREATE TABLE refinement_cases(occurrence INTEGER NOT NULL REFERENCES occurrences,
  slot INTEGER NOT NULL, case_id INTEGER NOT NULL REFERENCES cases, outcome TEXT NOT NULL,
  label_sha TEXT, binding TEXT, PRIMARY KEY(occurrence,slot));
CREATE VIEW witness_maps AS SELECT o.*, j.mode, l.labels, l.label_sha, l.complement_key,
  l.weights, l.missing, l.repeated, l.defect, g.vertices AS graph_order, c.family,
  c.max_section_branches, c.quota_distribution FROM occurrences o JOIN jobs j ON o.job=j.id
  JOIN labelings l ON l.id=o.labeling JOIN cases c ON c.id=o.case_id JOIN graphs g ON c.graph_id=g.id;
CREATE VIEW lift_steps AS SELECT s.*,o.job,o.line,o.case_id AS job_subject_case,o.kind,o.provenance,o.method,
  j.mode, c.family,c.max_section_branches,c.quota_distribution,
  g.vertices AS original_order, a.labels AS source_labels,b.labels AS target_labels,
  a.graph_id AS source_graph,b.graph_id AS target_graph
  FROM steps s JOIN occurrences o ON o.id=s.occurrence JOIN jobs j ON j.id=o.job
  JOIN cases c ON c.id=s.case_id JOIN graphs g ON c.graph_id=g.id
  JOIN labelings a ON a.id=s.source JOIN labelings b ON b.id=s.target;
"""


def json_data(data):
    def unique(pairs):
        d = {}
        for key, value in pairs:
            require(key not in d, f"Duplicate JSON key {key}")
            d[key] = value
        return d
    def nonfinite(value):
        raise ValueError(f"Invalid JSON constant {value}")
    return json.loads(data, object_pairs_hook=unique, parse_constant=nonfinite)


def file_hash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def publish_new(temp, dst):
    if os.name == "nt":
        # Windows rename refuses to replace an occupied destination.
        os.rename(temp, dst)
    else:
        os.link(temp, dst)


def preserve(src, dst, sha):
    require(file_hash(src) == sha, f"Incorrect supplied SHA-256 for {src.name}")
    require(not dst.is_symlink() and not dst.is_junction(), "Redirected custody path")
    if dst.exists():
        require(dst.is_file() and file_hash(dst) == sha, f"Occupied or changed custody path {dst.name}")
        return
    with NamedTemporaryFile(dir=dst.parent, prefix=".copy-", delete=False) as f:
        temp = Path(f.name)
        try:
            with src.open("rb") as data:
                shutil.copyfileobj(data, f, 1 << 20)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            temp.unlink()
            raise
    try:
        require(file_hash(temp) == sha, "Copied content differs from supplied bytes")
        try:
            publish_new(temp, dst)
        except FileExistsError:
            require(file_hash(dst) == sha, "Concurrent custody path changed")
    finally:
        temp.unlink(missing_ok=True)


def safe_zip(z):
    info = z.infolist()
    exact = {}
    folded = set()
    prefix = RUN + "/"
    for i in info:
        name = i.filename
        short = name.removeprefix(prefix)
        require(name.startswith(prefix) and re.fullmatch(r"[a-z0-9][a-z0-9.-]*", short)
                and ".." not in short and i.orig_filename == name and not i.is_dir()
                and stat.S_IFMT(i.external_attr >> 16) in (0, stat.S_IFREG)
                and not (i.flag_bits & 1), f"Unsafe archive member {name!r}")
        require(short.casefold() not in folded, f"Duplicate archive member {name!r}")
        folded.add(short.casefold())
        exact[short] = i
    require(set(exact) == EXPECTED and len(info) == 8971, "Unexpected ZIP member inventory")
    require(sum(i.file_size for i in info) == 1_881_875_940
            and max(i.file_size for i in info) <= 21 << 20, "Unexpected logical archive size")
    index = json_data(z.read(exact["manifest.json"]))["files"]
    require(set(index) == set(exact) - {"manifest.json"}, "Manifest membership differs")
    for name, row in index.items():
        require(type(row["bytes"]) is int and row["bytes"] == exact[name].file_size
                and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]), "Manifest size or digest field is invalid")
    return exact, index


class Payloads:
    def __init__(self, z, db):
        self.z = z
        self.members, self.manifest = safe_zip(z)
        self.done = set()
        self.db = db

    def finish(self, name, count, sha):
        if name in self.done:
            return
        advertised = self.manifest.get(name)
        require(advertised is None or advertised == {"bytes": count, "sha256": sha},
                f"Manifest hash or size mismatch: {name}")
        self.db.execute("INSERT INTO members VALUES(?,?,?)", (name, count, sha))
        self.done.add(name)

    def blob(self, name):
        data = self.z.read(self.members[name])
        self.finish(name, len(data), hashlib.sha256(data).hexdigest())
        return data

    def __getitem__(self, name):
        return json_data(self.blob(name))

    def events(self, index, counts):
        name = f"events-{index}.jsonl"
        hash_ = hashlib.sha256()
        size = 0
        with self.z.open(self.members[name]) as file:
            for n, line in enumerate(file, 1):
                size += len(line)
                hash_.update(line)
                # The exact archived format puts type first. Progress is
                # retained and hashed, and is intentionally absent from SQLite.
                if line.startswith(b'{"type":"progress",'):
                    counts["progress_lines"] += 1
                    continue
                event = json_data(line)
                counts["event_" + event["type"]] += 1
                yield n, event
        self.finish(name, size, hash_.hexdigest())


def shape_id(g):
    a = {v: set() for v in g["vertices"]}
    for u, v in g["edges"]:
        a[u].add(v)
        a[v].add(u)

    def marker(u, parent=None):
        return tuple(sorted(marker(v, u) for v in a[u] if v != parent))
    remaining = set(a)
    while len(remaining) > 2:
        remaining -= {v for v in remaining if len(a[v] & remaining) <= 1}
    return identity(min(marker(c) for c in remaining))


def provenance(cert, mode):
    if cert.get("source_method") == "caterpillar-plus-sibling-reflection":
        return "constructive_source_first_reported"
    if cert.get("source_method") == "independent-propagated-source":
        return "solver_source_first_reported"
    if "lift" in cert and mode == "constraint":
        return "target_joint_solver"
    if "lift" in cert and mode == "structured_gpu":
        return "target_derived_gpu_reverse"
    if "chain" in cert:
        return "legacy_greedy_chain_from_singleton"
    return "source_not_recorded"


class Index:
    def __init__(self, db):
        self.db = db
        self.graphs = {}
        self.maps = {}
        self.orig = {}
        self.numerical = Counter()
        self.interface_counts = Counter()
        self.inclusive = Counter()
        self.producer_features = Counter()
        self.interfaces = set()
        self.finals = Counter()
        self.chain_steps = Counter()
        self.endpoint = {}
        self.gpu = {}
        self.refinements = {}
        self.diagnostic_examples = {}

    def graph(self, graph):
        key = identity(named(graph))
        if key not in self.graphs:
            gkey = graph_check(graph)
            self.graphs[key] = gkey
            self.db.execute("INSERT OR IGNORE INTO graphs VALUES(?,?,?)",
                            (gkey, len(graph["vertices"]), compact(named(graph))))
        return self.graphs[key]

    def map(self, graph, labels):
        key = self.graph(graph)
        label_sha = identity(labels)
        text = compact(labels)
        index = key, label_sha
        if index in self.maps:
            id_, recorded = self.maps[index]
            require(text == recorded, "Unexpected named map identity collision")
            return id_
        _, missing, repeated = label_check(graph, labels)
        m = len(labels) - 1
        complement = identity({v: m - label for v,label in labels.items()})
        graph_order = named(graph)["edges"]
        weights = [abs(labels[u] - labels[v]) for u,v in graph_order]
        last = self.db.execute("INSERT INTO labelings VALUES(NULL,?,?,?,?,?,?,?,?)",
                               (key,label_sha,min(label_sha,complement),text,compact(weights),
                                compact(missing),compact(repeated),len(missing))).lastrowid
        self.maps[index] = last,text
        return last

    def add_cases(self, config):
        require(len(config["profiles"]) == len(config["cases"]) == 128, "Wrong case count")
        for i, row in enumerate(config["cases"]):
            profile = row["profile"]
            require(config["profiles"][i] == profile and identity(profile) == row["profile_sha256"],
                    "Configuration profile mismatch")
            graph = build_graph(profile)
            payload = {"vertices": graph["vertices"], "edges": graph["edges"]}
            graph_check(graph)
            require(row["order"] == len(payload["vertices"]),
                    "Input profile not a named lobster")
            self.orig[i] = (graph, row)
            quotas = Counter(q for section in profile for q in section)
            branches = sum(n for q,n in quotas.items() if q > 0)
            width = max(sum(q > 0 for q in sec) for sec in profile)
            self.db.execute("INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                            (i,self.graph(payload),row["original_sha256"],row["profile_sha256"],row["family"],
                             shape_id(payload),compact(profile),len(profile),branches,quotas[0],width,compact(quotas)))

    def add_event(self, job,line,cid,labels,kind,method,prov,rule,context):
        return self.db.execute("INSERT INTO occurrences VALUES(NULL,?,?,?,?,?,?,?,?,?)",
                               (job,line,cid,labels,kind,method,prov,rule,compact(context))).lastrowid

    def add_step(self, occ, case_id, relation, depth, target, old, features, source_prov):
        data = {key: value for key,value in features.items() if key not in ("source","labels")}
        data["source_provenance"] = source_prov
        k = len(data["holes"])
        separation = data["holes"][-1] - data["holes"][0] if k == 2 else None
        return self.db.execute("INSERT INTO steps VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?,?)",
            (occ,case_id,relation,depth,self.map(features["source"],old),self.map(target,features["labels"]),
             k,separation,len(data["host_ranks"]),int(data["extremal"]),data["status"],compact(data))).lastrowid

    def witness(self, job, line, cid, event, mode, originals):
        cert = event["certificate"]
        target = originals[cid]
        require(cert["original_sha256"] == self.orig[cid][1]["original_sha256"], "Witness bound to wrong original")
        graceful(target, cert["labels"])
        prov = provenance(cert, mode)
        occ = self.add_event(job,line,cid,self.map(target,cert["labels"]),
                             "witness",cert.get("source_method"),
                             prov,event.get("rule"),{k:v for k,v in event.items() if k != "certificate"} |
                             {"operator": cert.get("operator"), "gpu": cert.get("gpu")})
        if "lift" in cert:
            one = cert["lift"]
            require(one["labels"] == cert["labels"], "Explicit final lift differs from actual certificate")
            f = step(target, one)
            source_prov = "prior_chain_output" if len(cert.get("derivation",{}).get("steps",[])) > 1 else prov
            self.add_step(occ,cid,"explicit_final",0,target,one["source_labels"],f,source_prov)
            self.endpoint[(job,line)] = {k:f[k] for k in ("deleted","holes","host_ranks","extremal")} | {
                    "case_sha":cert["original_sha256"]}
            self.final_features(self.finals, f)
        for relation in ("chain","derivation"):
            if relation not in cert:
                continue
            raw = cert[relation]
            items = raw["steps"] if relation == "derivation" else raw
            require(type(items) is list and items, "Unbound or empty reconstruction chain")
            if relation == "derivation":
                g = induced(target,set(raw["base_labels"]))
                require(named(g) == named(raw["base"]) and items[0]["source_labels"] == raw["base_labels"],
                        "Constructive base or source map differs from retained graph")
                require(raw["base_method"] == cert["source_method"], "Inconsistent declared base method")
            else:
                g = induced(target,set(items[0]["source_labels"]))
            graceful(g, items[0]["source_labels"])
            prior = items[0]["source_labels"]
            for depth,item in enumerate(items, 1):
                require(item["source_labels"] == prior, "Steps fail literal chain continuity")
                intermediate = induced(target,set(item["labels"]))
                f = step(intermediate,item)
                self.add_step(occ,cid,relation,depth,intermediate,item["source_labels"],f,
                              prov if depth == 1 else "prior_chain_output")
                self.chain_steps[len(item["deleted"])] += 1
                prior = item["labels"]
            require(prior == cert["labels"], "Chain fails final original map binding")
            if relation == "derivation":
                require(items[-1] == cert["lift"], "Explicit lift differs from final derivation step")
            self.numerical[(mode,len(items))] += 1
            if relation == "chain" and "lift" not in cert:
                self.final_features(self.inclusive,f)
        terminal = cert.get("lift") or (cert.get("chain") or [None])[-1]
        if terminal is not None:
            labels = terminal["source_labels"]
            final_labels = cert["labels"]
            key = (cert["original_sha256"],tuple(sorted(terminal["deleted"])),tuple(terminal["holes"]),
                   tuple(labels[v] for v in sorted(labels)),tuple(final_labels[v] for v in sorted(final_labels)))
            if key not in self.interfaces:
                self.interfaces.add(key)
                self.final_features(self.producer_features,f)
        return cert

    @staticmethod
    def final_features(counter,f):
        k = len(f["holes"])
        counter[(k,"total")] += 1
        for element,value in (("extremal",f["extremal"]),
                              ("adjacent",k==1 or f["holes"][1]-f["holes"][0]==1),
                              ("single_host",len(f["host_ranks"])==1)):
            counter[(k,element,value)]+=1

    def diagnostics(self, occurrence, groups, originals, scopes):
        for bank, scope in groups.items():
            if not scope:
                continue
            require(all(type(n) is int and n >= 0 for n in scope["counts"].values()),
                    "Recorded interface counts contain invalid data")
            self.interface_counts.update(scope["counts"])
            for tier, sample in scope["examples"].items():
                binding = scopes[bank]
                target = sample["target"]
                require(identity(target) == sample["target_sha256"], "Diagnostic target identity mismatch")
                require(named(target) == named(induced(originals[binding],set(target["vertices"]))),
                        "Diagnostic target does not realize the registered original/role")
                require(tier == sample["reason"], "Diagnostic tier mismatch")
                old = sample["source_labels"]
                f = reconstruct(target,sample["deleted"],sample["holes"],old,
                                dict(zip(sample["deleted"],sample["hole_assignment"],strict=True)))
                require(f["status"] == tier and f["missing"] == sample["missing_weights"]
                        and sorted(edge[2] for edge in f["restored"]) == sorted(sample["restored_weights"]),
                        "Claimed diagnostic differs from literal physical weights")
                self.add_step(occurrence,binding,bank + ":" + tier,0,target,old,f,"diagnostic_source_lineage_unstated")
                self.diagnostic_examples.setdefault((occurrence,bank,tier),identity(sample))

    def event(self, job, line, task, event, originals):
        ids = task["case_ids"]
        def resolve(slot):
            require(type(slot) is int and 0 <= slot < len(ids), "Invalid local case slot")
            return ids[slot]
        typ = event["type"]
        cid = resolve(event.get("case",0))
        if typ == "witness":
            return self.witness(job,line,cid,event,task["mode"],originals)
        if typ == "gpu_best":
            candidate = event["candidate"]
            target = originals[cid]
            _, miss, repeat = label_check(target,candidate["labels"])
            require(task["mode"] == "structured_gpu" and len(ids) == 1 and
                    miss == candidate["missing"] and repeat == candidate["repeated"] and
                    len(candidate["labels"]) - 1 - len(miss) == candidate["distinct_differences"],
                    "Incorrect retained Radeon score")
            require(candidate["classification"] == ("FINITE_NEAR_MISS" if miss else "FULL_SPECTRUM"),
                    "Incorrect retained Radeon candidate classification")
            if not miss:
                graceful(target,candidate["labels"])
            occ = self.add_event(job,line,cid,self.map(target,candidate["labels"]),typ,None,
                                 "gpu_candidate",None,{k:v for k,v in event.items() if k != "candidate"})
            self.gpu[(job,line)] = {"case":cid,"candidate":candidate,"occurrence":occ}
        elif typ == "adaptive_diagnostics":
            d = event["diagnostics"]
            occ = self.add_event(job,line,cid,None,typ,None,"recorded_search_summary",None,d["counts"])
            self.diagnostics(occ,{"diagnostics":d},originals,{"diagnostics":cid})
        elif typ == "refinement":
            require(task["mode"] == "refine", "Refinement occurs outside its original job")
            context = {k:v for k,v in event.items() if k not in ("diagnostics","control_diagnostics")}
            occ = self.add_event(job,line,cid,None,typ,None,"recorded_bounded_program",event["program_id"],context)
            self.refinements[(job,line)] = event
            scopes = {"diagnostics":cid,"control_diagnostics":resolve(1)}
            self.diagnostics(occ,{k:event.get(k) for k in scopes},originals,scopes)
            case_list = event.get("cases")
            if case_list is not None:
                require([i["case"] for i in case_list] == list(range(len(ids))), "Unexpected matched refinement cases")
                require(event["outcome"] == ("SURVIVED_FINITE" if all(
                    row["outcome"] == "FINITE_WITNESS" for row in case_list) else "UNRESOLVED_BOUNDED"),
                    "Refinement outcome differs from its bounded case pair")
                for row in case_list:
                    sha = row["label_sha256"]
                    require((row["outcome"] == "FINITE_WITNESS" and bool(re.fullmatch(r"[a-f0-9]{64}",sha or ""))) or
                            (row["outcome"] == "UNRESOLVED_SLICE" and sha is None), "Malformed refinement case receipt")
                    self.db.execute("INSERT INTO refinement_cases VALUES(?,?,?,?,?,NULL)",
                                    (occ,row["case"],resolve(row["case"]),row["outcome"],sha))
            else:
                require(event["outcome"] in ("FINITE_WITNESS","FALSIFIED_RULE"),
                        "Unexpected deterministic legacy outcome")
        else:
            require(typ == "result", f"Unexpected event type {typ!r}")
        return None


    def add_job(self, job, task, config, originals, result, summary):
        require(result["task_id"] == task["task_id"] == job == summary["index"] == summary["task_id"],
                "Job identity mismatch")
        work = result["worker_result"]
        require(result["evidence_class"] == "ENGINEERING_FIXTURE_ONLY"
                and summary["result"] == work and result["status"] == summary["status"] == work["status"]
                and result["detail"] == summary["detail"] == work["detail"],
                "Job dispositions differ between archived index and result")
        effective = ({"shard":0,"shards":1} | task) if task["mode"] == "refine" else task
        for k in ("mode","family","case_ids","shard","shards"):
            require(effective[k] == summary[k], "Job selector differs between plan and summary")
        require(task["limits"] == config["limits"] and task["workload"] == config["workload"],
                "Wrong effective per-job config")
        self.db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,?)",
                        (job,task["mode"],effective["shard"],result["status"],result["detail"],work["nodes"],
                         work["elapsed_seconds"],compact(task),
                         compact({k:v for k,v in work.items() if k not in ("certificate","adaptive_diagnostics")})))
        require(len(originals) == len(task["case_ids"]) == len(task["profiles"]), "Job input bank mismatch")
        for slot,cid in enumerate(task["case_ids"]):
            require(type(cid) is int and 0 <= cid < len(self.orig), "Invalid global case ID")
            g,row = self.orig[cid]
            actual = originals[slot]
            require(named(actual) == named(g) and identity(actual) == row["original_sha256"]
                    and row["profile"] == task["profiles"][slot] and row["order"] == len(actual["vertices"]),
                    "Archived job graph is not the exact frozen profile original")
            self.db.execute("INSERT INTO job_cases VALUES(?,?,?)",(job,slot,cid))
        return dict(zip(task["case_ids"],originals,strict=True))

    def check_refinements(self, relationship):
        require(len(relationship["matched_control_observations"]) == len(self.refinements),
                "Refinement stream not aligned with matched-control table")
        seen = set()
        for report in relationship["matched_control_observations"]:
            j,l = report["job"],report["line"]
            require((j,l) not in seen and report["event_file"] == f"events-{j}.jsonl",
                    "Repeated or mismatched refinement locator")
            seen.add((j,l))
            original = self.refinements[(j,l)]
            roles = [r[0] for r in self.db.execute("SELECT case_id FROM job_cases WHERE job=? ORDER BY slot",(j,))]
            require([report["target_case"],report["control_case"]] == roles and
                    report["outcomes"] == original.get("cases") and report["program_id"] == original["program_id"],
                    "Refinement case/role mismatch")
        for item in relationship["refinement_examples"]:
            j,l = item["job"],item["line"]
            event = self.refinements[(j,l)]
            require(item["event_file"] == f"events-{j}.jsonl" and
                    all(event.get(k)==item[k] for k in ("program_id","parent","feedback","program","outcome","cases")),
                    "Refinement example does not reproduce its event")
        self.db.execute("""
        UPDATE refinement_cases AS rc SET binding =
          CASE WHEN rc.label_sha IS NULL THEN 'bounded_no_map'
           WHEN EXISTS (SELECT 1 FROM occurrences r JOIN witness_maps w
             ON w.job=r.job AND w.rule=r.rule AND w.case_id=rc.case_id AND w.label_sha=rc.label_sha
             WHERE r.id=rc.occurrence AND w.kind='witness') THEN 'same_job_same_program'
           WHEN EXISTS (SELECT 1 FROM occurrences r JOIN witness_maps w
             ON w.job=r.job AND w.case_id=rc.case_id AND w.label_sha=rc.label_sha
             WHERE r.id=rc.occurrence AND w.kind='witness') THEN 'same_job_other_program'
           WHEN EXISTS (SELECT 1 FROM witness_maps w
             WHERE w.case_id=rc.case_id AND w.label_sha=rc.label_sha AND w.kind='witness') THEN 'other_job'
           ELSE 'unbound_reported_hash' END
        """)

    def check_relationship_examples(self, relationship):
        for k, row in relationship["diagnostic_examples"].items():
            j,l = row["job"],row["line"]
            require(row["event_file"] == f"events-{j}.jsonl", "Diagnostic path identity differs")
            occ = self.db.execute("SELECT id FROM occurrences WHERE job=? AND line=?",(j,l)).fetchone()[0]
            require(self.diagnostic_examples[(occ,row["scope"],k)] == identity(row["sample"]),
                    "Archived diagnostic example differs from its recorded operand")
        for k, row in relationship["candidate_relationships"].items():
            for field in ("first_support","first_contrast"):
                case = row[field]
                j,l = case["job"],case["line"]
                hit = self.endpoint[(j,l)]
                require(hit["case_sha"] == case["original_sha256"] and hit["deleted"] == case["deleted"]
                        and hit["holes"] == case["holes"] and hit["host_ranks"] == case["source_host_ranks"],
                        "Published relationship example mismatches literal lift")
                predicate = {
                    "UNIT_EXTREMAL_SOURCE_HOST": len(hit["holes"]) == 1 and hit["extremal"],
                    "PAIR_ADJACENT_HOLES": len(hit["holes"]) == 2 and hit["holes"][1] == hit["holes"][0]+1,
                    "PAIR_SINGLE_RETAINED_HOST": len(hit["holes"]) == 2 and len(hit["host_ranks"]) == 1,
                }[k]
                require(case["event_file"] == f"events-{j}.jsonl" and predicate == (field == "first_support"),
                        "Published support/contrast example has wrong interpretation")

    def report(self, relationship, summary, director, counts, terminal):
        self.check_refinements(relationship)
        self.check_relationship_examples(relationship)
        query = lambda sql, params=(): self.db.execute(sql,params).fetchall()
        possible = [e[0] for e in query("SELECT DISTINCT case_id FROM occurrences WHERE kind='witness' ORDER BY 1")]
        def unique(col):
            return query(f"SELECT COUNT(*) FROM (SELECT DISTINCT graph_id,{col} FROM labelings "
                         "WHERE id IN (SELECT labeling FROM occurrences WHERE kind='witness'))")[0][0]
        finals = {str(k):n for k,n in self.finals.items()}
        chains = {str((k,"total")):n for k,n in self.chain_steps.items()}
        depths = {str(k):n for k,n in self.numerical.items()}
        require(ARCHIVE_SHA == director["zip_sha256"] and 8971 == director["archive_entries"]
                and not director["errors"] and not director["chain_errors"], "Director audit does not bind this scope")
        expected = {**dict(counts),"manifest_checked":8970,"valid_witness":counts["event_witness"]}
        require(expected == director["counts"] and finals == director["lift_features"] and
                chains == director["step_counts"] and depths == director["step_depth"],
                "Director counts differ from independently verified event/feature scope")
        named_count, refl_count = unique("label_sha"), unique("complement_key")
        require(named_count == director["unique_named"] and refl_count == director["unique_reflection"]
                and director["distinct_originals"] == 128 and len(possible) == 124, "Named certificate totals differ")
        methods = dict(query("SELECT mode,count(*) FROM witness_maps WHERE kind='witness' GROUP BY mode"))
        method_unique = dict(query("SELECT mode,count(*) FROM (SELECT DISTINCT mode, case_id, labeling "
                                   "FROM witness_maps WHERE kind='witness') GROUP BY mode"))
        method_cases = dict(query("SELECT mode,count(DISTINCT case_id) FROM witness_maps WHERE kind='witness' GROUP BY mode"))
        require((methods,method_unique,method_cases) == (director["methods"],director["method_unique_named"],
                director["method_positive_cases"]), "Method counts disagree with external audit")
        refine_count = dict(Counter(e["outcome"] for e in self.refinements.values()))
        require(refine_count == director["refinement_outcomes"] == relationship["refinement_outcomes"],
                "Refinement outcome table mismatch")

        require(self.interface_counts == relationship["attempted_interface_counts"] == summary["relationship_counts"],
                "Archive attempted-interface counters diverge")
        filters = {"UNIT_EXTREMAL_SOURCE_HOST":(1,"extremal"),
                   "PAIR_ADJACENT_HOLES":(2,"adjacent"),
                   "PAIR_SINGLE_RETAINED_HOST":(2,"single_host")}
        for name,query_ in filters.items():
            for predicate, field in ((True,"support"),(False,"contrasts")):
                observed = self.producer_features[(*query_,predicate)]
                require(observed == summary["relationship_candidates"][name][field]
                        == relationship["candidate_relationships"][name][field],
                        "Archive distinct-interface counter does not reconcile")
        best = {}
        for job_line,row in self.gpu.items():
            cid = row["case"]
            cand = row["candidate"]
            if cid not in best or cand["distinct_differences"] > best[cid][1]["distinct_differences"]:
                best[cid] = (job_line,cand)
        for row in director["case_rows"]:
            cid = row["case"]
            g, registered = self.orig[cid]
            total, common = query("SELECT count(*),count(DISTINCT labeling) FROM occurrences "
                                  "WHERE case_id=? AND kind='witness'",(cid,))[0]
            observed_modes = {a[0] for a in query("SELECT DISTINCT mode FROM witness_maps WHERE case_id=? AND kind='witness'",(cid,))}
            require((row["family"],row["order"],row["original_sha256"],row["occurrences"],row["unique_named"],set(row["methods"]))
                    == (registered["family"],len(g["vertices"]),registered["original_sha256"],total,common,observed_modes),
                    "Independent case counts/identity mismatch")
            locator,cand = best[cid]
            pcase = relationship["gpu_best_by_original"][row["original_sha256"]]
            require((pcase["job"],pcase["line"],pcase["candidate"],pcase["event_file"]) ==
                    (*locator,cand,f"events-{locator[0]}.jsonl"), "Published GPU best locator mismatch")
            require(row["gpu"] == {"distinct": cand["distinct_differences"], "m":len(g["edges"]), "missing":cand["missing"],
                     "repeated":cand["repeated"],"job":locator[0],"line":locator[1]}, "Director case GPU score mismatch")
        unresolved = sorted(set(self.orig) - set(possible))
        require(unresolved == [4,5,43,118], "Missing/unresolved scope differs")
        dossiers=[]
        for cid in unresolved:
            loc,cand=best[cid]
            g,row=self.orig[cid]
            labels=cand["labels"]
            repeated=[e for e in g["edges"] if str(abs(labels[e[0]]-labels[e[1]])) in cand["repeated"]]
            dossiers.append({"case":cid,"profile":row["profile"],"original_sha256":row["original_sha256"],
                             "lcl_graph_digest":self.graph(g),"family":row["family"],"order":row["order"],
                             "job":loc[0],"line":loc[1],"candidate":cand,"graph":named(g),
                             "repeat_owners":[[u,v,abs(labels[u]-labels[v])] for u,v in repeated],
                             "edges_with_weights":[[u,v,abs(labels[u]-labels[v])] for u,v in g["edges"]],
                             "incident_jobs":[dict(zip(("job","mode","status","detail"),r,strict=True))
                                for r in query("SELECT j.id,j.mode,j.status,j.detail FROM jobs j JOIN job_cases jc "
                                               "ON jc.job=j.id WHERE jc.case_id=? ORDER BY j.id",(cid,))]})
        return {"run_id":RUN,"zip_sha256":ARCHIVE_SHA,"verified_event_counts":expected,
                "terminal_result_certificates_matched":terminal,"named_originals":len(self.orig),
                "named_labelings":named_count,"complement_classes":refl_count,"positive_cases":len(possible),
                "job_statuses":dict(query("SELECT status,count(*) FROM jobs GROUP BY status")),
                "topology_classes":query("SELECT count(DISTINCT topology_sha) FROM cases")[0][0],
                "explicit_source_provenance":dict(query("SELECT json_extract(features,'$.source_provenance'),count(*) "
                                                         "FROM steps WHERE relation='explicit_final' GROUP BY 1")),
                "pair_and_unit_shapes":dict(query("SELECT json_extract(features,'$.attachment_kind'),count(*) "
                                                 "FROM steps WHERE relation='explicit_final' GROUP BY 1")),
                "positive_inversion_steps":query("SELECT count(*) FROM steps WHERE relation IN ('chain','derivation') "
                                                 "AND json_array_length(json_extract(features,'$.inversions_20'))>0")[0][0],
                "source_methods":{f"{m}:{p}":n for m,p,n in query("SELECT mode,provenance,count(*) FROM witness_maps "
                                                                 "WHERE kind='witness' GROUP BY mode,provenance")},
                "witness_methods":methods,"method_unique_named":method_unique,"method_positive_cases":method_cases,
                "director_final_lift_counts":finals,
                "inclusive_terminal_lift_counts":{str(k):n for k,n in (self.finals+self.inclusive).items()},
                "archive_distinct_interface_counts":{str(k):n for k,n in self.producer_features.items()},
                "recorded_chain_step_counts":chains,"chain_depths":depths,
                "archive_relationship_counts":summary["relationship_candidates"],
                "archive_attempted_interface_counts":relationship["attempted_interface_counts"],
                "refinement_outcomes":refine_count,"refinement_bindings":dict(query(
                    "SELECT binding,count(*) FROM refinement_cases GROUP BY binding")),
                "diagnostic_samples":dict(query("SELECT verdict,count(*) FROM steps WHERE relation LIKE '%diagnostics:%' GROUP BY verdict")),
                "matched_control_diagnostic_steps":query("SELECT count(*) FROM lift_steps s JOIN job_cases j "
                    "ON j.job=s.job AND j.slot=1 AND j.case_id=s.case_id WHERE s.relation LIKE 'control_diagnostics:%'")[0][0],
                "original_gpu_unresolved":dossiers,"science":{"generated_targets":0,"search_nodes":0,
                    "generated_candidates":0,"gpu_dispatches":0,"scientific_reruns":0}}


def import_index(root, sources):
    archive, detached, audit = sources
    started, cpu_start = time.perf_counter(), time.process_time()
    target = root / DB
    require(not target.is_symlink() and not target.is_junction(), "Redirected index path")
    if target.exists():
        with closing(open_database(target)) as db:
            require(db.execute("PRAGMA quick_check").fetchone()[0] == "ok", "Existing index failed integrity check")
            ids = get_metadata(db, "input_identities")
            require(ids == dict(SOURCE_FILES), "Existing index is bound to other supplied bytes")
            prior = get_metadata(db, "report")
            return {"status":"ALREADY_INDEXED", "database_sha256":file_hash(target),
                    "database_bytes":target.stat().st_size,"wall_seconds":time.perf_counter()-started,
                    "cpu_seconds":time.process_time()-cpu_start,"verified_event_counts":prior["verified_event_counts"]}
    with NamedTemporaryFile(prefix=".index-build-", suffix=".sqlite", dir=root, delete=False) as f:
        temp = Path(f.name)
    try:
        with closing(sqlite3.connect(temp)) as db, zipfile.ZipFile(archive) as z:
            db.executescript(SQL)
            data = Payloads(z,db)
            config, summary, plan = data["config.json"],data["summary.json"],data["plan.json"]
            relationship = data["relationships.json"]
            producer_sources = data["source-identities.json"]
            require(all(producer_sources[k] == v for k,v in PROVENANCE_SOURCES.items()),
                    "Archived producer version lacks reviewed provenance semantics")
            director = json_data(audit.read_bytes())
            require(summary == json_data(detached.read_bytes()), "Detached and embedded summaries differ as JSON")
            require(summary["run_id"] == RUN and summary["config"] == config
                    and summary["config_sha256"] == identity(config) and summary["plan_sha256"] == identity(plan["tasks"])
                    and summary["evidence_class"] == "ENGINEERING_FIXTURE_ONLY"
                    and len(plan["tasks"]) == len(summary["jobs"]) == 1792, "Frozen run metadata mismatch")
            i = Index(db)
            i.add_cases(config)
            events = Counter()
            terminals = 0
            for job, task in enumerate(plan["tasks"]):
                if job % 64 == 0:
                    require(shutil.disk_usage(root).free >= MIN_FREE, "Storage headroom guard")
                prepared = data[f"input-{job}.json"]
                result = data[f"result-{job}.json"]
                require(prepared == task | {"limits":config["limits"],"workload":config["workload"]}
                        and data[f"started-{job}.json"]["task_id"] == job, "Per-job freeze drift")
                actual = i.add_job(job,prepared,config,data[f"originals-{job}.json"],result,summary["jobs"][job])
                copied = result["worker_result"]["certificate"]
                copy_matches = 0
                count = 0
                final = None
                line = 0
                try:
                    for line, ev in data.events(job, events):
                        require(final is None, "Mathematical event after terminal result")
                        if ev["type"] == "result":
                            final = ev["result"]
                            continue
                        cert = i.event(job,line,prepared,ev,actual)
                        if cert is not None:
                            count += 1
                            if cert == copied and result["worker_result"]["certificate_case"] == ev.get("case",0):
                                copy_matches += 1
                except (ValueError, KeyError, IndexError, TypeError) as exc:
                    raise ValueError(f"Retained operand failure at events-{job}.jsonl line {line}: {exc}") from exc
                require(final == result["worker_result"] and
                        count == result["checked_stream_witnesses"] == summary["jobs"][job]["witness_count"],
                        f"Terminal event and witness inventory differ in job {job}")
                require(copy_matches == int(copied is not None), f"Unbound or ambiguous terminal certificate in job {job}")
                terminals += copy_matches
            for name in sorted(set(data.members) - data.done):
                data.blob(name)
            require(len(data.done) == len(data.members) == 8971, "Member checks incomplete")
            stats = i.report(relationship,summary,director,events,terminals)
            stats["metadata"] = {"origin_evidence_class":summary["evidence_class"],"origin_status":summary["status"],
                                 "config_sha256":summary["config_sha256"],"plan_sha256":summary["plan_sha256"],
                                 "producer_provenance_sources":PROVENANCE_SOURCES}
            origins = {k:summary[k] for k in ("run_id","evidence_class","status","config_sha256","plan_sha256",
                       "relationship_counts","relationship_candidates","actual_job_allocation")}
            for key,val in {"input_identities":dict(SOURCE_FILES),"config":config,"origin":origins,"report":stats}.items():
                db.execute("INSERT INTO metadata VALUES(?,?)",(key,compact(val)))
            require(db.execute("PRAGMA foreign_key_check").fetchone() is None, "Unbound indexed relationships")
            db.commit()
            require(db.execute("PRAGMA quick_check").fetchone()[0] == "ok", "Index failed integrity check")
        # Create-only publication leaves either the complete committed database
        # or a vacant final path. The checked input artifacts remain independent.
        try:
            publish_new(temp, target)
        except FileExistsError as e:
            raise ValueError("Concurrent index publication detected; rerun a read-only identity check") from e
        return {"status":"IMPORTED","report":stats,"database_sha256":file_hash(target),
                "database_bytes":target.stat().st_size,"wall_seconds":time.perf_counter()-started,
                "cpu_seconds":time.process_time()-cpu_start}
    finally:
        temp.unlink(missing_ok=True)


def get_metadata(db, key):
    row = db.execute("SELECT json FROM metadata WHERE key=?",(key,)).fetchone()
    require(row is not None, f"Index metadata is absent: {key}")
    return json_data(row[0])


def open_database(path):
    require(path.is_file() and not path.is_symlink() and not path.is_junction(), "Local verified index is absent or redirected")
    db = sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)
    if db.execute("PRAGMA user_version").fetchone()[0] != SCHEMA:
        db.close()
        raise ValueError("Index requires its recorded schema")
    return db


QUERY = {
    "nonextremal-unit": ("lift_steps", "relation='explicit_final' AND k=1 AND extremal=0"),
    "separated-pair": ("lift_steps", "relation='explicit_final' AND k=2 AND separation>1"),
    "multi-host-pair": ("lift_steps", "relation='explicit_final' AND k=2 AND hosts>1"),
    "constructive": ("lift_steps", "relation IN ('explicit_final','derivation') AND provenance='constructive_source_first_reported' "
                                   "AND json_extract(features,'$.source_provenance')='constructive_source_first_reported'"),
    "retained-collision": ("lift_steps", "verdict='retained_collision'"),
    "restored-mismatch": ("lift_steps", "verdict='restored_mismatch'"),
    "near": ("witness_maps", "kind='gpu_best' AND defect=1"),
}


def query_data(db, args):
    db.row_factory = sqlite3.Row
    where = []
    params = []
    def cond(col,value):
        if value is not None:
            where.append(col+"=?")
            params.append(value)

    if args.topic in QUERY:
        view, restrict = QUERY[args.topic]
        where.append(restrict)
        cond("case_id",args.case)
        cond("family",args.family)
        cond("original_order" if view == "lift_steps" else "graph_order",args.order)
        cond("max_section_branches",args.branches)
        sql = f"SELECT * FROM {view}"
        ordering = "job,line,id"
    elif args.topic == "chains":
        sql = """SELECT o.job,o.line,o.case_id,o.method,o.provenance,c.family,g.vertices AS graph_order,
                 c.max_section_branches,c.quota_distribution, COUNT(*) AS step_count
                 FROM occurrences o JOIN steps s ON s.occurrence=o.id JOIN cases c ON c.id=o.case_id
                 JOIN graphs g ON g.id=c.graph_id"""
        where.append("s.relation IN ('derivation','chain')")
        cond("o.case_id",args.case)
        cond("c.family",args.family)
        cond("g.vertices",args.order)
        cond("c.max_section_branches",args.branches)
        ordering = "step_count DESC,o.job,o.line"
    elif args.topic == "refinements":
        sql = """SELECT o.job,o.line,o.case_id,o.rule,o.context,c.family,g.vertices AS graph_order,
                 (SELECT json_group_array(json_object('slot',slot,'case_id',case_id,'outcome',outcome,
                                                    'label_sha',label_sha,'binding',binding))
                  FROM refinement_cases rc WHERE rc.occurrence=o.id) AS matched
                 FROM occurrences o JOIN cases c ON c.id=o.case_id JOIN graphs g ON g.id=c.graph_id"""
        where.append("o.kind='refinement'")
        cond("o.case_id",args.case)
        cond("c.family",args.family)
        cond("g.vertices",args.order)
        cond("c.max_section_branches",args.branches)
        cond("json_extract(o.context,'$.outcome')",args.outcome)
        ordering = "o.job,o.line"
    else:
        sql = "SELECT c.*,g.vertices AS graph_order,g.named_graph FROM cases c JOIN graphs g ON g.id=c.graph_id"
        cond("c.id",args.case)
        cond("c.family",args.family)
        cond("g.vertices",args.order)
        cond("c.max_section_branches",args.branches)
        ordering = "c.id"
    if where:
        sql += " WHERE " + " AND ".join(where)
    if args.topic == "chains":
        sql += " GROUP BY o.id"
    sql += f" ORDER BY {ordering} LIMIT ? OFFSET ?"
    rows = []
    for row in db.execute(sql,(*params,args.limit,args.offset)):
        obj = dict(row)
        for k in ("context","features","source_labels","target_labels","labels","weights","missing","repeated",
                  "quota_distribution","profile","named_graph","matched"):
            if k in obj:
                obj[k]=json_data(obj[k])
        rows.append(obj)
    return rows


def main():
    parser = ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    imp = sub.add_parser("import")
    imp.add_argument("--inputs",type=Path,required=True,help="Directory with all three exact supplied input files")
    imp.add_argument("--receipt",type=Path,help="Optional new JSON receipt path")
    q = sub.add_parser("query")
    q.add_argument("topic",choices=[*QUERY,"chains","refinements","cases"])
    q.add_argument("--case",type=int)
    q.add_argument("--family")
    q.add_argument("--order",type=int)
    q.add_argument("--branches",type=int,help="Maximum genuine branch centers in a spine section")
    q.add_argument("--outcome",choices=["FALSIFIED_RULE","UNRESOLVED_BOUNDED","SURVIVED_FINITE","FINITE_WITNESS"])
    q.add_argument("--limit",type=int,default=5)
    q.add_argument("--offset",type=int,default=0)
    sub.add_parser("report")
    ev = sub.add_parser("event")
    ev.add_argument("job",type=int,choices=range(1792),metavar="JOB")
    ev.add_argument("line",type=int)
    args = parser.parse_args()
    if args.command == "import":
        require(LOCAL.resolve() == LOCAL, "Redirected custody root")
        LOCAL.mkdir(parents=True,exist_ok=True)
        require(shutil.disk_usage(LOCAL).free >= MIN_FREE, "Insufficient storage headroom")
        if args.receipt is not None:
            require(not args.receipt.exists(), "Receipt output must be vacant")
        for name, sha in SOURCE_FILES:
            preserve(args.inputs / name, LOCAL / name, sha)
        result = import_index(LOCAL,[LOCAL / p for p,_ in SOURCE_FILES])
        if args.receipt is not None:
            with args.receipt.open("x",encoding="utf-8",newline="\n") as out:
                json.dump(result,out,indent=2)
                out.write("\n")
        print(compact({k:v for k,v in result.items() if k != "report"}))
    elif args.command == "event":
        require(args.line > 0,"Use a one-based ZIP event line")
        archive = LOCAL / SOURCE_FILES[0][0]
        require(file_hash(archive) == ARCHIVE_SHA,"Raw archive changed")
        with zipfile.ZipFile(archive) as z, z.open(f"{RUN}/events-{args.job}.jsonl") as f:
            for i,line in enumerate(f,1):
                if i==args.line:
                    sys.stdout.buffer.write(line)
                    return
        parser.error("No such retained line")
    else:
        require(LOCAL.resolve() == LOCAL, "Redirected custody root")
        with closing(open_database(LOCAL/DB)) as db:
            if args.command == "report":
                print(json.dumps(get_metadata(db,"report"),indent=2))
            else:
                require(1 <= args.limit <= 100 and args.offset >= 0, "Use limit 1–100 and a nonnegative offset")
                require(args.outcome is None or args.topic == "refinements","Outcome filter is for refinements")
                print(json.dumps(query_data(db,args),indent=2))


if __name__ == "__main__":
    main()
