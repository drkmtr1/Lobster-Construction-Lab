"""Disjoint fixed fixtures; no visits to the three scientific goal menus."""
from lcl.verify import verify_certificate
from research.d293_compact_spectrum.model import need
from research.d302_transfer_renewal import cohort,model,search


def exercise(case, seeds, meter):
    charge=meter.charge
    core=model.Core(case)
    for key,x in seeds.items():
        state=model.unpack(x)
        need(core.valid(state,charge) and len(set(state[1]))==core.N,"fixed source "+key)
    start=model.unpack(seeds["L"])
    need(start==((0,0),(0,3,1,2,4,5)),"literal independent P4-Q2 source")
    steps=[dict(state=model.packed(start),operation=None,collisions=0)]
    advance=(
        dict(kind="R",cuts=[2],eps=[1,1],signed=[-1],offsets=[0,-2],shift=0),
        dict(kind="T",donor=0,receiver=3,tokens=[0]),
        dict(kind="T",donor=0,receiver=3,tokens=[1]),
        dict(kind="R",cuts=[0,2],eps=[1,1,-1],signed=[1,3],offsets=[0,-2,2],shift=-3),
    )
    current=start
    for op in advance:
        current=core.apply(current,op,charge)
        need(current is not None and core.valid(current,charge),"literal exact compact P4 step")
        steps.append(dict(state=model.packed(current),operation=op,
                          collisions=core.N-len(set(current[1]))))
    need(current==((3,3),(3,4,2,5,1,0)),"literal P4 Q2 closed form")
    colliding=model.unpack(steps[3]["state"])
    g=case["goals"][0]["row"]
    labelled=dict(zip(g["graph"]["vertices"],colliding[1],strict=True))
    # At step 3 the named token-to-leaf ordering agrees with the target incidence.
    meter.named+=1
    charge(core.N+core.m)
    need(not verify_certificate(g["graph"],labelled,g["digest"])["valid"],
         "colliding state rejected by unchanged ordinary checker")
    end=search.endpoint(case,case["goals"][0],current,meter,charge)
    need(steps[1]["collisions"]==1 and steps[3]["collisions"]==1,"count actual duplicate occurrence")
    invalid=[
        ((0,0),(0,0,1,2,4,5)),          # zero edge
        ((0,0),(0,3,1,2,4,4)),          # repeated edge / multiplicity
        ((0,0),(0,3,1,2,4,6)),          # excess span
        ((0,0),(0,3,True,2,4,5)),       # boolean coordinate
        ((0,0),(0,3,1.0,2,4,5)),       # noninteger coordinate
        ((0,False),start[1]),           # boolean host
        ((0,4),start[1]),               # retained/token conflation
    ]
    for state in invalid:
        need(not core.valid(state,charge),"reject invalid relaxed state")
    for op in (
        dict(kind="T",donor=0,receiver=3,tokens=[0,0]),
        dict(kind="T",donor=3,receiver=1,tokens=[0]),
        dict(kind="T",donor=0,receiver=4,tokens=[1]),
        dict(kind="R",cuts=[2,2],eps=[1,1,1],signed=[1,1]),
        dict(kind="R",cuts=[2],eps=[1,True],signed=[1]),
        dict(kind="R",cuts=[2],eps=[1,1],signed=[2]),
        advance[0]|{"offsets":[0,-9]},
        advance[0]|{"offsets":[False,-2]},
    ):
        need(core.apply(start,op,charge) is None,"reject invalid move")
    hand=cohort.core_data("T",2,(),3,[("a",(1,2))])
    tri=model.Core(hand)
    star=((0,0,0),(0,4,1,2,3))
    pair=tri.transfer(star,0,1,(0,2),charge)
    midpoint=tri.transfer(star,0,1,(1,),charge)
    need(pair==((1,0,1),star[1]) and midpoint==((0,1,0),star[1])
         and all(tri.valid(x,charge) for x in (star,pair,midpoint)),
         "actual compact distinct-host pair and midpoint states")
    permuted=(start[0],(*start[1][:4],5,4))
    need(core.key(start,charge)==core.key(permuted,charge),"token-only multiset equivariance")
    require_distinct=(start[0],(3,0,1,2,4,5))
    need(core.key(start,charge)!=core.key(require_distinct,charge),"retain every skeleton name")
    case_counter=model.Count(meter,dict(events=50_000,cpu_seconds=20,wall_seconds=30,
                                         expanded=20,generated=5000,moves=10_000))
    facts={}
    for name,state in (("before",start),("after-transfer",colliding)):
        need(core.valid(state,case_counter),"valid fixed replay")
        case_counter(1,"expanded")
        start_count=case_counter.record()
        consumed=0
        for moved,_ in core.neighbors(state,case_counter):
            need(core.valid(moved,case_counter),"every fixed generated exact state")
            consumed+=1
        now=case_counter.record()
        facts[name]=dict(moves=now["moves"]-start_count["moves"],
                         events=now["events"]-start_count["events"],generated=consumed)
    cap=model.Count(meter,dict(events=1,cpu_seconds=20,wall_seconds=30,
                                expanded=0,generated=0,moves=0))
    try:
        cap(1,"moves")
    except model.CaseCap:
        need(cap.moves==cap.events==0,"fixed prospective counter rejection")
    else:
        raise ValueError("unsealed cap control")
    return dict(steps=steps,endpoint=end,invalid_states=len(invalid),cost_controls=facts,
                generator_counters=case_counter.record(),
                pair_midpoint={"before":model.packed(star),"pair":model.packed(pair),"midpoint":model.packed(midpoint)})
