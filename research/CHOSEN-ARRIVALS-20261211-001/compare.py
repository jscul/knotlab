"""Cross-check the literal schedules with the independently implemented physical menu."""
import argparse
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = runpy.run_path(str(HERE/'replay/reader.py'))['read_knots']


def check(c, pilot):
    seed, rows = c['start'], c['rows']
    law = 'positive' if c['variable_v'] else 'guide'
    end = c['choices'][0]['reverse_control']['through'] if pilot else len(rows)
    checks = dict(start=seed, schedule=c['schedule'], written=end-1, choices=0,
                  reverse_offered=0, rival_shut_out=0, offer_counts=[])
    present = set(rows[0])
    for i in range(1, end+1):
        now = rows[:i]
        r = read(now, seed, law)
        assert not r.error, (seed, law, c['schedule'], i, r.error)
        if i < end:
            u, v, x = rows[i]
            assert x not in present and frozenset((u, v)) in r.pairs, (seed, law, i, rows[i])
            present.add(x)
        for choice in c['choices']:
            rival = choice.get('alternative_same_target')
            if i == choice['before']:
                assert len(r.assignments) == 1
                checks['choices'] += 1
                checks['offer_counts'].append(len(r.pairs))
                if rival:
                    assert frozenset(rival['pair']) in r.pairs
            if rival and i in (choice['pending'], choice['finished']):
                assert frozenset(rival['pair']) not in r.pairs
                checks['rival_shut_out'] += 1
            rc = choice['reverse_control']
            if i == rc['through']:
                p = frozenset(rc['pair'])
                assert p not in r.pairs
                control = read(now, seed, law, reverse=True)
                assert not control.error
                assert (p in control.pairs) == rc['offered_if_reverse_unsuppressed']
                checks['reverse_offered'] += int(p in control.pairs)
    return checks


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', action='store_true')
    args = p.parse_args()
    cases = json.loads((HERE/'referee/prefixes.json').read_text())['cases']
    if args.pilot:
        cases = cases[3:4]
    print(json.dumps([check(c, args.pilot) for c in cases], indent=2))
