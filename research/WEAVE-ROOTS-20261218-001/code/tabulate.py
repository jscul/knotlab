"""Print the tables of finding.md from results/<cohort>.json (presentation only; decides nothing).

usage: tabulate.py heldout|discovery
"""
import json
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parent.parent
cohort = sys.argv[1] if len(sys.argv) > 1 else 'heldout'
R = json.loads((STUDY / 'results' / f'{cohort}.json').read_text())
W3 = ('3747', '3748', '3749')
CELLS = ('1000000:16', '1000000:32', '4000000:16', '4000000:32', '4000000:64', '16000000:32', '16000000:64')
GROUPS = ('SEED_SET', 'SEED_SINGLE', 'GROWN_HASH', 'DEEPEST', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'LATE_NARROW', 'LATE_WIDE')


def f(x, d=2):
    return '—' if x is None else f'{x:.{d}f}'


def ci(s):
    return f"{f(s.get('median'))} [{f(s['ci'][0])}, {f(s['ci'][1])}]" if 'ci' in s else f(s.get('median'))


print('### Registered seven cells and the 16M windows (median; eligible histories)\n')
for w in W3:
    print(f'\n**λ = {int(w) / 1000:.3f}** · stop rule: {R["stop_rule"][w]["verdict"]}\n')
    print('| Group | 1M 16→32 | 1M 32→64 | 4M 16→32 | 4M 32→64 | 4M 64→128 | 16M 32→64 | 16M 64→128 | Grade | 16M 128→256 | 16M 256→512 |')
    print('| --- |' + ' ---: |' * 10)
    for g in GROUPS:
        cells = [R['cells'][w][g][k]['summary'] for k in CELLS]
        extra = [R['cells'][w][g][f'16000000:{r}']['summary'] for r in (128, 256)]
        grade = R['grades'][w][g]
        txt = ['—' if c['n'] == 0 else f"{f(c['median'])} ({c['n']})" for c in cells + extra]
        print(f"| {g} | " + ' | '.join(txt[:7]) + f" | {'pass' if grade['pass'] else 'fail'} ({grade['cells_in_band']}/7) | " + ' | '.join(txt[7:]) + ' |')
print('\n### Grown pair minus seed set, paired by history, 16M (coverage ≥ 98.33%)\n')
print('| λ | 16→32 | 32→64 | 64→128 (primary) | verdict |')
print('| --- | --- | --- | --- | --- |')
for w in W3:
    s = R['stop_rule'][w]['grown_minus_seed']
    print(f"| {int(w) / 1000:.3f} | {ci(s['16'])} ({s['16']['n']}) | {ci(s['32'])} ({s['32']['n']}) | {ci(s['64'])} ({s['64']['n']}) | {R['stop_rule'][w]['verdict']} |")
print('\n### Attribution, paired by history, pooled over the three weights (coverage ≥ 95%)\n')
print('| Window | Late narrow − seed | Late wide − late narrow | Late wide − seed | Verdict |')
print('| --- | --- | --- | --- | --- |')
for r in ('32', '64'):
    a = R['attribution'][r]
    x, y, z = a['late_narrow_minus_seed'], a['late_wide_minus_late_narrow'], a['late_wide_minus_seed']
    print(f"| 16M {r}→{2 * int(r)} | {ci(x)} n={x['n']}, {x['verdict']} | {ci(y)} n={y['n']}, {y['verdict']} | {ci(z)} n={z['n']} | {a['verdict']} |")
print('\nPer weight (64→128): ' + '; '.join(
    f"{int(w) / 1000:.3f}: narrow−seed {f(R['attribution']['64']['per_weight'][w]['start'].get('median'))} (n={R['attribution']['64']['per_weight'][w]['start']['n']}), "
    f"wide−narrow {f(R['attribution']['64']['per_weight'][w]['selvage'].get('median'))}" for w in W3))
print('\n### Readings against x = log2(2r / mean seed shell over the ball), all weights pooled\n')
for r in ('16', '32', '64'):
    c = R['covariate'][r]
    print(f"\nWindow {r}→{2 * int(r)}: {c['n_roots']} roots; Spearman(α, x) = {f(c['spearman_alpha_x'], 3)}; "
          f"Spearman(α, log selvage over ball) = {f(c['spearman_alpha_log_selvage_at_construction'], 3)}; "
          f"Spearman(α, log own selvage at birth) = {f(c['spearman_alpha_log_born_selvage'], 3)}; "
          f"seed x median {f(c['seed_x'].get('median'))}, seed α median {f(c['seed_alpha'].get('median'))}")
    print('\n| x bin | roots | median α | median own-shell fill |')
    print('| ---: | ---: | ---: | ---: |')
    for b, v in c['by_xbin'].items():
        if v['n'] >= 5:
            print(f"| {b} | {v['n']} | {f(v['median'])} | {f(v['median_fill'])} |")
if 'heldout_fit_tests' in R:
    print('\n### Sealed discovery curve on held-out\n')
    for r, t in R['heldout_fit_tests'].items():
        print(f"- {r}→{2 * int(r)}: median abs. error {f(t['mae_x'], 3)} (x), {f(t['mae_x_epoch'], 3)} (x and epoch), "
              f"improvement {f(t['improvement'], 3)}; seed residual {ci(t['seed_residual'])} n={t['seed_residual']['n']}, {t['seed_residual'].get('verdict')}")
print('\n### Selvage walk\n')
print('| λ | compensator drift 4M→16M | 1/E[C/L ∣ L ≥ 1024] | mean μ at L < 128 | median L at 1M / 4M / 16M | median height at 16M | selvage spread in seed steps |')
print('| --- | --- | ---: | ---: | --- | ---: | ---: |')
for w in W3:
    d = R['drift'][w]
    L = R['selvage'][w]
    print(f"| {int(w) / 1000:.3f} | {ci({k: (v * 1e4 if isinstance(v, float) else [u * 1e4 for u in v] if k == 'ci' else v) for k, v in d['compensator_4M_16M'].items()})} ×10⁻⁴ | "
          f"{f(d['bins']['inverse_mean_rho_L_ge_1024'], 5)} | {f(d['bins']['mean_mu_L_lt_128'], 5)} | "
          f"{L['1000000']['median']:.0f} / {L['4000000']['median']:.0f} / {L['16000000']['median']:.0f} | {R['height'][w]['16000000']['median']:.0f} | "
          f"{f(R['selvage_from_seed_spread_16M'][w]['median'], 1)} |")
print('\nMean μ by ⌊log2 L⌋ (×10⁻⁴):')
for w in W3:
    b = R['drift'][w]['bins']['bins']
    print(f"- {int(w) / 1000:.3f}: " + ', '.join(f"{k}: {v['mean_mu'] * 1e4:.1f}" for k, v in b.items() if v['writes'] > 10000))
print(f"\nDrop α(32→64) − α(64→128) against 1/S̄: n = {R['drop_vs_inverse_shell']['n']}, Spearman = {f(R['drop_vs_inverse_shell']['spearman'], 3)}")
