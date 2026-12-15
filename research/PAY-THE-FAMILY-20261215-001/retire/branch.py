"""Independent physical replay of a return with two or three fresh copies."""
import argparse
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'KEPT-CHANGES-20261214-001/code'))
import law3 as law


def plan(m):
    tape, changes, joins, watches, targets = [], {}, {}, {}, []

    def pay(a,b):
        tape.append((a,b))
        return law.six(len(tape))

    for a,b in [(1,2),(3,9),(4,10),(5,11),(6,12),(7,8)]:
        s = pay(a,b)
    a,b,t = pay(*s[:2]),pay(*s[2:4]),s[4:]
    w = pay(a[0],b[0])
    joins[len(tape)] = t+a+b
    watches[len(tape)] = (t[0],a[5])
    changes[len(tape)] = b[4:]
    pay(a[1],w[0])
    q = pay(a[2],w[1])
    h = pay(a[3],b[1])
    targets.append((9,len(tape)))
    watches[len(tape)] = (a[4],q[2])
    changes[len(tape)] = q[:2]
    y = b
    previous = len(tape)

    def private(a,b):
        nonlocal y,h,previous
        issue = pay(a,b)
        pay(y[2],h[0])
        h1 = pay(y[3],w[4] if len(tape)+1==12+3*(9*m-6) else h[1])
        targets.append((previous,len(tape)))
        previous = len(tape)
        watches[previous] = (y[4],q[2])
        changes[previous] = q[:2]
        y,h=h,h1
        return issue

    leaves = [private(*w[2:4])]
    while len(leaves)<m:
        d = leaves.pop(0)
        u = private(*d[:2])
        leaves.extend([private(*d[2:4]),private(*d[4:])])
        i,k = private(*u[:2]),private(*u[2:4])
        private(i[0],k[0])
        private(u[4],i[1])
    arms = [(e[4:],private(*e[:2]),private(*e[2:4])) for e in leaves]
    for t,a,b in arms:
        pay(a[0],b[0])
        joins[len(tape)] = t+a+b
        targets.append((previous,len(tape)))
        watches[len(tape)] = (t[0],a[5])
    assert len(tape)-9==28*m-15
    return tape,changes,joins,watches,targets


def home(parts,u):
    return next(p for p in parts if u in p.varof)


def meets(parts,pair):
    a,b = pair
    p = home(parts,a)
    return b in p.varof and law.meets(p,a,b)


def advance(parts,pair,n):
    assert meets(parts,pair),(n,pair,'refusal')
    p = home(parts,pair[0])
    return tuple(q for q in parts if q is not p)+tuple(law.birth(p,*pair,law.six(n)))


def full_check(p,seq):
    assert set(seq)==set(p.names) and len(seq)==14
    count=0
    for word in range(1<<14):
        x = {v:(word>>i)&1 for i,v in enumerate(seq)}
        ok = word.bit_count()%2==p.parity
        for block in p.blocks:
            z=0
            for i,v in enumerate(block.vars):
                slots=law.var_names(v)
                u=sum(x[t] for t in slots)
                if len(slots)>1 and u in (0,len(slots)):
                    ok=False
                z |= (u%2)<<i
            ok &= z in block.words
        a,b=(sum(x[v] for v in names) for names in (seq[2:8],seq[8:]))
        expected = (0<a<6 and 0<b<6 and word.bit_count()%2==0
                    and not (a%2==b%2==1))
        assert ok==expected,(seq,word)
        count+=int(ok)
    return count


def run(m,pilot):
    tape,changes,joins,watches,targets=plan(m)
    if pilot:
        tape=tape[:24]
    stages=[(law.seed_part(),)]
    untouched=set()
    prices=[]
    sizes=[]
    matches={}
    for i,pair in enumerate(tape,1):
        before=stages[-1]
        current=home(before,pair[0])
        assert not untouched.intersection(pair)
        if i in joins:
            seq=joins[i]
            assert pair==(seq[2],seq[8])
            matches[i]=full_check(current,seq)
            if i>9:
                untouched.update(set(seq).difference(pair))
                untouched.update(law.six(i))
        size=len(current.names)
        assert all(law.meets(current,a,b) for a,b in combinations(current.names,2))
        sizes.append(size)
        if i>9:
            prices.append(Fraction(2,(18+4*(i-10))*(size-1)))
        after=advance(before,pair,i)
        if i in watches:
            assert meets(before,watches[i]) and not meets(after,watches[i])
        stages.append(after)
    checked=[]
    for a,b in targets:
        if b>len(tape):
            break
        alt=advance(stages[a-1],changes[a],a)
        assert meets(alt,watches[a]),(a,'source')
        track=set(home(stages[a-1],tape[a-1][0]).names)-set(tape[a-1])
        track.update(law.six(a))
        age=0
        for j in range(a+1,b+1):
            pair=tape[j-1]
            if j==b: assert meets(alt,watches[b]),(a,b,'before')
            if pair[0] in track:
                assert pair[1] in track
                track.difference_update(pair)
                track.update(law.six(j))
                age+=1
            alt=advance(alt,pair,j)
        assert meets(alt,watches[b]),(a,b,'after')
        assert 0<age<=3
        checked.append([a,b,age])
    if not pilot:
        assert len(untouched)==18*m
        assert max(sizes)<=68*m-14
    return dict(children=m,through=len(tape),pairs=tape,sizes=sizes,actual=watches,
                alternatives=changes,links=checked,word_counts=matches,
                unused_names=len(untouched),price=str(prod(prices)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pilot',action='store_true')
    args=parser.parse_args()
    print(json.dumps([run(k,args.pilot) for k in ([2] if args.pilot else [2,3])],indent=1))
