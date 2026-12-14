"""Check the signed inequalities over exact rationals. No numerical solver needed."""
from fractions import Fraction as F
from math import comb
from collections import Counter
from bill import HERE, bill, opening, price, read, schedules


def verify_small():
    table = read(HERE/"price18.json")
    h = {x:F(y) for x,y in table["values"].items()}
    assert (table["small"],table["limit"],table["ratio_percent"]) == (18,36,99)
    rho=F(99,100)
    assert min(h.values())>0
    u = lambda q: price(h,"U",q)
    v = lambda q: price(h,"V",q)
    a = lambda q: h[f"A{q}"] if q<36 else h["C"]*q
    b = lambda q: h[f"B{q}"] if 8<q<36 else h["C"]*(q-8)
    for s in range(2,36,2):
        assert u(s)<=a(s)<=s*h["C"]
        assert all(a(s)>=a(i)+a(s-i) for i in range(2,s,2))
        assert (s+8)*u(s)>=s*a(s+4)
        if s>8:
            assert v(s)<=b(s)<=(s-8)*h["C"]
            assert all(b(s)>=b(i)+a(s-i) for i in range(8,s,2))
            assert comb(s,2)*v(s)>=comb(s-6,2)*b(s+4)
    counts = Counter()
    for tag,index,row in schedules(18):
        k,s=tag[0],int(tag[1:])
        assert (k in "UV") or h[tag]<=price(h,"U" if k=="F" else "V",s)
        assert bill(h,rho,tag,row,h["T"])<=h[tag], (tag,index)
        counts[k]+=1
    print("small row counts",dict(counts))
    # Larger catalogue prices. The four early 14s are paid by the small rows.
    data=read(HERE/"rows.json")
    discounts=read(HERE/"price.json")
    fee={}
    for i,((s,ext),item) in enumerate(zip(data["sources"],discounts,strict=True)):
        assert item["type"]==i
        if s+sum(ext)-4<=18:
            continue
        if item["bound"] is None:
            assert opening(h,0,s,ext)<=rho*h["T"]
            fee[i]=h["T"]
        else:
            fee[i]=F(item["bound"])*h["T"]/rho
        assert 0<fee[i]<=h["T"]
    seen=set()
    counts=Counter()
    for row in data["tables"]:
        s=row["size"]
        if s<=18:
            continue
        for old,events in [([],row["exterior"]),*row["old"]]:
            assert sum(e[-1] for e in events)==comb(s-len(old),2)
            debit=0
            for target,c,ext,n in events:
                assert c+sum(ext)==s+4 and bool(c)==bool(old)
                if target>=0:
                    seen.add(target)
                added=fee[target] if target>=0 and not (c==6 and len(ext)==1) else 0
                debit+=n*(added+(0 if c==6 else v(c)+sum(map(u,ext))))
            if old:
                assert comb(s,2)*v(s)>=debit
            else:
                assert (s+8)*(s-1)*u(s)>=2*debit
            counts["protected" if old else "exterior"]+=1
    assert seen==set(fee) and len(seen)==108
    print("larger tables",dict(counts),"maximum price",max(fee.values())/h["T"])


def verify_obstruction():
    d=read(HERE/"obstruction.json")
    values=d["integer"]
    assert d["width"]==20 and d["extension"]==4
    assert all(n>0 for n in values.values()) and set(values)==set(d["tests"])
    selected={(tag,test[1]) for tag,test in d["tests"].items() if test[0]=="row"}
    book={(g,i):r for g,i,r in schedules(20) if (g,i) in selected}
    assert set(book)==selected
    for tag, index, row in schedules(20):
        if tag[0] in "FR":
            # Any two of the extra six must leave a single part.
            assert sum(k for (loss,old,new,rest),k in row if not rest and not old*new)>=15
    def apply(tag,values,rho):
        test=d["tests"][tag]
        n=int(tag[1:])
        kind=test[0]
        if kind=="row":
            y=bill(values,rho,tag,book[tag,test[1]])
        elif kind=="ordinary":
            assert test[1]==("F" if tag[0]=="U" else "R")+tag[1:]
            y=values[test[1]]
        else:
            sizes=test[1].copy()
            assert sum(sizes)==n+4 and n in (2,4,22,24)
            assert min(sizes)>=2 and all(s%2==0 for s in sizes)
            if kind=="exterior":
                assert tag[0]=="U" and max(sizes)>=6
                y=F(n,n+8)*sum(values[f"U{s}"] for s in sizes)
            else:
                assert kind=="internal" and tag[0]=="V" and test[2]>=8
                sizes.remove(test[2])
                y=F(comb(n-6,2),comb(n,2))*(price(values,"V",test[2])+sum(values[f"U{s}"] for s in sizes))
        return y
    ratios={g:F(apply(g,values,F(1)),values[g]) for g in values}
    assert min(ratios.values())==F(194076161,188847600)
    # A diagnostic for slack. The matrix is nonnegative, so floors only decrease.
    x=values
    for _ in range(4):
        x={g:int(apply(g,x,F(11,10))) for g in values}
    assert min(F(x[g],values[g]) for g in values)==F(104855383,104377856)
    print("four applications at 110 percent",min(F(x[g],values[g]) for g in values))
    print("width 20 test",len(ratios),"coordinates, minimum ratio",min(ratios.values()))


if __name__ == "__main__":
    verify_small()
    verify_obstruction()
