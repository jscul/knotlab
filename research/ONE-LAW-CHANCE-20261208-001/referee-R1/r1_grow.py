"""Referee R1, item 1a: rerun the authors' grower as a BLACK BOX (this script imports grow_chance.grow; nothing else of
the authors' is used) and compare the accepted knots and paying pairs with a stored history. Writes nothing outside
referee-R1/. Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/referee-R1/r1_grow.py CHANCE SEED BIRTHS STORED.json.gz [STORED2 ...]
"""
from pathlib import Path
import gzip, json, sys, time

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
import grow_chance   # black box


def main():
    chance, seed, births = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    t0 = time.time()
    out = grow_chance.grow(seed, births, chance)
    res = {'chance': chance, 'seed': seed, 'births': births, 'stalled': out['stalled_after_births'],
           'grown': len(out['accepted']), 'seconds': round(time.time() - t0, 1), 'compare': []}
    for s in sys.argv[4:]:
        h = json.loads(gzip.decompress((ROOT / s).read_bytes()))
        m = min(len(h['accepted']), len(out['accepted']))
        same_acc = h['accepted'][:m] == out['accepted'][:m]
        same_pay = (h.get('payers') or [])[:m] == out['payers'][:m] if h.get('payers') else None
        first_diff = next((i for i in range(m) if h['accepted'][i] != out['accepted'][i]), None)
        res['compare'].append({'stored': s, 'stored_len': len(h['accepted']), 'stored_stalled': h['stalled_after_births'],
                               'compared_prefix': m, 'same_accepted': same_acc, 'same_payers': same_pay,
                               'first_diff': first_diff, 'stored_chance': h.get('chance')})
    tag = f'grow_c{chance}_s{seed}_b{births}'
    (HERE / f'{tag}.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
