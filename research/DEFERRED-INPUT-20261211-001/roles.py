"""Count root assignments for small physical prefixes. No seed roles are input.

For the counting cross-check use the order only to orient the actual fresh
names. The proof of unique introduction identifies these orientations with
those recoverable from the unordered pattern. No candidate is stored from
one prefix to the next. The independent reader checks unordered sets.
"""
from itertools import permutations
import json

SEEDS = [('H',0,0),('V',1,0),('A',1,5),('G0',1,5),('G1',2,14)]
STEPS = dict(H=(1,0),V=(0,1),A=(1,3),B=(1,9),G0=(3,15),G1=(3,21),
             P0=(0,1),P1=(0,1),Q0=(0,1),Q1=(0,1),R0=(1,-5),R1=(1,-7))
BOTH = {frozenset(key.split()): out for key,out in [
    ('V A','B'),('V B','A'),('G0 V','P0'),('G1 V','P1'),
    ('B P0','Q0'),('A P1','Q1'),('Q0 G0','R0'),('Q1 G1','R1'),
    ('R0 H','V'),('R1 H','V')]}

def check(writes, a, b, e, roots):
    made = dict(zip(roots,SEEDS))
    reserved = set(SEEDS)
    pending = {}
    for u,v,t in writes:
        if a in (u,v):
            private = u if v == a else v
            if private not in pending:
                return False
            made[t] = pending.pop(private)
            continue
        if e in (u,v):
            c = u if v == e else v
            if c not in made:
                return False
            k,i,j = made[c]
            p,q = STEPS[k]
            target = k,i+p,j+q
        else:
            if u not in made or v not in made:
                return False
            c,i,j = made[u]
            f,l,m = made[v]
            g = BOTH.get(frozenset([c,f]))
            if (i,j)!=(l,m) or g is None:
                return False
            target = g,i,j
        if target in reserved or min(target[1:]) < 0:
            return False
        reserved.add(target)
        pending[t] = target
    return True

def assignments(rows):
    common = set.intersection(*(set(row) for row in rows[:6]))
    assert len(common)==2
    thirds = set.union(*(set(row) for row in rows[:6]))-common
    assert len(thirds)==6
    return [(a,b,e,*roots) for a,b in permutations(sorted(common))
            for e,*roots in permutations(sorted(thirds))
            if check(rows[6:],a,b,e,roots)]

def history(early_h=False,reverse=False):
    # Letters are only for making a test case. Only raw integer triples go to the check.
    a,b,h,v,s,g,l,e=range(1,9)
    rows=[(a,b,c) for c in (h,v,s,g,l,e)]
    def add(u,v):
        x = len(rows)+3
        rows.append((u,v,x))
        return x
    def meet(u,v):
        return add(add(u,v),a)
    def chain(c,n):
        for _ in range(n):
            c=meet(c,e)
        return c
    if early_h:
        h=chain(h,2)
    v=chain(v,5)
    if reverse:
        p=meet(v,g)
        x=meet(s,v)
    else:
        x=meet(v,s)
        p=meet(g,v)
    r=meet(g,meet(x,p))
    r=chain(r,1)
    if not early_h:
        h=chain(h,2)
    d=add(h,r)
    add(d,a)
    return rows

def run():
    data=[]
    for early in (False,True):
        for rev in (False,True):
            rows=history(early,rev)
            seen=set()
            for u,v,w in rows:
                if seen:
                    assert u in seen and v in seen
                assert w not in seen and len({u,v,w})==3
                seen.update([u,v,w])
            parts=[assignments(rows[:k]) for k in range(6,len(rows)+1)]
            assert all(set(y)<=set(x) for x,y in zip(parts,parts[1:]))
            counts=list(map(len,parts))
            assert len(rows)==32 and counts.index(1)+6==31
            assert parts[-1]==[(1,2,8,3,4,5,6,7)]
            data.append(dict(early_H=early,reverse_meetings=rev,from_six_to_32=counts,
                             before_claim=parts[-3],after_claim=parts[-2],knots=rows))
    return data
if __name__=='__main__':
    print(json.dumps(run(),indent=1))
