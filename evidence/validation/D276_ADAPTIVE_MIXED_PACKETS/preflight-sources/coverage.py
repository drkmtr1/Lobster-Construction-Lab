"""Run physical goals once, closing each on its first independently audited supplier."""

from research.d265_adjacent_five.fixed import durable_candidate, reject
from research.d275_mixed_packets import audit
from research.d276_adaptive_mixed_packets import alternates, catalog as c, crosswalk, search

OUT = "evidence/validation/D276_ADAPTIVE_MIXED_PACKETS"
WALK = "2fff8a7fec7d6351d9a13af3d69d1893834b3db6e3d13f4a2dbc7bb4fbd87bc9"


class Incomplete(Exception):
    """A registered resource bound, not a mathematical negative."""


class Work:
    def __init__(self, meter, placement, global_limit):
        self.meter = meter
        self.placement = placement
        self.limit = global_limit
        self.total = self.visits = self.local = 0

    def begin(self):
        if self.total >= self.limit or self.visits >= 6630:
            raise Incomplete("engine visit or node total")
        self.local = 0
        self.visits += 1

    def node(self):
        if self.total >= self.limit or self.local >= self.placement:
            raise Incomplete("ordered or engine node ceiling")
        self.scan()
        self.total += 1
        self.local += 1

    def scan(self, amount=1):
        if self.meter.events+amount > self.meter.limits["events"]-2_000_000 and self.limit==4_000_000:
            raise Incomplete("science event reserve reached")
        self.meter.charge(amount)


def checked_marks(rows, q, needed, meter):
    c.packet.check(rows,meter.charge,q)
    actual = c.true_marks(rows,meter.charge)
    c.require(set(needed) <= actual.keys(),"all genuine required marks simultaneously present")
    return actual


def certificate(entry, rows, meter):
    profile = entry["profile"]
    order = 4+sum(map(len,profile))+sum(map(sum,profile))
    c.require(order <= 78,"exact D276 named order bound")
    # Reuse the inherited arithmetic and checker with its wider order gate.
    return audit.certificate(entry | {"class":"dense"},rows,meter)


def fixtures(roster,meter,path):
    q = c.FIXTURE
    known = crosswalk.HARD
    states = c.required(q)
    report = []
    checked_marks(known,q,states,meter)
    for label,engine in (("primary",search.primary),("corroborating",search.corroborate)):
        w=Work(meter,80_000,80_000)
        w.begin()
        rows=engine(q,states,w)
        c.require(rows is not None,"independently known four-mark positive")
        checked_marks(rows,q,states,meter)
        report.append({"engine":label,"four-mark-positive":w.local})
    report.append({"known-negative": {}})
    for label,engine in (("primary",search.primary),("corroborating",search.corroborate)):
        w=Work(meter,80_000,80_000)
        w.begin()
        c.require(engine((3,1)*4,(0,1),w) is None and w.local>0,"proved high-count joint negative")
        report[-1]["known-negative"][label]=w.local

    # Fixed masks: n=7 has no slot for S2 and n=8 admits S1 and S−1
    # separately but has insufficient space to put them in one prefix chain.
    c.require(not c.mask_table(7)[2],"observed absent cut slots")
    table=c.mask_table(8)
    c.require(table[-1] and table[1] and all(a==b or (a<b and not p<=r) or (b<a and not r<=p)
              for a,p in table[-1].items() for b,r in table[1].items()), "conflicting prefix constraints")
    report.extend(["absent S2 slots", "individually available but incompatible prefixes"])

    base_entry=roster["fixtures"]["joint-fixed"]
    lift_entry=roster["fixtures"]["lift-fixed"]
    original=certificate(base_entry,known,meter)
    lifted=known
    for role in ("L3","H3"):
        at=min(c.true_marks(lifted,meter.charge)[0])
        lifted=c.packet.splice(lifted,at,c.packet.loop(role),meter.charge)
    checked_marks(lifted,c.LIFT_FIXTURE,states,meter)
    grown=certificate(lift_entry,lifted,meter)
    c.require(len(grown["return_replacements"])==len(grown["cap_replacements"])==2,
              "both named replacements at both joins")
    first,second=grown["return_replacements"]
    wrong=(first[:3]+(1,),second)
    report.append(reject("wrong-terminal",lambda:audit.designation(grown["incoming"],wrong,grown["returned"],
                         sum(c.LIFT_FIXTURE)//2),"actual inherited replacement identity"))
    report.append(reject("damaged-palette",lambda:checked_marks((known[0],*known[:-1]),q,states,meter),
                         "exact post-anchor packet inventories"))
    try:
        w=Work(meter,0,1)
        w.begin()
        search.primary(q,states,w)
    except Incomplete:
        c.require(w.total==0,"zero budget rejected before node charge")
        report.append("enforced node threshold")
    else:
        raise ValueError("missing node rejection")
    files={"joint-fixed":durable_candidate(path,"joint-fixed",original,meter),
           "lift-fixed":durable_candidate(path,"lift-fixed",grown,meter)}
    for physical,encoded,rows,marks in alternates.fixed():
        q=tuple(map(int,encoded))
        c.require(c.physical(q)==physical,"exact alternate physical pattern")
        checked_marks(rows,q,marks,meter)
        files["alternate-"+encoded]=durable_candidate(path,"alternate-"+encoded,
                          certificate(c.entry(q,roster),rows,meter),meter)
    files["fixtures"]=durable_candidate(path,"fixtures",{"outcomes":report},meter)
    return {"fixtures":14,"science_nodes":0,"records":files}


def order_key(q):
    # Sole witness required. More possible joint prefixes, then more high
    # reserve, are tried first. This changes ordering only.
    states=c.required(q)
    domains=c.mask_table(sum(q)//2)
    return (-sum(len(domains[s]) for s in states),-sum(q[1::2]),q)


def science(roster,meter,path):
    from pathlib import Path
    base,_,_=meter.read(Path(OUT)/"CROSSWALK.json",WALK)
    extra,_,_=meter.read(Path(OUT)/"CROSSWALK_ADDENDUM.json")
    other,_,_=meter.read(Path(OUT)/"CROSSWALK_B.json")
    six,_,_=meter.read(Path(OUT)/"CROSSWALK_D.json")
    constructive=six["physical"] | other["physical"] | extra["physical"] | base["physical"]
    accepted,_,_=meter.read(crosswalk.ARCHIVE/"science-001/receipt.json",
                            "454b10d0e47fc0bae0a120a6d5c83d116d63776a95c23fc2ec3aa53b9ecae866")
    primary=Work(meter,250_000,4_000_000)
    second=Work(meter,500_000,4_000_000)
    root=path/"cases"
    root.mkdir()
    all_records={}
    matrix={}

    def named(key,q,rows,origin):
        states=c.required(q)
        raw=durable_candidate(root,key+"-raw",{"rows":rows,"quota":q,"provenance":origin},meter)
        actual=checked_marks(rows,q,states,meter)
        if len(origin)==1 and origin[0].startswith("D275:"):
            # Reuse, rather than rerun, the exact old original-target proof.
            prior=origin[0].split(":")[1]
            archived,_,_=meter.read(crosswalk.ARCHIVE/"science-001/cases"/(prior+".json"),
                                    accepted["records"][prior]["sha256"])
            digests=[label["graph"] for label in archived["certificate"]["labelings"]]
            c.require(digests==roster["graphs"][c.encode(q)]["digests"]
                      and [list(r) for r in rows]==archived["certificate"]["reflected"],"exact existing named certificate")
            existing=prior
            cert=None
        else:
            existing=None
            cert=certificate(c.entry(q,roster),rows,meter)
        return {"quota":q,"source":origin,"marks":actual,"raw":raw,
                "certificate":cert,"retained_D275":existing}

    # Select the most simultaneous marked offsets first, and then the
    # smallest widths at equal marked-offset count.
    groups=sorted(roster["physical"].items(),key=lambda item:(
        -len(c.required(tuple(map(int,item[1][0])))),sum(map(int,item[1][0])),item[0]))
    for ordinal,(key,encoded) in enumerate(groups):
        file=f"packet-{ordinal+1:03d}"
        q_menu=[tuple(map(int,token)) for token in encoded]
        events={}
        supplier=None
        if key in constructive:
            seed=constructive[key]
            q=tuple(seed["quota"])
            c.require(c.encode(q) in encoded,"exact constructive physical placement")
            supplier=named(file,q,seed["rows"],seed["trace"])
            status="CONSTRUCTIVE_SUPPLIED"
        else:
            for q in sorted(q_menu,key=order_key):
                token=c.encode(q)
                blocked=search.obstruction(q)
                if blocked:
                    events[token]={"status":blocked}
                    continue
                before=primary.total
                try:
                    primary.begin()
                    rows=search.primary(q,c.required(q),primary)
                except Incomplete as error:
                    events[token]={"status":"PRIMARY_INCOMPLETE","reason":str(error),"primary_nodes":primary.total-before}
                    continue
                events[token]={"status":"PRIMARY_EXHAUSTED","primary_nodes":primary.total-before}
                if rows is not None:
                    supplier=named(file,q,rows,["D276-exact-primary",token])
                    events[token]["status"]="POSITIVE"
                    break
            if supplier is not None:
                status="DISCOVERED_SUPPLIED"
            else:
                # Prove a physical exclusion only if every placement either
                # has an exact symbolic obstruction or both traversals finish.
                if all(a["status"] in {"PRIMARY_EXHAUSTED","ABSENT_JOINT_CUT","HIGH_COUNT"} for a in events.values()):
                    for token,outcome in events.items():
                        if outcome["status"]!="PRIMARY_EXHAUSTED":
                            continue
                        q=tuple(map(int,token))
                        before=second.total
                        try:
                            second.begin()
                            rows=search.corroborate(q,c.required(q),second)
                        except Incomplete as error:
                            outcome.update(status="CORROBORATION_INCOMPLETE",reason=str(error),
                                           corroboration_nodes=second.total-before)
                            break
                        if rows is not None:
                            meter.write(root/(file+"-engine-disagreement.json"),{"rows":rows,"quota":q,"physical":key})
                            raise ValueError("exact engines disagree")
                        outcome.update(status="EXHAUSTED_BOTH",corroboration_nodes=second.total-before)
                status=("MARKED_ROUTE_EXCLUDED" if all(a["status"] in {"EXHAUSTED_BOTH","ABSENT_JOINT_CUT","HIGH_COUNT"}
                        for a in events.values()) else "UNRESOLVED")
        for code in encoded:
            if code not in events:
                events[code]={"status": "NOT_VISITED_PHYSICAL_SUPPLIED"}
        if supplier is not None and status=="CONSTRUCTIVE_SUPPLIED":
            events[c.encode(supplier["quota"])]={"status":"CONSTRUCTIVE_WITNESS"}
        record={"physical":key,"status":status,"ordered":events,"supplier":supplier}
        all_records[file]=durable_candidate(root,file,record,meter)
        matrix[key]={"case":file,"status":status}
    return {"records":all_records,"physical":matrix,
            "nodes":{"primary":primary.total,"corroboration":second.total},
            "visits":{"primary":primary.visits,"corroboration":second.visits}}
