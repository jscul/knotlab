"""Propose a lower obstruction. Check the returned integers with verify.py."""
import argparse
from collections import defaultdict
import json
from math import comb
import numpy as np
from bill import bill, schedules


def partitions(s,k=2):
    if not s:
        yield ()
    for a in range(k,s+1,2):
        for t in partitions(s-a,a):
            yield (a,*t)


def produce(width, extension, steps):
    docs=list(schedules(width))
    limit=max(24,width+extension)
    tags = [f"{k}{s}" for k,start in (("U",2),("V",10)) for s in range(start,limit+1,2)]
    tags += sorted({k for k,_,_ in docs if k[0] in "FR"})
    val=dict(zip(tags,np.eye(len(tags))))
    mats=defaultdict(list)
    labels=defaultdict(list)

    def add(tag, label, row):
        mats[tag].append(row)
        labels[tag].append(label)
    for tag in tags:
        if tag[0] in "FR":
            add(("U" if tag[0]=="F" else "V")+tag[1:],["ordinary",tag],val[tag])
    for tag,idx,data in docs:
        add(tag,["row",idx],np.array(bill(val,1.0,tag,data),dtype=float))
    for s in (2,4,*range(width+2,width+extension+1,2)):
        for cut in partitions(s+4):
            if max(cut)>limit or max(cut)<6:
                continue
            raw=sum(val[f"U{i}"] for i in cut)
            add(f"U{s}",["exterior",cut],raw*(s/(s+8)))
            if s<=8:
                continue
            for c in set(cut):
                if c>=8:
                    add(f"V{s}",["internal",cut,c],
                        (raw-val[f"U{c}"]+val.get(f"V{c}",0))*(comb(s-6,2)/comb(s,2)))

    mats={t:np.array(table) for t,table in mats.items()}
    x=np.array([1.0 if t in mats else 0.0 for t in tags])
    for _ in range(steps):
        y=np.array([max(mats[t]@x) if t in mats else 0 for t in tags])
        x=(x+y)/2
        x=x/max(x)
    low,rule={},{}
    for t,v in zip(tags,x):
        low[t]=round(v*10**9)
        if low[t]:
            rule[t]=labels[t][int(np.argmax(mats[t]@x))]
    return {"width":width,"extension":extension,"integer":low,"tests":rule,
            "estimated_min":min(float(np.max(mats[t]@x)/v) for t,v in zip(tags,x) if low[t])}


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--width",type=int,default=20)
    p.add_argument("--extension",type=int,default=4)
    p.add_argument("--steps",type=int,default=250)
    args=p.parse_args()
    print(json.dumps(produce(args.width,args.extension,args.steps),indent=2))
