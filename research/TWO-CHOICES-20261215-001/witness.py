"""Replay a three-payment witness by complete old letters and physical projection."""
from itertools import product
from functools import lru_cache

history=((1,2),(3,4),(5,9))
q,p,other=(6,7),(10,15),(11,12)

@lru_cache(None)
def missing(k,ones):
    if not k:
        assert ones<=set(range(1,9))
        return len(ones) in (2,4,6)
    issued=set(range(3+6*k,9+6*k))
    previous=ones-issued
    a,b=history[k-1]
    assert not ones.intersection((a,b))
    return all(missing(k-1,previous|f) for f in (set(),{a},{b},{a,b})
               if (len(f)+len(ones&issued))%2 or len(f)+len(ones&issued) in (0,8))

def letters(ab,t):
    return {u for u,x in zip(ab,t) if x}

def inspect(left,fixed,rows):
    assert not set(left+p).intersection(fixed)
    return ''.join(str(int(missing(3,frozenset(fixed|letters(left,a)|letters(p,b)))))
                   for a,b in rows)

def check():
    same=[(0,0),(1,1)]
    flip=[(0,1),(1,0)]
    for i,(x,y) in enumerate(product(range(2),repeat=2)):
        z=({8} if x else set()) | {11,12,16,21}
        if y:z.add(17)
        if x==y:z.add(22)
        mask=inspect(q,z,product(same,same))
        assert mask=='1'*i+'0'+'1'*(3-i)
        print('missing all except',x,y,'exterior ones',sorted(z),'mask',mask)
    for left,z,rows in [(q,{11,12,16,21},product(flip,same)),(other,{6,13,16,21,22},product(same,same))]:
        mask=inspect(left,z,rows)
        assert mask=='1111'
        print('first parents',left,'second',p,'exterior ones',sorted(z),'mask',mask)
if __name__=='__main__':
    check()
