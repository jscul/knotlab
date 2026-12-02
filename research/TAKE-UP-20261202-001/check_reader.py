"""check_reader.py: the exact reader of takeup.py against the registered gate and against brute force.
TAKE-UP-20261202-001.

Stages: every prefix (and one random extra birth on it) of the final stages recorded by PAIR-TOWER's rates runs, first
run of each file; and the founder-grown 49-law stage's prefixes.  For each: `faithful` from the reader equals the
registered `read_law_sat`; for stages with at most 20 distinctions the forced and twisted triples equal those read by
brute force over all states.
Usage: check_reader.py"""
import sys, json, random, itertools, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import takeup as tk


def brute(V, knots):
    st = np.array(sorted(tk.states_brute(V, knots)), dtype=np.int64)
    if len(st) == 0:
        return None
    ks = {tuple(sorted(t)) for t in knots}
    forced, twisted = [], []
    for t in itertools.combinations(range(V), 3):
        code = ((st >> t[0]) & 1) | (((st >> t[1]) & 1) << 1) | (((st >> t[2]) & 1) << 2)
        miss = sorted(set(range(8)) - set(np.unique(code).tolist()))
        if not miss or t in ks:
            continue
        pairs_free = all(len(set((((st >> a) & 1) | (((st >> b) & 1) << 1)).tolist())) == 4
                         for a, b in itertools.combinations(t, 2))
        if not pairs_free:
            continue
        (forced if miss == [0, 7] else twisted).append(t)
    return forced, twisted


def main():
    t0 = time.time()
    rng = random.Random(20261202)
    stages = []
    for b in ('0.3', '0.6', '0.9'):
        runs = json.load(open(ROOT / f'research/PAIR-TOWER-20261202-001/out/rates_b{b}_0.json'))
        for run in runs[:4]:
            st = run['final stage']
            for k in range(1, len(st) + 1):
                stages.append(st[:k])
    h2 = json.load(open(ROOT / 'research/PAIR-TOWER-20261202-001/out/tower_h2.json'))['birth order (relabelled)']
    for k in range(1, len(h2) + 1):
        stages.append(h2[:k])
    n = agree = 0; bn = bagree = 0; extra_tested = 0; with_forced = with_twisted = unfaithful = 0
    for st in stages:
        for variant in range(2):
            T = [tuple(x) for x in st]
            V = max(max(t) for t in T) + 1
            if variant == 1:                                  # one random extra proposal under the pair rule
                pairs = sorted({p for t in T for p in itertools.combinations(t, 2)})
                x, y = rng.choice(pairs); z = rng.randrange(V + 1)
                t = tuple(sorted((x, y, z)))
                if len(set(t)) < 3 or t in T:
                    continue
                T = T + [t]; V = max(V, z + 1); extra_tested += 1
            r = tk.Reader(V, T).read()
            f1 = bool(r.get('faithful')); f2 = tk.registered(V, T)
            n += 1; agree += (f1 == f2); unfaithful += not f2
            with_forced += bool(r.get('forced')); with_twisted += bool(r.get('twisted'))
            if V <= 20 and r['allowed']:
                bb = brute(V, T)
                bn += 1
                bagree += (bb is not None and sorted(bb[0]) == r['forced'] and sorted(bb[1]) == r['twisted'])
    out = {'stages read': n, 'faithful agrees with the registered gate': agree, 'extra proposals': extra_tested,
           'unfaithful (registered)': unfaithful, 'with a forced triple': with_forced, 'with a twisted triple': with_twisted,
           'stages with at most 20 distinctions checked by brute force': bn, 'forced and twisted agree': bagree,
           'seconds': round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1))
    json.dump(out, open(HERE / 'out/check_reader.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
