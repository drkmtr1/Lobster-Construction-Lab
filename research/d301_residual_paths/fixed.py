"""D.1 fixed controls, independent of any registered science placement."""
from research.d293_compact_spectrum.fixed import rejected
from research.d293_compact_spectrum.model import graph_row, need
from research.d293_compact_spectrum.search import check_final
from research.d301_residual_paths import model, selectors


def exercise(fixtures,meter):
    observations={}
    controls=(
      ("path",(4,8,0),((1,2,3),(),(5,6,7,9,10,11,12,13))),
      ("uniform",(0,6,3),((7,8),(1,2),(4,5))),
      ("zero-root",(4,0,2),((1,),(),(3,))),
      ("path-source",(0,6,2),((1,3,5,7,8),(),(4,))),
    )
    for key,h_values,pools in controls:
        spec=fixtures[key]
        h=dict(zip(spec["row"]["core"],h_values,strict=True))
        arcs=[(x,abs(x-h[u]),u) for u,ls in zip(h,pools,strict=True) for x in ls]
        observations[key]=model.pack(spec,h,arcs,meter)
        case=model.Case(meter,{"events":50000,"cpu_seconds":30,"wall_seconds":50,
                              "expanded":5000,"generated":5000,"placements":10})
        supplied=model.allocate(spec,h,case)
        need(supplied is not None,"fixed allocator agrees with independent supplied fixture")
        model.pack(spec,h,supplied,meter)
    uniform=fixtures["uniform"]
    before=selectors.placements(uniform,"core-sweep-block-ends",meter.charge)
    need(0<len(before)<=8 and before==selectors.placements(uniform,"core-sweep-block-ends",meter.charge),
         "fixed deterministic selector placements")
    selector_control=model.evaluate(uniform,meter,dict(events=50000,cpu_seconds=30,wall_seconds=50,
                    expanded=5000,generated=5000,placements=8),30117,before)
    need(len(selector_control["observations"])==1,"fixed actual selector-plus-allocator check")
    inherited=fixtures["archived-uniform"]
    h=dict(zip(inherited["row"]["core"],(6,0,2,4),strict=True))
    arcs=[(x,abs(x-h[u]),u) for u,x in zip(h,(1,7,5,3),strict=True)]
    observations["archived-uniform"]=model.pack(inherited,h,arcs,meter)
    need([x[:2] for x in observations["path-source"]["paths"][0]]==[[4,2]],"literal path orientation")
    need(len(observations["zero-root"]["cycles"])==1,"literal non-loop cycle")
    for names,edges,values in ((["r"],[],[0]),(["r","v"],[["r","v"]],[0,1]),
                               (["r","a","b"],[["r","a"],["r","b"]],[0,1,2])):
        row=graph_row("elementary",dict(vertices=names,edges=edges),["r"])
        check_final(row,values,meter)
    spec=fixtures["path-source"]
    h=observations["path-source"]["core"]
    arcs=[e for group in ("paths","cycles") for comp in observations["path-source"][group] for e in comp]
    bad=arcs[:]
    bad[0]=[bad[0][0],bad[0][1],"v0"]
    rejected(lambda:model.pack(spec,h,bad,meter),"physical colored arc")
    rejected(lambda:model.pack(spec,h,arcs[:-1],meter),"exact host quota")
    rejected(lambda:model.pack(spec,h,arcs+[arcs[-1]],meter),"exact host quota")
    rejected(lambda:model.palettes(spec,{"v0":0,"v1":6,"v2":6},meter.charge),"injective core")
    rejected(lambda:model.palettes(spec,{"v0":0,"v1":2,"v2":4},meter.charge),"distinct core differences")
    rejected(lambda:model.components([(1,2,"fake")],{1},{3},meter.charge),"exact residual ports")
    rejected(lambda:model.components([(1,1,"x"),(2,1,"x")],{1,2},{1,2},meter.charge),"exact residual ports")
    demo=model.Case(meter,dict(events=1,cpu_seconds=30,wall_seconds=50,expanded=0,generated=0,placements=0))
    try:
        demo.charge(2,"expanded")
    except model.CaseCap:
        need(demo.events==demo.generated==demo.expanded==0,"prospective refusal")
    else:
        raise ValueError("counter admitted out-of-scope work")
    # Empty demand for a supplied two-vertex core.
    empty=dict(row=graph_row("fixed-empty",dict(vertices=["r","v"],edges=[["r","v"]])),
               quotas={"r":0,"v":0},pools={"r":[],"v":[]})
    case=model.Case(meter,dict(events=20,cpu_seconds=30,wall_seconds=50,expanded=0,generated=0,placements=0))
    need(model.allocate(empty,{"r":0,"v":1},case)==[],"empty residual demand")
    return dict(observations=observations,elementary=3,native_fixture_only=True,
                selector_control=selector_control,
                adversarial=["wrong host","missing or repeated quota","repeated label","repeated difference",
                             "missing or repeated residual value","counter refusal","empty demand"])
