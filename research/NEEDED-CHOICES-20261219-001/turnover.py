"""Formal restoration, conditional word counts and a bounded matched example."""
from itertools import product, combinations
from fractions import Fraction
from math import log2
import json,sys

def mask(group):
    return sum(1<<v for v in group)

def parity(n):
    return n.bit_count()%2

def histories(n, steps):
    # Test the symbolic restoration on independent final basis settings.
    live = set(range(n))
    components = [(set([i]),set([i]),0) for i in live]
    record = []
    for t,(a,b) in enumerate(steps):
        assert a!=b and {a,b}<=live
        issue = set(range(n+6*t,n+6*t+6))
        take=[g for g in components if g[1]&{a,b}]
        first,last,offset = set(),set(),1
        for g in take:
            components.remove(g)
            first |= g[0]
            last |= g[1]
            offset ^= g[2]
        components.append((first,(last-{a,b})|issue,offset))
        live = (live-{a,b})|issue
        record.append((a,b,mask(issue)))
    for fixed in [0]+[1<<i for i in live]:
        current={fixed}
        for a,b,new in reversed(record):
            current={(w&~new)|(u<<a)|((u^1^parity(w&new))<<b)
                     for w in current for u in (0,1)}
        direct={w for w in range(1<<n) if all(parity(w&mask(old))==v^parity(fixed&mask(now))
                                               for old,now,v in components)}
        assert current==direct
    return dict(steps=steps,groups=[sorted(g[0]) for g in components],
                exteriors=1+len(live),orientations=len(current))

def price(sizes):
    # Sign counts for independent mixed groups.
    counts=[1,0]
    for size in sizes:
        t=2**(size-1)
        row=[t-1-(size%2==0),t-(size%2)]
        counts=[sum(counts[b^i]*row[i] for i in (0,1)) for b in (0,1)]
    return counts

def class_table(m, omitted=0):
    # A,B are the original side signs, not the signs of either triple.
    sizes=[5,6]
    while len(sizes)<2*m:
        sizes[-2]-=1
        sizes[-1]-=1
        sizes.append(6)
    groups=[v-(i>=2*omitted) for i,v in enumerate(sizes)]+[6]*(m-omitted)
    assert min(groups)>=3
    # two remaining triples may be constant. Sign r has one constant and
    # three mixed words for either value. Count whole words before averaging.
    side=price(groups)
    four=price([6])
    case={}
    base=0
    for d,e,a,b in product((0,1),repeat=4):
        if d^e^a^b:continue
        for ca,cb in product((0,1),repeat=2):
            # offsets agree on both sides and wash out under a free triple
            weight=four[d]*four[e]*sum(side)**2*(1 if ca else 3)*(1 if cb else 3)
            base+=weight
            def admits(s,t):
                return not (d and s and t) and (s or not ca) and (t or not cb)
            if admits(a,b):
                case[d,e,a,b,ca,cb]=(weight,admits(1-a,1-b))
    out=[]
    for crosses in [False,True]:
        rows={r:x for r,(x,f) in case.items() if f or not crosses}
        count=sum(rows.values())
        assert {r[:2] for r in rows}==set(product((0,1),repeat=2))-({(1,1)} if crosses else set())
        if crosses:
            assert all(not ca and not cb and not d*e for d,e,a,b,ca,cb in rows)
        # Every old group-pair type has a reversal while both triples mix.
        good={r[:4] for r in rows if not any(r[4:])}
        for i,j in product(range(4),repeat=2):
            assert any(tuple(v^(k==i)^(k==j) for k,v in enumerate(r)) in good for r in good)
        assert Fraction(count,base)>=Fraction(9,16)*Fraction(15,31)
        out.append(dict(missing=count,reference=base,extra_bits=log2(base/count)))
    assert out[1]['missing']<out[0]['missing']
    return dict(groups_per_side=groups,living=18+2*sum(groups),costs=out)

def orientations(m):
    # Two pairings across, internal, or omission. Compute all achievable
    # changes to the two input parities using separate old orientations.
    cells=set()
    for z in product(range(4),repeat=m):
        flips={0}
        for j in z:
            pairs=[(),((1,1),(2,2)),((1,2),(1,2)),((1,2),(2,1))][j]
            for a,b in pairs:flips|={v^a^b for v in flips}
        assert (flips=={0,3})==any(v>=2 for v in z)
        cells.add(tuple(sorted(flips)))
    return len(cells)

def anchored(limit):
    # Two quartets, arbitrary rank-at-most-two columns, arbitrary final
    # predicate checked by actual reachable image sets, including offsets.
    n=0
    for L in product(range(4),repeat=8):
        rows={}
        for z in product(range(2),repeat=2):
            pairs=[]
            for j,v in enumerate(z):
                x,y,u,w=L[4*j:4*j+4]
                pairs.extend([(x,u),(w,y)] if v else [(x,y),(w,u)])
            changes={0}
            for a,b in pairs:changes|={v^a^b for v in changes}
            key=tuple(sorted(changes))
            # Restore actual old letters for each issue parity.
            support=[]
            for totals in product(range(2),repeat=4):
                possible={0}
                for (a,b),t in zip(pairs,totals):
                    possible={v^(a if u else 0)^(b if u^t else 0) for v in possible for u in (0,1)}
                support.append(tuple(sorted(possible)))
            assert rows.setdefault(key,support)==support
        n+=1
        if n==limit:break
    return n

def controls():
    p=Fraction(15,31)
    for j in range(1,4):
        for lost in range(3):
            assert Fraction(32**j-lost,64**j-lost)>=p**j
    # Supplied parity per separate even six removes all the cost.
    # At a single global total the same m independent even sixes still cost.
    counts=[]
    for m in (2,4,8):
        counts.append([m,log2(price([6]*m)[0]/30**m),0])
    weak=[g for g in product(range(2),repeat=3) if not g[0] or not any(g[1:])]
    assert all(sum(x!=y for x,y in zip((1,1),g[1:]))>1 for g in weak if g[0])
    return counts

if __name__=='__main__':
    pilot='--pilot' in sys.argv
    tests=[[(0,1),(2,3),(4,5)],[(0,1),(6,7),(8,2),(3,4),(18,30)]]
    if not pilot:
        tests += [[(0,6),(1,7),(2,8),(3,9),(4,10)],[(0,1),(2,3),(4,5),(12,18),(13,24),(14,19)]]
    ans={'formal':[histories(12,t) for t in tests],
         'examples':{m:dict(rows=orientations(m),full=class_table(m),omission=class_table(m,1))
                     for m in range(1,2 if pilot else 5)},'separate':controls()}
    if not pilot or "--columns" in sys.argv:
        ans['two_choice_column_assignments']=anchored(256 if pilot else 65536)
    print(json.dumps(ans,indent=2))
