"""Small parity and binomial-count check independent of the physical replay."""

import json
from itertools import combinations_with_replacement, product
from math import comb, prod


SIZES={"plain":(6,), "once":(4,6), "old":(2,6,6), "cross":(3,5,6), "receipt":(4,4,6)}
STEPS={"plain":0,"once":1,"old":2,"cross":2,"receipt":2}


def original(form, word):
    return (sum(word)+STEPS[form])%2


def local(form,w):
    m=[0<x<n for x,n in zip(w,SIZES[form])]
    if form=="plain":
        return m[0]
    if form=="once":
        return m[1] and (m[0] or w[1]%2==0)
    if form=="old":
        return m[1] and m[2] and (m[0] or w[1]%2==0 or w[2]%2==0)
    if form=="cross":
        return m[1] and m[2] and (m[0] or original(form,w)==1)
    assert form=="receipt"
    return m[2] and (m[1] or w[2]%2==0) and (m[0] or (w[1]+w[2])%2==1)


def counts(sizes):
    return product(*(range(n+1) for n in sizes))


def flip(sizes,choose,test):
    other=list(sizes)
    for i in choose:
        other[i]-=1
    for w in counts(other):
        for bits in product((0,1),repeat=len(choose)):
            left,right=list(w),list(w)
            for i,b in zip(choose,bits):
                left[i]+=b
                right[i]+=1-b
            if test(left) and test(right):
                return True
    return False


def check(form):
    sizes=SIZES[form]
    indices=range(len(sizes))
    for i in indices:
        reduced=list(sizes)
        reduced[i]-=1
        def derivative(w):
            a=list(w)
            a[i]+=1
            return local(form,w) and local(form,a)
        assert all(flip(reduced,(j,),derivative) for j in indices)
    for i,j in combinations_with_replacement(indices,2):
        assert flip(sizes,(i,j),lambda w:local(form,w) and original(form,w)==0)
        reduced=list(sizes)+[6]
        reduced[i]-=1
        reduced[j]-=1
        def paid(w):
            if w[-1] in (0,6):
                return False
            for a in (0,1):
                old=list(w[:-1])
                old[i]+=a
                old[j]+=(a+1+w[-1])%2
                if not local(form,old):
                    return False
            return True
        assert all(flip(reduced,(k,),paid) for k,n in enumerate(reduced) if n)
        assert any(paid(w) and (sum(w)+1+STEPS[form])%2==0 for w in counts(reduced))
    table=[0,0]
    odd=[[0,0] for _ in sizes]
    zero=[[0,0] for _ in sizes]
    for w in counts(sizes):
        if not local(form,w):
            continue
        p=original(form,w)
        mass=prod(comb(n,x) for n,x in zip(sizes,w))
        table[p]+=mass
        for i,x in enumerate(w):
            odd[i][p]+=mass*(x%2)
            zero[i][p]+=mass*(x==0)
    return table, odd, zero


def main():
    data={form:check(form) for form in SIZES}
    answer={}
    for shape in ("twins","old","cross","receipt"):
        arms=["plain","once","once"] if shape=="twins" else ["plain","plain",shape]
        marks=[]
        for j,form in enumerate(arms):
            for i,group in enumerate(SIZES[form]):
                marginal=[]
                for field in (1,2):
                    marginal.append(sum(data[form][field][i][int(j==k)]*
                        prod(data[f][0][int(k==l)] for l,f in enumerate(arms) if l!=j) for k in range(3)))
                marks.append([group,*marginal])
        total=sum(prod(data[f][0][int(k==l)] for l,f in enumerate(arms)) for k in range(3))
        answer[shape]={"full":total,"group_size_odd_and_fixed_zero_counts":marks}
    print(json.dumps({"local_counts":{k:v[0] for k,v in data.items()},"tables":answer},indent=2))


if __name__=="__main__":
    main()
