"""Known fixed fixtures, including two traversals on a small path."""
from collections import Counter

from research.d281_sibling_inflation import model as named
from research.d290_adaptive_phase import model, search


def path_row(n):
    edges=[(i,i+1) for i in range(n-1)]
    graph,digest=model.sealed(edges,n)
    return dict(n=n,edges=[list(e) for e in edges],paths=[list(range(n))],graph=graph,digest=digest)


def originals(previous, archived, tick):
    rows=[]
    for kind,n,labels in (
        ("singleton",1,[0]),("edge",2,[0,1]),("P6-positive",6,[0,5,1,4,2,3]),
        ("P6-adverse",6,[1,5,0,3,2,4]),("P7-unpinned",7,[2,4,5,1,6,0,3])):
        row=path_row(n)
        adj=model.adjacency(row["edges"],n)
        row["paths"]=model.root_paths(adj,2,tick)
        rows.append(dict(id=kind,row=row,root=0,labels=labels))
    for prior in previous["cases"]:
        if prior["id"] not in {"P1","P2","P3","strict","frontier"}:
            continue
        profile=prior["profile"]
        graph=named.original(profile)
        names=graph["vertices"]
        edges=[[names.index(a),names.index(b)] for a,b in graph["edges"]]
        adj=model.adjacency(edges,len(names))
        digest=named.identity(graph)
        model.require(digest==prior["digests"][0],"prior actual named seal")
        row=dict(n=len(names),edges=edges,graph=graph,digest=digest,paths=model.root_paths(adj,2,tick))
        labels=archived[prior["id"]]["labels"]
        rows.append(dict(id=prior["id"],row=row,root=names.index(prior["root"]),
                         labels=[labels[v] for v in names]))
    return rows


def rejected(call, reason):
    try:
        call()
    except ValueError as err:
        model.require(str(err)==reason, f"unexpected adverse path: {err}")
    else:
        raise ValueError(f"unexpected pass: {reason}")


def evaluate(fixtures,path,meter):
    expected=Counter()
    certs={}
    seen={}
    for entry in fixtures:
        key,row,root,labels=(entry[k] for k in ("id","row","root","labels"))
        n,edges=row["n"],row["edges"]
        adj=model.adjacency(edges,n)
        if key=="P6-adverse":
            for witness in row["paths"]:
                r=witness[0]
                model.require(not model.phase_test(adj,r,labels,meter.charge) and
                              model.literal_peel(adj,r,labels,meter.charge) is None,"P6 all-root adverse")
                _,kids=model.specifications(adj,r,meter.charge)
                model.require(1 in kids[2][0] or 2 in kids[1][0],"P6 actual forced edge")
                expected["adverse_roots"]+=1
            certs[key]=search.certificate(row,(None,labels,"ORDINARY"),meter,meter.charge)
            continue
        certs[key]=search.certificate(row,(root,labels,"KNOWN_FIXED"),meter,meter.charge)
        edge_rev=[(n-1-a,n-1-b) for a,b in edges]
        g,seal=model.sealed(edge_rev,n)
        adj_rev=model.adjacency(edge_rev,n)
        reversal=dict(n=n,edges=edge_rev,graph=g,digest=seal,paths=model.root_paths(adj_rev,2,meter.charge))
        certs[key+"-renamed"]=search.certificate(
            reversal,(n-1-root,labels[::-1],"KNOWN_FIXED"),meter,meter.charge)
        comp=[n-1-x for x in labels]
        model.require(model.phase_test(adj,root,comp,meter.charge)==bool(n%2),
                      "fixed complement respects actual root phase exactly")
        expected["mapped_views"]+=1
        if key=="P7-unpinned":
            model.require(0<labels[root]<n-1 and 0<comp[root]<n-1,"genuinely unpinned even root")
    row=path_row(4)
    for name,engine in (("primary",search.primary),("independent",search.independent)):
        tick=search.Charge(meter,50_000)
        rec=engine(row,tick)
        model.require(rec is not None,"bounded known path traversal")
        certs[name]=search.certificate(row,rec,meter,tick)
        tick.finish()
        seen[name]=tick.count
    row["code"]=model.canonical(model.adjacency(row["edges"],4),meter.charge)
    known=model.supply(row,{},meter.charge)
    model.require(known is not None and known[2]=="CATERPILLAR_SWEEP","exact independent spine dispatch")
    certs["supplied"]=search.certificate(row,known,meter,meter.charge)
    a=model.adjacency([(i,i+1) for i in range(5)],6)
    for bits in range(64):
        phase=[(bits>>i)&1 for i in range(6)]
        actual=model.phase_test(a,0,phase,meter.charge)
        independent=model.literal_peel(a,0,phase,meter.charge) is not None
        model.require(actual==independent,"fixed complete phase-oracle comparison")
        expected["phase_masks"]+=1
    # Fixed boundary failure catches wrong event-count or delayed accounting.
    tick=search.Charge(meter,3)
    tick(3)
    try:
        tick(1)
    except search.Limit:
        model.require(tick.count==3,"exact soft counter boundary")
    else:
        raise ValueError("unregistered fourth event")
    tick.finish()
    meter.write(path/"FIXED_CERTIFICATES.json",certs)
    meter.write(path/"CONTROL_RESULTS.json",dict(controls=dict(expected),traversals=seen,scientific_nodes=0))
    return dict(controls=dict(expected),traversals=seen,fixed_certificates=len(certs))
