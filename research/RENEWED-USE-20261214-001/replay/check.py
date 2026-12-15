"""Replay the named candidate and changed first payments from literal eight-name knots."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'SECOND-KIND-20261214-001/referee-R1'))
from literal_fibers import Decisions, seed, birth

# Deliberately specify the 00 seed inputs rather than importing a table of parts.
OPEN = [(1, 2), (3, 9), (4, 10), (5, 11),
        (15, 16), (17, 33), (34, 39), (40, 45),
        (21, 22), (23, 57), (58, 63), (64, 69)]
FIRST = (35, 36)
SECOND = (18, 81)
THIRD = (75, 87)
RESERVE = set(range(27,33))
WATCH = [(29,37), (19,29)]


def pay(d, stage, pair):
    assert set(pair) <= set(stage.live)
    assert d.shares_word_after_flip(d.negate(stage.allowed), pair)
    child = birth(d, stage, tuple(sorted(pair)))
    assert child.allowed and d.negate(child.allowed)
    return child


def menu(d, stage):
    # Every permutation within a single surviving physical issue fixes the knots.
    # Read all distinct issue pairs from the projected predicate, not from a
    # forward factorization. Within an issue check a second representative.
    missing = d.negate(stage.allowed)
    blocks = defaultdict(list)
    for n in stage.live:
        blocks[max(0,(n-3)//6)].append(n)
    adj = {a:{a} for a in blocks}
    for a,g in blocks.items():
        if len(g)>1:
            assert d.shares_word_after_flip(missing, g[:2])
        for b,h in blocks.items():
            if b>a and d.shares_word_after_flip(missing,(g[0],h[0])):
                adj[a].add(b)
                adj[b].add(a)
    assert all(adj[a] == adj[b] for a in blocks for b in adj[a])
    parts = {frozenset(n for a in group for n in blocks[a]) for group in adj.values()}
    assert min(map(len,parts)) >= 2
    out = {n:p for p in parts for n in p}
    for pair in WATCH:
        if set(pair) <= out.keys():
            assert (pair[1] in out[pair[0]]) == d.shares_word_after_flip(missing,pair)
    return out


def perform(d, stage, before, pair):
    x,y = pair
    if not set(pair) <= before.keys():
        return None, None, {'pair':pair, 'status':'absent'}
    if y not in before[x]:
        return None, None, {'pair':pair, 'status':'refused'}
    next_stage = pay(d,stage,pair)
    after = menu(d,next_stage)
    remaining = before[x].difference(pair)
    split = len({after[n] for n in remaining})>1
    parts = set(after.values())
    obs = []
    for a,b in WATCH:
        if a not in after or b not in after:
            obs.append('absent')
        elif b not in before[a]:
            obs.append('already apart')
        else:
            obs.append('lost' if b not in after[a] else 'kept')
    return next_stage, after, dict(pair=pair,status='paid',separates=split,
        parts=sorted(map(len,parts),reverse=True),watch=obs,
        weight=str(Fraction(2,len(before)*(len(before[x])-1))))


def check(first):
    d = Decisions()
    start = seed(d)
    for pair in OPEN:
        start = pay(d,start,pair)
    initial = menu(d,start)
    assert len(initial)==56 and len(set(initial.values()))==1
    first_state, mid, a = perform(d,start,initial,first)
    row = {'first':a}
    assert first_state
    if set(first) & RESERVE:
        return row | {'outcome':'spent reserve'}
    second_state, later, b = perform(d,first_state,mid,SECOND)
    row['second'] = b
    if second_state is None:
        return row | {'outcome':'second '+b['status']}
    instead, other, b0 = perform(d,first_state,mid,(18,27))
    row['older_second'] = b0
    if instead is not None:
        _, _, c0 = perform(d,instead,other,THIRD)
        row['third_after_older_second'] = c0
    _, _, c = perform(d,second_state,later,THIRD)
    _, _, r = perform(d,second_state,later,(27,75))
    row.update(third=c,older_third=r)
    if c['status'] != 'paid' or r['status'] != 'paid':
        outcome = 'third '+c['status']+' / substitute '+r['status']
    elif c['watch'][1] != 'lost':
        outcome = 'third watch '+c['watch'][1]
    elif r['separates']:
        outcome = 'third substitute separates'
    elif b0['status']!='paid':
        outcome = 'second substitute unavailable'
    elif not b['separates']:
        outcome = 'third effect without second loss'
    elif b0['separates']:
        outcome = 'third effect with both second draws separating'
    else:
        outcome = 'two effects'
    return row | {'outcome':outcome}


def run(pilot):
    actual = check(FIRST)
    a,b,br,c,cr,alt = map(actual.get,
        ('first','second','older_second','third','older_third','third_after_older_second'))
    assert a['parts']==[60] and b['watch']==['lost','kept'] and b['parts']==[62,2]
    assert not br['separates'] and c['watch']==['already apart','lost']
    assert not cr['separates'] and alt['watch'][1]=='kept'
    probability = prod(Fraction(r['weight']) for r in (a,b,c))
    if pilot:
        return actual
    alive = set(range(1,81)).difference(n for r in OPEN for n in r)
    # The two payers of FIRST can be interchanged. They are unobserved in
    # every later pair and watch. Run both explicitly to check the symmetry.
    counts, undivided, records = Counter(), Counter(), []
    for p in sorted(combinations(alive,2)):
        if len(set(p).intersection(FIRST)) != 1:
            continue
        value = check(p)
        counts[value['outcome']] += 1
        if value['first']['parts']==[60]:
            undivided[value['outcome']] += 1
        records.append(value)
    assert len(records)==108
    other = check((59,60))
    assert other['first']['parts']==[60] and other['second']['parts']==[62,2]
    assert not other['older_second']['separates']
    assert other['third']['watch']==['kept','kept'] and not other['third']['separates']
    return dict(other_contribution=other,seed_tape=OPEN,watches=WATCH,actual=actual,probability=str(probability),
                all_shared_payer_changes=counts,first_whole=undivided,rivals=records)


if __name__=='__main__':
    print(json.dumps(run('pilot' in sys.argv),indent=2))
