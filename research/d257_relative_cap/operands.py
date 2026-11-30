"""D257 literal permutations and exact reflected growth, with no search."""

from research.d256_size_seven_cap import audit, known, model
from research.d255_side_selective.selective import PROJECTED as RETAINED_PROJECTED


def swap(a):
    return (("L2",a,a+1),("L4",a+1,a))


def cycle(a):
    return (("L1",a,a+2),("L2",a+2,a+3),("L5",a+3,a+1),("L4",a+1,a))


PROJECTED = {
    2: swap(0),
    3: (("H2",0,0),)+swap(1),
    4: cycle(0),
    5: (("H4",0,0),)+cycle(1),
    6: (("H5",0,0),("H1",2,2),("L1",1,3),("L5",3,1))+swap(4),
    7: (("H6",0,0),("H4",1,1),("H2",2,2))+cycle(3),
    8: (("H1",0,6),("H4",1,2),("L5",2,0),("L2",3,4),("L6",4,1),
        ("L1",5,7),("L4",6,5),("L7",7,3)),
}


def check_projection(projected,width,charge):
    hosts={h for h,_,_ in projected}
    audit.require(len(hosts)==width and hosts<=set(model.INTERIOR)-{"H3"}
                  and sorted(x for _,x,_ in projected)==sorted(y for _,_,y in projected)==list(range(width)),
                  "exact selective projected permutations")
    for host,x,y in projected:
        k=int(host[1:])
        audit.require(y-x==3-k if host.startswith("L") else x+y==width-1-k,
                      "exact selective projected equation")
        charge(5)
    return hosts


def selective(rows,width,charge,*,whole_three=False):
    audit.require(not whole_three or width==6,"exact retained three-pair shell width")
    projected=RETAINED_PROJECTED["617-24"] if whole_three else PROJECTED[width]
    hosts=check_projection(projected,width,charge)
    quota=known.row_counts(rows)
    n,marks=audit.verify(rows,quota,charge)
    result=[(h,a,x+width,b,y+width) for h,a,x,b,y in rows]
    for h,a,x,b,y in known.doubled(projected):
        result.append((h,a,width-7-x if a else x,b,width-7-y if b else y))
    quota.update({h:2 for h in hosts})
    size,after=audit.verify(result,quota,charge)
    audit.require(size==n+width and all({c+width for c in old}<=set(after.get(s,[]))
                                      for s,old in marks.items()),"selective shell width and mark transport")
    return result


def relative(rows,u,v,charge):
    audit.require(0<u<=v and u%2==v%2==1,"positive odd relative normalization")
    audit.require(known.row_counts(rows)["H3"]==1,"normalized singleton")
    for _ in range((v-u)//2):
        rows=known.shell(rows,charge,selective=True)
    return common(rows,u,charge)


def common(rows,floor,charge):
    audit.require(floor>=1 and floor%2,"positive odd common lift")
    for _ in range((floor-1)//2):
        rows=known.shell(rows,charge)
    return rows


def one_triple(charge):
    remove={("H4",1,-1,0,1),("H4",0,0,1,-2)}
    audit.require(remove<=set(known.PAIR_FIVE),"literal downstep rows")
    rows=[(h,a,x-(x>=0),b,y-(x>=0)) for h,a,x,b,y in known.PAIR_FIVE
          if (h,a,x,b,y) not in remove]
    quota=model.demands((1,)*13)
    quota["H4"]=3
    audit.require(audit.verify(rows,quota,charge)[0]==8,"literal one-triple width")
    return rows


def column(host,a,x):
    return (host,a,x,*model.destination(host,a,x))


def shift(rows,bias):
    return [(h,a,x+bias,b,y+bias) for h,a,x,b,y in rows]


def loop(s,t,low,high,inside=()):
    """A unit outward step on one side of zero and its matching return."""
    audit.require(abs(t)==abs(s)+1 and s*t>=0 and {model.offset(low),model.offset(high)}=={s,t}
                  and low.startswith("L") and high.startswith("H"),"exact adjacent excursion hosts")
    target_lane=int(t<0)
    width=len(inside)//2
    return [column(low,target_lane,0),column(high,1-target_lane,0),*shift(inside,1),
            column(low,1-target_lane,width+1),column(high,target_lane,width+1)]


def splice(source,s,band,required,charge):
    quota=known.row_counts(source)
    n,marks=audit.verify(source,quota,charge,required=(s,))
    c=marks[s][0]
    width=len(band)//2
    audit.require(len(band)==2*width and sorted((a,x) for _,a,x,_,_ in band)
                  ==[(a,x) for a in range(2) for x in range(width)],"exact inserted uniform input band")
    rows=[r for r in source if r[2]<c]+shift(band,c)+shift([r for r in source if r[2]>=c],width)
    quota.update(known.row_counts(band))
    nn,after=audit.verify(rows,quota,charge,required=set(required)|marks.keys())
    audit.require(nn==n+width and c+width in after[s] and
                  all({x+width*(x>c) for x in old}<=set(after[k]) for k,old in marks.items()),
                  "exact excursion returning frontier and inherited cuts")
    return rows


def menu_a(k,charge,*,h3=1):
    audit.require(1<=k<=8 and h3>=1 and h3%2 and (h3==1 or k>=2),"Menu A support and singleton scope")
    # Outward from 2 toward 0 uses the reverse of the standard outward step.
    def inward(s,t,low,high,inside):
        width=len(inside)//2
        return [column(low,1,0),column(high,0,0),*shift(inside,1),
                column(low,0,width+1),column(high,1,width+1)]

    band=[]
    if k>=8:
        band=loop(-1,-2,"L5","H7",band)
    if k>=6:
        band=loop(0,-1,"L4","H6",band)
    if k>=5:
        band=inward(1,0,"L2","H6",band)
    if k>=3:
        band=inward(2,1,"L1","H5",band)
    rows=splice(known.PAIR_FIVE,2,band,(),charge) if band else list(known.PAIR_FIVE)
    q=known.row_counts(rows)
    additions={2:"L1",4:"L2",7:"H7"}
    if k in additions:
        q[additions[k]]+=2
        rows=known.grow(rows,q,charge)
    if h3>1:
        rows=splice(rows,2,loop(2,3,"L1","H3"),(3,),charge)
        q=known.row_counts(rows)
        q["H3"]=h3
        rows=known.grow(rows,q,charge)
    q=known.row_counts(rows)
    selected={h for h in model.INTERIOR if h!="H3" and q[h]>1}
    audit.require(len(selected)==k and all(q[h]<=5 for h in selected) and q["H1"]==1 and q["H3"]==h3,
                  "Menu A exact seed demands")
    audit.verify(rows,q,charge,{model.offset(h) for h in selected})
    return rows


def negative(k):
    audit.require(k in range(1,5),"registered negative excursion")
    low=f"L{3+k}"
    return [row for x in range(k) for row in (column("H6",0,x),column(low,1,x))]+[
        row for x in range(k,2*k) for row in (column("H6",1,x),column(low,0,x))]


def menu_b(charge,*,h3=1):
    band=[column("L1",0,0),column("H2",1,0),column("L1",0,1),column("H2",1,1),
          column("L1",1,2),column("H2",0,2),column("L1",1,3),column("H2",0,3)]
    rows=splice(known.PAIR_FIVE,2,band,(4,),charge)
    # Two decreasing positive steps, then the matching inverse steps.
    bridge=[column("L2",1,0),column("H4",0,0),column("L2",1,1),column("H6",0,1),
            column("L2",0,2),column("H6",1,2),column("L2",0,3),column("H4",1,3)]
    rows=splice(rows,2,bridge,(0,1),charge)
    for k in range(1,5):
        rows=splice(rows,0,negative(k),(-k,),charge)
    if h3>1:
        rows=splice(rows,2,loop(2,3,"L1","H3"),(3,),charge)
        q=known.row_counts(rows)
        q["H3"]=h3
        rows=known.grow(rows,q,charge)
    audit.verify(rows,known.row_counts(rows),charge,required=set(range(-4,5))-({3} if h3==1 else set()))
    return rows
