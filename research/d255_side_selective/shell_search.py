"""Two-layer cover of new shell resources only. No cap allocation search."""

from itertools import chain

from .selective import doubled, validate


class ProjectionLimit(Exception):
    """Auxiliary sub-cap, after which the complete tagged model can be tried."""


def signs_mixed(hosts):
    return any(h in hosts for h in ("L1","L2")) and any(h in hosts for h in ("L4","L5","L6"))


def bits(mask):
    while mask:
        bit=mask & -mask
        yield bit.bit_length()-1
        mask^=bit


def cover(hosts, width, layers, charge):
    count=len(hosts)
    demand=[layers*width//count]*count
    slots=layers*width
    ii,ww,hh=[0]*slots,[0]*slots,[0]*count
    rows=[]
    for k,host in enumerate(hosts):
        high=host.startswith("H")
        shift=int(host[1:])
        for ix in range(slots):
            charge(1)
            a,x=divmod(ix,width)
            b=(1-a) if high and layers==2 else a
            y=width-1-shift-x if high else x+3-shift
            if not 0<=y<width:
                continue
            iy=b*width+y
            bit=1<<len(rows)
            rows.append((k,ix,iy,(host,a,x,b,y)))
            ii[ix]|=bit
            ww[iy]|=bit
            hh[k]|=bit
    path=[]

    def go(inputs,outputs,allowed):
        charge(1)
        if not inputs:
            return tuple(path) if not outputs and not any(demand) else None
        best=None
        size=len(rows)+1
        for slot in chain((ii[i] for i in bits(inputs)),(ww[i] for i in bits(outputs))):
            choices=slot&allowed
            n=choices.bit_count()
            if n<size:
                size,best=n,choices
                if not n:
                    return None
        for amount,choices in zip(demand,hh,strict=True):
            if amount>(choices&allowed).bit_count():
                return None
        for j in bits(best):
            charge(1)
            k,x,y,row=rows[j]
            demand[k]-=1
            path.append(row)
            more=allowed&~(ii[x]|ww[y]|(0 if demand[k] else hh[k]))
            found=go(inputs^(1<<x),outputs^(1<<y),more)
            if found is not None:
                return found
            path.pop()
            demand[k]+=1
        return None

    mask=(1<<slots)-1
    return go(mask,mask,(1<<len(rows))-1)


def shell(hosts,width,charge,projected_charge=None):
    if not signs_mixed(hosts):
        return None,"SCOPED_MAXIMUM_OBSTRUCTION"
    low=sum(3-int(h[1:]) for h in hosts if h.startswith("L"))
    high=sum(width-1-int(h[1:]) for h in hosts if h.startswith("H"))
    copies=width//len(hosts)
    # Projected moment parity has no force on a two-layer joint block.
    if copies*(low+high)%2==0 and projected_charge is not None:
        try:
            found=cover(hosts,width,1,projected_charge)
        except ProjectionLimit:
            found=None
        if found:
            witness=doubled((h,x,y) for h,_,x,_,y in found)
            validate(hosts,width,witness)
            return witness,"PROJECTED_POSITIVE"
    found=cover(hosts,width,2,charge)
    if found is not None:
        validate(hosts,width,found)
        return found,"JOINT_POSITIVE"
    return None,"UNRESOLVED_NO_WITNESS"
