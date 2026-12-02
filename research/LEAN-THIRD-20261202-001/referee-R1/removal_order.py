"""Check a possible gap between unrestricted peeling and pair-rule orders.

On the distinctions held by each saved inclusion-minimal witness, enumerate
subcollections of every parent law on those distinctions. Use literal states
and test all possible last births. This is a bounded check on this substitution.
"""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from time import monotonic

from removal import OUT, load, tower


def inspect(support, laws, pilot):
    names = sorted({x for i in support for x in laws[i]})
    name_set = set(names)
    table = [i for i, triple in enumerate(laws) if set(triple) <= name_set]
    triples = [tuple(names.index(x) for x in laws[i]) for i in table]
    count = len(triples)
    accepted = [0] * count
    for state in range(1 << len(names)):
        for i, (a, b, c) in enumerate(triples):
            if not (state >> a & 1 == state >> b & 1 == state >> c & 1):
                accepted[i] |= 1 << state
    all_states = (1 << (1 << len(names))) - 1
    all_laws = (1 << count) - 1
    adjacency = [0] * count
    for i, j in combinations(range(count), 2):
        if len(set(triples[i]) & set(triples[j])) == 2:
            adjacency[i] |= 1 << j
            adjacency[j] |= 1 << i

    stop = min(1 << count, 4096) if pilot else 1 << count
    states = [all_states] * stop
    empty_core = bytearray(stop)
    grown = bytearray(stop)
    connected = bytearray(stop)
    empty_core[0] = 1
    grown[0] = 1
    connected[0] = 1
    tally = Counter()
    examples = {}
    for mask in range(1, stop):
        bit = mask & -mask
        states[mask] = states[mask ^ bit] & accepted[bit.bit_length() - 1]
        missing = all_laws ^ mask
        faithful = True
        while missing:
            bit = missing & -missing
            missing ^= bit
            if states[mask] & (all_states ^ accepted[bit.bit_length() - 1]) == 0:
                faithful = False
                break
        present = mask
        while present:
            bit = present & -present
            present ^= bit
            rest = mask ^ bit
            if empty_core[rest] and states[rest] != states[mask]:
                empty_core[mask] = 1
            if rest == 0 or adjacency[bit.bit_length() - 1] & rest:
                if connected[rest]:
                    connected[mask] = 1
                if faithful and grown[rest]:
                    grown[mask] = 1
        if faithful:
            tally['faithful'] += 1
        if faithful and connected[mask] and empty_core[mask]:
            tally['faithful, connected and empty core'] += 1
            if not grown[mask]:
                tally['faithful, connected and empty core but no birth order'] += 1
                if 'no birth order' not in examples:
                    examples['no birth order'] = [table[i] for i in range(count) if mask & (1 << i)]
        if grown[mask]:
            assert faithful and connected[mask] and empty_core[mask]
            tally['admit a birth order'] += 1
    return {'supporting saved laws': sorted(support), 'distinctions': names, 'all parent laws on them': table,
            'nonempty subcollections tested': stop - 1, 'results': dict(sorted(tally.items())), 'examples': examples}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    start = monotonic()
    laws = tower()
    records = {'core_minimal.json': load(OUT / 'core_minimal.json')['minimal self-forcing set']}
    for path in sorted(OUT.glob('third3_*.json')):
        d = load(path)
        if 'minimal' in d:
            records[path.name] = d['minimal']
    out = {'pilot': args.pilot, 'cases': {p: inspect(s, laws, args.pilot) for p, s in records.items()},
           'seconds': round(monotonic() - start, 3)}
    args.output.write_text(json.dumps(out, indent=2) + '\n')
    print('seconds', out['seconds'], 'nonempty subcollections inspected per support',
          [v['nonempty subcollections tested'] for v in out['cases'].values()])


if __name__ == '__main__':
    main()
