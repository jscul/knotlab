"""joinsearch.py: from a strict stage that is not connected, look nearby for a strict stage with fewer parts.
STRICT-FORM-20261202-001.

A local search, not a proof.  Each step adds one pool law that shares a pair with two different parts of the stage
(or, failing that, with one part), then deletes laws in a seeded random order while every crossing stays bound, every
distinction stays held and the number of parts (connection by shared pairs) does not grow.  The result is kept when it
is strict (every law needed at the top, all seven crossings bound) and has no more parts than before; ties are kept
too, so the search can drift.  Seeded; stops after STEPS steps or when a connected strict stage is found, which is then
checked under the registered gate (whole stage, and every prefix of a breadth-first pair order).
Usage: joinsearch.py FILE SEED STEPS RNGSEED   (a sample2 output and a strict seed in it; writes out/join_SEED_RNGSEED.json)"""
import sys, json, random, time, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import strict2 as S2
from strict2 import POOL, SEL, MID, TOP, CROSS, IN, NBR, P, N
from sample2 import binds_all


def parts(K):
    Ks = set(K); seen = set(); comps = []
    for i in K:
        if i in seen:
            continue
        C = {i}; st = [i]
        while st:
            u = st.pop()
            for v in NBR[u]:
                if v in Ks and v not in C:
                    C.add(v); st.append(v)
        seen |= C; comps.append(C)
    return comps


def strict(K):
    if not binds_all(K):
        return False
    sel = [SEL[i] for i in K]
    return all(IN.solve(assumptions=[s for s in sel if s != SEL[l]] + [-t for t in TOP]) for l in K)


def shrink(K, rng, limit):
    K = list(K)
    held = {}
    for i in K:
        for x in POOL[i]:
            held[x] = held.get(x, 0) + 1
    for t in rng.sample(K, len(K)):
        if any(held[x] == 1 for x in POOL[t]):
            continue
        rest = [i for i in K if i != t]
        if len(parts(rest)) > limit or not binds_all(rest):
            continue
        K = rest
        for x in POOL[t]:
            held[x] -= 1
    return sorted(K)


if __name__ == '__main__':
    f, seed, steps, rs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    S = {r['seed']: r for r in json.load(open(HERE / f))}[seed]['stage']
    rng = random.Random(rs); t0 = time.time()
    cur = sorted(S); best = len(parts(cur)); hist = [best]
    for step in range(steps):
        comps = parts(cur); where = {i: k for k, C in enumerate(comps) for i in C}
        cand = [m for m in range(P) if m not in where]
        bridge = [m for m in cand if len({where[v] for v in NBR[m] if v in where}) >= 2]
        pool = bridge or [m for m in cand if any(v in where for v in NBR[m])]
        m = rng.choice(pool)
        K = shrink(cur + [m], rng, len(parts(cur + [m])))
        if strict(K) and len(parts(K)) <= len(comps):
            cur = K; best = min(best, len(parts(K)))
        hist.append(len(parts(cur)))
        if len(parts(cur)) == 1:
            break
    res = {'start': [f, seed], 'rng seed': rs, 'steps': len(hist) - 1, 'parts at start': hist[0], 'fewest parts': best,
           'final laws': len(cur), 'final strict': strict(cur), 'seconds': round(time.time() - t0, 1)}
    if len(parts(cur)) == 1:
        res['registered gate on the whole stage'] = S2.order2.registered([POOL[i] for i in cur])
        res.update(S2.grow(cur))
    res['stage'] = cur
    print(json.dumps({k: v for k, v in res.items() if k not in ('stage', 'birth order')}), flush=True)
    json.dump(res, open(HERE / ('out/join_%d_%d.json' % (seed, rs)), 'w'))
