"""Price a saved collection of actual services with exact rational arithmetic."""
import argparse
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
import json
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]


class Prices:
    def __init__(self, path, named_ends=None, arm_rates=False):
        blob = path.read_bytes()
        self.digest = sha256(blob).hexdigest()
        self.h = {k:int(v) for k,v in (line.split() for line in blob.decode().splitlines())}
        assert min(self.h.values()) > 0
        self.rho = F(self.h["rho"],1000)
        self.cap = self.h["T"]
        self.ending = named_ends or {}
        self.arm_rates = arm_rates

    def base(self,s,inside):
        if inside and s <= 8:
            return 0
        if s>=36:
            return self.h["C"]*(s-8*inside)
        return self.h[("V" if inside else "U")+str(s)]

    def discount(self,c,s):
        excess = 6*c-48 if self.arm_rates else 4*c-34
        return 1-F(max(excess,0),(c-1)*(s+c))

    def initial(self,c,ext):
        if c == 6:
            return 0
        return self.base(c,True)+sum(self.discount(c,s)*self.base(s,False) for s in ext)

    def table(self, row):
        plans = row["plans"]
        @cache
        def value(i):
            size,inside,events = plans[i]
            base = self.base(size,inside)
            if not events:
                return base
            bill = F(0)
            for n,keep,award in events:
                cost = sum(value(k) for k in keep)
                if award:
                    c,ext = award
                    if c == -1:
                        cost += self.cap
                    else:
                        cost += min(self.cap,self.initial(c,ext)/self.rho)
                bill += n*cost
            assert sum(n for n,_,_ in events) == comb(size-6*inside,2)
            denom = comb(size,2) if inside else (size+8)*(size-1)//2
            return min(base,bill/denom)

        prices = {}
        for pair,n,t,charges,start in row["events"]:
            if t<0:
                continue
            [(c,_,_)] = [x for x in start if x[1]]
            def factor(s):
                base = self.discount(c,s)
                if str(t) not in self.ending:
                    return base
                record = self.ending[str(t)]
                assert [c,s]==[record["own"],record["exterior"]]
                return min(base,F(record["exterior_factor"]))
            opening = F(0) if c==6 else sum(value(i)*(1 if inside else factor(s)) for s,inside,i in start)
            price = opening/self.rho
            prices[t] = min(prices.get(t,price),price)
        assert all(0 < x <= self.cap for x in prices.values())
        rows = []
        for j,w in enumerate(row["old"]):
            debit = F(0)
            count = 0
            for pair,n,t,charges,start in row["events"]:
                if charges[j] is None:
                    continue
                count += n
                can_pay,keep = charges[j]
                debit += n*(sum(value(k) for k in keep)+(prices[t] if can_pay else 0))
            assert count == comb(26-len(w),2)
            budget = 325*self.base(26,True) if w else 425*self.base(26,False)
            rows.append({"receipt":w,"ratio":str(debit/budget),"decimal":round(float(debit/budget),8),
                         "required_price":str(debit/(325 if w else 425))})
        return {"table":row["table"],"prices":{t:str(v) for t,v in prices.items()},
                "cap_fractions":{t:round(float(v/self.cap),8) for t,v in prices.items()},"rows":rows}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plans",type=Path,nargs="+")
    p.add_argument("--prices",type=Path,default=STUDY/"price/prices.txt")
    p.add_argument("--named-ends",type=Path)
    p.add_argument("--arm-rates",action="store_true")
    p.add_argument("--require-pass",action="store_true")
    a=p.parse_args()
    schedule=Prices(a.prices,json.loads(a.named_ends.read_text()) if a.named_ends else None,a.arm_rates)
    tables=[schedule.table(json.loads(x.read_text())) for x in a.plans]
    print(json.dumps({"prices_sha256":schedule.digest,"named_ends":bool(a.named_ends),
                      "arm_rates":a.arm_rates,"tables":tables},indent=2))
    if a.require_pass:
        assert len(tables)==4
        assert {t["table"]:len(t["rows"]) for t in tables} == {134:4,139:5,142:4,146:4}
        all_types = [n for t in tables for n in t["prices"]]
        assert sorted(all_types)==list(range(134,150))
        assert all(F(line["ratio"])<=1 for table in tables for line in table["rows"])
