"""chance.py: a rough count of the chance of the 19 births that hold a P6^2's C top through its own pairs.
TOWERS-JOINED-20261203-001.

Under W_one(b) and W_pair(b) (A342's and the registered weighting; `among.propose`), with a proposal that repeats a
distinction or a knot drawn again and one the gate refuses never a birth (`HELD-READING rates.next_birth_chance`), the
chance that the next 19 births beside P6^2 are the 19 knots of the construction in the builder's order (the anchors
(A[p], B[p], o), o new at the first, then the two chains).  Every one of the 19 holds o, so o's first knot comes first and
the other 18 can come in any order the gate keeps: at most 18! orders, so 18! times the written order's chance is a rough
upper estimate of the chance that the first 19 births hold the reading (orders differ in chance; not summed).
Usage: chance.py OUT.json"""
import sys, json, math, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TOWER-AMONG-20261203-001'))
sys.path.insert(0, str(ROOT / 'research/HELD-READING-20261203-001'))
sys.path.insert(0, str(ROOT / 'research/HELD-READING-20261203-001/referee-R1'))
import among as am
import importlib.util
_spec = importlib.util.spec_from_file_location('held_rates', ROOT / 'research/HELD-READING-20261203-001/rates.py')
rates = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(rates)    # HELD-READING's, not TAKE-UP's
import proof_check as pc


def main(outname):
    base, batches, output = pc.build('P6', 'old rows')
    m = lambda x: x - 1                                  # builder's 1..28 to 0..27
    laws = [tuple(sorted(m(x) for x in k)) for k in base]
    assert sorted(laws) == sorted(am.stage(2)[0])
    births = [tuple(sorted(m(x) for x in k)) for b in batches for k in b]
    out = {'births': births}
    for w in ('one', 'pair'):
        for b in (0.3, 0.6):
            t0 = time.time()
            knots = list(laws); logp = 0.0; nn = 27; cache = {}; steps = []
            for t in births:
                p = rates.next_birth_chance(knots, t, b, w, nn, cache)
                steps.append(p)
                if p == 0:
                    logp = float('-inf'); break
                logp += math.log10(p)
                held = {x for k in knots for x in k}
                nn += sum(1 for x in t if x not in held)
                knots.append(t)
            key = '%s(%s)' % (w, b)
            out[key] = {'log10 chance, written order': logp,
                        'log10 of 18! times it (rough upper estimate over orders)': logp + math.log10(math.factorial(18)),
                        'chance of each birth': steps, 'seconds': round(time.time() - t0, 1)}
            print(key, out[key]['log10 chance, written order'], out[key]['log10 of 18! times it (rough upper estimate over orders)'], flush=True)
    json.dump(out, open(HERE / outname, 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
