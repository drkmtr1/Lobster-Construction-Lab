from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import json
from lcl.model import build_graph, graph_digest
from lcl.verify import verify_certificate

p=Path("evidence/validation/D235_FINITE_GROWTH_MARKED_PAIR_COVERAGE/CONTROL_CERTIFICATE.json")
data=json.loads(p.read_bytes())
profile=data["profile"]
original=[tuple(edge) for edge in build_graph(profile)["edges"]]
reverse_profile=profile[::-1]
reverse_original=[tuple(edge) for edge in build_graph(reverse_profile)["edges"]]
def fold(edges):
    replace={("s:0","b:0:0"):("s:1","b:0:0"),("s:3","b:3:0"):("s:2","b:3:0")}
    assert set(replace)<=set(edges)
    return [replace.get(e,e) for e in edges]
graphs=(original,fold(original),reverse_original,fold(reverse_original))
protected_targets=[build_graph(profile),build_graph(reverse_profile)]
target_digests=list(map(graph_digest,protected_targets))
n=9
size=29
roles=[["L1"],["H1","L9"],["L2","L3","L4","H2","H3","H4","L5","L6","L7","L8","L12","H5","H6","H7","H8"],["L10"]]
carried=[(host[0]+str(int(host[1:])+4),i+n,w+n-4) for host,i,w in data["old"] if host not in ("L3","L4")]
anchors=[("L4",2,1),("L3",28,28)]
used_i={i for _,i,_ in carried+anchors}; used_w={w for _,_,w in carried+anchors}
def decode(tag,x): return x if tag=="L" else 25-x
rows=[(host,decode(tag[0],x),decode(tag[1],y)) for host,tag,x,y in data["rows"]]
assert sorted(i for _,i,_ in rows)==sorted(set(range(size))-used_i)
assert sorted(w for _,_,w in rows)==sorted(set(range(size))-used_w)
complete=carried+anchors+rows
assert sorted(i for _,i,_ in complete)==sorted(w for _,_,w in complete)==list(range(size))
lrows=defaultdict(list)
for host,i,w in complete:
    k=int(host[1:])
    center=k if host[0]=="L" else 51-k
    assert abs(center-13-i)==10+w
    lrows[host].append((i,w))
labels=dict(zip(("s:0","s:1","s:2","s:3"),(42,0,51,11)))
for section,(hostlist,quotas) in enumerate(zip(roles,profile,strict=True)):
    for j,(host,quota) in enumerate(zip(hostlist,quotas,strict=True)):
        labels[f"b:{section}:{j}"]=int(host[1:]) if host[0]=="L" else 51-int(host[1:])
        assert len(lrows[host])==quota
        for e,(i,w) in enumerate(sorted(lrows[host])):
            labels[f"l:{section}:{j}:{e}"]=13+i
def reverse(name):
    fields=name.split(":")
    fields[1]=str(3-int(fields[1]))
    return ":".join(fields)
rev={reverse(k):v for k,v in labels.items()}
assert sorted(labels.values())==list(range(52))
digests=[]
for edges,l in zip(graphs,(labels,labels,rev,rev),strict=True):
    assert sorted(abs(l[a]-l[b]) for a,b in edges)==list(range(1,52))
    payload=json.dumps({"edges":edges,"labels":l},sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    digests.append(sha256(payload.encode("utf-8")).hexdigest())
assert digests==data["expected"]
assert [abs(labels[a]-labels[b]) for a,b in (("s:1","b:0:0"),("s:2","b:3:0"))]==[1,41]
assert [abs(labels[a]-labels[b]) for a,b in (("s:0","b:0:0"),("s:3","b:3:0"))]==[41,1]
cuts={}
for c in (4,5):
    free=sorted((tag[1],y) for _,tag,x,y in data["rows"] if y<c<=x)
    claims=sorted((tag[1],y) for _,tag,x,y in data["rows"] if x<c<=y)
    cuts[c]=[free,claims]
assert cuts=={4:[[("U",3)],[("L",4)]],5:[[],[]]}
checked=[verify_certificate(g,ls,expected_graph_digest=h) for g,ls,h in zip(protected_targets,(labels,rev),target_digests,strict=True)]
assert all(r["valid"] and r["m"]==51 for r in checked), checked
print(json.dumps({"graph_and_label_digests":digests,"protected_original_checker":checked,
                  "cuts":cuts,"rows_by_host":{h:sorted(a) for h,a in lrows.items()},
                  "residual_rows":18,"full_rows":29,"edges_checked":204},indent=2))
