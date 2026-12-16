"""Sampled private histories (seeded), to reach longer histories than privates.py.
Each sample: u opening names, then up to DMAX payments of size four, each a uniformly chosen (seeded)
pair among those that leave some sign alive; checks Z1, Z2, C1, C2 of privates.py at
every connected prefix. Usage: python privates_sample.py U NMAX DMAX SAMPLES SEED"""
import sys, json, random, time
import law
from privates import check, connected_all_paid

u, nmax, dmax, samples, seed = (int(x) for x in sys.argv[1:6])
rng = random.Random(seed)
st = dict(samples=samples, seed=seed, pieces=0, both=0, zero_only=0, dead=0, dead_branches=0,
          fail_Z1=0, fail_Z2=0, fail_C1=0, fail_C2=0, histories=0)
t0 = time.time()
for _ in range(samples):
    G = [law.parity_class(u, 0), law.parity_class(u, 1)]
    L = u
    names = list(range(u))
    hist = ()
    for r in range(dmax):
        if L + 2 > nmax:
            break
        pairs = [(a, b) for a in range(L) for b in range(a + 1, L)]
        rng.shuffle(pairs)
        G2 = None
        for a, b in pairs:
            G2 = [law.pay(P, L, a, b, 4)[0] for P in G]
            if G2[0].any() or G2[1].any():
                break
            st['dead_branches'] += 1
            G2 = None
        if G2 is None:
            break
        nid = max(names) + 1
        new = list(range(nid, nid + 4))
        hist = hist + ((names[a], names[b], tuple(new)),)
        names = [x for i, x in enumerate(names) if i not in (a, b)] + new
        G, L = G2, L + 2
        st['histories'] += 1
        if connected_all_paid(u, hist):
            st['pieces'] += 1
            if u % 2 == 1 and (G[0].any() != G[1].any()):
                st['fail_Z2'] += 1
            check(G[0], G[1], L, st)
st['seconds'] = round(time.time() - t0, 1)
print(json.dumps(st))
json.dump(st, open(f'privates_sample_u{u}_n{nmax}_d{dmax}_s{samples}_seed{seed}.json', 'w'), indent=1)
