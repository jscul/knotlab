"""Referee R1: recheck stored census rows with the referee's own SAT code (Glucose 4, not the census's CaDiCaL).

Sample: every in-window row outside cohort 0, every row of three or more pairs outside cohort 0 (wide), every three-pair row
of a class other than (2, 2, 2), and a seeded stratified sample of the rest by law, read, three pairs or two, in window or
wide. For each: its missed words, its pairs, its class, whether every three-name part is free, its in-window flag.

  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/referee-R1/recheck_rows.py OUT.json [--per 6] [--seed 5]
"""
import argparse
import glob
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mysat import Stage, stage, klass  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--per', type=int, default=6); ap.add_argument('--seed', type=int, default=5)
    a = ap.parse_args()
    t0 = time.time()
    rng = random.Random(a.seed)
    rows = []
    for f in sorted(glob.glob(str(HERE.parent / 'out' / '*.json'))):
        j = json.loads(Path(f).read_text())
        law = 'A' if Path(f).name.startswith('A_') else 'W'
        for r in j['rows']:
            rows.append((law, j['history'], j['read'], j['lo'], Path(f).name, r))
    pick = []
    strata = defaultdict(list)
    for x in rows:
        law, hist, read, lo, fn, r = x
        if (r['in_window'] and lo > 0) or (r['pairs'] >= 3 and any(v >= 100 for v in r['set'])) or (r['pairs'] == 3 and r['class'] != [2, 2, 2]):
            pick.append(x)
        else:
            strata[(law, read, r['pairs'], r['in_window'], lo > 0)].append(x)
    must = len(pick)
    for key in sorted(strata):
        pick += rng.sample(strata[key], min(a.per, len(strata[key])))
    stages = {}
    results = []
    bad = []
    for law, hist, read, lo, fn, r in pick:
        if (hist, read) not in stages:
            stages[(hist, read)] = Stage(stage(hist, read))
        st = stages[(hist, read)]
        S = r['set']
        m = st.missed(S)
        free = st.parts_free(S)
        inw = all(lo <= v < lo + 100 for v in S)
        ok = (m == r['missing'] and len(m) // 2 == r['pairs'] and klass(m) == r['class'] and free == r['parts_free'] and inw == r['in_window'])
        results.append({'file': fn, 'set': S, 'pairs': r['pairs'], 'class': r['class'], 'in_window': r['in_window'], 'ok': ok})
        if not ok:
            bad.append({'file': fn, 'row': r, 'mine': {'missing': m, 'free': free, 'in_window': inw}})
    for st in stages.values():
        st.close()
    res = {'rows_in_census': len(rows), 'checked': len(results), 'forced_into_sample': must, 'mismatches': len(bad), 'bad': bad,
           'by_law_read': dict(Counter(f"{Path(x['file']).name[0]} read {x['file'].split('_r')[1].split('_')[0]}" for x in results)),
           'by_pairs': dict(Counter(x['pairs'] for x in results)),
           'by_class': dict(Counter(f"{x['pairs']}:{x['class']}" for x in results)),
           'wide_outside_window': sum(1 for x in results if not x['in_window']),
           'later_cohort_rows': sum(1 for x in results if any(v >= 100 for v in x['set'])),
           'seconds': round(time.time() - t0, 1), 'rows': results}
    Path(a.out).write_text(json.dumps(res, indent=1) + '\n')
    print({k: v for k, v in res.items() if k != 'rows'})


if __name__ == '__main__':
    main()
