"""A census of small media with nothing built: kinds, directions, meetings and seeds drawn uniformly (named weighting
below), each closed on windows [-N/2, N/2)^2 and read for a family on which levels look endless.
Weightings (uniform, seed given): 'small': K kinds in {3, 4, 5}, M meetings in {2, 3, 4}, S seeds in {1, 2, 3};
'richer': K in {4, 5, 6}, M in {3, 4, 5, 6}, S in {2, 3, 4, 5}. Each kind's direction from the 16 primitive pairs with
entries in {-2..2}; each meeting two different input kinds and a third output kind, distinct, the inputs' graph
two-colourable (a consistent sign exists; media without one are counted and not read); each seed a kind at an index in
[0, 4)^2. A window cut can only lose blocks (rays that leave and would return through a meeting outside).
Reading (a screen, not a proof): the proxy depth (threshold 2: L1 every stream, L(k+1) the streams with at least two
children in Lk) at windows N1 < N2 < N3; a medium is flagged when the depth rises at both steps and some stream has at
least 8 children at N3 (media not rising at N2 with 6 children are not read at N3). Unsigned media and media whose
first window holds at most 3 streams are counted, not stored; a summary line closes the file. Usage:
census.py SEED COUNT N1,N2,N3 OUT [WEIGHTING]"""
import json, random, sys, time
from math import gcd
import courseclose as cc

DIRS = [(a, b) for a in range(-2, 3) for b in range(-2, 3) if (a, b) != (0, 0) and gcd(abs(a), abs(b)) == 1]

WEIGHTINGS = {'small': dict(K=[3, 4, 5], M=[2, 3, 4], S=[1, 2, 3]),
              'richer': dict(K=[4, 5, 6], M=[3, 4, 5, 6], S=[2, 3, 4, 5])}

def draw(rng, w='small'):
    W = WEIGHTINGS[w]
    K = rng.choice(W['K']); kinds = 'ABCDEF'[:K]
    dirs = {k: rng.choice(DIRS) for k in kinds}
    M = rng.choice(W['M']); meets = set(); tries = 0
    while len(meets) < M and tries < 100:
        tries += 1
        a, b = rng.sample(kinds, 2); c = rng.choice([k for k in kinds if k not in (a, b)])
        if (b, a, c) in meets: continue
        meets.add((a, b, c))
    meets = sorted(meets)
    # two-colourable inputs
    col = {}; ok = True
    adj = {}
    for a, b, c in meets: adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    for s in adj:
        if s in col: continue
        col[s] = 0; st = [s]
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in col: col[v] = 1 - col[u]; st.append(v)
                elif col[v] == col[u]: ok = False
    S = rng.choice(W['S'])
    seeds = [(rng.choice(kinds), rng.randrange(4), rng.randrange(4)) for _ in range(S)]
    return dict(dirs=dirs, meets=meets, seeds=seeds, signed=ok)

def depth(ch, r):
    """proxy depth with threshold r: L1 every stream; L(k+1) streams with >= r children in Lk (on the window)"""
    L = set(ch) | {x for v in ch.values() for x in v}; k = 1
    while True:
        nxt = {s for s in L if sum(1 for c in ch.get(s, ()) if c in L) >= r}
        if not nxt or nxt == L: return k if not nxt else 99
        L = nxt; k += 1

def read(m, Ns):
    info = {}
    for N in Ns:
        fs = cc.close(m['dirs'], m['meets'], m['seeds'], -(N // 2), N // 2)
        ch = cc.children(fs, m['dirs'], m['meets'], m['seeds'])
        info[N] = dict(streams=sum(len(v) for v in fs.values()), d2=depth(ch, 2), d3=depth(ch, 3),
                       kids=max((len(v) for v in ch.values()), default=0))
        if N == Ns[1] and not (info[N]['d2'] > info[Ns[0]]['d2'] and info[N]['kids'] >= 6): break
    flag = len(info) == len(Ns) and info[Ns[2]]['d2'] > info[Ns[1]]['d2'] > info[Ns[0]]['d2'] and info[Ns[2]]['kids'] >= 8
    return flag, info

if __name__ == '__main__':
    seed, count = int(sys.argv[1]), int(sys.argv[2]); Ns = [int(x) for x in sys.argv[3].split(',')]
    w = sys.argv[5] if len(sys.argv) > 5 else 'small'
    rng = random.Random(seed); out = open(sys.argv[4], 'a')
    tally = dict(draws=0, unsigned=0, inert=0, read=0, flagged=0)
    for n in range(count):
        m = draw(rng, w); tally['draws'] += 1
        if not m['signed']:
            tally['unsigned'] += 1; continue                            # unsigned media are counted, not stored
        t = time.time()
        try:
            flag, info = read(m, Ns)
            if not flag and info[Ns[0]]['streams'] <= 3: tally['inert'] += 1; continue   # inert: counted, not stored
            tally['read'] += 1; tally['flagged'] += bool(flag)
            rec = dict(n=n, signed=True, medium=dict(dirs=m['dirs'], meets=m['meets'], seeds=m['seeds']),
                       flag=flag, info=info, secs=round(time.time() - t, 2))
        except RuntimeError as e:
            rec = dict(n=n, signed=True, medium=dict(dirs=m['dirs'], meets=m['meets'], seeds=m['seeds']), error=str(e))
        out.write(json.dumps(rec) + '\n'); out.flush()
    out.write(json.dumps(dict(summary=True, seed=seed, weighting=w, windows=Ns, **tally)) + '\n')
