"""Chain search as chain2, recording every far-making template (made knots reaching the last block) with the made set's
connected groups (knots joined when they share a name), and the template's states."""
import json, random, sys, time
from itertools import combinations
from chain2 import analyse, build
from chainL import comps

if __name__ == '__main__':
    seed = int(sys.argv[1]); trials = int(sys.argv[2]); L = int(sys.argv[3]); bs = [int(x) for x in sys.argv[4].split(',')]
    maxx = int(sys.argv[5]) if len(sys.argv) > 5 else 5
    rng = random.Random(seed); t0 = time.time(); nf = 0; seen = set(); out = []
    for tr in range(trials):
        b = rng.choice(bs)
        inner = list(combinations(range(b), 3))
        cross = [t for t in combinations(range(2 * b), 3) if min(t) < b <= max(t)]
        ti = sorted(rng.sample(inner, rng.randint(0, min(2, len(inner)))))
        tx = sorted(rng.sample(cross, rng.randint(1, maxx)))
        key = (b, tuple(ti), tuple(tx))
        if key in seen: continue
        seen.add(key)
        K = build(ti, tx, b, L)
        if len({v for k in K for v in k}) < b * L: continue
        r = analyse(K, b * L, b)
        if not r or not r['faithful']: continue
        nf += 1
        if r['far'] == L - 1:
            out.append({'b': b, 'in': ti, 'x': tx, 't': r['far_t'], 'made': len(r['far_made']), 'groups': comps(r['far_made']), 'states': r['states']})
    print(json.dumps({'seed': seed, 'trials': trials, 'distinct': len(seen), 'faithful': nf, 'far_to_end': len(out), 'secs': round(time.time() - t0, 1)}))
    for x in out: print(json.dumps(x))
