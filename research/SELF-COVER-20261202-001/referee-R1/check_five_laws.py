"""Finite premises for the five-law argument in the referee report."""
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
import argparse
import json

FIVE = ((0,3,6), (0,4,7), (0,5,8), (1,3,7), (2,4,6))
FOUR = ((0,3,6), (1,3,7), (1,4,6), (0,4,7))


def outside_words(laws, focus):
    names = sorted(set().union(*map(set, laws)) - set(focus))
    good = []
    for bits in product((0,1), repeat=len(names)):
        values = dict(zip(names, bits))
        if all({values[x] for x in law if x in values} == {0,1}
               for law in laws if law != focus):
            good.append(bits)
    return {'law': focus, 'outside': names, 'tested': 2**len(names), 'count': len(good),
            'first_witness': good[0] if good else None}


def check(laws):
    names = sorted(set().union(*map(set, laws)))
    states = []
    for bits in product((0,1), repeat=len(names)):
        values = dict(zip(names, bits))
        if all(len({values[x] for x in law}) == 2 for law in laws):
            states.append(values)
    cardinalities = {t: len({tuple(v[x] for x in t) for v in states})
                     for t in combinations(names,3)}
    return {'outside_assignments': [outside_words(laws, law) for law in laws],
            'allowed_states': len(states), 'total_states': 2**len(names),
            'pairs_all_four': all(len({(v[a],v[b]) for v in states}) == 4
                                  for a,b in combinations(names,2)),
            'held_six': all(cardinalities[k] == 6 for k in laws),
            'unheld_triples_missing_a_word': [k for k,n in cardinalities.items() if k not in laws and n < 8],
            'unheld_triples': len(cardinalities) - len(laws)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    if parser.parse_args().pilot:
        t = perf_counter()
        print(outside_words(FIVE,FIVE[0]), 'seconds', perf_counter()-t)
        return
    results = {'five_laws': check(FIVE), 'four_laws_meeting_once': check(FOUR)}
    assert results['five_laws']['unheld_triples_missing_a_word'] == []
    assert all(r['count'] for r in results['five_laws']['outside_assignments'])
    assert len(results['four_laws_meeting_once']['unheld_triples_missing_a_word']) == 4
    Path(__file__).with_name('five_law_counts.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__ == '__main__':
    main()
