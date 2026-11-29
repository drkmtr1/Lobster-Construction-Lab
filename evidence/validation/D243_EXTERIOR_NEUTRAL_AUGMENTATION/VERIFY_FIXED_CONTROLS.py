"""Verify four already supplied D243 named controls. No search or discovery."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import monotonic, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
START = monotonic(), process_time()
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_certificate

ARCHIVE = ROOT / "evidence/runs/d242-binary-interior-kernel-001"
ARCHIVED_OPERANDS = {
    "000": "661a5e8c5a29c2b0de8c47c50d65cbd2738bff4f714a6d48117c579dd0a6a74b",
    "008": "414fbc9221fe9ef4b8be6b17d96095a12fd990c0f7040b38dd83c57e9f6ac4ac",
    "016": "1479e75b510ea7ea248f80fc4bd6a2ac3a4844fd550ff38c0a8b27893703c97e",
    "082": "2f4812723ce61f919ab4bdeea49ea274a420f2b372b3332938f6560baae9e068",
    "162": "32f330c7a6b0a5650b3b30dcd4d46bc23ecf5c63290318c60f05e54d660d0968",
    "258": "4d1792aded1352d103df33faf45dc3e62d78cb87e3be424f59c2ad37a538ccb0",
}
CHECKER = "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"


class Meter:
    def __init__(self):
        self.events = 0
        self.calls = 0

    def debit(self, events):
        self.events += events
        if self.events > 30_000 or monotonic()-START[0] > 5 or process_time()-START[1] > 4:
            raise RuntimeError("fixed-control verification allowance")

    def protected_call(self, graph, labels, digest):
        self.debit(3*len(graph["edges"]))
        if self.calls == 8:
            raise RuntimeError("fixed-control checker calls")
        self.calls += 1
        return verify_certificate(graph, labels, expected_graph_digest=digest)


def sha(data):
    return sha256(data).hexdigest()


def digest_document(document):
    return sha(json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def read(path, meter):
    raw = path.read_bytes()
    if len(raw) > 256*1024:
        raise ValueError("oversized fixed operand")
    meter.debit(1+(len(raw)+1023)//1024)
    return json.loads(raw), sha(raw)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def numerical(rows, quotas, cut, meter):
    width = len(rows)
    meter.debit(4*width)
    require(Counter(i for _,i,_ in rows)==Counter(range(width)), "input palette")
    require(Counter(w for _,_,w in rows)==Counter(range(width)), "weight palette")
    require(Counter(host for host,_,_ in rows)==Counter(quotas), "host demands")
    for host,i,w in rows:
        k = int(host[1:])
        low = host.startswith("L")
        value = w-i if low else i+w
        require(value==(3-k if low else width-1-k), "actual numerical equation")
        if cut:
            require(((i>=cut[0])==(w>=cut[1]))==low, "actual cut sign")


def core_quota(g):
    roles = [f"L{k}" for k in range(1,g+2)]
    roles += [f"H{k}" for k in range(1,g) if k!=g-4]
    return {host:1 for host in roles}


def pre_cap(rows, n, demands, meter):
    il, wl = set(range(n)) | {n+2}, set(range(n-4)) | {n-3}
    iu, wu = set(range(n-1,2*n)), set(range(n-5,2*n))
    meter.debit(5*len(rows))
    require(Counter((tag,x) for _,(tag,x),_ in rows)==Counter(
        [("L",x) for x in il]+[("U",x) for x in iu]), "tagged input inventory")
    require(Counter((tag,x) for _,_,(tag,x) in rows)==Counter(
        [("L",x) for x in wl]+[("U",x) for x in wu]), "tagged weight inventory")
    require(Counter(host for host,_,_ in rows)==Counter(demands), "cap demands")
    for host,(a,i),(b,w) in rows:
        k = int(host[1:])
        if host.startswith("L"):
            require(a==b and w-i==3-k, "cap low equation")
        else:
            require(a!=b and i+w==2*n-1-k, "cap high equation")


def from_archive(index, meter):
    document, identity = read(ARCHIVE / f"candidate-{index}.json",meter)
    require(identity==ARCHIVED_OPERANDS[index], "accepted operand identity")
    return document


def expand_core(base, auxiliary, g, right_triple, meter):
    small = [("".join(map(str,host)),i[1],w[1]) for host,i,w in base["rows"]]
    quotas = core_quota(g)
    if right_triple:
        quotas[f"L{g}"]=3
    cut = tuple(base["cut"])
    require(cut==((g,4) if right_triple else (g-1,3)), "actual base cut")
    numerical(small,quotas,cut,meter)
    require(("L3",len(small)-1,len(small)-1) in small and ("L4",2,1) in small, "base S2 anchors")
    operand = [tuple(row) for row in auxiliary["rows"]]
    omitted = f"L{g-1}"
    demands = dict.fromkeys(core_quota(g),1)
    del demands[omitted]
    numerical(operand,demands,None,meter)
    size, width = len(small),len(operand)
    require(width==2*g-2 and ("L4",2,1) in operand
            and ("L3",width-1,width-1) in operand, "auxiliary S2")
    meter.debit(len(small)+2*width)
    out = [(host,i+width,w+width) for host,i,w in small]
    upper = size+width
    for host,i,w in operand:
        if host.startswith("L"):
            out.extend(((host,i,w),(host,upper+i,upper+w)))
        else:
            out.extend(((host,i,upper+w),(host,upper+i,w)))
    final_quota = {host:q+2*(host!=omitted) for host,q in quotas.items()}
    new_cut = cut[0]+width,cut[1]+width
    numerical(out,final_quota,new_cut,meter)
    require(("L4",2,1) in out and ("L3",len(out)-1,len(out)-1) in out, "actual returned anchors")
    return out, new_cut


def expand_cap(base, aux, left_triple, meter):
    demands = {f"{tag}{k}":1 for tag in ("L","H") for k in range(1,5)}
    demands["H3"] = 3 if left_triple else 1
    demands.update(L7=1,L8=1)
    rows = [("".join(map(str,host)),tuple(i),tuple(w)) for host,i,w in base["rows"]]
    n = (len(rows)-2)//2
    pre_cap(rows,n,demands,meter)
    require(n==4+left_triple, "actual terminal width")
    operand = [tuple(row) for row in aux["rows"]]
    numerical(operand,{host:1 for host in demands if host not in ("L3","L7","L8")},None,meter)
    d = len(operand)
    require(d==7, "cap auxiliary width")
    upper = 2*n+d
    meter.debit(len(rows)+2*d)
    enlarged = [(host,(a,i+d),(b,w+d)) for host,(a,i),(b,w) in rows]
    for host,i,w in operand:
        if host.startswith("L"):
            enlarged.extend(((host,("L",i),("L",w)),(host,("U",upper+i),("U",upper+w))))
        else:
            enlarged.extend(((host,("L",i),("U",upper+w)),(host,("U",upper+i),("L",w))))
    for host,_,_ in operand:
        demands[host] += 2
    pre_cap(enlarged,n+d,demands,meter)
    return enlarged, n+d


def label_original(original, h, rows, meter):
    profile = original["profile"]
    ell = len(profile[1])
    m = len(original["edges"])
    terminal = {}
    meter.debit(3*len(rows)+m)
    for host,i,w in rows:
        terminal.setdefault(host,[]).append((i,w))
    g = h-4
    free = [k for k in range(1,h-1) if k not in (3,g)]
    left_pairs = set(free[:(ell-2)//2])
    role_groups = (
        ["L3"], ["H3",f"L{g}"], [f"H{h-1}",f"L{h}",f"L{h+1}"], [f"L{h-1}"],
    )
    for k in free:
        role_groups[1 if k in left_pairs else 2].extend((f"L{k}",f"H{k}"))
    labels = {"s:0":m-h+4,"s:1":0,"s:2":m,"s:3":h+2}
    assigned_roles = {}
    for section, demands in enumerate(profile):
        available = list(role_groups[section])
        for a,q in enumerate(demands):
            selected = next((host for host in available if len(terminal[host])==q),None)
            require(selected is not None, "actual side and quota match")
            available.remove(selected)
            k = int(selected[1:])
            name = f"b:{section}:{a}"
            assigned_roles[name] = selected
            center = k if selected.startswith("L") else m-k
            labels[name] = center
            for e,(i,w) in enumerate(sorted(terminal[selected])):
                value = h+3+i
                require(abs(value-center)==h+w, "named lifted endpoint")
                labels[f"l:{section}:{a}:{e}"] = value
        require(not available, "unused actual role")
    require(Counter(assigned_roles.values())==Counter(terminal.keys()), "bijective named role inventory")
    return labels, assigned_roles


def reversed_name(name):
    fields = name.split(":")
    fields[1] = str(3-int(fields[1]))
    return ":".join(fields)


def fold(edges, orientation):
    low, high = (0,3) if orientation=="original" else (3,0)
    moves = {(f"s:{low}",f"b:{low}:0"):(f"s:{1 if low==0 else 2}",f"b:{low}:0"),
             (f"s:{high}",f"b:{high}:0"):(f"s:{2 if high==3 else 1}",f"b:{high}:0")}
    return [moves.get(tuple(edge),tuple(edge)) for edge in edges]


def graphs(control,labels,meter):
    result = {}
    original, reverse = control["original"],control["reversal"]
    h,m = control["h"],len(original["edges"])
    reversed_labels = {reversed_name(name):v for name,v in labels.items()}
    named_edges = lambda es: sorted(sorted(edge) for edge in es)
    require(named_edges(reverse["edges"])==named_edges(
        [[reversed_name(v) for v in edge] for edge in original["edges"]]), "physical reversal")
    for name,graph,lab in (("original",original,labels),("reversal",reverse,reversed_labels)):
        folded = fold(graph["edges"],name)
        outer = (0,3) if name=="original" else (3,0)
        physical_exterior = tuple(abs(lab[f"s:{j}"]-lab[f"b:{j}:0"]) for j in outer)
        folded_exterior = (abs(lab["s:1" if name=="original" else "s:2"]-lab[f"b:{outer[0]}:0"]),
                           abs(lab["s:2" if name=="original" else "s:1"]-lab[f"b:{outer[1]}:0"]))
        require(physical_exterior==(m-h+1,3) and folded_exterior==(3,m-h+1), "literal exterior exchange")
        for typ,edges in ((name,graph["edges"]),("fold-"+name,folded)):
            meter.debit(5*m)
            require(set(graph["vertices"])==set(lab)
                    and sorted(lab.values())==list(range(m+1)), "named vertex bijection")
            actual = [(u,v,abs(lab[u]-lab[v])) for u,v in edges]
            require(sorted(w for _,_,w in actual)==list(range(1,m+1)), "actual edge spectrum")
            structure = {k:graph[k] for k in ("profile","spine","roles")}
            structure.update(vertices=sorted(graph["vertices"]),edges=named_edges(edges))
            identity = digest_document(structure)
            checked = None
            if typ==name:
                verdict = meter.protected_call(graph,lab,identity)
                require(verdict["valid"] and verdict["graph_digest"]==identity
                        and verdict["edge_differences"]==[w for _,_,w in actual], "protected checker")
                checked = True
            result[typ] = {"graph_sha256":identity,"graph_and_label_sha256":digest_document(
                {"edges":named_edges(edges),"labels":lab}),"protected_pass":checked,"endpoints":actual}
    return result, reversed_labels


def main():
    meter = Meter()
    source_manifest = {}
    for rel in ("lcl/__init__.py","lcl/verify.py",str(Path(__file__).relative_to(ROOT).as_posix())):
        file = ROOT / rel
        source_manifest[rel] = sha(file.read_bytes())
    loaded_project = {name:Path(module.__file__).resolve().relative_to(ROOT).as_posix()
                      for name,module in sys.modules.items() if name=="lcl" or name.startswith("lcl.")}
    require(sys.dont_write_bytecode and source_manifest["lcl/verify.py"]==CHECKER
            and loaded_project=={"lcl":"lcl/__init__.py","lcl.verify":"lcl/verify.py"},
            "historical checker bytes and resolved closure")
    aux, aux_hash = read(HERE/"AUXILIARIES.json",meter)
    registry, target_hash = read(HERE/"ORIGINALS.json",meter)
    result = []
    for control, operand, core_index in zip(registry["controls"],aux["cores"],
                                            ("016","082","162","258"),strict=True):
        h = control["h"]
        profile = control["original"]["profile"]
        require(operand["g"]==h-4 and profile[0]==profile[3]==[1]
                and set(profile[1]+profile[2])=={3,5}, "fixed theorem-instance scope")
        core, cut = expand_core(from_archive(core_index,meter),operand,h-4,5 in profile[2],meter)
        cap_index = "008" if 5 in profile[1] else "000"
        cap,n = expand_cap(from_archive(cap_index,meter),aux["cap"],5 in profile[1],meter)
        f = len(core)
        old = [((host[0]+str(int(host[1:])+4)),i+n,w+n-4) for host,i,w in core
               if (host,i,w) not in (("L4",2,1),("L3",f-1,f-1))]
        fresh = [(host,i+(f if a=="U" else 0),w+(f if b=="U" else 0))
                 for host,(a,i),(b,w) in cap]
        require(len(old)==f-2 and len(old)+len(fresh)==f+2*n, "two omissions and two replacements")
        rows = old+fresh
        numerical(rows,dict(Counter(host for host,_,_ in rows)),None,meter)
        labels, role_assignment = label_original(control["original"],h,rows,meter)
        exact,reverse_labels = graphs(control,labels,meter)
        result.append({"id":control["id"],"edges":len(control["original"]["edges"]),
                       "core_record":core_index,"cap_record":cap_index,"core_size":f,
                       "current_cut":cut,"cap_n":n,"final_terminal_count":len(rows),
                       "labels":labels,"reversal_labels":reverse_labels,
                       "role_assignment":role_assignment,"spectra":exact})
    require(meter.calls==8, "eight requested fixed checker calls")
    output = {"scope":"four frozen positive controls only; no solver or target discovery",
              "source_hashes":source_manifest,"archives":ARCHIVED_OPERANDS,
              "auxiliary_sha256":aux_hash,"original_registry_sha256":target_hash,
              "runtime":{"python":sys.version,"launcher":sys.executable,"base":sys._base_executable,
                         "startup_paths":sys.path,"loaded_project_sources":loaded_project},
              "endpoint_differences":sum(4*c["edges"] for c in result),
              "checker_calls":meter.calls,"charged_fixture_events":meter.events,"controls":result}
    output["process_cpu_through_check_seconds"] = process_time()-START[1]
    output["wall_through_check_seconds"] = monotonic()-START[0]
    print(json.dumps(output,separators=(",",":"),allow_nan=False))


if __name__ == "__main__":
    main()
