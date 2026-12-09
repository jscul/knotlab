"""Referee R1: the two-pin referee's enumeration (TWO-PINS referee-R1/ref_native.py, read and rewritten): every forced
four-name parity T formed from two pairs of names with the same nonzero signature difference (so T may hold a tied pair,
a pin's own pair included), with any number of pinned names, not inside the pins' names and not forced under either pin
alone; S = the pins' names and T, kept at six names or more with |S| - rank = 3, each read exactly (rcensus.form_ok).
This is the method the census's class-level enumeration replaces; the output lists every set it finds, to compare with
the class-level sets and the width-2 family.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LAYER-SCALE-20261209-001/referee-R1/rrefmethod.py LAW SEEDS OUT.json
"""
from itertools import combinations
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as L   # noqa: E402
import rcensus as C   # noqa: E402


def main():
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    rows = L.rate_rows(law)
    res = []
    for sd in seeds:
        t0 = time.time()
        v = rows[sd]['reads']['150']
        kn = L.regrow(law, sd, v['births'])
        kinds = v.get('sets') or []
        rd = L.Reader(kn)
        rng = random.Random(31 + sd)
        cache = {}
        found = {}
        ntargets = 0
        for P1, P2 in C.frozen_pins(kinds):
            for P in (P1, P2):
                if P not in cache:
                    cache[P] = L.Forced(kn, [P], rng)
            V1, V2 = cache[P1], cache[P2]
            V12 = L.Forced(kn, [P1, P2], rng)
            if V1.empty or V2.empty or V12.empty:
                continue
            pinned = {P1[0], P1[1], P2[0], P2[1]}
            pair_by = {}
            for u, w in combinations(V12.names, 2):
                k = V12.sig[u] ^ V12.sig[w]
                if k:
                    pair_by.setdefault(k, []).append((u, w))
            targets = set()
            for k, prs in pair_by.items():
                for (u, w), (x, y) in combinations(prs, 2):
                    if len({u, w, x, y}) == 4:
                        targets.add(tuple(sorted((u, w, x, y))))
            ntargets += len(targets)
            for T in targets:
                if set(T) <= pinned:
                    continue
                S = tuple(sorted(pinned | set(T)))
                if len(S) < 6 or (S, P1, P2) in found:
                    continue
                if V1.forced(T) or V2.forced(T) or len(S) - V12.rank_of(S) != 3:
                    continue
                ok, nw, parts = C.form_ok(rd, S, P1, P2, T, V12.value(T))
                if ok:
                    cl = len({V12.sig[t] for t in T})
                    found[(S, P1, P2)] = {'S': list(S), 'P1': list(P1), 'P2': list(P2), 'T': list(T), 'classes_in_T': cl,
                                          'parts_free': parts}
        sets = sorted({tuple(f['S']) for f in found.values()})
        res.append({'seed': sd, 'sets': [list(s) for s in sets], 'hits': list(found.values()), 'targets': ntargets,
                    'seconds': round(time.time() - t0, 1)})
        print(sd, 'sets', len(sets), 'hits by classes in T', sorted({(f['classes_in_T']) for f in found.values()}),
              'two-class sets', sorted({tuple(f['S']) for f in found.values() if f['classes_in_T'] < 4}),
              'targets', ntargets, res[-1]['seconds'], flush=True)
        Path(outp).write_text(json.dumps(res) + '\n')
        rd.close()


if __name__ == '__main__':
    main()
