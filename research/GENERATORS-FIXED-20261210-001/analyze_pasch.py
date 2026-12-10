"""Summarise G3b/c (pasch_*.jsonl) and score A2-A5, T7, T8."""
import json, glob, sys
import numpy as np
out = {}
for n in (21, 27):
    R = [json.loads(l) for f in sorted(glob.glob(f'runs/pasch_{n}_*.jsonl')) for l in open(f)]
    means = np.array([r['implied_mean'] for r in R]); unw = np.array([r['unwritten_crossing'] for r in R])
    mx = np.array([r['implied_max'] for r in R])
    impl_tot = np.array([r['implied_mean'] * r['unwritten_crossing'] for r in R])
    pasch_hit = np.array([(r['pasch_share_of_implied'] or 0) * r['implied_mean'] * r['unwritten_crossing'] for r in R])
    ratio = np.array([r['near_halves_mean'] / r['near_halves_random_mean'] for r in R])
    out[n] = {'draws': len(R), 'median_of_mean_implied': float(np.median(means)), 'mean_implied_range': [float(means.min()), float(means.max())],
              'max_implied': int(mx.max()), 'max_share_of_unwritten_crossing': float((mx / unw).max()),
              'pasch_share_pooled': float(pasch_hit.sum() / impl_tot.sum()), 'pasch_share_range': [float(min(r['pasch_share_of_implied'] for r in R)), float(max(r['pasch_share_of_implied'] for r in R))],
              'near_halves_ratio_median': float(np.median(ratio)), 'near_halves_ratio_range': [float(ratio.min()), float(ratio.max())],
              'near_halves_below_random_share': float(np.mean([r['near_halves_mean'] < r['near_halves_random_mean'] for r in R])),
              'near_halves_below_2sd': float(np.mean([r['near_halves_mean'] < r['near_halves_random_mean'] - 2 * r['near_halves_random_sd'] for r in R])),
              'near_halves_draws_mean': float(np.mean([r['near_halves_mean'] for r in R])), 'near_halves_random_mean': float(np.mean([r['near_halves_random_mean'] for r in R])),
              'knots_mean': float(np.mean([r['knots'] for r in R]))}
print(json.dumps(out, indent=1))
json.dump(out, open('runs/pasch_summary.json', 'w'), indent=1)
