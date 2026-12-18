"""Random multigraphs of knots with eight places each, including dead knots (no living names).  Pairs related by
degree-preserving switches (same labeled living counts).  Among pairs whose labeled W0 tables are equal, which knot rules
give different labeled tables, and do such pairs have the same labeled reduced data?  Usage: randgraph2.py SEED TRIALS"""
import sys, os, json, random, time
from collections import Counter
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import St, wmask, is_knot, FULL, wset
from randgraph import reduced, switch

W0 = wmask([0, 1, 3, 5, 7, 8])
KNOT = [w for w in range(1, FULL) if is_knot(w)]


def random_graph(rng, R, m):
    for _ in range(200):
        deg = [0] * R; links = []
        order = list(range(R)); rng.shuffle(order)
        for i in range(1, R):
            a = order[i]; b = order[rng.randrange(i)]
            links.append((a, b)); deg[a] += 1; deg[b] += 1
        tries = 0
        while len(links) < m and tries < 500:
            tries += 1
            a, b = rng.sample(range(R), 2)
            if deg[a] < 8 and deg[b] < 8:
                links.append((a, b)); deg[a] += 1; deg[b] += 1
        if len(links) == m and max(deg) <= 8:
            return [tuple(sorted(l)) for l in links]
    return None


def main():
    global RS
    seed = int(sys.argv[1]); trials = int(sys.argv[2])
    RS = [3, 4, 4, 5, 5, 6] if len(sys.argv) < 4 else [int(x) for x in sys.argv[3].split(',')]
    rng = random.Random(seed); t0 = time.time()
    st_ = Counter(); rules = Counter(); ex = []
    for tr in range(trials):
        R = rng.choice(RS)
        lo, hi = R + 1, min(4 * R, {3: 10, 4: 12, 5: 12, 6: 11}[R])
        m = rng.randint(lo, hi)
        g = random_graph(rng, R, m)
        if g is None:
            continue
        cur = g; partners = []
        for _ in range(25):
            nxt = switch(rng, cur)
            if nxt is None:
                break
            if reduced(R, nxt) is None:
                continue
            cur = nxt
            if sorted(cur) != sorted(g):
                partners.append(cur)
        uniq = []
        for p in partners:
            if sorted(p) not in [sorted(q) for q in uniq]:
                uniq.append(p)
        partners = uniq[:4]
        if not partners:
            continue
        deg = [0] * R
        for a, b in g:
            deg[a] += 1; deg[b] += 1
        l = [8 - d for d in deg]
        s0 = St(l, g); M0 = ~s0.allowed_all()
        for p in partners:
            s1 = St(l, p); M1 = ~s1.allowed_all()
            st_['pairs'] += 1
            if not M0[W0].any():
                st_['w0_empty'] += 1
                continue
            if not np.array_equal(M0[W0], M1[W0]):
                continue
            same_red = reduced(R, g) == reduced(R, p)
            st_['w0_equal'] += 1
            st_['w0_equal_same_reduced' if same_red else 'w0_equal_diff_reduced'] += 1
            sep = [w for w in KNOT if not np.array_equal(M0[w], M1[w])]
            if sep:
                st_['knot_separates' + ('_same_reduced' if same_red else '_diff_reduced')] += 1
                st_[f'knot_separates_dead{int(min(l) == 0)}'] += 1
                for w in sep:
                    rules[str(wset(w))] += 1
                if len(ex) < 8:
                    ex.append(dict(living=l, g=g, p=p, same_reduced=same_red, rules=[wset(w) for w in sep]))
                    print('EXAMPLE', json.dumps(ex[-1], default=str), flush=True)
        if tr % 100 == 0:
            print(tr, dict(st_), round(time.time() - t0, 1), flush=True)
    print(json.dumps(dict(seed=seed, trials=trials, stats=dict(st_), rules=rules.most_common(), examples=ex), default=str))


if __name__ == '__main__':
    main()
