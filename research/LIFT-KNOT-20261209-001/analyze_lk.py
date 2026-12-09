"""Tallies of the lift, written to analysis.json. Run from the repository root after run.sh:
  .venv/bin/python -B research/LIFT-KNOT-20261209-001/analyze_lk.py
"""
from collections import Counter
from pathlib import Path
import glob
import json

HERE = Path(__file__).resolve().parent
WEIGHT2 = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]


def main():
    res = {}
    for mode in ('seen', 'own'):
        T = Counter(); bases = Counter()
        for f in sorted(glob.glob(str(HERE / f'out/{mode}_base_*.json'))):
            d = json.loads(Path(f).read_text())
            for r in d['results']:
                T['runs'] += 1; T['grown write by write'] += r['grown']
                if not r['grown']:
                    continue
                T['faithful'] += r['faithful']
                T['three forced parities, one per copy'] += len(r['forced_parities']) == 3
                free = all(x == 0 for x in r['five_name_parts_missing'])
                if mode == 'seen':
                    ok = r['missing'] == 16 and r['missing_is_all_equal_distinctions'] and free
                    T['the lifted knot: 16 words, all-equal distinctions, every part free'] += ok
                else:
                    ok = r['missing'] == 40 and sorted(map(list, r['allowed_distinction_patterns'])) == WEIGHT2
                    T['own pairs: 24 allowed words, distinctions of weight two'] += ok
                bases[Path(f).name] += ok
        res[mode] = {'tally': dict(T), 'by_base': dict(bases)}
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
