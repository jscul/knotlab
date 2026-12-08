"""Two checks the advisor proposed on the depth-two credits, beyond deep_checks.py.

1. Other readings. The reader stops at its first depth-two credit of a write. For each credited write here, try
   every other pair of its names as operands: pair each earlier credited reading of one operand with each of the
   other, aligned so both force the same value (a reading's complement is a reading, since every knot is
   not-all-equal), merge the measured originals, and keep pairings whose two parts have disjoint causes and agree
   on shared originals. Each is then given the independent exact check, the parent omissions, the complete-original
   sibling and four-to-three.
2. Three-to-two. For the credit's own pair, held with an original third t before the write: pin t opposite to the
   free name's sign and ask for one complete original at which the pair takes its three remaining values before the
   write and only its two unequal values after.
Run from the repository root:
  .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/other_readings.py
"""
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from deep_checks import R, allowed, independent, V   # noqa: E402


def readings(cen, name, before_birth):
    """Each earlier credited reading forcing `name`: {original: value}, the forced value, causes, birth."""
    out = []
    for r in cen['closings']:
        if r['free'] == name and r['birth'] < before_birth:
            vals = {o: int(c) for o, c in zip(r['axes'][:-1], r['word'][:-1])}
            out.append({'birth': r['birth'], 'values': vals, 'forced': 1 - int(r['word'][-1]), 'causes': r['causes']})
    return out


def flip(rd):
    return {**rd, 'values': {o: 1 - v for o, v in rd['values'].items()}, 'forced': 1 - rd['forced']}


def three_to_two(before, after, pair, free, sign, third):
    p, q = pair
    fixed = (R.lit(free, sign), R.lit(third, 1 - sign))
    words = [w for w in product((0, 1), repeat=2) if w != (1 - sign, 1 - sign)]
    same = R.same_original(V, ((before, fixed + (R.lit(p, a), R.lit(q, b))) for a, b in words))
    if same is None:
        return {'passes': False, 'reason': 'no complete original holds all three values before'}
    pins = fixed + R.fixed_original(V, same)
    with R.Exact(before) as old, R.Exact(after) as new:
        pre = {f'{a}{b}': old.model(pins + (R.lit(p, a), R.lit(q, b))) is not None for a, b in words}
        post = {f'{a}{b}': new.model(pins + (R.lit(p, a), R.lit(q, b))) is not None for a, b in words}
    return {'passes': all(pre.values()) and {w for w, s in post.items() if s} == {w for w in pre if w[0] != w[1]},
            'before': pre, 'after': post}


def main():
    deep = json.loads((HERE / 'deep_checks.json').read_text())
    out = []
    for d in deep:
        tape = json.loads((HERE / f"tapes/{d['arm']}_s{d['seed']}.json").read_text())
        cen = json.loads((HERE / f"census/{d['arm']}_s{d['seed']}.json").read_text())
        base = [tuple(k) for k in tape['base']]
        upper = [tuple(k) for k, _ in tape['accepted']]
        b = d['birth']
        before, after = base + upper[:b - 1], base + upper[:b]
        write = d['write']
        free = d['axes'][-1]
        pair = [x for x in write if x != free]
        held_with = [k for k in before if pair[0] in k and pair[1] in k]
        thirds = [next(v for v in k if v not in pair) for k in held_with]
        ttt = [dict(three_to_two(before, after, pair, free, int(d['word'][-1]), t), third=t) for t in thirds if t < V]
        others = []
        for x, y in ((a, c) for a in write for c in write if a < c):
            z = next(v for v in write if v not in (x, y))
            if {x, y} == set(pair):
                continue
            for rx in readings(cen, x, b):
                for ry0 in readings(cen, y, b):
                    ry = ry0 if ry0['forced'] == rx['forced'] else flip(ry0)
                    if set(rx['causes']) & set(ry['causes']):
                        continue
                    shared = set(rx['values']) & set(ry['values'])
                    if any(rx['values'][o] != ry['values'][o] for o in shared):
                        continue
                    vals = {**rx['values'], **ry['values']}
                    axes = sorted(vals) + [z]
                    word = ''.join(str(vals[o]) for o in sorted(vals)) + str(rx['forced'])
                    causes = sorted(set(rx['causes']) | set(ry['causes']))
                    rec = {'operands': [x, y], 'free': z, 'parents': [rx['birth'], ry0['birth']], 'axes': axes,
                           'word': word, 'causes': causes,
                           'independent': independent(before, upper[b - 1], axes, word, causes)}
                    if rec['independent']['passes']:
                        comp = word.translate(str.maketrans('01', '10'))
                        rec['parent_omissions_return'] = [
                            allowed([k for i, k in enumerate(after) if i != len(base) + pb - 1], axes, word)
                            for pb in rec['parents']]
                        rec['sibling'] = all(R.transfer_fixed_original(V, before, after, tuple(axes), w, z)['passes'] for w in (word, comp))
                        rec['four_to_three'] = all(R.four_to_three(V, before, after, (x, y), z, int(w[-1]), {})['passes'] for w in (word, comp))
                    others.append(rec)
        rec = {'arm': d['arm'], 'seed': d['seed'], 'birth': b, 'write': write, 'credited_pair': pair,
               'pair_held_with': [list(k) for k in held_with], 'three_to_two': ttt,
               'other_readings_tried': len(others),
               'other_readings_passing_independent': sum(o['independent']['passes'] for o in others),
               'other_readings': others}
        out.append(rec)
        print(json.dumps({k: v for k, v in rec.items() if k != 'other_readings'}), flush=True)
        for o in others:
            if o['independent']['passes']:
                print('  passes:', json.dumps(o), flush=True)
    (HERE / 'other_readings.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
