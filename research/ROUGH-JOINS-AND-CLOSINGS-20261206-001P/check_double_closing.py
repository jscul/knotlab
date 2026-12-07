"""Recount the doubled-closing drift on cyclic type words and literal knot histories."""

import argparse
import importlib.util
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROW_READER = HERE.parent / 'ROUGH-WEAVE-20261206-001P' / 'check_step_balls.py'
CANONICAL_READER = HERE.parent / 'RANDOM-ORDER-WEAVE-20261206-001' / 'referee' / 'physical_menu.py'
KNOWN_CLASSES = HERE.parent / 'ROUGH-WEAVE-20261206-001' / 'referee' / 'small.json'


def load_source(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


literal = load_source('earlier_literal_step_reader', ROW_READER)
canonical = load_source('earlier_physical_name_reader', CANONICAL_READER).canonical

# u holds one knot, e an even count, b a blocked odd count >=3, c an offered odd count >=3.
WEIGHT = {'u': 6, 'e': 5, 'b': 4, 'c': 4}
BUMP = {'u': 'e', 'e': 'b', 'b': 'e', 'c': 'e'}
Q = frozenset(('u', 'e'))


def word_values(word):
    w = sum(WEIGHT[x] for x in word)
    d = sum(x in Q and word[i-1] in Q for i, x in enumerate(word))
    return w, d


def record_check(summary, counts, sums):
    n, odds, d, both_odd, closings = counts
    lw, ld = sums
    t = n + 2*closings
    assert lw >= 4*d
    assert ld >= 2*odds - 7*d
    assert n <= 2*odds + d
    assert 2*(2*lw+ld) >= t
    assert 2*odds == n - d + both_odd
    assert lw >= 4*(d + both_odd)
    assert ld >= 2*n - 9*d
    assert 2*lw + ld >= t
    drift = Fraction(2*lw+ld, 2*t)
    summary['parents'] += 1
    summary['fresh_triples'] += n
    summary['old_triples'] += closings
    summary['slots_recounted'] += t
    summary['parents_with_zero_drift_of_W'] += lw == 0
    summary['minimum_drift_of_Z'] = min(summary.get('minimum_drift_of_Z', drift), drift)


def check_words(maximum_n):
    by_size = {}
    for n in range(3, maximum_n + 1):
        summary = Counter()
        # Below five the real rule allows no old closings.
        for word in product('ueb' if n < 5 else 'uebc', repeat=n):
            w, d = word_values(word)
            odds = n - sum(x in Q for x in word)
            assert 2*w+d <= 13*n
            lw = ld = local_table = 0
            for i in range(n):
                c = word[i:] + word[:i]
                # Fresh on c[0],c[1]. Recount the whole child word.
                fw, fd = word_values((BUMP[c[0]], 'u', BUMP[c[1]]) + c[2:])
                lw += fw-w
                ld += fd-d
                neighbors_that_close = int(c[-1] == 'c') + int(c[1] == 'c')
                if c[0] == 'c':
                    # Close c[0]. Its surviving partners were c[-1] and c[1].
                    old_word = (BUMP[c[1]],) + c[2:-1] + (BUMP[c[-1]],)
                    ow, od = word_values(old_word)
                    lw += 2*(ow-w)
                    ld += 2*(od-d)
                    local_table += 2*neighbors_that_close
                elif c[0] in Q:
                    local_table += 4-2*neighbors_that_close
                else:
                    local_table += 8+2*neighbors_that_close
            assert lw == local_table
            both_odd = sum(x not in Q and word[i-1] not in Q for i, x in enumerate(word))
            record_check(summary, (n, odds, d, both_odd, word.count('c')), (lw, ld))
        by_size[n] = dict(summary)
    return by_size


def roster_values(rows):
    incident, held, single = literal.counts(rows)
    boundary = {x for p in single for x in p}
    odd = {x for x in boundary if incident[x] >= 3 and incident[x] % 2}
    w = sum(6 if incident[x] == 1 else 4 if x in odd else 5 for x in boundary)
    d = sum(x not in odd and y not in odd for x, y in single)
    return incident, held, single, w, d, odd


def earlier_potentials(rows):
    incident, _, single = literal.counts(rows)
    boundary = {x for p in single for x in p}
    one = sum(incident[x] == 1 for x in boundary)
    shortage = sum(max(3-incident[x], 0) for x in boundary)
    return len(single) + Fraction(one, 4), len(single) + Fraction(shortage, 4)


def roster_check(rows, levels, last_size, fixture):
    incident, held, single, w, d, odd = roster_values(rows)
    neighbors = {x: set() for x in incident}
    for x, y in held:
        neighbors[x].add(y)
        neighbors[y].add(x)
    fresh, old = literal.menu(rows, incident, held, single, neighbors)
    assert len(fresh) == len(single)
    assert 2*w + d <= 13*len(single)
    lw = ld = 0
    for t in sorted(fresh | old):
        slots = 1 if t in fresh else 2
        child = rows + (t,)
        _, _, _, nw, nd, _ = roster_values(child)
        lw += slots*(nw-w)
        ld += slots*(nd-d)
        if len(rows) < last_size:
            roster_check(child, levels, last_size, fixture)
    both_odd = sum(x in odd and y in odd for x, y in single)
    counts = (len(single), len(odd), d, both_odd, len(old))
    record_check(levels.setdefault(len(rows), Counter()), counts, (lw, ld))
    if rows == ((0, 1, 2), (0, 1, 3), (1, 2, 4), (0, 2, 5)):
        t = len(fresh)+2*len(old)
        assert (lw, ld, t) == (0, 24, 12)
        old_one, old_shortage = earlier_potentials(rows)
        delta_one = delta_shortage = 0
        single_action = {}
        for knot in fresh | old:
            slots = 2 if knot in old else 1
            next_one, next_shortage = earlier_potentials(rows + (knot,))
            _, _, _, next_w, next_d, _ = roster_values(rows + (knot,))
            change = (next_one-old_one, next_shortage-old_shortage, next_w-w, next_d-d)
            if knot in fresh:
                assert change == (1, Fraction(5, 4), 6, 3)
                single_action['fresh'] = list(map(str, change))
            else:
                assert change == (Fraction(-3, 2), Fraction(-3, 2), -6, 1)
                single_action['old'] = list(map(str, change))
            delta_one += slots*change[0]
            delta_shortage += slots*change[1]
        assert delta_one/t == Fraction(-1, 4)
        assert delta_shortage/t == Fraction(-1, 8)
        fixture.update(rows=rows, fresh=sorted(fresh), old=sorted(old), slots=t,
                       change_of_earlier_one_earlier_shortage_W_and_D_per_action=single_action,
                       earlier_one_knot_mean_change=str(delta_one/t),
                       earlier_shortage_mean_change=str(delta_shortage/t),
                       sum_change_W=lw, sum_change_D=ld,
                       mean_change_Z=str(Fraction(2*lw+ld, 2*t)))
    return fresh | old


def check_classes(maximum_knots):
    levels = {}
    reached = {canonical(literal.SEED)}
    earlier = {r['knots']: r for r in json.loads(KNOWN_CLASSES.read_text())['primary']}
    for size in range(1, maximum_knots+1):
        following = set()
        for rows in reached:
            offered = roster_check(rows, levels, 0, {})
            if size < maximum_knots:
                following.update(canonical(rows + (t,)) for t in offered)
        if size in earlier:
            assert len(reached) == earlier[size]['classes']
            assert levels[size]['fresh_triples'] + levels[size]['old_triples'] == earlier[size]['slots_over_classes']
        reached = following
    return levels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--word-length', type=int, default=8)
    parser.add_argument('--roster-knots', type=int, default=6)
    parser.add_argument('--class-knots', type=int, default=10)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    assert args.word_length >= 3 and args.roster_knots >= 4
    rosters, control = {}, {}
    roster_check(literal.SEED, rosters, args.roster_knots, control)
    assert control
    report = {
        'cyclic_type_word_checks': check_words(args.word_length),
        'physical_rosters_by_written_knots': rosters,
        'unlabelled_reached_rosters_by_written_knots': check_classes(args.class_knots),
        'scope': 'All ordered type words in the stated lengths. In lengths 3 and 4 closing flags are absent. From 5 any subset of names with odd count at least three may be flagged. Distinct linear readings of the same cycle are retained. Physical histories admit every distinct successor, and transition sums count both slots of each old write.',
        'checks': 'Recounted W,D on all children. Checked LW >= 4D, LD >= 2|O|-7D, N <= 2|O|+D and E(delta Z)>=1/4. Also counted odd-odd pairs X to check LW >= 4(D+X), LD >= 2N-9D and E(delta Z)>=1/2. Reconstructed the per-name contribution table from both neighbors on type words.',
        'reachable_zero_drift_control_for_W_alone': control,
    }
    body = json.dumps(report, indent=2, default=str) + '\n'
    if args.output:
        args.output.write_text(body)
    else:
        print(body, end='')


if __name__ == '__main__':
    main()
