"""Witness a cross-closure meeting for each legal smaller alternative."""

import argparse
import json
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from literal_replay import HERE, case_tape, fresh
from literal_reverse import full_predicate_check, make_constraints, read


def omitted_with_users(pairs, drops):
    omitted = set()
    dead = set()
    for birth, pair in enumerate(pairs, 1):
        if birth in drops or not dead.isdisjoint(pair):
            omitted.add(birth)
            dead.update(fresh(birth))
    return omitted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--limit', type=int)
    args = parser.parse_args()
    started = perf_counter()
    source = HERE / f'literal_exact_{args.seed}.json'
    exact = json.loads(source.read_text())
    pairs, inside, transitions = case_tape(exact['seed'], exact['target'], exact['root'])
    assert inside == exact['inside'] and transitions == [(exact['target'], True)]
    control = full_predicate_check(pairs[:10])
    rows = []
    for attempt in exact['smaller_closed_omitting_target'][:args.limit]:
        assert attempt['legal'] and not attempt['narrow'] and len(attempt['mixed_pair']) == 1
        cross_pair, = attempt['mixed_pair']
        omitted = omitted_with_users(pairs, set(inside) - set(attempt['kept']))
        assert len(omitted) == len(pairs) - attempt['paid']
        query = read(make_constraints(pairs, omitted), cross_pair)
        assert query['meets'], (attempt, query)
        rows.append({'kept': attempt['kept'], 'omitted': sorted(omitted), 'literal_meeting': query})
    print(json.dumps({'seed': exact['seed'], 'target': exact['target'], 'root': exact['root'],
                      'tape_sha256': exact['tape_sha256'], 'control_comparisons': control,
                      'crossing_witnesses': rows, 'seconds': round(perf_counter() - started, 3),
                      'peak_rss_kib': getrusage(RUSAGE_SELF).ru_maxrss}, indent=2))


if __name__ == '__main__':
    main()
