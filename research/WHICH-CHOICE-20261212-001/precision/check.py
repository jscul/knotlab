"""Two actual histories, one name matching, and every measured pair under it."""
import argparse
import json
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "TWO-COUNTS-20261212-001"
sys.path.insert(0, str(PRIOR / "reduced"))
from marked import Tape, measure, val
from replay import direct, physical, step, trial


def build(t, moved):
    tape = Tape()
    for tag, left, right in [
        ("A", "S", "S"), ("v", "S", "A"), ("B", "v", "v"),
        ("U", "v", "v"), ("W", "v", "U"), ("X", "v", "U"),
        ("D", "W", "W"), ("E", "W", "W"), ("F", "D", "D"),
        ("G", "W", "D"), ("H", "E", "F"), ("I", "U", "U"),
        ("J", "U", "U"),
    ]:
        tape.make(tag, left, right)

    def live(tag):
        return list(tape.remaining[tape.sites[tag]])

    arms = [{2: [], 10: [], 16: []} for _ in range(3)]
    arms[0][10].append(live("S") + live("A"))
    calls = [(0, "B", t - 1 + moved), (1, "I", 2),
             (1, "J", 2*t - 3), (2, "X", 2*t + 1 - moved)]
    for site, tag, count in calls:
        while True:
            k, l, m = (tag + suffix for suffix in (".K", ".L", ".M"))
            tape.make(k, tag, tag)
            tape.make(l, tag, k)
            tape.make(m, tag, l)
            arm = live(k) + live(l) + live(m)
            assert [len(live(s)) for s in (k, l, m)] == [5, 5, 6]
            arms[site][16].append(arm)
            if count == 2:
                arms[site][2].append(live(tag))
                break
            child = tag + ".N"
            tape.make(child, tag, tag)
            tag, count = child, count - 1
    assert len(tape.steps) == 20*t - 11
    return tape, arms


def matching(old, new, within):
    old_tape, old_arms = old
    new_tape, new_arms = new
    target = [{size: arms.copy() for size, arms in site.items()} for site in new_arms]
    if within:
        target[0][2][0], target[2][2][0] = target[2][2][0], target[0][2][0]
        marked = old_arms[0][2][0][0]
    else:
        target[2][16].insert(0, target[0][16].pop())
        marked = old_arms[2][16][0][0]
    match = {}
    for a, b in zip(old_arms, target, strict=True):
        for size in a:
            for first, second in zip(a[size], b[size], strict=True):
                match.update(zip(first, second, strict=True))
    old_names = set().union(*old_tape.remaining)
    new_names = set().union(*new_tape.remaining)
    extras = old_names - match.keys()
    assert len(extras) == 26 and extras == new_names - set(match.values())
    match.update((i, i) for i in extras)
    assert set(match) == old_names and set(match.values()) == new_names
    assert match[4] == 4 and match[79] == 79
    return match, marked


def arm_formula(arms, labels):
    sizes = [sum(map(len, by_size.values())) for by_size in arms]
    z = 1 + sum(sizes[i]*sizes[j] for i, j in combinations(range(3), 2))
    by_knot = {}
    for site, by_size in enumerate(arms):
        for size, collection in by_size.items():
            for number, letters in enumerate(collection):
                for position, name in enumerate(letters):
                    group = 0 if size == 2 else min(position // 5, 2)
                    width = 2 if size == 2 else 6 if group == 2 else 5
                    role = (site, size, number, group, width)
                    assert by_knot.setdefault(labels[name], role) == role
    free = {2: F(1), 5: F(14, 15), 6: F(30, 31)}

    def entries(i, j):
        if i not in by_knot or j not in by_knot:
            return None
        a, b = by_knot[i], by_knot[j]
        s, v = a[0], b[0]
        q = F(sum(sizes) - sizes[s], z)
        if a[:3] != b[:3]:
            f = sum(sizes) - sizes[s] if s == v else 1 + sizes[3-s-v]
            return F(1, 2) - free[a[4]]*free[b[4]]*F(f, z), F(1, 2)
        if a[1] == 2:
            return 0, 1-q
        if a[3] == b[3]:
            return 0, F(1 << (a[4]-1), (1 << a[4])-2)
        if 6 in (a[4], b[4]):
            return F(3, 62), F(1, 2)
        den = 225 if a[1] == 10 else 6975
        r = (2*q-1)/den
        return (1-F(14, 15)**2+3*r)/2, (1-r)/2

    return entries


def full_table(tape, arms):
    values, _ = measure(tape.state)
    labels = {letter: knot for knot, names in enumerate(tape.remaining) for letter in names}
    rows = {ij: tuple(F(*v) for v in row[:2]) for ij, row in values.items()}
    predicted = arm_formula(arms, labels)
    for (i, j), row in rows.items():
        expected = predicted(i, j)
        if expected is not None:
            assert expected == row, (i, j, expected, row)
    return lambda i, j: val(rows, labels[i], labels[j])


def physical_offer(tape, survivor, rows):
    # Read the original conjoin-and-forget relation independently of tree transfer.
    state = physical([tuple(row[1:]) for row in tape.steps])
    pair = (4, 79)
    for i, j in combinations((*pair, survivor), 2):
        _, fractions, offered = direct(state, i, j)
        assert offered and tuple(F(*r) for r in fractions[:2]) == rows(i, j)
    after = step(state, pair, len(tape.steps))
    fresh = min(after.live - state.live)
    _, fractions, offered = direct(after, survivor, fresh)
    actual = after.attempt(trial((survivor, fresh), len(tape.steps)+1))[0]
    assert bool(actual) == offered
    return dict(survivor=survivor, fresh=fresh, loss=str(F(*fractions[0])), allowed=offered)


def compare(t, old, new, within, direct_check):
    first, second = old[0], new[0]
    match, marked = matching(old, new, within)
    a = full_table(*old)
    b = a if within else full_table(*new)
    counts = Counter((a(i, j), b(match[i], match[j])) for i, j in combinations(sorted(match), 2))
    delta_d, delta_u = (max(abs(left[k] - right[k]) for left, right in counts)
                        for k in (0, 1))
    if within:
        assert max(delta_d, delta_u) == F(15, 62*t)
    else:
        largest = F(30, 31) * F(8*t-5, 4*t*(8*t+1))
        assert F(1, 6*t) < largest == max(delta_d, delta_u) <= F(1, 2*t)
    options = [(first, marked, a), (second, match[marked], b)]
    if direct_check:
        outcomes = [physical_offer(*opt) for opt in options]
    else:
        outcomes = [tp.spend(4, 79, i) for tp, i, _ in options]
    assert [row['allowed'] for row in outcomes] == [not within, within]
    # Nearest rounding, ties to even. Rounding Fraction never converts to a float.
    grids = {}
    for n in (1, 2, 4, 8, 10, 16, 32, 100):
        diff = sum(count for (lrow, rrow), count in counts.items()
                   if any(round(n*x) != round(n*y) for x, y in zip(lrow, rrow)))
        grids[str(n)] = diff
    return dict(pairs=sum(counts.values()), max_d=str(delta_d), max_u=str(delta_u),
                unequal_rounded_pairs_by_grid_denominator=grids, post=outcomes)


def run(t, direct_check):
    base, moved = build(t, 0), build(t, 1)
    if t == 3:
        prior = json.loads((PRIOR / "reduced" / "marked.json").read_text())
        assert base[0].steps == prior['tie']['writes']
    return dict(t=t, births=len(base[0].steps), names=sum(map(len, base[0].remaining)),
                direct_post=direct_check,
                distinct=compare(t, base, moved, False, direct_check),
                permutation=compare(t, base, base, True, direct_check))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    out = [run(3, True)]
    if not args.pilot:
        out.append(run(5, True))
    print(json.dumps(out, indent=2))
