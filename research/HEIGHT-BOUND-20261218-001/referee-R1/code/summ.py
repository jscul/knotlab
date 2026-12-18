import json, glob, os, math, statistics as st
from collections import defaultdict
A = defaultdict(lambda: defaultdict(list))
meta = defaultdict(list)
for f in sorted(glob.glob('out/rep/*.json')):
    d = json.load(open(f))
    arm = d['arm']
    meta[arm].append((d['n_illegal'], d['origin_mismatch'], d['F_fallback_births'], d['min_full_from16']))
    for c in d['checkpoints']:
        A[arm][c['n']].append(c)
def med(v): return st.median(v)
for arm in sorted(A):
    print('==', arm, 'tapes', len(meta[arm]), 'illegal', sum(m[0] for m in meta[arm]), 'origin mismatch', sum(m[1] for m in meta[arm]), 'F fallback', sum(m[2] for m in meta[arm]))
    for n in sorted(A[arm]):
        cs = A[arm][n]
        line = f"  n={n:6d} Np/n {med([c['Np']/n for c in cs]):.3f} [{min(c['Np']/n for c in cs):.3f},{max(c['Np']/n for c in cs):.3f}] Cnamed max {max(c['C_named'] for c in cs):.3f} Cblind {max(c['C_blind'] for c in cs):.3f} Rnamed {med([c['R_named'] for c in cs]):.3f} closed/n {med([c['closed']/n for c in cs]):.3f} h* {med([c['hstar'] for c in cs])} b* {med([c['bstar'] for c in cs])} ecc {med([c['ecc_seed'] for c in cs])} h*/ln n {med([c['hstar']/math.log(n) for c in cs]):.2f}"
        if 'C_pair' in cs[0]:
            line += f"\n           Cpair med {med([c['C_pair'] for c in cs]):.1f} [{min(c['C_pair'] for c in cs):.1f},{max(c['C_pair'] for c in cs):.1f}] Rpair med {med([c['R_pair'] for c in cs]):.3f} max {max(c['R_pair'] for c in cs):.3f} M/n {med([c['M']/n for c in cs]):.1f} degmax {med([c['deg_max'] for c in cs])} heavy birth/n {med([c['heavy_birth_frac'] for c in cs]):.3f} heavy h/h* {med([c['heavy_h']/c['hstar'] for c in cs]):.2f} half-mass names/L {med([c['names_for_half_mass']/c['L'] for c in cs]):.3f} 90%-mass names/L {med([c['names_for_90_mass']/c['L'] for c in cs]):.3f} top1% mass {med([c['top1pct_mass'] for c in cs]):.3f} knots for half charge/n {med([c['knots_for_half_charge']/n for c in cs]):.3f} heavy class sizes {[c['heavy_class_sizes'] for c in cs][:4]}"
        print(line)
