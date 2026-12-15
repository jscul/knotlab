"""Physical joins for the entrance, single-step identities, and finite witness checks."""

import argparse
from itertools import chain, product
import json
from math import comb, prod
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from certificate import names, pair, replacement


BLOCK = ((1, 2), (3, 4), (7, 8), (5, 9), (13, 19))
ROOT = Path(__file__).resolve().parents[3]


def physical(width, first_missing, schedule):
    """The masks enumerate every assignment to the spent names in the physical copies."""
    groups = [list(range(1, width+1))]
    copies = [groups[0].copy()]
    hidden = {}
    for j, (a, b) in enumerate(schedule):
        hidden[a] = 1 << (2*j)
        hidden[b] = 1 << (2*j+1)
        start = width + 1 + 6*j
        fresh = list(range(start, start+6))
        groups.append(fresh)
        copies.append([a, b] + fresh)
    sizes = [sum(a not in hidden for a in g) for g in groups]
    assignments = range(1 << len(hidden))
    all_fillings = (1 << len(assignments)) - 1
    possible = []
    for j, (g, s) in enumerate(zip(copies, sizes)):
        m = sum(hidden.get(a, 0) for a in g)
        counts = [(u & m).bit_count() for u in assignments]
        excluded = {2, 4, 6} if j else first_missing
        possible.append([sum(1 << u for u, c in enumerate(counts) if c+t not in excluded)
                         for t in range(s+1)])
    missing = set()
    for w in product(*(range(s+1) for s in sizes)):
        common = all_fillings
        for masks, t in zip(possible, w):
            common &= masks[t]
        if not common:
            missing.add(w)
    count = sum(prod(comb(s,t) for s,t in zip(sizes, w)) for w in missing)
    return sizes, missing, count


def check_enters(h, limit):
    rows = []
    for j in range(1, limit+1):
        sizes, missing, total = physical(6, {k for k in range(1,6) if k%2 == h}, BLOCK[:j])
        if j == 5:
            assert sizes == [1, 3, 5, 5, 6, 6]
            goal = {w for w in product(*(range(s+1) for s in sizes))
                    if h and sum(w)%2 == 0 and all(0<t<s for t,s in zip(w[1:], sizes[1:]))}
            assert missing == goal
        else:
            assert total
        rows.append({'birth': j, 'living_by_issue': sizes, 'missing_words': total})
    return rows


def same_group_controls():
    for width, excluded in [(8, {2,4,6}), (6, {2,4})]:
        sizes, h, _ = physical(width, excluded, [(1,2)])
        expect = {w for w in product(*(range(s+1) for s in sizes))
                  if sum(w)%2 and all(0<t<s for t,s in zip(w,sizes))}
        assert h == expect
    crosses = doubles = 0
    for a,b in product(range(3,7), repeat=2):
        for s,t,u,h in product(range(a),range(b),range(7),range(2)):
            # h is the old required total after subtracting all exterior letters.
            got = all((0 < s+x < a and 0 < t+y < b and (s+t+x+y)%2 == h)
                      or u+x+y in (2,4,6) for x,y in product(range(2), repeat=2))
            assert got == (0<s<a-1 and 0<t<b-1 and 0<u<6 and (s+t+u)%2 != h)
            crosses += 1
    for c,t,h in product(range(2),range(7),range(2)):
        got = all((0 < c+x+y < 3 and (c+x+y)%2 == h) or t+x+y in (2,4,6)
                  for x,y in product(range(2), repeat=2))
        assert got == (t in (2,4) and c != h)
        doubles += 1
    return {'mixed_group_crosses': crosses, 'triple_doubles': doubles}


def canonical(mask):
    names = 'abc'
    clauses = [' '.join(('~' if b else '') + x for x,b in zip(names,w))
               for i,w in enumerate(product((0,1), repeat=3)) if mask & (1 << i)]
    cmd = [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', ';'.join(clauses),
           '--loops', 'a', 'b', '--contact', 'c', '--json']
    result = subprocess.check_output(cmd, cwd=ROOT, env={**os.environ, 'PYTHONPATH':str(ROOT/'tools')})
    return json.loads(result)


def fixed_parity_slices(pilot):
    masks = [1] if pilot else [m for m in range(256)
             if len({i.bit_count()%2 for i in range(8) if m & (1<<i)}) <= 1]
    for m in masks:
        got = canonical(m)
        assert got['loss_on_erasure'] and got['coexistence'] and got['is_knot'] == bool(m)
    assert not canonical(3)['loss_on_erasure']
    return len(masks)


def is_missing(w, parity, whole, mixed):
    return (w & whole).bit_count()%2 == parity and all(0 < (w & m) < m for m in mixed)


def local_masks(part, ix):
    mask = lambda g: sum(1 << ix[x] for x in g)
    return part['parity'], mask(names(part)), [mask(g) for g in part['mixed']]


def check_gap(parts):
    tested = {}
    for p in parts:
        signature = (p['parity'], len(p['free']), tuple(map(len,p['mixed'])))
        if signature in tested:
            continue
        ix = {x:j for j,x in enumerate(names(p))}
        criteria = local_masks(p, ix)
        choices = [(ix[a], ix[b], q) for a,b,q in replacement(p)]
        for v in range(1 << len(choices)):
            w = 0
            for j,(i,k,s) in enumerate(choices):
                b = (v >> j)&1
                w |= (b << i) | ((s ^ b) << k)
            assert is_missing(w, *criteria)
        tested[signature] = 1 << len(choices)
    return [{'parity':h,'free':f,'mixed':m,'orientations':n} for (h,f,m),n in tested.items()]


def transform(a):
    n = len(a)
    step = 1
    while step < n:
        for first in range(0, n, 2*step):
            for i in range(first, first+step):
                x,y = a[i],a[i+step]
                a[i],a[i+step] = x+y,x-y
        step *= 2
    return a


def marginal_check(receipt):
    a,b = receipt['A'],receipt['B']
    left_names = list(chain.from_iterable(names(p) for p in a['data']))
    rename = dict(receipt['named_table_bijection_A_to_B'])
    spectra = []
    for arm, roster in ((a,left_names),(b,[rename[i] for i in left_names])):
        ix = {x:i for i,x in enumerate(roster)}
        criteria = [local_masks(p, ix) for p in arm['data']]
        table = [int(all(is_missing(w,*c) for c in criteria)) for w in range(1 << len(ix))]
        spectra.append(transform(table))
    x,y = spectra
    first = min(i.bit_count() for i in range(len(x)) if x[i] != y[i])
    assert x[0] == y[0] and first >= 3
    return {'data_names':len(left_names),'missing_assignments_on_each_data_roster':x[0],
            'first_different_marginal_order_under_recorded_map':first}


def next_even_example():
    receipt = pair(10)
    data = receipt['A']['data'][1]
    pinned = data['free'] + [g[0] for g in data['mixed']]
    rename = dict(receipt['named_table_bijection_A_to_B'])
    counts = []
    for key, fixed in [('A', pinned), ('B', [rename[i] for i in pinned])]:
        total = 1
        for part in receipt[key]['data']:
            ix = {x:j for j,x in enumerate(names(part))}
            pins = sum(1 << ix[x] for x in fixed if x in ix)
            criteria = local_masks(part, ix)
            total *= sum(is_missing(w, *criteria) and not (w & pins) for w in range(1 << len(ix)))
        counts.append(total)
    assert len(pinned) == 6 and counts == [2048, 2304]
    return {'size':10, 'pinned_zero_names_in_A':pinned, 'data_completions_A_B':counts,
            'rank':receipt['A']['rank'], 'living':receipt['A']['roster']}


def main(pilot):
    t = perf_counter()
    stages = {'even':check_enters(0, 2 if pilot else 5),
              'odd':check_enters(1, 2 if pilot else 5)}
    joins_end = perf_counter()
    slices = fixed_parity_slices(pilot)
    cli_end = perf_counter()
    outputs = {}
    gaps = []
    for s in ([None] if pilot else [None,8]):
        receipt = pair(s)
        outputs[str(s or 'six_and_eight')] = marginal_check(receipt)
        if s:
            assert outputs[str(s)]['first_different_marginal_order_under_recorded_map'] == s-4
        arms = (receipt['A'],receipt['B'])
        for arm in arms:
            if not pilot:
                gaps += [arm['small_common'],*arm['odd_spectators'],*arm['even_sixes'],*arm['data']]
    data_end = perf_counter()
    gap_results = check_gap(gaps)
    return {'entrance':stages,'local':same_group_controls(),'canonical_masks':slices,
            'data':outputs,'gap_checks':gap_results,'seconds':{
                'physical_entrance':joins_end-t,'canonical':cli_end-joins_end,
                'data':data_end-cli_end,'gap_and_local':perf_counter()-data_end},
            'next_even_example':None if pilot else next_even_example()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    print(json.dumps(main(parser.parse_args().pilot), indent=2))
