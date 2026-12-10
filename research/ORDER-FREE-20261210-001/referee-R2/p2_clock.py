"""Referee R2, point 2: gains per doubling of the law's names 100 to 115 (and of an order's own names 100 to 115) at
1,200 names, in the law's order and in a reversed uniform peeling of my own, on two clocks:
- names: the longest prefix with at most 150, 300, 600, 1,200 names (the study's clock);
- knots: the prefix with as many knots as the law's prefix with 150, 300, 600, 1,200 names.
Per prefix: its knots and names, how many of the set's names are present, how many knots touch the set, and the bits.
Run from the repository root:  .venv/bin/python -B .../referee-R2/p2_clock.py OUT.json NAME [NAME ...]
"""
from pathlib import Path
import json
import random
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2lib as R  # noqa: E402

SIZES = (150, 300, 600, 1200)


def read(prefix, W):
    Ws = set(W)
    pres = R.names_of(prefix)
    return {'knots': len(prefix), 'names': len(pres), 'set_names_present': len(Ws & pres),
            'set_knots': sum(1 for k in prefix if set(k) & Ws), 'bits': R.bits(prefix, W)}


def main():
    outp = Path(sys.argv[1])
    out = json.loads(outp.read_text()) if outp.exists() else {}
    for name in sys.argv[2:]:
        if name in out:
            continue
        t0 = time.time()
        K = R.prefix_names(R.load(name), 1200)
        assert len(R.names_of(K)) == 1200
        seed = int(name.split('_')[1])
        law_rank = R.birth_rank(K)
        W_law = sorted(v for v, r in law_rank.items() if 100 <= r < 116)
        law_knots = {n: len(R.prefix_names(K, n)) for n in SIZES}
        t1 = time.time()
        peel = R.peel_order_lazy(K, random.Random(f'r2-bigpeel-{seed}'))
        peel_sec = round(time.time() - t1, 1)
        assert peel is not None and sorted(peel) == sorted(K)
        fails, unheld = R.gate_every_prefix(peel) if '--gate' in sys.argv[2:] else (None, None)
        rank = R.birth_rank(peel)
        W_ord = sorted(v for v, r in rank.items() if 100 <= r < 116)
        rec = {'W_law': W_law, 'W_peel': W_ord, 'law_knots_at_names': law_knots, 'peel_seconds': peel_sec,
               'peel_gate_failed': None if fails is None else len(fails), 'law': {}, 'peel_names': {},
               'peel_knots': {}}
        for n in SIZES:
            P = R.prefix_names(K, n)
            rec['law'][str(n)] = read(P, W_law)
            P = R.prefix_names(peel, n)
            rec['peel_names'][str(n)] = {'law_set': read(P, W_law), 'own_set': read(P, W_ord)}
            P = peel[:law_knots[n]]
            rec['peel_knots'][str(n)] = {'law_set': read(P, W_law), 'own_set': read(P, W_ord)}
        rec['seconds'] = round(time.time() - t0, 1)
        out[name] = rec
        outp.write_text(json.dumps(out) + '\n')
        print(name, 'peel', peel_sec, 'total', rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
