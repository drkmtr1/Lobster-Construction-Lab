"""Read recorded moves and parents without regenerating a research neighbor."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import struct
import sys
from zipfile import ZipFile, ZIP_DEFLATED

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import HERE, ROOT, checker, digest, load, require, save
from worker import OUT_DIR

SCRATCH = ROOT/"runs"/OUT_DIR
REVIEW_CAP = 1500000


def readings(case, evidence, row):
    n = case["order"]
    m = n-1
    graph = case["original"]
    names = graph["vertices"]
    positions = {name:i for i,name in enumerate(names)}
    listed = [(positions[u],positions[v]) for u,v in graph["edges"]]
    pairs = tuple(combinations(range(n),2))
    result = load(evidence/"result.json")
    require(digest(evidence/"result.json")==row["result_sha256"],"TERMINAL_HASH_MISMATCH")
    require(result["original_digest"]==case["digest"] and result["lane"]==row["lane"],"WRONG_RECORDED_ORIGINAL")
    receipt = load(evidence/"receipt.json")
    require(receipt["result_sha256"]==row["result_sha256"] and receipt["native_drain"]
            and receipt["native"]["active"]==0 and receipt["returncode"]==0,"UNVERIFIED_DRAIN")
    fmt = struct.Struct(f"<{n}s{m}siB")
    state_rows = list(fmt.iter_unpack((evidence/"states.bin").read_bytes()))
    attempted = list(struct.iter_unpack("<IIB",(evidence/"moves.bin").read_bytes()))
    scans = dict(struct.iter_unpack("<IB",(evidence/"scans.bin").read_bytes()))
    require(len(state_rows)==result["states_retained"] and len(scans)==result["states_expanded"],
            "RAW_STATE_COUNT")
    require(len(attempted)+result["rejected"]+int(result["reason"]=="retained_cap") ==
            result["attempted_transitions"],"RAW_MOVE_COUNT")
    all_vectors = set()
    state = []
    for labels, discrepancy, parent, pair in state_rows:
        labels=tuple(labels)
        require(set(labels)==set(range(n)) and labels not in all_vectors,"INVALID_RECORDED_NAMED_VECTOR")
        all_vectors.add(labels)
        ws = tuple(abs(labels[i]-labels[j]) for i,j in listed)
        exact = tuple(sum(w<=k for w in ws)-k for k in range(1,n))
        require(exact==tuple(k-128 for k in discrepancy),"SIGNED_THRESHOLD_MISMATCH")
        energy = sum(abs(w-k) for k,w in enumerate(sorted(ws),1))
        if parent>=0:
            require(parent<len(state) and pair<len(pairs),"PARENT_ORDER")
            old = list(state[parent]["labels"])
            x,y = pairs[pair]
            old[x],old[y] = old[y],old[x]
            require(tuple(old)==labels and energy<=state[parent]["phi"],"MISBOUND_PARENT_EDGE")
        else:
            require(len(state)==0 and pair==255,"BAD_SEED_PARENT")
        require(row["lane"]=="B" or min(exact,default=0)>=0,"INVALID_A_STATE")
        state.append({"labels":labels,"weights":ws,"discrepancy":exact,
                      "phi":energy,"parent":parent,"pair":pair})
    seed = next(x for x in load(HERE/"SEEDS.json")["rows"] if x["id"]==case["id"])
    require(state[0]["labels"]==tuple(seed["directions"][row["direction"]]["labels"]),"WRONG_SEED")
    linked = [set() for item in state]
    lower = set()
    seen_moves = set()
    for i,j,pair in attempted:
        require(i in scans and 0<=j<len(state) and pair<scans[i] and (i,pair) not in seen_moves,
                "DUPLICATE_OR_OUT_OF_SCAN_EDGE")
        seen_moves.add((i,pair))
        old = list(state[i]["labels"])
        x,y = pairs[pair]
        old[x],old[y] = old[y],old[x]
        require(tuple(old)==state[j]["labels"] and state[j]["phi"]<=state[i]["phi"],"FALSE_STORED_ARC")
        if state[j]["phi"]==state[i]["phi"]:
            linked[i].add(j)
            linked[j].add(i)
        else:
            lower.add(i)
    plateau_record = load(evidence/"plateaus.json")
    claimed = set(plateau_record["complete_closed_positive"])
    observed = set()
    histogram = {}
    membership = plateau_record["root_by_state"]
    components = {r[0]:r for r in plateau_record["components"]}
    unseen = set(range(len(state)))
    for first in range(len(state)):
        if first not in unseen:
            continue
        fringe=[first]
        unseen.remove(first)
        reached=[first]
        while fringe:
            a=fringe.pop()
            for b in linked[a]:
                if b in unseen:
                    unseen.remove(b)
                    reached.append(b)
                    fringe.append(b)
        is_complete=all(scans.get(i)==len(pairs) for i in reached)
        has_exit=bool(lower.intersection(reached))
        root=membership[first]
        recorded=components[root]
        require(all(root==membership[i] for i in reached) and len(reached)==recorded[2]
                and is_complete==recorded[3] and state[first]["phi"]==recorded[4]
                and has_exit==(recorded[5] is not None),"MISMATCHED_PLATEAU_RECORD")
        if is_complete and state[first]["phi"] and not has_exit:
            observed.add(recorded[1])
            histogram[state[first]["phi"]]=histogram.get(state[first]["phi"],0)+1
    require(observed==claimed,"MISCLASSIFIED_RECORDED_SINK")
    path=[]
    for i in result["path_indices"]:
        stop=state[i]
        if not path:
            require(i==0,"PATH_DOES_NOT_START_AT_FROZEN_SEED")
        else:
            require(stop["parent"]==path[-1]["index"],"FALSE_RETAINED_PATH")
        path.append({"index":i,**stop,"swap":None if stop["pair"]==255 else
                     [names[j] for j in pairs[stop["pair"]]]})
    if result["disposition"]=="PROVISIONAL_POSITIVE":
        require(bool(path) and path[-1]["phi"]==0,"INVALID_ORDINARY_END")
        verify = checker()
        literal = dict(zip(names,path[-1]["labels"],strict=True))
        reverse = {case["reversal"][name]:label for name,label in literal.items()}
        final = verify.verify_certificate(graph,literal,case["digest"])
        inverse = verify.verify_certificate(case["reverse"],reverse,case["reverse_digest"])
        require(final["valid"] and inverse["valid"] and final==result["certificates"]["endpoint"]
                and inverse==result["certificates"]["reverse"],"PROTECTED_CHECKER_MISMATCH")
    return {"run":row["run"],"case":row["case"],"direction":row["direction"],"lane":row["lane"],
            "disposition":row["disposition"],"states":len(state),"retained_arc_checks":len(attempted),
            "sink_histogram":histogram,"path":path}


def main():
    if sys.argv[1:] == ["audit"]:
        source = load(SCRATCH/"DISCOVERY_RESULT.json")
        originals={row["id"]:row for row in load(HERE/"ORIGINALS.json")["rows"]}
        all_results=[]
        incoming = [row for row in source["records"] if "result_sha256" in row]
        estimate = source["totals"]["generated"]+source["totals"]["retained"]
        require(estimate<=REVIEW_CAP,"RETAINED_ONLY_AUDIT_BUDGET")
        for row in incoming:
            all_results.append(readings(originals[row["case"]],SCRATCH/row["run"],row))
        save(HERE/"READBACK.json",{
            "verified_lanes":len(all_results),"enumeration_replay":False,
            "read_only_records":all_results,"upper_charged_states_and_arcs":estimate})
        print("Readback complete, retained lanes",len(all_results))
    elif sys.argv[1:] == ["archive"]:
        archive=HERE/"RAW_EVIDENCE.zip"
        paths = sorted((p.relative_to(SCRATCH).as_posix(),p) for p in SCRATCH.rglob("*") if p.is_file())
        require(sum(p.stat().st_size for _,p in paths)<1<<30,"RAW_CAP")
        rows=[]
        with ZipFile(archive,"x",compression=ZIP_DEFLATED) as z:
            for rel,path in paths:
                b=path.read_bytes()
                z.writestr(rel,b)
                rows.append({"path":rel,"bytes":len(b),"sha256":sha256(b).hexdigest()})
        with ZipFile(archive) as z:
            require(z.namelist()==[x["path"] for x in rows],"ARCHIVE_ROSTER")
            for row in rows:
                b=z.read(row["path"])
                require(len(b)==row["bytes"] and sha256(b).hexdigest()==row["sha256"],"ARCHIVE_MEMBER_CHANGED")
        save(HERE/"RAW_INDEX.json",{"sha256":digest(archive),"members":rows})
        print("Sealed",len(rows),"exact raw members; archive",archive.stat().st_size,"bytes.")
    else:
        raise ValueError("expected readback scope or archive")


if __name__=="__main__":
    main()
