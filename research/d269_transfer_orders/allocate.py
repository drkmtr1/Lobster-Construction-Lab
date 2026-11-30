"""Two-palette exact-cover search for the single registered bypass key."""

from . import construct as c


class Capped(Exception):
    pass


def allocate(demands, charge, maximum):
    """Return one exact row set or a scoped finite disposition."""
    F=sum(demands.values())
    c.require(type(maximum) is int and 0<maximum<=1_000_000 and 0<F<=96
              and all(type(q) is int and q>0 for q in demands.values()),"bounded positive integer allocation")
    roles=tuple(demands)
    missing=list(demands.values())
    inputs=[0]*F
    outputs=[0]*F
    hosts=[0]*len(roles)
    rows=[]
    for i in range(F):
        for j,host in enumerate(roles):
            k=int(host[1:])
            w=i+1-k if host[0]=="L" else F-1-k-i
            charge()
            if 0<=w<F:
                bit=1<<len(rows)
                inputs[i]|=bit
                outputs[w]|=bit
                hosts[j]|=bit
                rows.append((i,w,j))
    nodes=0
    path=[]

    def visit(live, ix, wx):
        nonlocal nodes
        if nodes==maximum:
            raise Capped
        nodes+=1
        charge()
        if ix==0:
            return all(q==0 for q in missing) and wx==0
        best=live
        size=live.bit_count()+1
        for marks,masks in ((ix,inputs),(wx,outputs)):
            while marks:
                bit=marks & -marks
                can=live & masks[bit.bit_length()-1]
                charge()
                number=can.bit_count()
                if number<size:
                    best,size=can,number
                    if not size:
                        return False
                marks^=bit
        for m,q in zip(hosts,missing,strict=True):
            charge()
            if q and (live&m).bit_count()<q:
                return False
        while best:
            bit=best & -best
            i,w,j=rows[bit.bit_length()-1]
            missing[j]-=1
            path.append((roles[j],i,w))
            carry=live & ~(inputs[i]|outputs[w])
            if missing[j]==0:
                carry&=~hosts[j]
            if visit(carry,ix^(1<<i),wx^(1<<w)):
                return True
            path.pop()
            missing[j]+=1
            best^=bit
        return False

    try:
        full=(1<<F)-1
        found=visit((1<<len(rows))-1,full,full)
    except Capped:
        return {"status":"INCOMPLETE","nodes":nodes,"rows":None}
    return {"status":"CANDIDATE" if found else "ENGINE_EXHAUSTED_UNCORROBORATED",
            "nodes":nodes,"rows":path if found else None}


def labels(profile,spec,rows,charge):
    h=c.height(profile)
    ports=c.names(profile,spec)
    F=sum(map(sum,profile))
    c.require(len(rows)==F,"exact full rows")
    I,W=set(),set()
    leaves={host:[] for host in ports}
    for role,i,w in rows:
        c.require(role in leaves and type(i) is int and type(w) is int and 0<=i<F and 0<=w<F
                  and i not in I and w not in W,"exact tagged resource ownership")
        k=int(role[1:])
        c.require(w-i==1-k if role[0]=="L" else i+w==F-1-k,"independent normalized host edge")
        leaves[role].append(h+2+i)
        I.add(i)
        W.add(w)
        charge(6)
    return c.labels_from(profile,spec,leaves)
