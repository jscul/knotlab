"""Check the law count, deletion witnesses, and the scope of the holding criterion."""

import argparse
import json
from itertools import product
from pathlib import Path
from time import perf_counter

from gate import check_gate, prefix_gates
from tower import Readings


LISTS = ((0, 1, 4, 5, 6, 0), (0, 2, 3, 7, 8, 0))


def words(height):
    return tuple(product(range(3), repeat=height))


def allowed(row):
    return tuple(product(*((d, (d + 1) % 3) for d in row)))


def raw_laws(height):
    return [(p, q) for p in words(height) for q in allowed(p)]


def word_name(word):
    return ''.join(map(str, word))


def height_counts(pilot):
    rows = []
    for height in ((4,) if pilot else (2, 3, 4)):
        laws = raw_laws(height)
        for layer in ((2,) if pilot else range(2, height + 1)):
            d = height - layer
            prefixes = words(d)[:1] if pilot else words(d)
            for prefix in prefixes:
                selected = [(p, q) for p, q in laws if q[:d] == prefix]
                crossings = {p[:d] for p, _ in selected}
                anchors = {p for p, _ in selected}
                assert (len(crossings), len(anchors), len(selected)) == (
                    2**d, 2**d * 3**layer, 2**d * 6**layer)
            rows.append({'height': height, 'layer': layer, 'C prefixes checked': len(prefixes),
                         'crossings per prefix': len(crossings), 'anchors per prefix': len(anchors),
                         'laws per prefix': len(selected), 'tower laws': len(laws)})
    return rows


def majority(word):
    level = list(word)
    while len(level) > 1:
        level = [sum(level[j:j+3]) >= 2 for j in range(0, len(level), 3)]
    return level[0]


def private_labels():
    # Fix output 1. The uncovered row takes (0,0). Every other row has a
    # single 1, on its first or second member as recorded by the label.
    answers = []
    for hole in range(9):
        for covered in product((0, 1), repeat=8):
            labels = [*covered[:hole], None, *covered[hole:]]
            if all(labels[i] != (k + j) % 2 or labels[u] != (k + j) % 2
                   for k, seq in enumerate(LISTS) for j, (i, u) in enumerate(zip(seq, seq[1:]))):
                answers.append(labels)
                break
        else:
            raise AssertionError(f'no extension after uncovering row {hole}')
    return answers


def deletion_witnesses(pilot):
    w = words(3)
    index = {p: i for i, p in enumerate(w)}
    lower_words = words(2)
    covers = [tuple(lower_words.index(s) for s in allowed(t)) for t in lower_words]
    labels = private_labels()

    def check_private(values):
        o = int(majority(values))
        hole = next(i for i, cover in enumerate(covers) if all(values[j] == o for j in cover))
        label = labels[hole]
        pairs = [(1-o, 1-o) if k is None else ((o, 1-o) if k == 0 else (1-o, o)) for k in label]
        assert all(len({*pair, o}) == 2 for pair in pairs)
        assert all(len({*pair, values[j]}) == 2 for pair, cover in zip(pairs, covers) for j in cover)
        assert all(len({pairs[i][(k+s) % 2], pairs[j][(k+s) % 2], o}) == 2
                   for k, seq in enumerate(LISTS) for s, (i, j) in enumerate(zip(seq, seq[1:])))

    laws = raw_laws(3)
    chosen = laws[:1] if pilot else laws
    for p, q in chosen:
        left = set(product(*(((x-1) % 3, x) for x in p)))
        right = set(allowed(p))
        assert left & right == {p}
        a = [int(x in left) for x in w]
        b = [1 if x == p else 1-a[index[x]] for x in w]
        c = [int(x == q or x not in right) for x in w]
        assert majority(a) == majority(b) == majority(c) == 1
        failed = [(u, v) for u, v in laws if a[index[u]] == b[index[u]] == c[index[v]]]
        assert failed == [(p, q)]
        check_private(a[:9])
        check_private(b[:9])
    return {'individual laws with explicit raw and two private witnesses': len(chosen),
            'possible uncovered private rows checked': len(labels)}


def listed_pairs(pairs, output):
    return [tuple(sorted((pairs[i][(s + k) % 2], pairs[j][(s + k) % 2], output)))
            for k, seq in enumerate(LISTS) for s, (i, j) in enumerate(zip(seq, seq[1:]))]


def private(group, start, output):
    pairs = [(start + i, start + 9 + i) for i in range(9)]
    suffixes = words(2)
    rows = [(output, a, b) for a, b in pairs]
    inputs = [(group[suffixes.index(s)], a, b) for (a, b), t in zip(pairs, suffixes) for s in allowed(t)]
    return rows, listed_pairs(pairs, output) + inputs


def stages():
    w = words(3)
    index = {p: i for i, p in enumerate(w)}
    groups = tuple(tuple(range(27 * g, 27 * (g + 1))) for g in range(3))
    a, b, c = groups
    base = [(a[index[p]], b[index[p]], c[index[q]]) for p, q in raw_laws(3)]
    pairs = list(zip(a, b))
    new = 81, 82, 83
    fit = [j for j, p in enumerate(w) if p[0] in (0, 2)]

    def build(old_holder_starts, whole=False, alias=False):
        out = (*new[:2], c[0] if alias else new[2])
        parts = [private(g, 84+18*i, o) for i, (g, o) in enumerate(zip(groups, out))]
        placed = [(*pairs[p], out[2]) for p in (fit if alias else range(27))]
        if whole:
            placed.append(tuple(sorted(out)))
        if alias:
            selected = [0, 1, 2] if whole else [2]
            placed += [k for i in selected for k in parts[i][0]]
            placed += [k for i in selected for k in parts[i][1]]
        else:
            if whole:
                placed += [k for i in (0, 1) for batch in parts[i] for k in batch]
            for s in old_holder_starts:
                placed += listed_pairs(pairs[s:s+9], out[2])
        laid = set(base)
        births = []
        for knot in placed:
            knot = tuple(sorted(knot))
            if knot not in laid:
                births.append(knot)
                laid.add(knot)
        return births, out, whole

    return base, groups, {
        'one original nine-row holding': build([0]),
        'two disjoint original nine-row holdings': build([0, 18]),
        'whole crossing with C held by the other original nine rows': build([18], whole=True),
        'C output identified with input 000': build([], alias=True),
        'whole crossing, C output identified with input 000': build([], whole=True, alias=True),
    }


def read_stages(pilot):
    base, gs, candidates = stages()
    words3 = words(3)
    affected = {i for i, (_, _, c) in enumerate(base) if c in gs[2][:9]}
    assert len(affected) == 72

    def named(indices):
        return [[word_name(words3[base[i][0]]), word_name(words3[base[i][2]-54])] for i in sorted(indices)]

    results = {}
    for name, (outside, outs, whole) in candidates.items():
        if pilot:
            outside = outside[:1]
        full = base + outside
        held = set().union(*base)
        for k in outside:
            assert len(set(k)) == 3 and held.intersection(k)
            held.update(k)
        verdict = check_gate(full)
        prefixes = list(prefix_gates(base, outside))
        record = {'outside births': len(outside), 'eligible single births': len(outside),
                  'gate passes': verdict.passed, 'prefixes passing': sum(v.passed for v in prefixes),
                  'prefixes checked': len(prefixes)}
        results[name] = record
        if pilot:
            break
        assert verdict.passed and all(v.passed for v in prefixes)
        with Readings(full, gs) as r:
            layers = r.layers[0]
            t0, t2 = [[layers[2][i] for i in t] for t in ((0, 3, 6), (2, 5, 6))]
            top = layers[-1]
            active = set(range(len(full)))
            tower = set(range(len(base)))
            part = active - tower
            c_output = outs[2] + 1
            readable = [x+1 for x in outs]
            needed = set(r.needed(active, tower, top))
            record.update({'C equality in complete stage': r.equivalent(active, c_output, t0[2]),
                           'single law deletions retaining C equality': sum(
                               r.equivalent(active - {i}, c_output, t0[2]) for i in tower),
                           'top laws individually needed': len(needed),
                           'among affected 72 individually needed': len(needed & affected),
                           'affected law pairs still needed': named(needed & affected)})
            for title, retained in (('after all 72 removed', active - affected),
                                    ('after all tower laws removed', part)):
                record[title] = {'C output equals reading': r.equivalent(retained, c_output, t0[2]),
                                 'words at first raw crossing': len(r.words(retained, t0)),
                                 'words at second raw crossing': len(r.words(retained, t2)),
                                 'words at raw top': len(r.words(retained, top))}
            if whole:
                join = full.index(tuple(sorted(outs)))
                record['outputs equal their three readings'] = [
                    r.equivalent(active, y, t) for y, t in zip(readable, t0)]
                record['tower laws individually needed at selected raw crossing'] = len(r.needed(active, tower, t0))
                record['with joining knot removed'] = {
                    'output words with tower': len(r.words(active-{join}, readable)),
                    'output words without tower': len(r.words(part-{join}, readable)),
                    'raw crossing words without tower': len(r.words(part-{join}, t0)),
                    'tower laws individually needed for output implication': named(
                        r.needed(active - {join}, tower, readable))}
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    begin = perf_counter()
    result = {'height checks': height_counts(args.pilot),
              'original A and B parts': deletion_witnesses(args.pilot),
              'stages': read_stages(args.pilot)}
    result['seconds'] = round(perf_counter() - begin, 3)
    body = json.dumps(result, indent=2) + '\n'
    if args.output:
        args.output.write_text(body)
    else:
        print(body, end='')
