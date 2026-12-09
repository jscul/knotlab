"""Known answers for the late-kinds reads.

1. The 8 stored law-A histories regrown here (seeds 0, 2, 6, 8, 9, 10, 15, 16) equal the stored ones on their first
   3,000 births (`ONE-HISTORY-DEPTH-20261207-001/histories/A_s<seed>_b3000.json.gz`).
2. At the 150-name read, on every law-A history of the rate sample (`KIND-RATE-20261209-001/out/rate_A_*.json`, whose
   reader was exact over every pin): the read has the same number of births; every set the rate study listed whose
   pinned pair is held at that stage is among this study's held-pin kinds, with the same class; and every held-pin kind
   found here is in the rate study's list.
Run from the repository root:
  .venv/bin/python -B research/LATE-KINDS-20261209-001/known_answers.py
"""
from pathlib import Path
import glob
import gzip
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    out = {'regrown': {}, 'rate_150': {'histories': 0, 'rate_sets_held': 0, 'found': 0, 'missing': [], 'extra': [],
                                       'births_differ': []}}
    for s in (0, 2, 6, 8, 9, 10, 15, 16):
        mine = json.loads(gzip.decompress((HERE / 'histories' / f'A_{s}.json.gz').read_bytes()))['accepted']
        ref = json.loads(gzip.decompress((ROOT / f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz')
                                         .read_bytes()))['accepted']
        out['regrown'][s] = mine[:3000] == ref[:3000]
    rate = {}
    for f in glob.glob(str(ROOT / 'research/KIND-RATE-20261209-001/out/rate_A_*.json')):
        for r in json.load(open(f))['rows']:
            rate[r['seed']] = r
    o = out['rate_150']
    for p in sorted((HERE / 'out').glob('read_*_A_*.json')):
        seed = int(p.stem.split('_')[-1])
        if seed not in rate or rate[seed]['stalled']:
            continue
        mine = json.loads(p.read_text())
        rd, ref = mine['reads'].get('150'), rate[seed]['reads'].get('150')
        if rd is None or ref is None or 'sets' not in ref:
            continue
        o['histories'] += 1
        if rd['births'] != ref['births']:
            o['births_differ'].append(seed)
            continue
        h = json.loads(gzip.decompress((HERE / 'histories' / f'A_{seed}.json.gz').read_bytes()))
        kn = [tuple(sorted(k)) for k in h['start'] + h['accepted'][:rd['births']]]
        held = {p_ for k in kn for p_ in ((k[0], k[1]), (k[0], k[2]), (k[1], k[2]))}
        found = {(tuple(x['set']), x['class']) for x in rd['kinds'] if x['family'] == 'held'}
        listed = {(tuple(x['set']), x['class']) for x in ref['sets'] if tuple(sorted(x['pair'])) in held}
        o['rate_sets_held'] += len(listed)
        o['found'] += len(listed & found)
        o['missing'] += [[seed, list(S), c] for S, c in sorted(listed - found)]
        o['extra'] += [[seed, list(S), c] for S, c in sorted(found - {(tuple(x['set']), x['class'])
                                                                       for x in ref['sets']})]
    (HERE / 'out' / 'known_answers.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))
    assert all(out['regrown'].values()), 'a regrown history differs'
    assert not o['missing'] and not o['extra'] and not o['births_differ'], 'the 150-name read disagrees'


if __name__ == '__main__':
    main()
