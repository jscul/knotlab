"""Does perwrite's sampling step skip names that are not forced? perwrite drops every name that takes one value in all 192
random-phase CaDiCaL samples of Q, as "forced or nearly". Emulate that step (own code, same solver and sample count) and
compare with the exact forced names and forced-xor classes from complete.method_x, for every old write and pair on two
stages. Counts: unforced names constant in all samples, and exact xor-tied pairs (c, d) that the skip would have hidden.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/referee-R1/sampler_gap.py
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import random
import sys

import numpy as np
from pysat.solvers import Cadical195

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import lit, nae, load_tape, load_history   # noqa: E402
from complete import Inc, method_x   # noqa: E402

HERE = Path(__file__).resolve().parent


def run(base, upper, births, samples=192):
    rng, rng2 = random.Random(1), random.Random(7)
    cad = Cadical195(bootstrap_with=[c for k in base for c in nae(k)])
    ex = Inc(base)
    names = {v for k in base for v in k}
    tally = Counter()
    hidden = []
    for i, K in enumerate(upper[:births]):
        if set(K) <= names:
            pool = sorted(names - set(K))
            for a, b in combinations(K, 2):
                t = next(v for v in K if v not in (a, b))
                ass = [lit(a, 0), lit(b, 0), lit(t, 1)]
                tally['pairs'] += 1
                if not cad.solve(assumptions=ass):
                    continue
                X = np.zeros((samples, len(pool)), dtype=np.uint8)
                for r in range(samples):
                    cad.set_phases([lit(v, rng.random() < 0.5) for v in pool])
                    assert cad.solve(assumptions=ass)
                    m = cad.get_model()
                    X[r] = [1 if m[v] > 0 else 0 for v in pool]
                const = {v for j, v in enumerate(pool) if X[:, j].min() == X[:, j].max()}
                forced, classes, _ = method_x(ex, ass, pool, rng2, Counter())
                unforced_const = const - set(forced)
                tally['names_read'] += len(pool)
                tally['forced'] += len(forced)
                tally['constant_in_samples'] += len(const)
                tally['unforced_but_constant'] += len(unforced_const)
                tally['pairs_with_unforced_constant'] += bool(unforced_const)
                for members in classes:
                    for (c, _), (d, _) in combinations(members, 2):
                        tally['exact_xor_pairs'] += 1
                        if c in unforced_const or d in unforced_const:
                            tally['xor_pairs_hidden_by_skip'] += 1
                            hidden.append({'birth': i, 'write': list(K), 'pair': [a, b], 'c': c, 'd': d})
        for c in nae(K):
            cad.add_clause(c)
        ex.add(K)
        names |= set(K)
    cad.delete()
    return dict(tally), hidden


def main():
    res = {}
    for label, loader, births in (('l94_open_s13 to 300 births', lambda: load_tape('research/MISSING-CELLS-20261208-001/tapes/l94_open_s13.json')[1:], 300),
                                  ('A_c0.9_s0 to 400 births', lambda: load_history('research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s0_b3000.json.gz'), 400)):
        base, upper = loader()
        tally, hidden = run(base, upper, births)
        res[label] = {'tally': tally, 'hidden_examples': hidden[:20], 'hidden': len(hidden)}
        print(label, tally, flush=True)
    (HERE / 'sampler_gap.json').write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
