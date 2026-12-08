"""Referee R1, P4: every actual old write on three upper-born names, tested with my own code.

For each tape, walk the upper births; an actual write qualifies when it names no fresh name, all three names are
upper-born, and at least two distinct outputs of live parts (credited before it) are among its names. Each pair of such
parts goes through my test with the write's remaining name as the third. Compares the count of tested writes, those
reaching a compatible pair, and ready ones with the probe's records.
Usage: python -B actual_check.py
"""
from itertools import combinations
import gzip
import json
import sys
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rtest import Stage, load_tape, base_reading, load_parts, make_part, joined, ready_test, lit  # noqa: E402

STUDY = HERE.parent
TAPES = (('A', 2, 100), ('A', 6, 100), ('A', 8, 100), ('A', 2, 200), ('B47', 1, 100))


def main():
    out = {}
    for law, seed, W in TAPES:
        t0 = perf_counter()
        start, births, _ = load_tape(law, seed)
        lower, upper, _ = base_reading(start, births, W)
        census = load_parts(law, seed, W)
        upper = upper[:census['births_read']]
        parts = sorted((make_part(e) for e in census['closings']), key=lambda p: p['birth'])
        n = max(max(k) for k in lower) + 1
        tested, compat, ready, rows, mine_writes = 0, 0, 0, [], []
        for i, k in enumerate(upper, 1):
            old = max(k) < n
            n = max(n, max(k) + 1)
            if not old or min(k) < W:
                continue
            cands = [p for p in parts if p['birth'] <= i - 1 and p['out'] in k]
            if len({p['out'] for p in cands}) < 2:
                continue
            st = Stage(lower, upper[:i - 1], bank=128)
            live = [p for p in cands if st.allowed([lit(o, b) for o, b in p['S']])]
            if len({p['out'] for p in live}) < 2:
                st.delete()
                continue
            tested += 1
            mine_writes.append((i, tuple(k)))
            reached = False
            for P, Q in combinations(live, 2):
                if P['out'] == Q['out']:
                    continue
                reason, J = joined(st, P, Q)
                if J is None:
                    continue
                reached = True
                g = next(v for v in k if v not in (P['out'], Q['out']))
                res = ready_test(st, P, Q, J, g)
                rows.append({'birth': i, 'write': k, 'parts': (P['birth'], Q['birth']), 'fail': res['fail']})
                ready += bool(res.get('ready'))
            compat += reached
            st.delete()
        theirs = []
        for f in sorted((STUDY / 'probes').glob(f'{law}_s{seed}_W{W}_cp*.json.gz')):
            d = json.loads(gzip.decompress(f.read_bytes()))
            theirs += d['actual_writes']
        out[f'{law}_s{seed}_W{W}'] = {
            'tested_mine': tested, 'tested_theirs': len(theirs), 'reached_compatible_mine': compat,
            'reached_compatible_theirs': sum(a['tally'].get('compatible_pairs', 0) > 0 for a in theirs),
            'ready_mine': ready, 'ready_theirs': sum(len(a['ready']) for a in theirs),
            'writes_match': sorted((a['birth'], tuple(a['write'])) for a in theirs) == sorted(mine_writes),
            'compatible_rows': rows, 'seconds': round(perf_counter() - t0, 1)}
        print(f'{law}_s{seed}_W{W}', {k: v for k, v in out[f'{law}_s{seed}_W{W}'].items() if k != 'compatible_rows'},
              flush=True)
    (HERE / 'actual_check.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
