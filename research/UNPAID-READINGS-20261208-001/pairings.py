"""What stops a depth-two reading being paid: every stored reading of each row read at nominal depth two.

For one census file, take every credited row of nominal depth two or more (the reader found two credited parts).
For each pair of names (x, y) of its write, with z the third, pair every earlier credited reading of x with every
earlier credited reading of y (a reading of a name is a credited closing whose free name it is; its complement is
also a reading, since every knot is not-all-equal, so the second is aligned to force the same value). Each pairing
climbs a ladder of tests and stops at the first it fails:
  compatible  the two parts share no lower cause and agree on shared originals
  full        every word of the merged panel has a state before the write
  table       after the write exactly the word and its complement are lost
  causes      omitting each of the four lower causes alone returns the word
  parents     omitting either part's own closing returns the word
  four_three  the archived four-to-three test (both words): the pair takes all four values at one complete original
A pairing passing all six is a paid candidate; it also gets the complete-original sibling. For the row, record the
furthest rung any pairing reached, and for the reader's own operand pair whether it was held before the write and
whether each earlier third is an original. Run from the repository root:
  prlimit --as=4294967296 -- .venv/bin/python -B research/UNPAID-READINGS-20261208-001/pairings.py CENSUS.json OUT.json
"""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/TWO-CONSTITUENTS-20261208-001'))
sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
from deep_checks import R, allowed, independent   # noqa: E402
from sim import lower   # noqa: E402

RUNGS = ['compatible', 'full', 'table', 'causes', 'parents', 'four_three']


def readings(rows, name, before_birth):
    out = []
    for r in rows:
        if r['free'] == name and r['birth'] < before_birth:
            vals = {o: int(c) for o, c in zip(r['axes'][:-1], r['word'][:-1])}
            out.append({'birth': r['birth'], 'values': vals, 'forced': 1 - int(r['word'][-1]), 'causes': r['causes']})
    return out


def climb(V, base, upper, b, x, y, z, rx, ry):
    """Return (last rung passed or None, record)."""
    if ry['forced'] != rx['forced']:
        ry = {**ry, 'values': {o: 1 - v for o, v in ry['values'].items()}, 'forced': 1 - ry['forced']}
    rec = {'operands': [x, y], 'free': z, 'parents': [rx['birth'], ry['birth']]}
    shared = set(rx['values']) & set(ry['values'])
    if set(rx['causes']) & set(ry['causes']) or any(rx['values'][o] != ry['values'][o] for o in shared):
        return None, {**rec, 'failed': 'compatible'}
    vals = {**rx['values'], **ry['values']}
    axes = sorted(vals) + [z]
    word = ''.join(str(vals[o]) for o in sorted(vals)) + str(rx['forced'])
    causes = sorted(set(rx['causes']) | set(ry['causes']))
    rec.update(axes=axes, word=word, causes=causes)
    before, after = base + upper[:b - 1], base + upper[:b]
    ind = independent(before, upper[b - 1], axes, word, causes)
    if not ind['passes']:
        failed = {'not_full_before': 'full', 'table': 'table'}.get(ind.get('failed'), 'causes')
        last = RUNGS[RUNGS.index(failed) - 1]
        return last, {**rec, 'failed': failed, 'returning': ind.get('returning')}
    comp = word.translate(str.maketrans('01', '10'))
    par = [allowed([k for i, k in enumerate(after) if i != len(base) + pb - 1], axes, word) for pb in rec['parents']]
    if not all(par):
        return 'causes', {**rec, 'failed': 'parents', 'parent_returns': par}
    ftt = all(R.four_to_three(V, before, after, (x, y), z, int(w[-1]), {})['passes'] for w in (word, comp))
    if not ftt:
        return 'parents', {**rec, 'failed': 'four_three'}
    sib = all(R.transfer_fixed_original(V, before, after, tuple(axes), w, z)['passes'] for w in (word, comp))
    return 'four_three', {**rec, 'failed': None, 'sibling': sib}


def main():
    p = ArgumentParser()
    p.add_argument('census'); p.add_argument('out')
    a = p.parse_args()
    c = json.loads(Path(a.census).read_text())
    tape = json.loads((ROOT / c['tape']).read_text())
    V = tape['lower']
    base = [tuple(k) for k in (tape.get('base') or lower(V))]
    upper = [tuple(t) for t, _ in tape['accepted']]
    rows = c['closings']
    out = []
    t0 = time.time()
    for r in rows:
        if r['nominal_depth'] < 2:
            continue
        b = r['birth']
        write = list(upper[b - 1])
        assert sorted(write) == sorted(r['operands'] + [r['free']]), (b, write, r['operands'], r['free'])
        before = base + upper[:b - 1]
        p_, q_ = r['operands']
        held = [list(k) for k in before if p_ in k and q_ in k]
        best, best_rec, tried, by_rung = None, None, 0, {k: 0 for k in RUNGS + ['none']}
        for x, y in ((write[0], write[1]), (write[0], write[2]), (write[1], write[2])):
            z = next(v for v in write if v not in (x, y))
            for rx in readings(rows, x, b):
                for ry in readings(rows, y, b):
                    tried += 1
                    last, rec = climb(V, base, upper, b, x, y, z, rx, ry)
                    by_rung[last or 'none'] += 1
                    if best_rec is None or (last is not None and (best is None or RUNGS.index(last) > RUNGS.index(best))):
                        best, best_rec = last, rec
        out.append({'birth': b, 'n': r['n'], 'write': write, 'reader_depth': r['depth'], 'reader_operands': r['operands'],
                    'reader_free': r['free'], 'reader_causes': r['causes'], 'held_before': r['held_before'],
                    'pair_held_with': held, 'earlier_thirds_original': [next(v for v in k if v not in (p_, q_)) < V for k in held],
                    'pairings': tried, 'furthest_by_pairing': by_rung, 'furthest': best,
                    'first_failing': best_rec['failed'] if best_rec else 'no_pairing', 'best': best_rec})
        print(json.dumps({k: out[-1][k] for k in ('birth', 'reader_depth', 'pairings', 'furthest', 'first_failing')}), flush=True)
    Path(a.out).write_text(json.dumps({'census': a.census, 'tape': c['tape'], 'lower': V, 'rows': out,
                                       'seconds': round(time.time() - t0, 1)}, indent=1) + '\n')


if __name__ == '__main__':
    main()
