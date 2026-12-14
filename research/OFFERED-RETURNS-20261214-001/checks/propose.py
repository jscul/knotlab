"""Optional proposer only. Integer checks are separate."""
import argparse
from pathlib import Path
from math import comb
from fractions import Fraction as F
import json
import numpy as np
from scipy.optimize import linprog

DIR = Path(__file__).resolve().parent


def solve(data, factor, limit, small):
    names = ["C","T"] + [f"{tag}{s}" for tag,start in zip("UAVB",(2,2,10,10))
                     for s in range(start,limit+4,2)]
    intact = {(n,k):rows for n,k,rows in json.loads((DIR.parent/"sizes"/"intact20.json").read_text()) if rows and n<=small}
    names += [("R" if k else "F")+str(n) for n,k in intact]
    zero = np.zeros(len(names))
    val = dict(zip(names,np.eye(len(names))))
    C = val["C"]
    def u(s):
        return val["U"+str(s)]
    def v(s):
        return val.get("V"+str(s),zero)
    def a(s):
        return val["A"+str(s)] if s<limit else C*s
    def b(s):
        return val.get("B"+str(s),zero) if s<limit else C*(s-8)
    M = []
    for i in range(2,limit,2):
        M.extend([C*i-a(i),a(i)-u(i)])
        for j in range(2,i//2+1,2):
            M.append(a(i)-a(j)-a(i-j))
        if i < limit:
            M.append((i+8)*u(i)-i*a(i+4))
        if i <= 8:
            continue
        M.extend([C*(i-8)-b(i),b(i)-v(i)])
        for j in range(8,i,2):
            M.append(b(i)-b(j)-a(i-j))
        if i < limit:
            M.append(comb(i,2)*v(i)-comb(i-6,2)*b(i+4))
    def f(n):
        return val.get("F"+str(n),u(n))
    def r(n):
        return val.get("R"+str(n),v(n))
    for n,k in intact:
        M.append((v(n)-r(n)) if k else (u(n)-f(n)))
    def opening(old,new,ext):
        if new==6:
            return zero
        c=new or old
        def rebate(s):
            return 1 if c<=8 else 1-(4-30/(c-1))/(s+c)
        return (r(c) if not new else v(c)) + sum((rebate(q)*u(q) for q in ext),zero)+(rebate(old)*f(old) if new and old else zero)
    offers = set()
    for s,inside,rows in json.loads((DIR.parent/"sizes"/"through20.json").read_text()):
        if s>small:
            continue
        special={str(schedule) for schedule in intact.get((s,inside),[])}
        for schedule in rows:
            cost = zero
            for (loss,old,new,ext),n in schedule:
                base = sum((u(q) for q in ext),zero)
                cont = zero if old==6 else base+((v(old)+f(new)) if new else r(old))
                start = opening(old,new,ext)
                if loss and new!=6:
                    key=(new,old,tuple(ext))
                    if key not in offers:
                        M.append(val["T"]*factor-start)
                        offers.add(key)
                cost = cost + n*(cont+loss*start/factor)
            narrow=str(schedule) in special
            if inside:
                M.append(comb(s,2)*(r(s) if narrow else v(s))-cost)
            else:
                M.append(comb(s,2)*(1+8/s)*(f(s) if narrow else u(s))-cost)
    prices = []
    for i,item in enumerate(json.loads((DIR/"price.json").read_text())):
        c,ext=data["sources"][i]
        if c+sum(ext)-4<=small:
            prices.append(zero)
            continue
        if item["bound"] is None or float(F(item["bound"]))>=factor:
            M.append(val["T"]*factor - opening(0,c,ext))
            prices.append(val["T"])
        else:
            prices.append(val["T"]*float(F(item["bound"]))/factor)
    def cost(outcomes):
        bill = zero
        for idx,inside,ext,count in outcomes:
            future = zero if inside == 6 else v(inside)+sum((u(m) for m in ext),zero)
            extra = prices[idx] if idx != -1 and not (inside == 6 and len(ext)==1) else zero
            bill = bill+count*(future+extra)
        return bill
    for row in data["tables"]:
        s = row["size"]
        if s<=small:
            continue
        M.append((s+8)*(s-1)*u(s)-2*cost(row["exterior"]))
        for _,outcomes in row["old"]:
            M.append(comb(s,2)*v(s)-cost(outcomes))
    out = linprog(np.ones(len(names)),A_ub=-np.array(M),b_ub=-np.ones(len(M)),method="highs")
    if not out.success:
        return {"proposal":out.message}
    return {"ratio_percent":round(100*factor),"limit":limit,"small":small,
            "values":{x:round(y*10**7) for x,y in zip(names,out.x) if y}}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ratio",type=int,default=99)
    p.add_argument("--limit",type=int,default=36)
    p.add_argument("--small",type=int,default=18,choices=(16,18,20))
    args=p.parse_args()
    assert args.limit==36 and args.ratio>0
    print(json.dumps(solve(json.loads((DIR/"rows.json").read_text()),args.ratio/100,args.limit,args.small),indent=2))
