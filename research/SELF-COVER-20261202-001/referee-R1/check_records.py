"""Recount the stored orders, parent/child birth kinds and archived seed tables."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
import argparse
import json


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
ORIGINAL_PAIR_ORDER = (HERE.parents[1] / 'TWO-STACK-20261130-001' / 'referee-R1' /
                       'growth_other.json')


def load(path):
    return json.loads(path.read_text())


def held_kind(law, pairs):
    return 'pair' if any(p in pairs for p in combinations(sorted(law), 2)) else 'off'


def six_law_covers(data, limit=4):
    """Match the five consecutive proposals to each parent, checking their identities."""
    laws = list(map(tuple, data['knots']))
    # The base order, derived from the six laws by taking the first connected
    # candidate, is M0, L1, M1, L2, M2. Zero denotes L0.
    slots = ((0,0,1), (1,1,1), (1,1,2), (2,2,2), (2,2,0))
    addresses = {i: (i, 0) for i in range(3)}
    kinds = ['founder']
    seen_pairs = set(combinations(laws[0], 2))
    stages = []
    for r in range(1, limit + 1):
        old_size = 6 ** (r-1)
        parent_names = addresses.copy()
        addresses = {x: (g, 3 * p) for x,(g,p) in parent_names.items()}
        totals = defaultdict(Counter)
        per_parent = defaultdict(Counter)
        for parent_id in range(old_size):
            parent = sorted(laws[parent_id], key=lambda x: parent_names[x][0])
            children = laws[old_size+5*parent_id : old_size+5*(parent_id+1)]
            child_kinds = []
            # The A/B pair first met and the shared C distinguish the two new
            # members by their occurrences over ALL five printed laws. No names
            # supplied by the producer are assumed in this comparison.
            child_names = set().union(*map(set, children))
            for x in child_names:
                if x in addresses:
                    continue
                mask = tuple(i for i,law in enumerate(children) if x in law)
                matches = [(g,d) for g,d in product(range(3), (1,2))
                           if tuple(i for i,s in enumerate(slots) if s[g] == d) == mask]
                # A and B have identical occurrences. Use their consistent
                # free exchange, resolving a fresh pair by allocation order.
                if len(matches) == 2:
                    twins = sorted(y for y in child_names
                                   if tuple(i for i,law in enumerate(children) if y in law) == mask)
                    g,d = matches[twins.index(x)]
                else:
                    (g,d), = matches
                addresses[x] = (g, 3 * parent_names[parent[g]][1] + d)
            for placed, digits in zip(children, slots, strict=True):
                actual = sorted(addresses[x] for x in placed)
                expected = [(g, 3 * parent_names[parent[g]][1] + digits[g]) for g in range(3)]
                assert actual == expected
                child_kind = held_kind(placed, seen_pairs)
                child_kinds.append(child_kind)
                kinds.append(child_kind)
                totals[kinds[parent_id]][child_kind] += 1
                seen_pairs.update(combinations(placed, 2))
            per_parent[kinds[parent_id]][child_kinds.count('off')] += 1
        assert len(set(addresses.values())) == len(addresses)
        off = sum(row['off'] for row in totals.values())
        assert off == 2 * 3 ** (r-1)
        assert 5 * old_size - off == data['rounds'][r-1]['births sharing a pair']
        stages.append({'round': r, 'pair_by_parent_kind': dict(totals),
                       'covers_by_parent_kind_and_off_pair_children': dict(per_parent),
                       'off_pair_births': off, 'pair_births': 5 * old_size - off})
    return stages


def reordered_cover_witness(data):
    # Undo only the order of the first two P6 covers at round two. They have
    # the same A/B pair; both orders meet a held distinction at every birth.
    laws = list(map(tuple, data['knots']))
    old = laws[:6]
    kinds = ['founder']
    pairs = set(combinations(old[0],2))
    for law in old[1:]:
        kinds.append(held_kind(law, pairs))
        pairs.update(combinations(law,2))
    held = set().union(*map(set, old))
    totals = defaultdict(Counter)
    for j in (1,0,2,3,4,5):
        for law in laws[6+5*j:11+5*j]:
            assert held.intersection(law)
            totals[kinds[j]][held_kind(law,pairs)] += 1
            pairs.update(combinations(law,2))
            held.update(law)
    return dict(totals)


def seven_law_order():
    row, = (r for r in load(ORIGINAL_PAIR_ORDER)['7']['candidate_checks']
            if 'birth_order' in r)
    template = {tuple(law) for law in row['template']}
    order = row['birth_order']
    held = set()
    pairs = set()
    covers = defaultdict(Counter)
    for law in order:
        upper = tuple(x // 3 for x in law)
        assert upper in template
        kind = held_kind(law, pairs)
        fresh = len(set(law) - held)
        label = 'founder' if not held else f'{kind}, {fresh} fresh'
        covers[str(upper)][label] += 1
        held.update(law)
        pairs.update(combinations(law,2))
    assert len(covers) == 7 and all(sum(v.values()) == 7 for v in covers.values())
    return {'order_path': str(ORIGINAL_PAIR_ORDER.relative_to(HERE.parents[2])),
            'including_founder': len(order), 'per_upper_law': dict(covers),
            'overall': dict(sum(covers.values(), Counter()))}


def archive():
    result = {}
    for path in sorted(OUT.glob('*.json')):
        rows = load(path)
        if path.name.startswith('async'):
            result[path.name] = [
                [x['seed'], x['births'], x['prefixes read'], x['faithful'],
                 x['never legal'], x['equals R^D under the record']] for x in rows]
        elif 'runs' in rows:
            runs = rows['runs']
            assert len(runs) == rows['seeds']
            assert len({r['seed'] for r in runs}) == len(runs)
            h = rows['rounds']
            finish = sum(x['rounds completed faithful'] == h for x in runs)
            strict = sum(x['strict'] is True for x in runs)
            assert strict == rows['strict at the last round']
            key = next(k for k in rows if k.startswith('reached the last round'))
            assert finish == rows[key]
            item = {'seeds': [runs[0]['seed'], runs[-1]['seed']], 'completed': finish, 'strict': strict,
                    'entered_last_round': sum(x['rounds completed faithful'] >= h-1 for x in runs)}
            if 'check every' in rows:
                iso = sum(r['isomorphic to R^r'] is True for r in runs)
                if h <= 2:
                    assert iso == rows['isomorphic to R^r']
                item.update(check_every=rows['check every'], equal_by_name=sum(x['equals R^r by name'] for x in runs),
                            isomorphic=iso if h <= 2 else None,
                            first_refusals=dict(Counter(str(x['first refusal']) for x in runs
                                                       if x['first refusal'] is not None)))
                assert rows['equal to R^r by name'] == item['equal_by_name']
            else:
                item.update(equal_by_name=sum(x['equals P6^r'] for x in runs),
                            with_wait=sum(x['waited'] > 0 for x in runs))
                assert item['equal_by_name'] == rows['equal to P6^r']
            result[path.name] = item
        else:
            assert len(rows['knots']) == rows['rounds'][-1]['knots']
            result[path.name] = [
                {k: v for k,v in row.items() if k in ('round','knots','first refusal','births',
                                                      'prefixes read','prefixes faithful','births sharing a pair')}
                for row in rows['rounds']]
    log = OUT / 'log2_ingredients.py_shared_order_3_1_3_1_P6.log'
    if not log.is_file():
        result[log.name] = {'comparison': 'local console log unavailable'}
        return result
    header, rest = json.JSONDecoder().raw_decode(log.read_text())
    assert 'FileNotFoundError' in log.read_text()[rest:]
    result[log.name] = {k: v for k,v in header.items() if k != 'seconds'}
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pilot', action='store_true')
    args = ap.parse_args()
    data = load(OUT / 'selfcover_P6_base_0_r4.json')
    t = perf_counter()
    pilot = six_law_covers(data, 1)
    if args.pilot:
        print(pilot, 'seconds', perf_counter()-t)
        return
    report = {'six_law_parent_and_child': six_law_covers(data),
              'two_covers_exchanged_round_two': reordered_cover_witness(data),
              'recorded_49_law_held_pair_order': seven_law_order(),
              'archived_rows': archive()}
    (HERE / 'record_counts.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
