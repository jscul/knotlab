"""Rule out every last ordinary parent group on each of the two successful classes."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ONE_PAIR = ((0, 1, 2), (0, 1, 3), (2, 4, 5), (3, 6, 7), (4, 6, 8), (5, 7, 8))
STOCK = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))
CONTROL = ((0, 1, 3), (1, 2, 4), (2, 0, 5), (3, 4, 5))


def examine(knots):
    # A closed final round has no fresh distinctions and no sharing between births.
    held = {x: [j for j, k in enumerate(knots) if x in k] for k in knots for x in k}
    assert all(len(js) == 2 for js in held.values())
    all_knots = set(range(len(knots)))
    meetings = {i: {j for j in all_knots - {i} if set(knots[j]) & set(k)} for i, k in enumerate(knots)}
    by_reason = Counter()
    singles, passed = [], []
    for count in range(1, len(knots) + 1):
        for born in combinations(range(len(knots)), count):
            old = all_knots.difference(born)
            if any(meetings[i].difference(old) for i in born):
                by_reason['two births share a distinction'] += 1
                continue
            failures = []
            for i in born:
                parents = sorted(meetings[i])
                missing = [list(pair) for pair in combinations(parents, 2)
                           if not old.intersection(*(meetings[p] for p in pair))]
                if len(parents) != len(knots[i]):
                    reason = 'two distinctions from the same parent'
                elif missing:
                    reason = 'two parents lack a common old witness'
                elif old.intersection(*(meetings[p] for p in parents)):
                    reason = 'all parents have one common old witness'
                else:
                    reason = 'passes necessary parent checks'
                if reason != 'passes necessary parent checks':
                    failures.append(reason)
                if count == 1:
                    singles.append(dict(birth=list(knots[i]), parents=parents,
                                        missing_witness_pairs=missing, outcome=reason))
            if failures:
                by_reason[sorted(failures)[0]] += 1
            else:
                passed.append(list(born))
                by_reason['passes necessary parent checks'] += 1
    return dict(supports=knots, counts=by_reason, surviving_birth_sets=passed, single_birth_checks=singles)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    pilot = parser.parse_args().pilot
    start = perf_counter()
    out = {'four-knot positive control': examine(CONTROL)}
    # Three pairwise meeting old knots, each with one loose distinction. Their one
    # group has three parents, zero next demand and ordinary input count one.
    # The two fresh-count cuts each reduce one to zero.
    assert [3] in out['four-knot positive control']['surviving_birth_sets']
    if not pilot:
        for name, knots in [('one doubled pair', ONE_PAIR), ('three doubled pairs', STOCK)]:
            row = examine(knots)
            assert sum(row['counts'].values()) == 63
            assert not row['surviving_birth_sets']
            out[name] = row
    out['elapsed_seconds'] = perf_counter() - start
    if not pilot:
        (HERE / 'last_round.json').write_text(json.dumps(out, indent=2) + '\n')
    print(out['elapsed_seconds'], {k: dict(v['counts']) for k, v in out.items() if isinstance(v, dict)})
