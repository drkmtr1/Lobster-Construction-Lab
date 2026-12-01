"""Independent input-first and output-first bounded carry and completion traversals."""
from collections import Counter
from itertools import groupby

from research.d279_two_axis_skew.model import require
from . import model as m


class Limit(Exception):
    pass


class Engine:
    def __init__(self, meter, output_first, limits):
        self.meter=meter
        self.output_first=output_first
        self.limits=limits
        self.groups=0
        self.carry_nodes=0
        self.invocations=0
        self.residual_nodes=0
        self.key_nodes=Counter()
        self.cutoff=set()

    def node(self, kind, key=None):
        if kind=="carry":
            if self.carry_nodes>=self.limits["carry"]:
                raise Limit("carry")
            self.carry_nodes+=1
        else:
            if self.key_nodes[key]>=self.limits["per_key"]:
                raise Limit("per-key cover")
            if self.residual_nodes>=self.limits["residual"]:
                raise Limit("total cover")
            self.key_nodes[key]+=1
            self.residual_nodes+=1
        self.meter.charge()

    def carries(self, old, total):
        self.groups+=1
        f=len(old)
        size=f+total
        n,s=divmod(total,2)
        retained=sorted(set(old)-m.anchors(f),key=lambda row:row[2 if self.output_first else 1])
        table=[]
        for h,i,w,j in retained:
            choices=[]
            for z in range(-1,s+2):
                cross=z if h[0]=="L" else s-z
                e,delta=(cross,z) if self.output_first else (z,cross)
                x,y=i+n+e,w+n-4+delta
                self.meter.charge()
                if 0<=x<size and 0<=y<size and x not in {2,size-1} and y not in {1,size-1}:
                    choices.append((1<<x,1<<y,(m.shift(h,4),x,y,j)))
            table.append(choices)
        rows=[]
        def walk(k,inputs,outputs):
            self.node("carry")
            if k==len(table):
                yield tuple(rows),inputs,outputs
                return
            self.meter.charge(len(table[k]))
            for x,y,row in table[k]:
                if not (x&inputs or y&outputs):
                    rows.append(row)
                    yield from walk(k+1,inputs|x,outputs|y)
                    rows.pop()
        yield from walk(0,0,0)

    def cover(self, q, size, inputs, outputs, key):
        if self.invocations>=self.limits["invocations"]:
            raise Limit("cover invocations")
        self.invocations+=1
        pins=sorted(m.anchors(size))
        ios={x for _,x,_,_ in pins}
        wos={x for _,_,x,_ in pins}
        free_i=[i for i in range(size) if not ((inputs>>i)&1 or i in ios)]
        free_w=[w for w in range(size) if not ((outputs>>w)&1 or w in wos)]
        roles=Counter(q)|Counter({"L7":1,"L8":1})
        roles.subtract(("L3","L4"))
        require(len(free_i)==len(free_w)==sum(roles.values()),"exact residual pin subtraction")
        if self.output_first:
            table=[]
            for w in free_w:
                opts=[]
                for i in free_i:
                    for h in (f"L{3+i-w}",f"H{size-1-i-w}"):
                        self.meter.charge()
                        if roles[h]>0:
                            opts.append((h,i,w))
                table.append(opts)
            def fill(depth,mask):
                self.node("residual",key)
                if depth==len(table):
                    return ()
                self.meter.charge(len(table[depth]))
                for h,i,w in table[depth]:
                    if roles[h] and not (mask>>i)&1:
                        roles[h]-=1
                        tail=fill(depth+1,mask|1<<i)
                        roles[h]+=1
                        if tail is not None:
                            return ((h,i,w),*tail)
                return None
            result=fill(0,0)
        else:
            table={}
            for i in free_i:
                opts=[]
                for h,count in roles.items():
                    self.meter.charge()
                    if count<=0:
                        continue
                    k=int(h[1:])
                    w=i+3-k if h[0]=="L" else size-1-k-i
                    if w in free_w:
                        opts.append((h,i,w))
                table[i]=opts
            def fill(remaining,mask):
                self.node("residual",key)
                if not remaining:
                    return ()
                smallest=None
                for i in remaining:
                    self.meter.charge(len(table[i])+1)
                    options=[(h,x,w) for h,x,w in table[i] if roles[h] and not (mask>>w)&1]
                    if smallest is None or len(options)<len(smallest):
                        smallest=options
                    if not smallest:
                        return None
                for h,i,w in smallest:
                    roles[h]-=1
                    tail=fill(remaining-{i},mask|1<<w)
                    roles[h]+=1
                    if tail is not None:
                        return ((h,i,w),*tail)
                return None
            result=fill(set(free_i),0)
        if result is None:
            return None
        idx=Counter({"L3":1,"L4":1})
        for h,i,w in result:
            pins.append((h,i,w,idx[h]))
            idx[h]+=1
        return pins

    def recover(self, entries, save):
        result={}
        mapping={}
        for group,stream in groupby(entries,key=lambda e:(e["arm"],e["t"],e["total"])):
            pending={e["key"]:e for e in stream}
            if not pending:
                continue
            arm,t,total=group
            old=m.source(arm,t,self.meter.charge)
            seen=set()
            compact=bytearray()
            axis=2 if self.output_first else 1
            retained=sorted(set(old)-m.anchors(len(old)),key=lambda row:row[axis])
            shift=total//2 if axis==1 else total//2-4
            try:
                for carry,ims,wms in self.carries(old,total):
                    compact.extend(49+new[axis]-prior[axis]-shift for new,prior in zip(carry,retained,strict=True))
                    self.meter.charge(len(retained))
                    if (ims,wms) in seen:
                        continue
                    seen.add((ims,wms))
                    for key,entry in list(pending.items()):
                        try:
                            outcome=self.cover(entry["q"],len(old)+total,ims,wms,key)
                        except Limit as error:
                            if str(error)!="per-key cover":
                                raise
                            result[key]="INCOMPLETE"
                            pending.pop(key)
                        else:
                            if outcome is not None:
                                save(entry,old,list(carry),outcome)
                                result[key]="POSITIVE"
                                pending.pop(key)
                    if not pending:
                        break
            except Limit:
                result.update(dict.fromkeys(pending,"INCOMPLETE"))
            else:
                result.update(dict.fromkeys(pending,"EXHAUSTED"))
            mapping["-".join(map(str,group))]={"corrections":compact.decode("ascii"),"axis":axis,"frame":len(retained),"distinct_vacancies":len(seen)}
        return result,mapping

    def receipt(self):
        return {"carry_traversals":self.groups,"carry_nodes":self.carry_nodes,
                "invocations":self.invocations,"residual_nodes":self.residual_nodes,"per_key":self.key_nodes}
