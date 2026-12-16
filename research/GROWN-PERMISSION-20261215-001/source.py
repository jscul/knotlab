"""The earlier questions, a control outside the six, and explicit living-name lists."""
import sys
import json
from itertools import combinations, product
from collections import Counter
from math import comb

A = (41,42,43,44)
B = tuple(range(51,57))
C = tuple(range(57,63))
p = (43,44)
q = (54,55)
choices = {'AB':(41,51), 'AA':(41,42), 'BB':(52,53)}
prefix = [(1,2),(3,9),(4,10),(5,11),(6,12),(7,8),(13,14),(39,40)]
suffix = [(63,64),(65,66),(69,70),(67,71)]
test = (75,81)

def bit(a):
    return 1 << a

def mask(places):
    return sum(bit(a) for a in places)

def words(places):
    # The integers are merely sets of names having letter one.
    out=[0]
    for a in places:
        out += [x|bit(a) for x in out]
    return out

def mixed(w,S):
    return (w&S) not in (0,S)

def old_table():
    return {w for w in words(A+B) if w.bit_count()%2 and mixed(w,mask(A)) and mixed(w,mask(B))}

def at_choice(uv):
    # Proven 14-name predicates. An independent replay starts from the rule itself.
    L=tuple(a for a in A+B+C if a not in uv)
    X,Y,Z=mask(L)&mask(A),mask(L)&mask(B),mask(C)
    i=len(set(uv)&set(A))
    def keep(w):
        even=(w&Z).bit_count()%2==0
        return (w.bit_count()%2==0 and mixed(w,Z)
                and (mixed(w,X) or (i==2 and even))
                and (mixed(w,Y) or (i==0 and even)))
    return L,{w for w in words(L) if keep(w)}

def slices(m,pair):
    v=mask(pair)
    # Index by the complete exterior. Store the response parity on the fresh six.
    return {w&~v:1-(w&v).bit_count()%2 for w in m if w^v in m}

def outside(Z,pair):
    # One outside payment. At fixed U parity, accept two opposite orientations
    # of one payer parity, hence a mixed issue of the complementary parity.
    v=mask(pair)
    return sorted({t for z,t in Z.items() if Z.get(z^v)==t})

def check_offer(H,birth,names):
    # A name exchange on the old table differs from flipping both bits.
    u,v=map(bit,birth)
    invariant=all((w^u^v) in H for w in H if bool(w&u)!=bool(w&v))
    assert any(w^u^v in H for w in H)
    available={*range(1,9)}
    for i,(a,b) in enumerate(prefix+[birth,p]+suffix):
        assert a!=b and {a,b}<=available
        available-={a,b}
        available.update(range(9+6*i,15+6*i))
        if i==8:assert available==set(names)|set(range(15,39))|set(range(45,51))
        if i>=12:assert set(test)<=available
    assert len(available)==64
    return invariant

def evaluate(label,H):
    u=choices[label]
    names,M=at_choice(u)
    swap=check_offer(H,u,names)
    x,b,c=43,56,57
    P,Q=mask((x,b)),mask((x,c))
    wit=next((w for w in sorted(M) if w^P in M and w^Q in M and w^P^Q not in M),None)
    X=slices(M,p)
    def summary(Z):
        n=dict(Counter(Z.values()))
        return dict(even_exteriors=n.get(0,0),odd_exteriors=n.get(1,0),
                    local_missing_after=30*n.get(0,0)+32*n.get(1,0))
    # A negative control using separate settings instead of the same exterior.
    separate=all(any(w&mask(p)==a for w in M) for a in (0,mask(p)))
    triples=list(product(p,sorted(set(B)-set(u)),C))
    verdicts=[]
    for a,j,k in triples:
        r,s=mask((a,j)),mask((a,k))
        verdicts.append(any(w^r in M and w^s in M and w^r^s not in M for w in M))
    assert set(verdicts)=={wit is not None}
    assert separate and X and slices(M,q)
    return dict(pair=u,swap=swap,missing=len(M),I_example=None if wit is None else
                [a for a in names if wit&bit(a)],I_checked=len(triples),separate=separate,
                A_parents=summary(X),B_parents=summary(slices(M,q)),
                outside_BB=outside(X,q),outside_AB=outside(X,(42,56)) if 42 in names else None)

def main():
    old=old_table()
    all_pairs=Counter(''.join('A' if i in A else 'B' for i in uv)
                      for uv in combinations(tuple(a for a in A+B if a not in p),2))
    assert sum(all_pairs.values())==comb(8,2)
    rows={t:evaluate(t,old) for t in (['AB'] if '--pilot' in sys.argv else choices)}
    print(json.dumps(dict(counts=all_pairs,rows=rows),indent=2))

if __name__=='__main__':
    main()
