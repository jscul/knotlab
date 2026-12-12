"""Independent finite checks for the projection argument. Run from the repo root."""
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys

from projections import MeetingTable, pair_masks, split_rank

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def knotlab(n, allowed):
    variables = 'abcdefgh'[:n]
    clauses = [' '.join(('~' if bit == '1' else '') + k
                        for k, bit in zip(variables, format(x, f'0{n}b')))
               for x in range(1 << n) if x not in allowed]
    job = subprocess.run([sys.executable, '-B', '-m', 'knotlab', 'check',
                          '--cnf', ';'.join(clauses), '--loops', *variables[:-1],
                          '--contact', variables[-1], '--json'], cwd=ROOT,
                         env={**os.environ, 'PYTHONPATH': str(ROOT / 'tools')},
                         text=True, capture_output=True)
    if job.returncode not in (0, 1):
        raise RuntimeError(job.stderr)
    result = json.loads(job.stdout)
    assert {int(w, 2) for w in result['allowed']} == allowed
    return {k: result[k] for k in ('binding', 'invisible_in_parts', 'coexistence', 'is_knot')}


def profile(n, support):
    # Of the two complementary masks retain only the one omitting the top bit.
    counts = Counter()
    for mask in range(1, 1 << (n-1)):
        size = min(mask.bit_count(), n - mask.bit_count())
        rank, quotient = split_rank(n, support, mask)
        counts[(size, rank, str(quotient))] += 1
    return [dict(smaller=size, rank=r, quotient=q, splits=count)
            for (size, r, q), count in sorted(counts.items())]


def three():
    eq, parity, clause = {0, 7}, {0, 3, 5, 6}, set(range(1, 8))
    # Each output sign is a product of three entries of [[1,1],[1,-1]].
    transformed = [sum((-1)**((x & y).bit_count()) for x in eq) for y in range(8)]
    assert transformed == [2 * (x in parity) for x in range(8)]
    out = {label: dict(allowed=sorted(s), check=knotlab(3, s), splits=profile(3, s))
           for label, s in [('equal', eq), ('even', parity), ('clause', clause)]}
    assert out['equal']['splits'] == out['even']['splits']
    assert [d['check']['is_knot'] for d in out.values()] == [False, True, True]
    assert out['clause']['splits'][0]['quotient'] == '8/7'
    return dict(inputs=out, transformed=transformed)


def control():
    # The two retained projection SETS are identical, even as labelled sets.
    i, j = 12, 3
    both = [{0, 12, 3, 10, 6, 9}, {0, 12, 3, 15, 10, 5}]
    assert all({x & mask for x in both[0]} == {x & mask for x in both[1]}
               for mask in (i, j))
    result = []
    for rows in both:
        t = MeetingTable(4, rows)
        assert t.predict(i, j) is None
        result.append(dict(missing=sorted(rows), a=t.count[i], b=t.count[j],
                           complete=sum(t.simultaneous(i, j))))
    assert [v['complete'] for v in result] == [0, 1]
    return result


def literal_birth(missing, primitive):
    # Spend the two high bits. Existentially quantify the two original letters.
    out = set()
    for old in range(64):
        for fresh in range(64):
            if not any(((pair << 6) | old) not in missing and
                       ((pair << 6) | fresh) in primitive for pair in range(4)):
                out.add((old << 6) | fresh)
    return out


def eight(label, weights, primitive):
    h = {x for x in range(256) if x.bit_count() in weights}
    allowed = set(range(256)) - h
    check = knotlab(8, allowed)
    assert check['is_knot']
    table = MeetingTable(8, h)
    assert all(table.count.values())
    ranks = profile(8, h)
    assert sum(r['splits'] for r in ranks) == 127
    # Independent physical join for one representative of each symmetric case.
    after = literal_birth(h, primitive)
    direct = [sum(1 for x in after if x < (x ^ (j << 6)) and (x ^ (j << 6)) in after)
              for j in pair_masks(6)]
    assert len(set(direct)) == 1
    classes = Counter()
    for i in pair_masks(8):
        for j in pair_masks(8):
            if i & j:
                continue
            a, b = table.count[i], table.count[j]
            q0, q1 = table.simultaneous(i, j)
            lo, hi = table.interval(i, j)
            assert lo <= q0 + q1 <= hi
            assert 32*q0 + 30*q1 == direct[0]
            classes[(a,b,lo,hi,q0,q1,table.predict(i,j))] += 1
    assert len(classes) == 1 and sum(classes.values()) == 420
    a,b,lo,hi,q0,q1,predicted = next(iter(classes))
    if label == 'primitive':
        assert allowed == primitive and (q0,q1) == (14,16)
        assert len(after) == 1920 and direct[0] == 928 and (lo, hi) == (30,30)
    return dict(missing_weights=sorted(weights), words=len(h), check=check, ranks=ranks,
                rank_allowed=profile(8, allowed), offers=28, ordered_trials=420,
                a=a, b=b, bounds=[lo,hi], simultaneous=[q0,q1], shortcut=predicted,
                after_words=len(after), after_per_watched_pair=direct[0],
                survivors=sum(v>0 for v in direct))


def main():
    result = {'three': three(), 'same_two_projections': control()}
    if '--pilot' not in sys.argv:
        allowed = {int(w, 2) for w in json.loads((HERE.parent/'primitive.json').read_text())['allowed']}
        inputs = {'primitive': {2,4,6}, 'outer': {1,7}, 'inner': {3,5}}
        result['eight'] = e = {k: eight(k,w,allowed) for k,w in inputs.items()}
        def ranks(k):
            return [(v['smaller'],v['rank'],v['splits']) for v in e[k]['ranks']]
        assert ranks('outer') == ranks('inner')
        assert (e['outer']['survivors'],e['inner']['survivors']) == (0,15)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
