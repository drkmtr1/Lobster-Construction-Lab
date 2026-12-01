"""Independent original-target audit of repeatable packet comparison templates."""

from collections import Counter
from itertools import accumulate, combinations, product
from math import comb, factorial, perm

from research.d284_dormant_banks.audit import check_binding, graph, require, spectra


BASE_QUOTA = {"U": 1, "E": 2, "O": 3, "D": 0}
GROWING = {"E", "O"}
LAYOUTS = {"U": [[1]], "E": [[2], [1, 1]], "O": [[3], [1, 2]], "D": [[1]]}
ORDERS = (("local", "local_edges"), ("pair", "pair_edges"), ("triple", "triple_edges"))
CONTEXTS = {"S": (1,0), "P2": (2,0), "P3": (3,0), "M3": (3,1)}
KINDS = ("U", "E", "O", "UU", "UE", "UO", "EE", "EO", "OO")


def _actual_profile(case, copies, additions):
    kinds = case["kind"] * copies
    require(len(kinds) == len(additions), "exact physical copy and group increments")
    profile = [[] for _ in range(case["K"])]
    profile[case["host"]] = [BASE_QUOTA[c]+d for c,d in zip(kinds, additions, strict=True)]
    return profile


def _target(case, copies, additions):
    p = _actual_profile(case, copies, additions)
    return {"profile": p, "digests": [graph(p)[-1], graph(p[::-1])[-1]]}


def _frozen_targets(case, meter, totals):
    n,h,tags = case["K"],case["host"],case["kind"]
    require(type(n) is int and n >= 1 and type(h) is int and 0 <= h < n,
            "exact actual core and host")
    require(type(tags) is str and tags and (tags == "D" or set(tags) <= {"U","E","O"}),
            "exact physical packet word")
    require(len(case["targets"]) == 3, "three independently frozen copy counts")
    for r, archived in enumerate(case["targets"], 1):
        width = len(tags)*r
        active = [i for i,c in enumerate(tags*r) if c in GROWING]
        base = _target(case, r, [0]*width)
        combined = _target(case, r, [2*int(i in active) for i in range(width)])
        isolates = [_target(case,r,[2*int(i==j) for i in range(width)]) for j in active]
        require(archived == {"base":base, "combined":combined, "isolated":isolates},
                "exact independently rebuilt frozen originals and reversals")
        totals["frozen_graph_seals"] += 2*(2+len(isolates))
        meter.charge(12*(2+len(isolates))*(width+n))


def _shape(case, witness, totals):
    require(type(witness) is dict and witness.keys() == {"core_labels", "layout", "directions",
            "local", "local_edges", "pair", "pair_edges", "triple", "triple_edges"},
            "exact three-copy witness schema")
    n, tags, core = case["K"], case["kind"], witness["core_labels"]
    require(type(core) is list and all(type(i) is int for i in core) and sorted(core) == list(range(n)),
            "exact original core vertex spectrum")
    require(sorted(abs(a-b) for a,b in zip(core,core[1:])) == list(range(1,n)),
            "exact original path differences")
    ns, es = 0, 0
    for c, widths, direction in zip(tags, witness["layout"], witness["directions"], strict=True):
        require(type(widths) is list and all(type(w) is int and w>0 for w in widths)
                and widths in LAYOUTS[c], "exact positive packet slot widths")
        require(sum(widths) == (BASE_QUOTA[c] if c!="D" else 1), "actual packet quota from its slots")
        require(type(direction) is list and len(direction) == len(widths)
                and all(type(d) is int and d>=0 for d in direction)
                and sum(direction) == (2 if c in GROWING else 0), "exact independent pure +2 directions")
        ns += len(widths)+(c!="D")
        es += len(widths)+(c!="D")
    totals["local_width_slots"] += ns
    return ns, es


def _restrict(word, core, stride, keep):
    renamed = {old:core+i*stride+j for i, copy in enumerate(keep)
               for j, old in enumerate(range(core+copy*stride,core+(copy+1)*stride))}
    return [i if i<core else renamed[i] for i in word if i<core or i in renamed]


def _comparisons(case, witness, ns, es, meter, totals):
    n, core = case["K"], witness["core_labels"]
    old_rank = sorted(range(n-1),key=lambda i:abs(core[i]-core[i+1]))
    for axis, core_count, stride, old_order in ((0,n,ns,sorted(range(n),key=core.__getitem__)),
                                                (1,n-1,es,old_rank)):
        choices = [witness[names[axis]] for names in ORDERS]
        for i, word in enumerate(choices, 1):
            require(type(word) is list and all(type(v) is int for v in word)
                    and sorted(word) == list(range(core_count+i*stride)), "exact slot-order permutation")
            require([v for v in word if v<core_count] == old_order, "retained core's relative order")
            for copy in range(i):
                require(_restrict(word,core_count,stride,[copy]) == choices[0],
                        "each actual copy projects to one local template")
                totals["local_projection_checks"] += 1
            for first, second in combinations(range(i), 2):
                require(_restrict(word,core_count,stride,[first,second]) == choices[1],
                        "triple is the exact pullback of the common pair comparison template")
                totals["pair_projection_checks"] += 1
            meter.charge(6*len(word))


def _structure(case, witness, copies):
    n, host, kinds = case["K"], case["host"], case["kind"]
    vertex = [(f"s:{i}", None, 1, 0) for i in range(n)]
    edge = list(zip(range(n-1), range(1,n)))
    parents = []
    for index, (tag, widths, steps) in enumerate(zip(kinds*copies,witness["layout"]*copies,
                                                    witness["directions"]*copies,strict=True)):
        root = f"b:{host}:{index}"
        center = len(vertex)
        vertex.append((root,None,1,0))
        edge.append((host,center))
        parents.append((root,[]))
        if tag == "D":
            continue
        for w,d in zip(widths,steps,strict=True):
            parents[-1][1].append(len(vertex))
            edge.append((center,len(vertex)))
            vertex.append((None,index,w,d))
    return vertex, edge, parents


def _literal(case, copies, slots, edges, parents, orders, active, target, archived, meter, totals):
    order, rank = orders
    widths = [base+step*(parent in active) for _,parent,base,step in slots]
    start = dict(zip(order,accumulate([0]+[widths[i] for i in order])))
    at = 1
    for edge in rank:
        u,v = sorted(edges[edge],key=start.__getitem__)
        require(widths[u]==1 or widths[v]==1, "fixed actual center on every interval edge")
        lo = start[v]-start[u]-widths[u]+1
        hi = start[v]+widths[v]-1-start[u]
        require(lo==at and hi>=lo, "ordered literal interval differences tile exactly")
        at = hi+1
        totals["rank_interval_checks"] += 1
    require(at==sum(widths), "full rank palette, including final endpoint")
    labels = {name:start[i] for i,(name,_,_,_) in enumerate(slots) if name is not None}
    for parent,(name,leaf_slots) in enumerate(parents):
        cutoff = BASE_QUOTA[(case["kind"]*copies)[parent]]
        ordinary, fresh = 0, cutoff
        for slot in leaf_slots:
            old = slots[slot][2]
            more = widths[slot]-old
            indices = [*range(ordinary,ordinary+old),*range(fresh,fresh+more)]
            for j,k in enumerate(indices):
                label = f"l:{name[2:]}:{k}"
                require(label not in labels, "fresh and retained sibling names are distinct")
                labels[label]=start[slot]+j
            ordinary+=old
            fresh+=more
            totals["retained_sibling_names"] += old
            totals["added_sibling_names"] += more
        require(ordinary==cutoff and fresh==cutoff+2*int(parent in active), "exact actual sibling identities")
    expected = _actual_profile(case,copies,[2*int(i in active) for i in range(len(parents))])
    require(expected==target["profile"], "literal spectrum uses the exact frozen profile")
    meter.charge(4*(len(labels)+len(edges)))
    spectra(expected, labels, target["digests"], archived, meter, totals, "named")


def _positive(case, witness, record, meter, totals):
    ns, es = _shape(case,witness,totals)
    _comparisons(case,witness,ns,es,meter,totals)
    require(type(record) is list and len(record) == 3, "one actual certificate per copy count")
    for copies, (frozen, cert, keys) in enumerate(zip(case["targets"],record,ORDERS,strict=True),1):
        require(type(cert) is dict and cert.keys() == {"base","combined","isolated"},
                "exact archived spectrum entries at each copy count")
        require(all(type(cert[k]) is list and len(cert[k]) == 2 for k in ("base","combined")),
                "both original and literal reversal recorded")
        groups = [i for i,c in enumerate(case["kind"]*copies) if c in GROWING]
        require(len(cert["isolated"]) == len(groups), "one isolated certificate per actual growing group")
        vertices, edges, parents = _structure(case,witness,copies)
        orders = [witness[k] for k in keys]
        _literal(case,copies,vertices,edges,parents,orders,set(),frozen["base"],cert["base"],meter,totals)
        _literal(case,copies,vertices,edges,parents,orders,set(groups),frozen["combined"],cert["combined"],meter,totals)
        for g,p,archived in zip(groups,frozen["isolated"],cert["isolated"],strict=True):
            require(type(archived) is list and len(archived) == 2, "isolated literal reversal included")
            _literal(case,copies,vertices,edges,parents,orders,{g},p,archived,meter,totals)
            totals["independent_growth_directions"] += 1
        totals["copy_count_certificates"] += 1


def _registry(roster, meter):
    expected = {f"{context}/{kind}": (n,h,kind) for context,(n,h) in CONTEXTS.items() for kind in KINDS}
    actual = {r["id"]:(r["K"],r["host"],r["kind"]) for r in roster["cases"]}
    require(actual==expected, "complete independent structural packet registry")
    raw_core = sum(factorial(n) for n,_,_ in expected.values())
    visit = complete = prefix = 0
    maxima = (0,0)
    for n,_,kind in expected.values():
        for slots in product(*(LAYOUTS[c] for c in kind)):
            m = len(kind)+sum(map(len,slots))
            leaves = perm(n+m,m)
            nodes = sum(perm(n+i,i) for i in range(m+1))
            visit += factorial(n)
            complete += factorial(n)*leaves
            prefix += factorial(n)*nodes
            maxima = max(maxima,(leaves,nodes))
            meter.charge(1+m)
    views = 0
    for c in roster["cases"]+roster["controls"]["cases"]:
        growth = sum(g in GROWING for g in c["kind"])
        views += 12+12*growth
    independent = dict(registered=len(actual),raw_core_candidates=raw_core,raw_layouts=visit,
                       complete_local=complete,prefix_local=prefix,maxima=list(maxima),frozen_graph_views=views)
    require(independent==roster["census"], "independent combinatorial and frozen-view counts")


def _attempts(case, result, totals):
    status = result["status"]
    rows = result["attempts"]
    n, kind = case["K"],case["kind"]
    special = n==1 and kind=="UU"
    if len(kind)==1 or special or (n>1 and kind in {"UU","UO","OO"}):
        analytic = len(kind)==1 or special
        source = ("UNIT_PAIR_SINGLETON_CORE" if special else "SINGLE_ARM_PRIORITY_CLASSES"
                  if analytic else "ODD_PAIR_INTERVALS")
        require(not rows and status==("ANALYTICAL_EXCLUSION" if analytic else "SUPPLIED")
                and result["source"]==source,
                "exact frozen symbolic and analytical scope")
        totals["analytical_deductions" if analytic else "symbolic_deductions"] += 1
        return
    require("primary" in rows and rows.keys() <= {"primary","independent"}
            and ("independent" in rows) == (rows["primary"]["status"]!="SUPPLIED"),
            "required independent corroborating attempt")
    maxima = {"primary":dict(core=135,layouts=330,local=3_486_998,pair=2_000_000,generator=0),
              "independent":dict(core=135,layouts=330,local=3_074_058,pair=2_000_000,generator=4_000_000)}
    selected = None
    complete = True
    for engine, row in rows.items():
        outcome, counts = row["status"],row["counts"]
        require(outcome in {"SUPPLIED","EXHAUSTED","INCOMPLETE"}
                and counts.keys()==maxima[engine].keys()
                and all(type(v) is int and 0<=v<=maxima[engine][k] for k,v in counts.items()),
                "exact declared per-case scientific counters")
        for field, value in counts.items():
            totals[engine+"_"+field] += value
        totals[engine+"_visits"] += 1
        if outcome=="EXHAUSTED":
            paths = {1:1,2:2,3:4}[n]
            layouts = []
            for slots in product(*(LAYOUTS[c] for c in kind)):
                m = len(kind)+sum(map(len,slots))
                layouts.append(m)
            require(counts["core"]==factorial(n) and counts["layouts"]==paths*len(layouts),
                    "exact exhausted eligible core and layout census")
            if engine=="primary":
                charge=paths*sum(sum(perm(n+i,i) for i in range(m+1)) for m in layouts)
            else:
                charge=paths*sum(perm(n+m,m) for m in layouts)
                require(counts["generator"]==paths*sum(comb(n+m,m) for m in layouts),
                        "complete independent position-set census")
            require(counts["local"]==charge, "exact unpruned exhausted local interleaving census")
            totals[engine+"_exhausted_cases"] += 1
        if outcome=="SUPPLIED":
            require(row.get("witness") is not None and (engine!="independent" or
                    rows["primary"]["status"]!="EXHAUSTED"), "no contradictory scientific witness")
            selected = row["witness"]
        else:
            require(row.get("witness") is None, "no witness in an unsupplied attempt")
        complete &= (outcome=="EXHAUSTED")
    if selected is not None:
        require(status=="SUPPLIED" and result["source"]=="SCIENCE" and selected==result["witness"],
                "exact complete scientific witness provenance")
    else:
        require(rows.keys()=={"primary","independent"} and
                status==("JOINTLY_EXHAUSTED" if complete else "INCOMPLETE"),
                "exact jointly exhausted or incomplete scientific status")


def verify_fixed_extras(fixture, extras, meter):
    """Check the actual heterogeneous spectra and the three named comparison edges."""
    require(extras.keys()=={"heterogeneous","cycles"}, "exact fixed heterogeneous archive schema")
    totals = Counter()
    data = fixture["heterogeneous"]
    require(data["profile"]==[[1,1]], "exact heterogeneous control graph")
    cert = extras["heterogeneous"]
    labels = cert[0]["labels"]
    spectra(data["profile"],labels,data["digests"],cert,meter,totals,"fixed_extra")
    for group, view in enumerate(((1,0,2),(0,1,2))):
        root, leaf, center = (labels[k] for k in ("s:0",f"l:0:{group}:0",f"b:0:{group}"))
        bins = sorted((root,leaf,center))
        require(tuple(bins.index(v) for v in (root,leaf,center))==view,
                "distinct exact named local projections")
    views = []
    for q, data, cert in zip(([12,4],[12,2],[4,2]),fixture["cycle"],extras["cycles"],strict=True):
        require(data["profile"]==[q], "exact named heterogeneous comparison profile")
        labels = cert[0]["labels"]
        spectra(data["profile"],labels,data["digests"],cert,meter,totals,"fixed_extra")
        views.append(labels)
    a,b,c=views
    require(a["l:0:1:3"]<a["l:0:0:8"] and b["l:0:0:8"]<b["b:0:1"] and c["b:0:1"]<c["l:0:0:3"],
            "actual named heterogeneous precedence cycle")
    return dict(totals)


def verify(roster, dispositions, certificates, meter):
    """Rebuild all registered targets and check the complete selected witnesses."""
    cases = roster["cases"]
    ids = {r["id"] for r in cases}
    require(len(ids)==len(cases) and ids==dispositions.keys(), "exact audited packet case roster")
    if "census" in roster:
        _registry(roster,meter)
    counts, totals = Counter(), Counter()
    supplied = set()
    for case in cases:
        _frozen_targets(case,meter,totals)
        key = case["id"]
        result = dispositions[key]
        status = result["status"]
        require(status in {"SUPPLIED","JOINTLY_EXHAUSTED","INCOMPLETE","ANALYTICAL_EXCLUSION"}, "exact packet outcome")
        counts[status] += 1
        if "census" in roster:
            _attempts(case,result,totals)
        if status == "SUPPLIED":
            require(result.get("witness") is not None and key in certificates, "exact witnessed packet key")
            _positive(case,result["witness"],certificates[key],meter,totals)
            supplied.add(key)
        else:
            require(result.get("witness") is None and key not in certificates, "no unbound archived packet witness")
    require(supplied == certificates.keys(), "complete independently audited packet evidence")
    if "census" in roster:
        require(totals["analytical_deductions"]==13 and totals["symbolic_deductions"]==9,
                "exact pre-release deduction census")
        for engine, local, generator in (("primary",3_486_998,0),("independent",3_074_058,4_000_000)):
            require(totals[engine+"_core"]<=135 and totals[engine+"_layouts"]<=330
                    and totals[engine+"_local"]<=local and totals[engine+"_pair"]<=12_000_000
                    and totals[engine+"_generator"]<=generator and totals[engine+"_visits"]<=14,
                    "exact aggregate scientific caps")
    return {"cases":len(cases),"dispositions":dict(counts),**totals}
