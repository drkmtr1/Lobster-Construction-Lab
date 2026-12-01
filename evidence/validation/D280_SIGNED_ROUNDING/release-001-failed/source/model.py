"""Frozen sources, named targets, checked arithmetic and literal signed return."""
from collections import Counter
from itertools import combinations

from research.d242_binary_interior_kernel.originals import original
from research.d268_parity_skeleton.construct import terminal_cap
from research.d271_parity_shells.controls import verify_ends
from research.d279_two_axis_skew import model as m, targets

HOSTS = tuple(f"{s}{k}" for k in range(1, 5) for s in "LH")
PINS = {("L4", 2, 1, 0), ("L3", -1, -1, 0)}


def source(arm, t, charge):
    rows = m.indexed(m.UNIT[arm])
    if t != 1:
        rows, _ = m.insert(rows, m.SK[arm], "L5", t-1, 0, charge)
    return rows


def anchors(width):
    return {("L4", 2, 1, 0), ("L3", width-1, width-1, 0)}


def shift(host, a):
    return host[0]+str(int(host[1:])+a)


def fills(h, i, w, size):
    k = int(h[1:])
    return w-i == 3-k if h[0] == "L" else i+w == size-1-k


def vectors(total):
    for chosen in combinations(HOSTS, 2 if total == 10 else 1):
        yield {h: (0 if total == 7 else 2) if h in chosen else 1 for h in HOSTS}


def parity(q, f):
    total = sum(q.values())
    return sum(n*(3-int(h[1:]) if h[0]=="L" else f+total-1-int(h[1:]))
               for h,n in q.items()) % 2 == (4*f+4*total) % 2


def profile(arm, old, q, left=()):
    final = {shift(h, 8):n for h,n in m.counts(old).items()} | {shift(h, 4):n for h,n in q.items()} | dict.fromkeys(HOSTS, 1)
    return targets.record(arm, 14, final, left)


def roster(charge):
    result = []
    for arm in m.MARK:
        for t in (1,2):
            old = source(arm,t,charge)
            for total in (7,9,10):
                for q in vectors(total):
                    key = f"{arm}-{t}-{total}-"+"".join(str(q[h]) for h in HOSTS)
                    entry = profile(arm,old,q)
                    m.require(len(original(entry["profile"])["vertices"])<=61,"actual original order")
                    eligible = q["L3"]>0 and q["L4"]>0 and parity(q,len(old))
                    result.append(entry | {"key":key,"t":t,"total":total,"q":q,"eligible":eligible})
                    charge()
    m.require(Counter(x["total"] for x in result)=={7:32,9:32,10:112} and
              Counter(x["total"] for x in result if x["eligible"])=={7:12,9:16,10:48},"exact 176 and 76")
    q=dict.fromkeys(HOSTS,1) | {"H1":2,"H3":2}
    fixed=[]
    for t,left in ((1,()),(2,()),(5,(5,7)),(57,())):
        entry=profile("standard",source("standard",t,charge),q,left)
        fixed.append(entry | {"key":f"literal-{t}","t":t,"q":q})
    qodd=dict.fromkeys(HOSTS,1)|{"H4":2}
    odd=profile("standard",source("standard",4,charge),qodd)|{"key":"known-odd","q":qodd}
    zero=targets.record("standard",14,dict.fromkeys(fixed[0]["ports"],0))
    return {"cases":result,"fixed":fixed,"odd":odd,"zero":zero}


def literal(old):
    f=len(old)
    m.require(f>=9 and anchors(f)<=set(old),"literal source anchors")
    ordinary=[r for r in old if r not in anchors(f)]
    zero=[r for r in ordinary if r[:3]==("L6",3,0)]
    m.require(len(zero)==1,"literal actual weight-zero row")
    carry=[(shift(h,4),i+(4 if (h,i,w,j)==zero[0] else 5),w+(0 if (h,i,w,j)==zero[0] else 1),j)
           for h,i,w,j in ordinary]
    new=[("L4",2,1,0),("L3",f+9,f+9,0),("L1",f+4,f+6,0),("L2",f+6,f+7,0),
         ("L7",f+8,f+4,0),("L8",f+7,f+2,0),("H2",f+5,2,0),
         ("H1",8,f,0),("H1",0,f+8,1),("H3",1,f+5,0),("H3",3,f+3,1),("H4",4,f+1,0)]
    return carry,new


def audit_carry(old, q, carry, fresh, charge):
    total=sum(q.values())
    width=len(old)+total
    n,s=divmod(total,2)
    by_id={(h,j):(i,w) for h,i,w,j in carry}
    retained=[r for r in old if r not in anchors(len(old))]
    m.require(len(by_id)==len(carry)==len(retained),"every ordinary actual index")
    for h,i,w,j in retained:
        x,y=by_id[shift(h,4),j]
        e,f=x-i-n,y-w-n+4
        m.require(-1<=e<=s+1 and -1<=f<=s+1 and (f==e if h[0]=="L" else e+f==s),
                  "exact signed coordinate corrections")
    wanted=Counter({h:n for h,n in q.items() if n})
    wanted.update(("L7","L8"))
    m.require(m.counts(fresh)==wanted and ("L7",0) in {(h,j) for h,i,w,j in fresh}
              and ("L8",0) in {(h,j) for h,i,w,j in fresh},"exact fresh counts and inherited replacements")
    rows=carry+fresh
    m.require(anchors(width)<=set(fresh),"two named outgoing pins")
    m.require(sorted(i for h,i,w,j in rows)==list(range(width)) and
              sorted(w for h,i,w,j in rows)==list(range(width)),"both raw resource inventories")
    m.require(all(fills(h,i,w,width) for h,i,w,j in rows),"all new equations")
    charge(12*width)
    return rows


def named(entry, old, carry, fresh, meter):
    rows=audit_carry(old,entry["q"],carry,fresh,meter.charge)
    final,replacements=terminal_cap(rows,4,meter.charge)
    ports=entry["ports"]
    from research.d268_parity_skeleton.construct import marked_ports, skeleton, quota
    got,ends=marked_ports(entry["profile"],*entry["spec"]["mark"],entry["left_pairs"])
    m.require(got==ports,"exact actual side roles")
    labels=skeleton(entry["profile"],ports,ends)
    graph=original(entry["profile"])
    parents={v:u for u,v in graph["edges"] if v.startswith("l:")}
    demand={h:quota(entry["profile"],v) for h,v in ports.items()}
    m.require(all(m.counts(final)[h]==n for h,n in demand.items()) and m.counts(final).keys()<=demand.keys(),
              "exact actual quotas including zero")
    for role,i,w,j in final:
        branch=ports[role]
        leaf=f"l:{branch[2:]}:{j}"
        m.require(leaf not in labels and parents.get(leaf)==branch and abs(17+i-labels[branch])==14+w,
                  "actual terminal parent and weight")
        labels[leaf]=17+i
    return {"carry":carry,"fresh":fresh,"source":old,"final":final,"cap_replacements":replacements,
            "named":verify_ends(entry,labels,meter)}
