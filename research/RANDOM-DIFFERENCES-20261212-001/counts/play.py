"""Finite challenges to the exact-count and inherited-report arguments."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "draw"))
from menus import PairedHistory, Q, cross_counts


def four_steps(history, six):
    first = history.birth(six[:2])
    second = history.birth((six[2], first[0]))
    w = history.birth((six[3], second[0]))
    v = history.birth(six[4:])
    assert cross_counts(history.ids, w, v) == (0, 36)
    return first[1:], second[1:], w, v


def witness(k, further):
    h = PairedHistory()
    source = Q
    for _ in range(k):
        *_, source = four_steps(h, source)
    assert [row['birth_ids'] for row in h.reports] == [(4*i-1, 4*i) for i in range(1, k+1)]
    assert all(row['kind'] == 'new' for row in h.reports)
    prior = tuple(h.reports)
    d = h.birth(source[:2])
    latest = source[2:]
    for x in d[:4]:
        latest = h.birth((x, latest[0]))
    t = h.birth(d[4:])
    assert cross_counts(h.ids, latest, t) == (0, 0)
    for parts in h.parts:
        assert t in parts
    for _ in range(further):
        t = h.birth(t[:2])
    assert tuple(h.reports) == prior
    return dict(k=k, last=len(h.pairs), new=len(prior), common_births_after=6+further)


def old_division(repeats, *, same=False):
    h = PairedHistory()
    left, middle, w, v = four_steps(h, Q)
    new = h.birth(v[:2])
    sides = [[left, middle, w], [v[2:], new]]
    for j in range(repeats):
        for branch in (0, int(not same)):
            groups = sides[branch]
            # Use the two newest groups. No group will be shortened below two.
            x, y = groups[-2:]
            f = h.birth((x[0], y[0]))
            groups[-2:] = [x[1:], y[1:], f]
        r = (6+2*j, 7+2*j)
        found = [row for row in h.reports if row['birth_ids'] == r]
        if same:
            assert not found
        else:
            assert len(found) == 1 and found[0]['kind'] == 'inherited'
            if j:
                assert 6 in found[0]['ancestors_of_each_output'][0]
                assert 7 in found[0]['ancestors_of_each_output'][1]
    return dict(rounds=repeats, same_side=same, designated_inherited=0 if same else repeats,
                reports=[(row['birth_ids'], row['kind']) for row in h.reports])


def one_group(probes):
    h = PairedHistory()
    a = h.birth(Q[:2])
    b = h.birth((a[0], Q[2]))
    c = h.birth((a[1], Q[3]))
    for six in (b, c)[:probes]:
        l = h.birth(six[:2])
        i = h.birth((six[2], l[0]))
        w = h.birth((six[3], i[0]))
        v = h.birth(six[4:])
        assert cross_counts(h.ids, w, v) == (36, 36)
        h.birth((w[0], v[0]))
    four = a[2:]
    assert all(len({arm[x] for x in four}) == 1 for arm in h.ids)
    left = h.birth(four[:2])
    right = h.birth(four[2:])
    counts = cross_counts(h.ids, left, right)
    assert counts == ((0, 36) if probes == 2 else (36, 36))
    if probes == 2:
        assert h.reports[-1]['birth_ids'] == (14, 15) and h.reports[-1]['kind'] == 'new'
    return dict(probes=probes, steps=h.pairs, four=four, final_counts=counts)


def main(pilot):
    sizes = [0, 1] if pilot else [0, 1, 2, 5, 16, 33]
    turns = 3 if pilot else 36
    return {"one_group": [one_group(j) for j in (1, 2)], "exact": [witness(k, turns) for k in sizes],
            "opposite": old_division(turns), "negative": old_division(turns, same=True)}


if __name__ == '__main__':
    print(json.dumps(main('--pilot' in sys.argv), sort_keys=True, indent=1))
