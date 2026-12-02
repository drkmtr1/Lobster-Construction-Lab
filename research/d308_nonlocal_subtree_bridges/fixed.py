"""Disjoint bridge, lazy enumeration and retained exact arithmetic controls."""

from base64 import b64decode
from sys import getsizeof
from lcl.verify import verify_certificate

from research.d293_compact_spectrum.fixed import rejected
from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import Core
from research.d303_core_spectrum_exchange.search import endpoint
from research.d304_folded_column_growth.strip import certify
from research.d306_sparse_preserving_growth.growth import grow
from research.d307_structural_affine_realizability.fixed import BOUNDS, exercise as prior_checks
from research.d307_structural_affine_realizability.search import Retained, SYSTEM, count_for, finish, formal, signatures

from .bridge import construct
from .search import reconstruct, MAX_LIVE


RECIPE = {"fixed": "F128/F416 bridge and actual growth; Prefix fresh construction; fixed four-branch lazy round caps; affected D307 exact arithmetic and lifecycle paths"}


def shape(instance, h, count):
    T = h[instance.names.index("p")]//2
    slopes = tuple(0 if n == instance.names[0] or v < T//2 else 1 if v < 3*T//2 else 2
                   for n,v in zip(instance.names,h,strict=True))
    z = tuple(v-k*T for v,k in zip(h,slopes,strict=True))
    owners = {x:i for i,x in enumerate(h) if i}
    signed = []
    for u,v in instance.edges:
        count()
        if h[u]>h[v]:
            u,v=v,u
        signed.append((u,v,owners[h[v]-h[u]]))
    formal(instance,slopes,signed,z,count)
    return slopes,z,signed


def literal(rows, start, end, h, increments, threshold, meter, count):
    original = rows[start]
    ident = Retained(original,count)
    labels = dict(zip(original["retained"]["vertices"],h,strict=True))
    h = [labels[w] for w in ident.names]
    k,z,signed = shape(ident,h,count)
    obj = finish(ident,k,signed,z,{"given":True},meter,count)
    need(obj["threshold"]==threshold and obj["literal"] is not None, "exact supplied bridge threshold")
    core = Core(original,count)
    big = Core(rows[end],count)
    proof = obj["literal"]
    r = core.names.index(original["root"])
    G = {core.names.index(v) for v in original["growing"]}
    arr, named, splice = grow(core,proof["core"],proof["allocation"],obj["B"],proof["cut"],r,increments,
                              big.goal["pools"],G,count)
    arcs = [(a["label"],a["difference"],big.names.index(a["host"])) for a in named]
    cert = endpoint(big,arr,big.magnitudes(arr,count),arcs,meter,count)
    need(cert["allocation"]==named and all(big.q[j]==core.q[j] for j in range(core.n) if j not in G)
         and all(not certify(big,arr,arcs,obj["B"],c,r,count)[1] for c in splice["outer_cuts"]),
         "physical bridge growth with fixed quotas and renewed exact seam")
    return dict(begin=obj,grown=cert | {"core":arr}, splice=splice)


def exercise(fixtures,meter):
    control = fixtures["bridge"]
    count = count_for(meter,BOUNDS)
    positive = {
        "F128": literal(control,"F128","F166",(0,128,2,126,124,5,121),(0,0,0,1),
                        [158,0,0,3],meter,count),
        "F416": literal(control,"F416","F538",(0,416,8,16,408,4,392,204,2),(1,0,0,0,2,0),
                        [524,0,0,0,2,1],meter,count),
    }
    first = control["F128"]["goals"][0]["row"]
    second = control["F416"]["goals"][0]["row"]
    count(2*first["order"])
    need(meter.named < meter.limits["named_evaluations"], "protected adverse checker allowance")
    meter.named += 1
    need(not verify_certificate(first["graph"],positive["F128"]["begin"]["literal"]["labels"],
                                second["digest"])["valid"], "wrong frozen original identity refused")
    prefixes = {}
    for key,want in (("F128",["p","x","x","t"]),("F416",["p","x","y","t"]),("Prefix",["p","x","y","t"])):
        spec = control[key]
        c = Core(spec,count)
        instance = Retained(spec,count)
        r,t = (c.names.index(w) for w in spec["growing"])
        k,z,signed,rational = construct(c,instance,r,t,{r,t},count)
        formal(instance,k,signed,z,count)
        need(rational["bridge"]==want, "actual middle subtree ports")
        prefixes[key] = dict(names=instance.names,slopes=k,offsets=z,assignment=signed,trace=rational)
    got = prefixes["Prefix"]["trace"]["chosen"]
    need("p" in got["j"]["high"] and len(got["p"]["high"])==len(got["p"]["low"])==1,
         "ordinary high-prefix continuation and even off-path barrier children")
    valid = prefixes["F416"]
    instance = Retained(control["F416"],count)
    wrong = list(valid["assignment"])
    wrong[0] = wrong[1]
    rejected(lambda: formal(instance,valid["slopes"],wrong,valid["offsets"],count),"actual edge ownership")
    acted = reconstruct(control["Lazy"],meter,BOUNDS)
    need(acted["status"]=="PROVISIONAL_SUPPLIED", "lazy existing exact positive")
    shared = reconstruct(control["Lazy"],meter,BOUNDS | {"proposals":4})
    need(shared["shared_cap"]=="proposals" and shared["rounds"]==2 and
         all(j["attempted"]==1 for j in shared["branches"].values()), "one exact type attempt per registered lane")
    cap = reconstruct(control["Lazy"],meter,BOUNDS | {"systems":4},SYSTEM | {"events":1})
    need(cap["shared_cap"]=="systems" and len(cap["capped_systems"])==4,
         "exact incomplete system records and deterministic continuation")
    need(all(len(b64decode(j["state"]))==j["attempted"] and len(b64decode(j["steps"]))==4*j["attempted"]
             for j in acted["branches"].values()), "exact packed stream inventory")
    # Finite size observation for the actual qualified CPython, distinct from scientific traversal.
    inst = Retained(control["Lazy"]["branches"][0],count)
    slopes = acted["certificate"]["slopes"] if acted["certificate"]["branch"]==inst.branch["key"] else (0,)*len(inst.names)
    sig = signatures(inst,slopes,count)
    next(sig)
    size = {"outer_generator_bytes":getsizeof(sig),"outer_frame_bytes":getsizeof(sig.gi_frame),"max_live":MAX_LIVE}
    inherited = prior_checks(fixtures["prior"],meter)
    return dict(fixed_groups=46,given=positive,rational=prefixes,lazy_positive=acted,
                lazy_shared=shared,lazy_local=cap,cp_memory=size,reused=inherited)

