"""Score the frozen predictions of WEAVE-ROOTS-20261218-001 on the held-out results.

usage: evaluate.py   (reads results/heldout.json, writes results/predictions.json)
Each prediction is evaluated by the exact rule stated in preregistration.md; a reading that the
data cannot supply is scored 'not available', never as a failure or a success.
"""
import json
from pathlib import Path

STUDY = Path(__file__).resolve().parent.parent
R = json.loads((STUDY / 'results' / 'heldout.json').read_text())
W, LOW = '3748', 2 / 1.2
EPOCHS = ('E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7')


def cell(w, g, key):
    return R['cells'][w][g][key]


def med(w, g, key, need=8):
    s = cell(w, g, key)['summary']
    return s['median'] if s['n'] >= need else None


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        out = [0.0] * len(v)
        for pos, i in enumerate(order):
            out[i] = pos
        return out
    a, b = ranks(xs), ranks(ys)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    den = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** .5
    return num / den if den else None


def score(ok):
    return 'not available' if ok is None else ('held' if ok else 'failed')


out = {}
out['F1 seed set fails the registered grade'] = score(not R['grades'][W]['SEED_SET']['pass'])
out['F2 grown pair passes all seven cells'] = score(R['grades'][W]['GROWN_HASH']['pass'])
g = R['stop_rule'][W]['grown_minus_seed']['64']
out['F3 grown minus seed at 16M 64->128: median >= 0.3, interval above 0'] = score(
    g['median'] >= .3 and g['ci'][0] > 0 if 'ci' in g else None)
out['F3b stop rule verdict is SEPARATION'] = score(R['stop_rule'][W]['verdict'] == 'SEPARATION')
pairs = [(med(W, 'GROWN_HASH', f'4000000:{r}'), med(W, 'GROWN_HASH', f'16000000:{r}')) for r in (16, 32, 64)]
out['F4 grown 16M median above 4M median at 16, 32, 64'] = score(
    None if any(a is None or b is None for a, b in pairs) else all(b > a for a, b in pairs))
m = med(W, 'GROWN_HASH', '16000000:256')
out["F5 grown 256->512 at 16M below 5/3"] = score(None if m is None else m < LOW)
m = med(W, 'GROWN_HASH', '16000000:128')
out["F5' grown 128->256 at 16M below 5/3"] = score(None if m is None else m < LOW)
s = R['covariate']['32']['small_x_lt_0.05']
out['F6 roots with 2r/shell < 0.05 read median >= 2.2 at 32->64 (pooled)'] = score(s['median'] >= 2.2 if s['n'] >= 8 else None)
t = R['heldout_fit_tests']
out['F7 birth epoch after x improves held-out median absolute error by < 0.1 (32 and 64)'] = score(
    t['32']['improvement'] < .1 and t['64']['improvement'] < .1)
sr = t['64']['seed_residual']
out['F8 seed residual from the x curve within +-0.25 at 64->128'] = score(abs(sr['median']) <= .25 if sr['n'] else None)
a, b, c = (med(W, 'SEED_SET', f'16000000:{r}') for r in (64, 512, 1024))
out['F9 seed 512->1024 and 1024->2048 exceed 64->128 by >= 0.3'] = score(
    None if None in (a, b, c) else (b - a >= .3 and c - a >= .3))
x = cell(W, 'SEED_SET', '16000000:64')
out['F10 seed mean minus median at 64->128 >= 0.3'] = score(x['mean'] - x['summary']['median'] >= .3)
d = R['drop_vs_inverse_shell']
out['F11 drop 32->64 minus 64->128 rises with 1/shell (Spearman > 0.3)'] = score(d['spearman'] > .3 if d['spearman'] is not None else None)
inv = [R['drift'][w]['bins']['inverse_mean_rho_L_ge_1024'] for w in ('3747', '3748', '3749')]
out['F12 1/E[C/L | L >= 1024] in [3.747, 3.751] at each weight'] = score(all(3.747 <= v <= 3.751 for v in inv))
signs = {}
for w in ('3747', '3749'):
    sgn = [R['stop_rule'][w]['grown_minus_seed']['64'].get('median'),
           R['attribution']['64']['per_weight'][w]['start'].get('median'),
           R['attribution']['64']['per_weight'][w]['selvage'].get('median')]
    signs[w] = [None if v is None else v > 0 for v in sgn]
out['F13 the three contrasts have the same sign at 3.747 and 3.749'] = score(
    None if None in signs['3747'] + signs['3749'] else signs['3747'] == signs['3749'])
rises = []
for r in (16, 32, 64):
    pts = [(i, med(W, e, f'16000000:{r}')) for i, e in enumerate(EPOCHS)]
    pts = [(i, v) for i, v in pts if v is not None]
    rises.append(spearman([p[0] for p in pts], [p[1] for p in pts]) if len(pts) >= 3 else None)
out['P5 epoch medians rise with epoch (Spearman >= 0.5 at 16, 32, 64)'] = score(
    None if None in rises else all(v >= .5 for v in rises))
out['P6 reading rises with log selvage at birth (Spearman > 0.2 at 16, 32, 64)'] = score(
    all(R['covariate'][r]['spearman_alpha_log_born_selvage'] > .2 for r in ('16', '32', '64')))
cd = [R['drift'][w]['compensator_4M_16M']['median'] for w in ('3747', '3748', '3749')]
out['P9 compensator drift 3.747 > 3.748 > 3.749 and positive at 3.747'] = score(cd[0] > cd[1] > cd[2] and cd[0] > 0)
out['A1 attribution at 64->128 (predicted SELVAGE)'] = R['attribution']['64']['verdict']
nt = R.get('nomination_test')
out['N1 nominated threshold epoch: younger pass and older fail'] = (
    'not available (no discovery nomination)' if nt is None else score(nt['younger_pass'] and nt['older_fail']))
out['_values'] = {'F12_inverse_rho': inv, 'P5_spearman': rises, 'P9_compensator_medians': cd,
                  'F7_improvement': {k: v['improvement'] for k, v in t.items()}, 'F8_seed_residual': sr, 'F9': [a, b, c],
                  'F10_mean_median': [x['mean'], x['summary']['median']], 'F11': d, 'F13_signs': signs, 'F4': pairs}
(STUDY / 'results' / 'predictions.json').write_text(json.dumps(out, indent=1) + '\n')
for k, v in out.items():
    if not k.startswith('_'):
        print(f'{v:>14}  {k}')
