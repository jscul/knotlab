"""Recount named reversal pairs and attack the published fifth-stage receipts."""
import argparse
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys


STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[1]
PREVIOUS = STUDY.parent / 'SAME-LAW-ODDS-20261215-001'
TICKET = STUDY.name + 'A'
RUN = ROOT / 'artifacts' / TICKET / (TICKET + '-E001_fifth') / 'run'
FOREIGN = PREVIOUS.name + 'B'
OLD = ROOT / 'artifacts' / FOREIGN / (FOREIGN + '-E001_four_meetings') / 'run'
sys.path.insert(0, str(PREVIOUS / 'review'))
from attack import verify_steps


@lru_cache(maxsize=24)
def named_questions(shape):
    """Count roles by visiting every actual unordered pair of reversals once."""
    owner = [i for i, s in enumerate(shape) for _ in range(s)]
    pairs = list(combinations(range(len(owner)), 2))
    by_role = Counter()
    moves = {(a,b):tuple(sorted((owner[a],owner[b]))) for a,b in pairs}
    for key in moves.values():
        by_role[(0,*key)] += 1
    for (a,b),(c,d) in combinations(pairs, 2):
        if a == c:
            center, ends = a, (b,d)
        elif a == d:
            center, ends = a, (b,c)
        elif b == c:
            center, ends = b, (a,d)
        elif b == d:
            center, ends = b, (a,c)
        else:
            p, q = moves[a,b], moves[c,d]
            by_role[(2,*min(p,q),*max(p,q))] += 1
            continue
        x, y = sorted(owner[i] for i in ends)
        by_role[(1,owner[center],x,y)] += 1
    domain = [sum(n for role,n in by_role.items() if role[0] == kind) for kind in range(3)]
    assert domain == [780,29640,274170]
    return sorted(by_role.items())


def recount(x):
    shape, bits = x['reading']
    assert len(bits) <= 378 and set(bits) <= {'0','1'}
    roles = named_questions(tuple(shape))
    totals = [0,0,0]
    for bit,(role,multiplicity) in zip(bits, roles, strict=True):
        if bit == '1':
            totals[role[0]] += multiplicity
    assert totals == x['totals']
    return tuple(totals)


def incoming(parents, children):
    paths = Counter()
    witnessed = set()
    for x in parents:
        assert sum(step[1] for step in x['steps']) == x['offered']
        for pair, count, destination in x['steps']:
            assert count > 0 and 0 <= destination < len(children)
            paths[destination] += x['paths'] * count
            if [*x['history'],pair] == children[destination]['history']:
                witnessed.add(destination)
    return [paths[i] for i in range(len(children))], witnessed


def first(scores, entries, i, j):
    a, b = scores[i], scores[j]
    if sum(a[1:]) != sum(b[1:]):
        return 'total'
    if a[1:] != b[1:]:
        return 'components'
    if entries[i]['reading'] != entries[j]['reading']:
        return 'indexed'
    return 'full_match'


def certify_prices(counts, prices):
    # This receipt has no pair that qualified for pricing.
    assert counts.get('full_match',0) == 0 and prices == []


def must_fail(operation, *args):
    try:
        operation(*args)
    except AssertionError:
        return
    raise AssertionError('The altered evidence passed')


def read_levels(folder):
    return list(map(json.loads, (folder/'levels.jsonl').read_text().splitlines()))


def compare_separate_ledger(parents, children):
    path = STUDY / 'independent' / 'receipts.jsonl'
    data = list(map(json.loads,path.read_text().splitlines()))
    assert [r['rank'] for r in data] == list(range(6))
    pre, post = data[4:]
    def identity(x):
        return (tuple(x['totals']),x['paths'])
    def other_identity(x):
        return ((x['eligible_reversals'],x['overlap_I'],x['disjoint_I']),x['named_histories'])
    assert Counter(map(identity,parents)) == Counter(map(other_identity,pre['states']))
    assert Counter(map(identity,children)) == Counter(map(other_identity,post['states']))
    assert post['first_distinguisher'] == {'total':190,'overlap_disjoint':0,'indexed':0,'no_separation':0}
    assert post['ties_in_total'] == []
    primary_parents = {identity(x):x for x in parents}
    refused = 0
    for row in pre['outgoing']:
        x = primary_parents.pop(other_identity(pre['states'][row['parent']]))
        dest = Counter()
        for _, ways, j in x['steps']:
            dest[identity(children[j])] += ways
        separate = Counter()
        assert sum(t[1] for t in row['choices']) == comb(34,2)
        for _,ways,j in row['choices']:
            if j is None:
                refused += ways
            else:
                separate[other_identity(post['states'][j])] += ways
        assert dest == separate
    assert not primary_parents and refused == len(parents)*comb(34,2) - sum(x['offered'] for x in parents)
    return refused


def main(pilot):
    levels = read_levels(RUN)
    assert [r['rank'] for r in levels] == list(range(6))
    assert all(r['r'] == 10 and r['F'] == [1,3,7,9] for r in levels)
    last = levels[-1]
    entries = last['classes']
    if pilot:
        return {'one_complete_named_reading':recount(entries[0])}

    old = [r for r in read_levels(OLD) if r['r'] == 10 and r['F'] == [1,3,7,9]]
    assert len(old) == 5 and levels[:4] == old[:4]
    stripped = deepcopy(levels[4])
    for x in stripped['classes']:
        x['steps'] = []
    assert stripped == old[4]
    parents = levels[4]['classes']
    expected_paths = sum(x['paths']*x['offered'] for x in old[4]['classes'])
    paths, witnessed = incoming(parents, entries)
    assert paths == [x['paths'] for x in entries]
    assert sum(paths) == last['paths'] == expected_paths == 52292580480
    assert witnessed == set(range(len(entries)))

    scores = [recount(x) for x in entries]
    pairs = list(combinations(range(len(entries)), 2))
    counts = Counter(first(scores, entries, i, j) for i,j in pairs)
    summary = json.loads((RUN/'comparison.json').read_text())
    prices = json.loads((RUN/'prices.json').read_text())
    assert counts == summary['first'] == {'total':190}
    assert len(scores) == summary['relations'] == summary['distinct_totals'] == 20
    assert len({s[1:] for s in scores}) == summary['distinct_component_pairs'] == 20
    assert len({(tuple(x['reading'][0]),x['reading'][1]) for x in entries}) == summary['distinct_readings'] == 20
    assert summary['named_histories'] == expected_paths and summary['comparisons'] == len(pairs)
    assert summary['ties'] == [] and last['matches'] == []
    assert sum(s[0] == 0 for s in scores) == summary['stopped'] == 0
    certify_prices(counts,prices)
    refused = compare_separate_ledger(parents,entries)

    # Swap equal-multiplicity receipts for genuinely different children of one parent.
    parent_id = 1
    actual = parents[parent_id]
    verify_steps(10,(1,3,7,9),actual,entries)
    corrupted = deepcopy(parents)
    before, after = next((a,b) for a,b in combinations(corrupted[parent_id]['steps'],2)
                         if a[1] == b[1] and a[2] != b[2])
    before[2], after[2] = after[2], before[2]
    assert incoming(corrupted,entries)[0] == paths
    must_fail(verify_steps,10,(1,3,7,9),corrupted[parent_id],entries)

    # Preserve the scalar while corrupting which role actually answered yes.
    changed = deepcopy(entries[1])
    changed['totals'][1] += 1
    changed['totals'][2] -= 1
    assert sum(changed['totals'][1:]) == sum(scores[1][1:])
    must_fail(recount,changed)
    must_fail(certify_prices,counts,[{'ids':[0,1], 'reuse':['0','0']}])

    sums = sorted(sum(s[1:]) for s in scores)
    return {'parents':len(parents),'parent_steps':sum(len(x['steps']) for x in parents),
            'refused_named_pairs_over_twelve_representatives':refused,
            'named_histories':sum(paths),'openings':len(entries),'comparisons':len(pairs),
            'total_I_sorted':sums,'minimum_gap':min(b-a for a,b in zip(sums,sums[1:])),
            'values_also_at_rank_four':sorted(set(sums) & {sum(x['totals'][1:]) for x in parents}),
            'individual_tie_counts':[sum(scores[i][k] == scores[j][k] for i,j in pairs) for k in range(3)],
            'first_distinguisher':dict(counts),'priced':len(prices),
            'detected':['charge-preserving destination swap','total-preserving component alteration','invented zero prices']}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot',action='store_true')
    print(json.dumps(main(parser.parse_args().pilot),indent=2))
