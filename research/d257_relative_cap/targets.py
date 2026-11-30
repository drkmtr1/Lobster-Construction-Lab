"""Freeze named D257 original geometries without importing the row constructors."""

from research.d242_binary_interior_kernel.originals import identity, original


PAIRS=(("L1","H1"),("L2","H2"),("L4","H4"),("L5","H5"),("L6","H6"),("L7","H7"))
A=("H4","L1","H5","L2","H6","L4","H7","L5")
B={"L1":5,"L2":5,"L4":3,"L5":5,"L6":7,"L7":9,"H1":1,"H2":5,"H4":7,"H5":1,"H6":23,"H7":1}
ADJ=((),("H4",),("L2","L4"),("L2","H2","L4"),("L1","L2","L4","L5"),
     ("L1","L2","L4","H4","L5"),("L1","H1","L2","L4","L5","H5"),
     ("L1","L2","H2","L4","H4","L5","H6"),("L1","H1","L2","L4","H4","L5","L6","L7"))


def fixture(key,mode,k,u,v,left_quota,p,t,*,gap=2,mask=0,restore=0,high_core=False):
    slots={h:v for pair in PAIRS for h in pair}
    if mode=="whole-three":
        slots.update({h:v+gap for pair in PAIRS[:3] for h in pair})
    elif mode=="shell":
        slots.update({h:v+gap for h in ADJ[k]})
    elif mode=="sparse":
        slots.update({h:v+4+2*(r%3) for r,h in enumerate(A[:k])})
    elif mode=="threshold":
        slots={h:v+base-1 for h,base in B.items()}
        slots["H5"]+=2
        slots["H7"]+=4
        if u>v:
            slots["L1"]+=2
    else:
        raise ValueError("unregistered fixed operand")
    slots["H3"]=u
    left=["H3"]
    right=[]
    for index,pair in enumerate(PAIRS):
        (left if mask>>index&1 else right).extend(pair)
    core_right=[3]*8+[1] if high_core else [1]*9
    profile=[[p],[slots[h] for h in left]+[left_quota],
             [slots[h] for h in right]+core_right+[restore]*8*bool(restore),[t]]
    return {"id":key,"mode":mode,"k":k,"u":u,"v":v,"gap":gap,"mask":mask,"restore":restore,
            "high_core":high_core,"cap_hosts":[left,right],"cap_quotas":slots,"profile":profile,
            "identities":[identity(original(profile)),identity(original(profile[::-1]))]}


def controls():
    specs=[
        fixture("adjacent-0","shell",0,7,3,5,3,5),
        fixture("adjacent-1","shell",1,1,3,7,5,3),
        fixture("adjacent-2-adaptive-E10","shell",2,3,1,1,7,3,high_core=True),
        fixture("adjacent-3","shell",3,3,5,5,5,7),
        fixture("adjacent-4-repeated","shell",4,5,1,7,3,5,gap=4),
        fixture("adjacent-5-split","shell",5,1,1,5,3,7,mask=0b001100),
        fixture("adjacent-6-physical-pure-three","whole-three",6,1,1,5,7,5,mask=0b111000),
        fixture("adjacent-7","shell",7,1,1,7,3,5),
        fixture("adjacent-8","shell",8,5,3,9,3,7),
        fixture("sparse-3-relative","sparse",3,3,5,5,7,3),
        fixture("sparse-6","sparse",6,1,1,7,3,5),
        fixture("sparse-8-spur-split","sparse",8,3,1,9,5,7,mask=1),
        fixture("threshold-relative","threshold",0,1,3,5,3,7),
        fixture("threshold-spur","threshold",0,5,1,7,7,3),
        fixture("restore-P1","shell",4,3,1,5,5,3,restore=1),
        fixture("restore-P3","sparse",5,1,1,5,5,7,restore=3),
    ]
    return {"schema":"lcl.d257.fixed-targets.v1","controls":specs}
