"""Independently specify literal named controls before any label allocation."""

from collections import defaultdict

from research.d242_binary_interior_kernel.originals import identity, original

from .construct import require


CORE_RIGHT = {
    5: ("L2","H2","L3","H3","H4","L5","L6"),
    6: ("L1","H1","L3","H3","L4","H4","H5","L6","L7"),
}


def target(identifier, g, p, t, packet_controls):
    profile = [[p], [1,1], [1]*(len(CORE_RIGHT[g])+6), [t]]
    indices = defaultdict(list)
    core = {"L1" if g == 5 else "L2":"b:1:0", f"L{g-1}":"b:3:0"}
    core.update({host:f"b:2:{j}" for j, host in enumerate(CORE_RIGHT[g])})
    cap = {"L3":"b:0:0", "H3":"b:1:1"}
    cap.update({host:f"b:2:{len(CORE_RIGHT[g])+j}"
                for j, host in enumerate(("L1","H1","L2","H2","L4","H4"))})
    groups = []
    for kind, pairs in packet_controls:
        indices.clear()
        require(len(pairs) == 4 and all(s in (1,2) and len(q) == 2 for s, q in pairs),
                "four actual pairs, one side each")
        for side, values in pairs:
            ports = []
            for value in values:
                ports.append(f"b:{side}:{len(profile[side])}")
                profile[side].append(value)
            indices[side].append({"values": values, "names": ports})
        groups.append({"kind":kind, "sides":dict(indices)})
    require(len(profile[2]) >= 3 and len(profile[1]) % 2 == 0 and len(profile[2]) % 2 == 1,
            "registered actual original geometry")
    return {"id":identifier, "g":g, "profile":profile, "core":core, "cap":cap, "groups":groups,
            "identities":[identity(original(profile)), identity(original(profile[::-1]))]}


def frozen():
    p2 = ((2,(2,2)),)*4
    p4 = ((2,(4,4)),)*4
    separated = ((1,(2,6)),(1,(8,10)),(2,(2,6)),(2,(8,10)))
    growing = ((2,(4,4)),(2,(4,6)),(2,(8,10)),(2,(10,12)))
    nonempty = ((2,(2,2)),(2,(2,2)),(2,(4,4)),(2,(4,6)))
    mixed = ((1,(1,2)),(1,(5,5)),(2,(1,1)),(2,(3,4)))
    return {"schema":"lcl.d267.named-originals.v1", "targets":[
        target("adjacent-hard",6,1,1,(("even",((1,(2,2)),)*3+((1,(2,4)),)),)),
        target("separated-hard",6,1,1,(("even",separated),)),
        target("incoming-nine",5,1,1,(("even",p2),)),
        target("two-returns-unequal-odd-flanks",6,3,5,(("even",p2),("even",p4))),
        target("common-and-independent-growth",6,5,3,(("even",growing),)),
        target("nonempty-parity-literal",6,1,3,(("S1",nonempty),)),
        target("mixed-packet-two-even",6,5,7,(("mixed",mixed),)),
    ]}
