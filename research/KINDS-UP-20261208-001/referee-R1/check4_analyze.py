"""Item 4 sensitivity, analysis of check4_restricted_*.jsonl (referee's extension; not the frozen decision).

D1 with filled classes: per tape, the frozen statistic (size-matched share of sets missing two or more pairs, weighted by
1/pairs, differences averaged by the lesser count, sizes 4 to 8) between the originals-only probe's sets (lower) and the
upper-born-only probe's sets (upper), with the permutation null of check3. Also, within the originals-only probe, the D2
split (made by the bare lower vs changed or made by the upper) compared the same way.
Run from the repository root:
  .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check4_analyze.py
"""
from collections import defaultdict, Counter
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check3_decision import tape_value, sign, poisson_binomial_at_least   # noqa: E402  (referee's own)

PERMS = 2000


def compare(lo_rows, up_rows, rng):
    S = defaultdict(lambda: ([], []))
    for r in lo_rows:
        if 4 <= r['size'] <= 8:
            S[r['size']][0].append(r['pairs'])
    for r in up_rows:
        if 4 <= r['size'] <= 8:
            S[r['size']][1].append(r['pairs'])
    v = tape_value(S)
    cnt = Counter()
    if v is not None:
        for _ in range(PERMS):
            P = {}
            for n, (lo, up) in S.items():
                if lo and up:
                    pool = lo + up
                    rng.shuffle(pool)
                    P[n] = (pool[:len(lo)], pool[len(lo):])
            cnt[sign(tape_value(P))] += 1
    matched = {n: (len(lo), sum(p >= 2 for p in lo), len(up), sum(p >= 2 for p in up)) for n, (lo, up) in sorted(S.items()) if lo and up}
    return (None if v is None else float(v)), matched, {k: cnt[k] / PERMS for k in (1, -1, 0)} if v is not None else None


def main():
    rng = random.Random(1)
    recs = []
    for p in sorted(HERE.glob('check4_restricted_*.jsonl')):
        recs += [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    by_arm = defaultdict(list)
    for r in recs:
        by_arm[r['arm']].append(r)
    out = {}
    for arm, rs in sorted(by_arm.items()):
        res = {}
        for label, lo_f, up_f in (
                ('D1 filled: originals-only vs upper-born-only', lambda r: r['orig'], lambda r: r['up']),
                ('D2 within originals: made by bare lower vs changed/made by upper', lambda r: [x for x in r['orig'] if x['d2'] == 'lower'],
                 lambda r: [x for x in r['orig'] if x['d2'] == 'upper'])):
            per = {}
            for r in sorted(rs, key=lambda r: r['index']):
                v, matched, null = compare(lo_f(r), up_f(r), rng)
                per[r['stage']] = {'value': v, 'matched (lo, lo_multi, up, up_multi)': matched, 'null': null}
            sg = [sign(None if p['value'] is None else p['value']) for p in per.values()]
            pu = [(p['null'] or {}).get(1, 0.0) for p in per.values()]
            pd = [(p['null'] or {}).get(-1, 0.0) for p in per.values()]
            up, down = sg.count(1), sg.count(-1)
            res[label] = {'tapes': len(per), 'up': up, 'down': down, 'zero': sg.count(0), 'none': sg.count(None),
                          'null_P(>=obs up)': poisson_binomial_at_least(pu, up) if up else 1.0,
                          'null_P(>=obs down)': poisson_binomial_at_least(pd, down) if down else 1.0,
                          'pooled_counts_by_size (lo, lo_multi, up, up_multi)': {},
                          'per_tape': per}
            pool = defaultdict(lambda: [0, 0, 0, 0])
            for p in per.values():
                for n, c in p['matched (lo, lo_multi, up, up_multi)'].items():
                    for i in range(4):
                        pool[n][i] += c[i]
            res[label]['pooled_counts_by_size (lo, lo_multi, up, up_multi)'] = dict(sorted(pool.items()))
        # sizes and kinds found by the upper-born-only probe
        res['upper_born_only_kinds'] = Counter(f"{x['size']}|{x['pairs']}|{x['kind']}" for r in rs for x in r['up']).most_common()
        res['originals_only_max_pairs'] = max((x['pairs'] for r in rs for x in r['orig']), default=0)
        res['upper_born_only_max_pairs'] = max((x['pairs'] for r in rs for x in r['up']), default=0)
        out[arm] = res
    (HERE / 'check4_analyze.json').write_text(json.dumps(out, indent=1, default=str) + '\n')
    for arm, res in out.items():
        print(arm)
        for label in [k for k in res if k.startswith('D')]:
            r = res[label]
            print(f"  {label}: tapes {r['tapes']} up {r['up']} down {r['down']} zero {r['zero']} none {r['none']}  "
                  f"null P(>=obs up) {r['null_P(>=obs up)']:.4f}  P(>=obs down) {r['null_P(>=obs down)']:.4f}")
            print('     pooled by size (lo, lo_multi, up, up_multi):', r['pooled_counts_by_size (lo, lo_multi, up, up_multi)'])
            print('     per tape:', {t: (None if p['value'] is None else round(p['value'], 3)) for t, p in r['per_tape'].items()})
        print('  upper-born-only kinds:', res['upper_born_only_kinds'][:14], 'max pairs orig/up', res['originals_only_max_pairs'], res['upper_born_only_max_pairs'])


if __name__ == '__main__':
    main()
