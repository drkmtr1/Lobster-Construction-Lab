"""Exact returning operands for the homogeneous dispatch and named controls."""

from collections import Counter

from research.d253_size_six_cap import named
from research.d254_archived_donor.crosswalk import require


SHARED=(('L1',4,6),('L2',8,9),('L3',10,10),('L4',2,1),('L5',5,3),('L6',7,4),('L7',9,5),
        ('H1',1,8),('H3',0,7),('H4',6,0),('H5',3,2))
SMALL_FIVE=(('L1',1,3),('L3',14,14),('L4',2,1),('L5',8,6),('L6',13,10),('L7',4,0),
            ('H1',6,7),('H3',9,2),('H4',5,5),('H5',0,9)) + tuple(('L2',i,i+1) for i in (3,7,10,11,12))
ALL_SHELL=[('LL','L4',8,7),('LL','L1',1,3),('LL','L3',5,5),('UU','L1',1,3),('UU','L4',3,2),('UU','L3',4,4),
           ('LU','H4',0,1),('LU','H3',3,-1),('LU','H1',4,0),('UL','H4',-1,2),('UL','H3',2,0),('UL','H1',0,4)]
PAIRS=(('L1','H1'),('L3','H3'),('L4','H4'))
LOW_LEFT=(3,2,1,3,3,3,0,1,0)
HIGH_LEFT=(3,2,3,0,3,2,2,0,0)


def shift_cut(rows,cut,gap):
    i,w=cut
    require(all(((x>=i)==(y>=w))==h.startswith('L') for h,x,y in rows),"exact reservoir cut")
    return [(h,x+gap*(x>=i),y+gap*(y>=w)) for h,x,y in rows]


def exterior(rows,cut,demand):
    i,w=cut
    return shift_cut(rows,cut,demand-1)+[('L5',i+j,w+j) for j in range(demand-1)]


def nine_corner(u,v,a,b,t):
    """D248 guarded odd reservoir and the exact exceptional even rotation."""
    X,Y,Z,D=((q-1)//2 for q in (u,a,b,v))
    n=X+Y+Z+D
    pairs=[]
    odd=1
    if (u,v,a,b)==(3,7,7,7):
        odd=0
        pairs=[(j,(j+1)%4) for j in range(4)]+[(j,j+2) for j in (4,5,6)]
        shifts={-3:'L2',1:'L6',2:'L7'}
    else:
        shifts={-2:'L2',2:'L6',3:'L7'}
        lineup=[-2]*X+[2]*Y+[3]*Z
        c=max(0,-min(lineup,default=0))
        pairs=[(c+j,c+j+s) for j,s in enumerate(lineup)]
    require(len(pairs)==X+Y+Z and len({f for f,e in pairs})==len({e for f,e in pairs})==len(pairs) and
            all(0<=f<n and 0<=e<n+odd for f,e in pairs),"exact guarded reservoir scope")
    gap=2*n
    carried=shift_cut(SHARED,(4,2),gap)
    if odd:
        carried.remove(('H5',3,2+gap))
    width=gap+odd
    weights=list(range(width-1,-1,-1))
    hosts=['H5']*width
    for src,dst in pairs:
        other=width-1-src
        hosts[other]=hosts[dst]=shifts[dst-src]
        weights[dst],weights[other]=weights[other],weights[dst]
    carried.extend((h,4-odd+j,2+w) for j,(h,w) in enumerate(zip(hosts,weights,strict=True)))
    out=exterior(carried,(4+n,2+n),t)
    expected=Counter(h for h,*_ in SHARED)
    expected.update({h:q-1 for h,q in zip(('L2','H5','L6','L7','L5'),(u,v,a,b,t),strict=True)})
    require(Counter(h for h,*_ in out)==expected,"exact nine-corner input compulsory quotas")
    return index(out)


def index(rows):
    top=len(rows)-1
    counts=Counter()
    out=[]
    for h,i,w in sorted(rows,key=lambda p:(p not in {('L3',top,top),('L4',2,1)},p)):
        out.append((h,i,w,counts[h]))
        counts[h]+=1
    return out


def corners(rows,P,Q):
    require(P>=3 and Q>=3 and P%2==Q%2==1,"positive odd paired elevation")
    old=len(rows)-1
    G=(P+Q-2)//2
    z=(Q-3)//2
    remove={('H3',0,old-3),('H1',1,old-2),('H4',old-4,0),('L4',2,1),('L1',old-6,old-4),
            ('L6',old-3,old-6),('L2',old-2,old-1),('L7',old-1,old-5),('L3',old,old)}
    held={h:e for h,i,w,e in rows if (h,i,w) in remove}
    require(len(held)==9 and held['L3']==held['L4']==0,"actual nine-corner source and exact S2 indices")
    blocks=[('LL','L4',2,1),('LL','L6',3,0),('LU','H4',1,5),('UL','H1',4,3),('UU','L7',2,6),
            ('UU','L2',3,2),('UU','L1',6,4),('LU','H3',0,3),('LU','H3',G+2,G+5),('UL','H3',5,2),
            ('UU','L3',0,0),('UU','L3',1,1),('UU','L3',G+6,G+6)]
    for x in range(4,G+2):
        if x<4+z:
            blocks.extend([('LU','H3',x,x+3),('UL','H3',x+3,x)])
        else:
            blocks.extend([('LL','L3',x,x),('UU','L3',x+3,x+3)])
    require(Counter((tag[0],i) for tag,_,i,_ in blocks)==
            Counter([('L',i) for i in range(G+3)]+[('U',i) for i in (*range(G+5),G+6)]) and
            Counter((tag[1],w) for tag,_,_,w in blocks)==
            Counter([('L',w) for w in range(G+2)]+[('U',w) for w in range(G+7)]),"exact generalized corner palettes")
    maximum=old+2*G
    counts=Counter(h for h,*_ in rows)
    carried=[(h,i+G,w+G,e) for h,i,w,e in rows if (h,i,w) not in remove]
    for tag,h,x,y in blocks:
        if h in held:
            e=held.pop(h)
        else:
            e=counts[h]
            counts[h]+=1
        carried.append((h,maximum-x if tag[0]=='U' else x,maximum-y if tag[1]=='U' else y,e))
    require(not held and counts['L3']==P and counts['H3']==Q,"exact corner restoration and quotas")
    return carried


def relocate(rows,shell,G):
    F=len(rows)
    require({('L3',F-1,F-1,0),('L4',2,1,0)}<=set(rows),"exact relocation input anchors")
    counts=Counter(h for h,*_ in rows)
    out=[]
    for h,i,w,e in rows:
        if (h,e)==('L3',0):
            out.append((h,F+2*G-1,F+2*G-1,e))
        elif (h,e)==('L4',0):
            out.append((h,2,1,e))
        else:
            out.append((h,i+G,w+G,e))
    for tag,h,i,w in shell:
        out.append((h,i+(F+G)*(tag[0]=='U'),w+(F+G)*(tag[1]=='U'),counts[h]))
        counts[h]+=1
    return out


def homogeneous_pairing(profile, retained_shells, charge):
    """Fixed named roster. The proof uses general D248 supply outside this roster."""
    left,right=profile[1:3]
    u,v=left[0],right[0]
    j=len(right)
    r=(LOW_LEFT if u<=v else HIGH_LEFT)[(j-3)//2]
    s=3-r
    a,b=len(left)-1-2*r,j-3-2*s
    require(a>=1 and a%2 and b>=0 and b%2==0 and (a-1)//2+b//2==5,"lawful two-pair withholding and exact side counts")
    if v==1 and u==5:
        base=index(exterior(SMALL_FIVE,(7,5),profile[3][0]))
    else:
        base=nine_corner(u,v,v,v,profile[3][0])
    free=[]
    if r in (0,3):
        free=[1 if r==3 else 2]*3
        common=u if r==3 else v
    else:
        lower=1 if u<v else 2
        higher=3-lower
        if (r if higher==1 else s)==1:
            base=corners(base,abs(v-u)+1,abs(v-u)+1)
            free=[lower,higher,lower]
        else:
            half=abs(v-u)//2
            for _ in range(half%2):
                base=relocate(base,retained_shells['12'],12)
            for _ in range((half-3*(half%2))//2):
                base=relocate(base,retained_shells['8'],8)
            free=[higher,lower,higher]
        common=min(u,v)
    for _ in range((common-1)//2):
        base=relocate(base,ALL_SHELL,6)
    named.exact_rows(base,charge,True)
    roles={'L2':f'b:1:{a}','H5':f'b:2:{b}','L6':f'b:2:{b+1}','L7':f'b:2:{b+2}','L5':'b:3:0'}
    next_index={1:a+1,2:b+3}
    for pair,side in zip(PAIRS,free,strict=True):
        for h in pair:
            roles[h]=f'b:{side}:{next_index[side]}'
            next_index[side]+=1
    require(next_index=={1:len(left),2:len(right)},"all actual core names used")
    return base,roles,(a,b)


def two_unequal(profile,charge):
    u=profile[1][0]
    v,a,b,p,q=profile[2]
    require(len(profile[1])==16 and v>=a>=b>=u+4 and min(p,q)>=u+4,"high right pair and guarded compulsory source")
    base=nine_corner(u,v,a,b,profile[3][0])
    try:
        corners([(h,i,w,1 if (h,e)==('L4',0) else e) for h,i,w,e in base],p-u+1,q-u+1)
    except ValueError as error:
        require(str(error)=="actual nine-corner source and exact S2 indices","known missing designated anchor rejected")
    else:
        raise ValueError("wrong designated anchor accepted")
    base=corners(base,p-u+1,q-u+1)
    for _ in range((u-1)//2):
        base=relocate(base,ALL_SHELL,6)
    named.exact_rows(base,charge,True)
    names={'L2':'b:1:11','L1':'b:1:12','H1':'b:1:13','L4':'b:1:14','H4':'b:1:15',
           'H5':'b:2:0','L6':'b:2:1','L7':'b:2:2','L3':'b:2:3','H3':'b:2:4','L5':'b:3:0'}
    return base,names,(11,0)
