"""Two distinct paying pairs on a legal closing; the physical growth rule is imported unchanged."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EARLIER = HERE.parent / 'ROUGH-WEAVE-20261206-001A'
METRICS = HERE.parent / 'ROUGH-WEAVE-20261206-001M'
sys.path.insert(0,str(EARLIER))
sys.path.insert(0,str(METRICS))
from accretion import Growth, audit

def input_seed(i):
    spelling=f'ROUGH-WEAVE-20261206-001A|uniform-written-knot|seed_{i:02d}'
    return int.from_bytes(sha256(spelling.encode('utf-8')).digest(),'big')


def two_payers(growth, knot):
    payers=[p for p in combinations(knot,2) if growth.holders.get(p,0)==1]
    assert len(payers)==2
    return payers


def paid_draw(growth, rng):
    f,c=len(growth.fresh),len(growth.close)
    assert f>0
    slot=rng.randrange(f+2*c)
    if slot<f:
        p=growth.fresh.cards[slot]
        return (*p,len(growth.incident)),p,None
    card,which=divmod(slot-f,2)
    knot=growth.close.cards[card]
    return knot,two_payers(growth,knot)[which],which


def all_slots(growth):
    new=len(growth.incident)
    singles={(p,(*p,new)) for p in growth.fresh.cards}
    doubles={(p,t) for t in growth.close.cards for p in two_payers(growth,t)}
    assert len(singles)+len(doubles)==len(growth.fresh)+2*len(growth.close)
    return singles|doubles


def literal_slots(rows):
    """Reconstruct directly from each single paying pair, trying either endpoint as the closing name."""
    holds=Counter(p for t in rows for p in combinations(t,2))
    counts=Counter(v for t in rows for v in t)
    co=defaultdict(set)
    singles=defaultdict(set)
    for (a,b),k in holds.items():
        co[a].add(b);co[b].add(a)
        if k==1:
            singles[a].add(b);singles[b].add(a)
    n=max(counts)+1
    result=set()
    written=set(rows)
    for p,h in holds.items():
        if h!=1: continue
        result.add((p,(*p,n)))
        for x,a in (p,p[::-1]):
            if len(singles[x])!=2 or counts[x]<3 or counts[x]%2==0: continue
            b,=singles[x]-{a}
            t=tuple(sorted((x,a,b)))
            if t in written: continue
            if b not in co[a] and co[a]&co[b]=={x}:
                result.add((p,t))
            elif b in singles[a] and all(singles[w]==set(t)-{w} and counts[w]>=3 and counts[w]%2 for w in t):
                result.add((p,t))
    return result


def all_local_keys(rows, rename=True):
    g=Growth.replay(rows)
    physical=all_slots(g)
    assert physical==literal_slots(rows)
    class FixedSlot:
        def __init__(self, slot):
            self.slot=slot
        def randrange(self, limit):
            assert limit==len(physical)
            return self.slot
    sampled=[]
    for i in range(len(physical)):
        t,p,_=paid_draw(g,FixedSlot(i))
        sampled.append((p,t))
    assert len(sampled)==len(set(sampled)) and set(sampled)==physical
    successors={t for _,t in physical}
    assert successors==g.offered_knots()
    f,c=len(g.fresh),len(g.close)
    m=Counter(t for _,t in physical)
    assert sorted(m.values())==[1]*f+[2]*c
    if rename:
        n=len(g.incident)
        def flipped(t): return tuple(sorted(n-1-v if v<n else n for v in t))
        assert {(flipped(p),flipped(t)) for p,t in physical}==literal_slots([flipped(t) for t in rows])
    return {'written_knots':len(rows),'distinct_fresh':f,'distinct_old':c,'distinct_paying_keys':len(physical)}


def verify_small_histories():
    layer=[((0,1,2),)]
    stages=[]
    for size in range(1,6):
        children=[]
        keys=0
        for rows in layer:
            checked=all_local_keys(rows)
            keys+=checked['distinct_paying_keys']
            if size<5:
                children.extend((*rows,t) for t in sorted({t for _,t in literal_slots(rows)}))
        stages.append({'knots':size,'physical_birth_sequences':len(layer),'indexed_keys_verified':keys})
        layer=children
    return stages


def control():
    rows=[(0,1,2),(0,1,3),(1,2,4),(0,2,5)]
    info=all_local_keys(rows)
    g=Growth.replay(rows)
    f,c=len(g.fresh),len(g.close)
    assert (f,c)==(6,3)
    def before_w(knots):
        pairs=Counter(p for t in knots for p in combinations(t,2));degree=Counter(v for t in knots for v in t)
        return Fraction(sum(v==1 for v in pairs.values()))+Fraction(sum(v==1 for v in degree.values()),4)
    prior=before_w(rows)
    changes={t:before_w([*rows,t])-prior for t in g.offered_knots()}
    keys=literal_slots(rows)
    equal=sum(changes.values(),Fraction())/(f+c)
    doubled=sum((changes[t] for _,t in keys),Fraction())/(f+2*c)
    assert equal==Fraction(1,6) and doubled==Fraction(-1,4)
    return {**info,'rows':rows,'old_paid_keys':sorted((p,t) for p,t in keys if t[-1]<len(g.incident)),
            'chance_at_next_write_old':{'one_slot':str(Fraction(c,f+c)),'paid_pairs':str(Fraction(2*c,f+2*c))},
            'N_plus_U_over_four_drift':{'one_slot':str(equal),'paid_pairs':str(doubled)}}
