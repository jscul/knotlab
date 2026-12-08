"""Referee R1, item 4 support: how the post-hoc recount depends on its choice of exposure, and the finding's side claims.

Uses recount.py (the referee's own module) for spare bits and arms. Computes: the number of originals in the write of
every stored join (closed, span and knob arms); the open arm's expected joins at the closed arm's band rates when the
exposure is old writes with no original (all three names upper-born) instead of at most one; the make-up of the open
arm's old writes at 25 or more spare bits by originals in the knot; the knots wholly on the originals present
before each knob-arm join; and the same band-rate model applied to the knob arms themselves (their expected joins at
the closed arm's band rates on the same lower, under each exposure, against the joins seen).
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SPARE-BITS-20261208-001/referee-R1/posthoc.py
"""
from collections import Counter, defaultdict
from math import exp
from pathlib import Path
import glob
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recount as R   # noqa: E402  (the referee's own module)


def main():
    exposure = defaultdict(lambda: defaultdict(Counter))   # arm -> max originals allowed -> band -> old writes
    exposure_all = defaultdict(Counter)                    # arm -> band -> old writes
    joins = defaultdict(Counter)                           # arm -> originals in join write
    joins_band = defaultdict(Counter)
    high = defaultdict(Counter)                            # arm -> originals in knot, old writes at 25+
    before_join = []
    for d in R.DIRS:
        for f in sorted(glob.glob(str(d / '*.json'))):
            rows = json.loads(Path(f).read_text())
            tape = json.loads((R.ROOT / rows['tape']).read_text())
            cen = json.loads((R.ROOT / rows['census']).read_text())
            base = R.base_of(tape)
            per = R.spare_and_old(tape, base)
            a = R.arm(f, tape)
            V = tape['lower']
            for i in range(1, cen['births'] + 1):
                sb, old, no = per[i - 1]
                if not old:
                    continue
                exposure_all[a][R.band(sb)] += 1
                for m in (0, 1):
                    if no <= m:
                        exposure[a][m][R.band(sb)] += 1
                if sb >= 25:
                    high[a][no] += 1
            built = 'after_ten' in rows['tape'] or 'after10' in rows['tape']
            for r in rows['rows']:
                if r['first_failing'] is None and not (built and r['birth'] == 10):
                    k = tape['accepted'][r['birth'] - 1][0]
                    joins[a][sum(v < V for v in k)] += 1
                    joins_band[a][R.band(per[r['birth'] - 1][0])] += 1
                    if d == R.STUDY / 'rows':
                        on = sum(1 for kk, _ in tape['accepted'][:r['birth'] - 1] if max(kk) < V)
                        before_join.append([Path(f).stem, r['birth'], on])
    out = {'originals_in_join_writes': {k: dict(v) for k, v in joins.items()},
           'open_old_writes_at_25_plus_by_originals_in_knot': {k: dict(sorted(v.items())) for k, v in high.items() if 'open' in k},
           'knots_on_originals_before_each_knob_join': before_join, 'expected_open_joins': {}}
    for L in ('94', '139'):
        c, o = f'{L} closed 0.9', f'{L} open 0.9'
        for m in (0, 1):
            e = sum(exposure[o][m][b] * joins_band[c][b] / exposure[c][m][b] for b in R.BANDS if exposure[c][m][b])
            out['expected_open_joins'][f'{L}, exposure: old writes with at most {m} original(s)'] = {
                'expected': round(e, 3), 'p_zero': round(exp(-e), 4),
                'closed_exposure_by_band': [exposure[c][m][b] for b in R.BANDS],
                'open_exposure_by_band': [exposure[o][m][b] for b in R.BANDS],
                'closed_joins_by_band': [joins_band[c][b] for b in R.BANDS]}
    # the same band-rate model applied to the knob arms: expected joins at the closed arm's rates (same lower)
    from math import factorial
    def p_at_most(k, lam):
        return sum(exp(-lam) * lam ** i / factorial(i) for i in range(k + 1))
    out['knob_arms_at_closed_band_rates'] = {}
    for L in ('94', '139'):
        c = f'{L} closed 0.9'
        for knob in (f'{L} openc05 0.5', f'{L} openc07 0.7'):
            obs = sum(joins_band[knob].values())
            rec = {'observed': obs}
            for lab, m in (('all old writes', None), ('at most one original', 1), ('no original', 0)):
                if m is None:
                    ce = {b: sum(exposure_all[c][b] for _ in [0]) for b in R.BANDS}
                    oe = {b: exposure_all[knob][b] for b in R.BANDS}
                else:
                    ce = {b: exposure[c][m][b] for b in R.BANDS}
                    oe = {b: exposure[knob][m][b] for b in R.BANDS}
                e = sum(oe[b] * joins_band[c][b] / ce[b] for b in R.BANDS if ce[b])
                rec[lab] = {'expected': round(e, 2), 'p_observed_or_fewer': float(f'{p_at_most(obs, e):.2e}')}
            out['knob_arms_at_closed_band_rates'][knob] = rec
    (R.HERE / 'posthoc.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
