"""Referee R1, item 1b: rebuild every census tape from its stored history with my own code (no authors' modules),
and compare with tapes/*.json. Also check: names arrive in order of first appearance, no history stalled, the tape
reaches the birth that would bring name 500 (so it is not cut by the history's end), and the arm's seed lists.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/referee-R1/r1_tapes.py
"""
from pathlib import Path
import gzip, json, glob

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
W, N = 100, 500


def rebuild(h):
    knots = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    # names numbered by first appearance: each knot brings at most one new name, and it is the next one
    n = 0
    order_ok = True
    for k in knots:
        new = [v for v in k if v >= n]
        if new:
            if not (len(new) <= 3 and sorted(new) == list(range(n, n + len(new)))):
                order_ok = False
            n = max(k) + 1
    first = next(i for i, k in enumerate(knots) if max(k) >= W)
    base = [list(k) for k in knots[:first]]
    acc, n, stop = [], W, None
    for j, k in enumerate(knots[first:]):
        if max(k) >= N:
            stop = first + j
            break
        acc.append([list(k), 'fresh' if max(k) >= n else 'old'])
        n = max(n, max(k) + 1)
    return base, acc, order_ok, stop is not None, n


def main():
    out = {'tapes': [], 'mismatches': []}
    for f in sorted(glob.glob(str(STUDY / 'tapes/*.json'))):
        t = json.loads(Path(f).read_text())
        h = json.loads(gzip.decompress((ROOT / t['history']).read_bytes()))
        base, acc, order_ok, reached, n = rebuild(h)
        same = base == t['base'] and acc == t['accepted']
        fresh_in_base_lt_W = all(max(k) < W for k in base)
        rec = {'tape': Path(f).stem, 'history': t['history'], 'stalled': h['stalled_after_births'], 'chance': h.get('chance', 0.9),
               'seed': h['seed'], 'base': len(base), 'upper': len(acc), 'fresh': sum(k == 'fresh' for _, k in acc),
               'old': sum(k == 'old' for _, k in acc), 'names': n, 'order_ok': order_ok, 'reached_500': reached,
               'base_below_W': fresh_in_base_lt_W, 'same_as_stored': same,
               'old_wholly_lower': sum(1 for k, kind in acc if kind == 'old' and max(k) < W)}
        out['tapes'].append(rec)
        if not same:
            out['mismatches'].append(rec['tape'])
        print(json.dumps(rec), flush=True)
    # seed lists and stalls of the 9/10 arm beyond seed 16
    stalls = {}
    for f in sorted(glob.glob(str(STUDY / 'histories/*.json.gz'))):
        h = json.loads(gzip.decompress(Path(f).read_bytes()))
        stalls[Path(f).name] = h['stalled_after_births']
    out['history_stalls'] = stalls
    (HERE / 'r1_tapes.json').write_text(json.dumps(out, indent=1) + '\n')
    print('mismatches', out['mismatches'])
    print(json.dumps(stalls))


if __name__ == '__main__':
    main()
