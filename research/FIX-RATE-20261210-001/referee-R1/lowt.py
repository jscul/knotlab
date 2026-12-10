"""Referee R1, item 3: is the agreement of i(F4) at matched S-bits a near-cap effect?  Read every order at lower matched
S-bits (t = 1/8 and 1/4 of the final stage's bits) with the referee's own reader, beside the stored t = 1/2.
Usage (repository root): .venv/bin/python -B research/FIX-RATE-20261210-001/referee-R1/lowt.py KEY [t ...]
Writes referee-R1/lowt_<key>.json."""
from math import log2
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import r1_reader as RR   # noqa: E402
import reorder as RO     # noqa: E402  (the copied frozen re-order code, to regenerate the stored orders)

ROOT = HERE.parents[2]
LK = ROOT / 'research/LATE-KINDS-20261209-001/histories'
key = sys.argv[1]
TS = [float(x) for x in sys.argv[2:]] or [0.125, 0.25]
t0 = time.time()
h, start, acc = RR.load(LK / f'{key}.json.gz')
law = RR.names_prefix(start + acc, 1200)
stored = json.loads((HERE.parent / 'out' / f'f_{key}.json').read_text())
F4 = stored['F']['F4']
fb = stored['final_S_bits']


def bits_reach(knots, target):
    """Does the prefix's S hold at least `target` bits?  (Counts S's words, stopping above the limit.)"""
    st = RR.Stage(knots)
    P = st.Sp
    lim = RR.FULL * 2 ** (-target) / 2 ** (RR.M - len(P))
    tup = st.project([RR.S[j] for j in P], limit=int(lim) + 1)
    st.close()
    return tup is not None and len(tup) <= lim


def matched(order, target):
    lo, hi = 1, len(order)
    while lo < hi:
        mid = (lo + hi) // 2
        if bits_reach(order[:mid], target):
            hi = mid
        else:
            lo = mid + 1
    return lo


orders = {'law': law}
for r in range(2):
    orders[f'peeling {r + 1}'] = RO.random_order(law, random.Random(h['seed'] * 101 + r + 1))
orders['pair rule'] = RO.pair_order(law, random.Random(h['seed'] * 103 + 7))
print('orders made', round(time.time() - t0, 1), flush=True)
out = {'key': key, 'final_S_bits': fb, 'F4': F4, 'orders': {}}
for name, o in orders.items():
    if o is None:
        out['orders'][name] = None
        continue
    st_o = stored['orders'].get(name)
    rec = {}
    if st_o is not None:
        Ls = st_o['matched']['0.5']['length']
        rec['stored_half_length_regenerated_bits'] = RR.bits_of(o[:Ls])
        rec['stored_half_bits'] = st_o['matched']['0.5']['S_bits']
    for t in TS:
        L = matched(o, t * fb)
        r = RR.read(o[:L], F4)
        r['length'] = L
        r['knots_share'] = L / len(o)
        r.pop('union_Rb_is_R', None)
        rec[str(t)] = r
        print(key, name, t, L, round(L / len(o), 3), 'bits', round(r['S_bits'], 3), 'H4', round(r['H'][4], 3), 'i', round(r['i'], 3),
              'cap', round(log2(r['words_of_B']), 3), 'E4', round(r['E'][4], 3), round(time.time() - t0, 1), flush=True)
    out['orders'][name] = rec
out['seconds'] = round(time.time() - t0, 1)
(HERE / f'lowt_{key}.json').write_text(json.dumps(out) + '\n')
print('done', out['seconds'], flush=True)
