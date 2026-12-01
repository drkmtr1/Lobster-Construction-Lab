"""Fixed D280 fixtures and exact separate raw and named scientific records."""
from collections import Counter

from research.d242_binary_interior_kernel.originals import original
from research.d268_parity_skeleton import construct as ex
from research.d271_parity_shells.controls import verify_ends
from research.d279_two_axis_skew import construct as skew, model as base
from . import model as m
from .search import Engine

FIX_ENGINES = [
    dict(carry=100_000, residual=100_000, per_key=100_000, invocations=500),
    dict(carry=200_000, residual=200_000, per_key=200_000, invocations=500),
]
ENGINES = [
    dict(carry=7_226_698,residual=4_000_000,per_key=150_000,invocations=100_000),
    dict(carry=7_226_698,residual=6_000_000,per_key=300_000,invocations=100_000),
]


def exact_record(entry,old,carry,fresh,path,meter):
    key=entry["key"]
    raw=path/f"{key}-raw.json"
    meter.write(raw,{"entry":entry,"old":old,"carry":carry,"fresh":fresh})
    _,hash_,_=meter.read(raw)
    meter.write(path/f"{key}.json",{"raw_sha256":hash_}|m.named(entry,old,carry,fresh,meter))


def fixed(roster,path,meter):
    for entry in roster["fixed"]:
        old=m.source("standard",entry["t"],meter.charge)
        carry,fresh=m.literal(old)
        exact_record(entry,old,carry,fresh,path,meter)

    # Already proved D279 odd-total H4 continuation, at t=4.
    old,cut=base.insert(base.indexed(base.UNIT["standard"]),(5,3),"L5",3,3,meter.charge)
    even,cut,_=skew.transport(old,cut,4,"P1",meter.charge)
    odd,cut=base.insert(even,cut,"H4",1,0,meter.charge)
    inherited={(m.shift(h,4),j) for h,i,w,j in old if (h,i,w,j) not in m.anchors(len(old))}
    carry=[r for r in odd if (r[0],r[3]) in inherited]
    fresh=[r for r in odd if (r[0],r[3]) not in inherited]
    exact_record(roster["odd"],old,carry,fresh,path,meter)

    old=m.source("standard",1,meter.charge)
    q=dict.fromkeys(m.HOSTS,1)|{"H1":2,"H3":2}
    carry,fresh=m.literal(old)
    controls=(
        (carry[:-1]+[(carry[-1][0],-1,carry[-1][2],carry[-1][3])],fresh),
        (carry[:-1]+[(carry[-1][0],0,1,carry[-1][3])],fresh),
        (carry,[tuple(row[:3])+(1,) if row[0]=="L7" else row for row in fresh]),
        (carry,[(row[0],3,row[2],row[3]) if row[0]=="L4" else row for row in fresh]),
        (carry[:-1]+[(carry[-1][0],carry[0][1],carry[-1][2],carry[-1][3])],fresh),
    )
    for defective,supplements in controls:
        try:
            m.audit_carry(old,q,defective,supplements,meter.charge)
        except ValueError:
            pass
        else:
            raise ValueError("malformed fixed carry accepted")

    # Exact zero-terminal control outside the scientific slice.
    entry=roster["zero"]
    ports,ends=ex.marked_ports(entry["profile"],3,2,[])
    graph=original(entry["profile"])
    base.require(len(graph["edges"])==30 and not any(v.startswith("l:") for v in graph["vertices"]),
                 "actual direct-leaf skeleton with no padding")
    meter.write(path/"zero-skeleton.json",{"entry":entry,"named":verify_ends(entry,ex.skeleton(entry["profile"],ports,ends),meter)})

    controls=[]
    n=len(old)+10
    for i, limits in enumerate(FIX_ENGINES):
        engine=Engine(meter,bool(i),limits)
        im=sum(1<<r[1] for r in carry)
        wm=sum(1<<r[2] for r in carry)
        got=engine.cover(q,n,im,wm,"known-literal")
        base.require(got is not None,"known literal residual")
        m.audit_carry(old,q,carry,got,meter.charge)
        test=engine.carries(old,10)
        first,_,_=next(test)
        test.close()
        base.require(len(first)==len(old)-2,"known nonempty carry")
        # Empty candidate column on exact masks: fresh H4 cannot consume
        # eleven slots in this reservoir.
        impossible=dict.fromkeys(m.HOSTS,0)|{"L3":1,"L4":1,"H4":8}
        base.require(engine.cover(impossible,n,im,wm,"adverse-quota") is None,"known impossible completion")
        controls.append(engine.receipt())
    meter.write(path/"fixed-summary.json",{"fixed_engine_controls":controls,"registered_count":len(roster["cases"]),
                                           "eligible":sum(e["eligible"] for e in roster["cases"])})
    return controls


def symbolic(entry):
    return entry["arm"]=="standard" and entry["total"]==10 and {h for h,n in entry["q"].items() if n==2}=={"H1","H3"}


def science(roster,path,meter):
    entries=roster["cases"]
    result={}
    for e in entries:
        if not e["eligible"]:
            result[e["key"]]="ANALYTICAL_ANCHOR_OR_MOMENT"
        elif symbolic(e):
            result[e["key"]]="SYMBOLIC_LITERAL"
    use=[e for e in entries if e["key"] not in result]
    def write(entry,old,carry,fresh):
        exact_record(entry,old,carry,fresh,path,meter)
    primary=Engine(meter,False,ENGINES[0])
    p,maps=primary.recover(use,write)
    meter.write(path/"primary-carries.json",maps)
    del maps
    meter.write(path/"primary-dispositions.json",p)
    independent=Engine(meter,True,ENGINES[1])
    other=[e for e in use if p[e["key"]]!="POSITIVE"]
    q,maps=independent.recover(other,write)
    meter.write(path/"independent-carries.json",maps)
    meter.write(path/"independent-dispositions.json",q)
    for e in use:
        key=e["key"]
        a,b=p[key],q.get(key)
        if a=="EXHAUSTED" and b=="POSITIVE":
            raise ValueError("independent certificate contradicts primary exhaustion")
        result[key]="COMPUTED_POSITIVE" if "POSITIVE" in (a,b) else (
              "JOINTLY_EXHAUSTED" if a==b=="EXHAUSTED" else "INCOMPLETE")
    meter.write(path/"coverage.json",{"status":result,"census":Counter(result.values())})
    return {"primary":primary.receipt(),"independent":independent.receipt(),"census":Counter(result.values())}
