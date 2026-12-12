"""Literal projected state sets and offer changes on small unguided histories."""
import argparse
import json
import subprocess
import sys
from collections import Counter
from functools import cache
from itertools import combinations


@cache
def canonical(missing):
    # Each invocation checks exactly the measured word set, with the last name
    # serving as the contact. The enumeration below also checks all projections.
    width = len(missing[0])
    ns = [f'x{i}' for i in range(width)]
    cnf = ';'.join(' '.join(('~' if b == '1' else '')+x for b,x in zip(w,ns)) for w in missing)
    answer = json.loads(subprocess.check_output([sys.executable, '-B', '-m', 'knotlab', 'check',
                 '--cnf', cnf, '--loops', *ns[:-1], '--contact', ns[-1], '--json']))
    assert answer['is_knot'] and answer['minimum_width'] == width
    assert len(answer['allowed']) + len(missing) == 2**width
    assert set(missing).isdisjoint(answer['allowed'])
    return True


def subword(w, names):
    return sum(((w >> x) & 1) << i for i,x in enumerate(names))


def observe(rows):
    count = Counter(x for row in rows for x in row)
    assert set(count.values()) <= {1, 2}
    active = sorted(x for x in count if count[x] == 1)
    spent = sorted(x for x in count if count[x] == 2)
    masks = [sum(1 << x for x in row) for row in rows]
    ok, cuts = [], [[] for _ in rows]
    for state in range(1 << (1+max(count))):
        bad = [j for j,m in enumerate(masks) if (m & state) in (0,m)]
        if not bad:
            ok.append(state)
        elif len(bad) == 1:
            cuts[bad[0]].append(state)
    assert ok
    readings = []
    for l in range(len(spent)+1):
        for extra in combinations(spent, l):
            names = sorted(active + list(extra))
            missing = set(range(1<<len(names))) - {subword(w,names) for w in ok}
            if not missing or any((w ^ (1<<j)) in missing for w in missing for j in range(len(names))):
                continue
            if not all(missing <= {subword(w,names) for w in changed} for changed in cuts):
                continue
            words = tuple(sorted(format(w, f'0{len(names)}b')[::-1] for w in missing))
            assert len(words) == 2 and all(a != b for a,b in zip(*words))
            canonical(words)
            readings.append(dict(names=names, missing=words))
    assert readings
    def actions(when):
        meetings = [[x,y] for x,y in combinations(active,2)
                    if when(w[r['names'].index(x)] != w[r['names'].index(y)]
                            for r in readings for w in r['missing'])]
        return meetings + [[x] for x in active if all(x not in p for p in meetings)]
    return dict(active=active, possible_active=len({subword(w,active) for w in ok}),
                readings=readings, every=actions(all), some=actions(any))


def inherited(before, prev, row, reading, nxt):
    # On the actual names, test elimination with *just* the old relation and
    # the new knot. Do not use a physical history to infer inherited signs.
    old = before['names']
    spent = [x for x in row if x in prev['active']]
    if not set(spent) <= set(old):
        return False
    if len(spent)==2 and any(w[old.index(spent[0])] == w[old.index(spent[1])]
                             for w in before['missing']):
        return False
    if set(old)|set(row) != set(reading['names']) | (set(spent) - set(reading['names'])):
        return False
    if len(set(old)-set(reading['names'])) != 1:
        return False
    names = reading['names']
    gone, = set(old)-set(names)
    assert gone in spent and set(nxt['active']) <= set(names)
    bad = []
    for n in range(1<<len(names)):
        w = format(n,f'0{len(names)}b')
        s = dict(zip(names,w))
        for b in '01':
            s[gone] = b
            if ''.join(s[x] for x in old) not in before['missing'] and len({s[x] for x in row})==2:
                break
        else:
            bad.append(w)
    return tuple(bad) == reading['missing']


def trace(rows, law):
    previous, seq = None, []
    for j,row in enumerate(rows):
        now = observe(rows[:j+1])
        if previous is not None:
            move = sorted(set(previous['active']) & set(row))
            assert move in previous[law], (move, previous[law])
            live = [i for i,v in enumerate(now['readings'])
                    if any(inherited(previous['readings'][k], previous, row, v, now)
                           for k in previous['carried'])]
        else:
            live = [0]
        now['carried'] = live
        seq.append(now)
        previous = now
    return dict(rows=rows, law=law, stages=seq)


def main(pilot):
    base = [(0,1,2,3), (0,4,5,6), (2,5,7,8), (3,9,10,11), (1,9,12,13)]
    every = trace(base[:3] if pilot else base, 'every')
    meet = every['stages'][2]
    assert len(meet['carried']) == 2 and len(meet['readings']) == 3
    assert [1,4] not in meet['every'] and [1,4] in meet['some']
    for i in meet['carried']:
        r = meet['readings'][i]
        assert all(w[r['names'].index(1)] != w[r['names'].index(4)] for w in r['missing'])
    if pilot:
        return dict(pilot=every)
    assert all(s['carried'] for s in every['stages'])
    full = every['stages'][3]
    assert [1,9] in full['every'] and [1,8] not in full['every']
    released = observe([base[i] for i in (0,2,3)])
    assert [1,8] in released['every']
    some = trace([(0,1,2,3),(0,4,5,6),(1,4,7,8),(2,7,9,10),(5,8,11,12)], 'some')
    assert all(s['carried'] for s in some['stages'][:-1]) and not some['stages'][-1]['carried']
    triples = [(0,1,2),(0,3,4),(1,3,5),(2,4,6),(5,6,7),(7,8,9)]
    three = trace(triples,'some')
    assert [5,6] in three['stages'][3]['some']
    refusal = observe(triples[1:4])
    assert [5,6] not in refusal['some']
    for t in (three,every,some):
        for s in t['stages'][2:]:
            assert s['possible_active'] == 1<<len(s['active'])
    return dict(universal=every, existential=some, ternary=three,
                omit_second_of_four=released, omit_first_of_three=refusal)



if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    output = main(p.parse_args().pilot)
    output['canonical_checks'] = canonical.cache_info().misses
    print(json.dumps(output, indent=2))
