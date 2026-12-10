"""Referee R1: read the study's stored out/f_*.json (no import of the authors' code) and test whether
gamma >= 0.8 and the across-order agreement are forced by the final stage's share.
gamma = (e_f*H_f - e_h*H_h)/(H_f - H_h) >= (e_f - a)/(1 - a), a = H_h/H_f, since e_h <= 1 (E_m <= H_m)."""
import json, glob, os
from math import log2
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
rows = []
allH4eqS = True
for f in sorted(glob.glob(os.path.join(D, 'f_*.json'))):
    h = json.load(open(f))
    key = f"{h['arm']}_{h['seed']}"
    fin = h['orders']['law']['grid']['1200']
    Hf, Ef = fin['H']['4'], fin['F4']['E']['4']
    ef = Ef / Hf
    capf = log2(fin['F4']['words_of_B'])
    for oname, o in h['orders'].items():
        if o is None:
            continue
        for grp in ('grid', 'matched'):
            for t, r in o[grp].items():
                if abs(r['H']['4'] - r['S_bits']) > 1e-9:
                    allH4eqS = False
                    print('H4 != S_bits', key, oname, grp, t, r['H']['4'], r['S_bits'])
        hm = o['matched']['0.5']
        Hh, Eh = hm['H']['4'], hm['F4']['E']['4']
        a = Hh / Hf
        g = (Ef - Eh) / (Hf - Hh)
        lb = (ef - a) / (1 - a)
        rows.append((key, oname, round(ef, 3), round(Eh / Hh, 3), round(a, 3), round(g, 3), round(lb, 3),
                     round(hm['F4']['i'], 3), round(log2(hm['F4']['words_of_B']), 3), round(fin['F4']['i'], 3), round(capf, 3),
                     round(hm['knots'] / fin['knots'], 3)))
print('H4 == S_bits at every stored read:', allH4eqS)
print('key order e_final e_half alpha gamma gamma_lower_bound(e_h=1) i_half cap_half i_final cap_final knots_share')
for r in rows:
    print(*r)
# how many order-rows have gamma >= 0.8 forced by the bound
n = sum(1 for r in rows); forced = sum(1 for r in rows if r[6] >= 0.8)
print('rows', n, 'gamma>=0.8 forced by final share alone', forced, 'gamma>=0.8 observed', sum(1 for r in rows if r[5] >= 0.8))
