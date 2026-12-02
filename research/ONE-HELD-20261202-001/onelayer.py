"""onelayer.py: how often the first births make a strict first layer, under one-distinction proposals and under
held-pair proposals.  ONE-HELD-20261202-001.

The event (as the TWO-STACK referee's count, which it sets beside): the first K proposals after the founder are each a
valid knot (three distinct distinctions, not already a knot), each kept by the registered gate (faithful: decided here
exactly over all states, at most nine distinctions), and the stage they make holds nine distinctions that split into
three blocks of three with each knot holding one member of each block, the three block majorities never all equal,
and every knot needed for that (deleting it lets the majorities be all equal).  K = 5 (six knots, P6's size) and
K = 6 (seven knots, T7's size).  Refused or invalid proposals end the sample, so this is the chance of the event in the
first K proposals, a lower bound on its chance in a longer run.

Weightings.  W_pair(b), a variant of PAIR-TOWER's that also biases the first draw (PAIR-TOWER's forces it fresh): a pair held by some knot uniformly (each pair once), the third distinction old
with probability b (uniformly from the held distinctions) or the next new one.  W_one(b): a held distinction uniformly,
then two more one after the other, each old with probability b (uniformly from the distinctions held before the birth)
or the next new one.  Monte Carlo with seed 20261202, SAMPLES per cell; the standard error is reported.
Usage: onelayer.py SAMPLES"""
import sys, json, random, itertools, math, time
from pathlib import Path
HERE = Path(__file__).resolve().parent

PARTS = []
for a in itertools.combinations(range(9), 3):
    rest = [x for x in range(9) if x not in a]
    for b in itertools.combinations(rest, 3):
        c = tuple(x for x in rest if x not in b)
        key = tuple(sorted((a, b, c)))
        if key not in PARTS:
            PARTS.append(key)
assert len(PARTS) == 280
STATES = list(range(512))


_NAE = {}
_WORD = {}


def nae_mask(t, V):
    key = (t, V)
    if key not in _NAE:
        _NAE[key] = sum(1 << s for s in range(1 << V) if len({(s >> x) & 1 for x in t}) == 2)
    return _NAE[key]


def word(vs, w, V):
    key = (vs, w, V)
    if key not in _WORD:
        _WORD[key] = sum(1 << s for s in range(1 << V) if all(((s >> v) & 1) == ((w >> i) & 1) for i, v in enumerate(vs)))
    return _WORD[key]


def faithful(knots, V):
    """registered gate's verdict, exactly, over all 2^V states (V <= 9)"""
    full = (1 << (1 << V)) - 1
    M = full
    for t in knots:
        M &= nae_mask(t, V)
    if not M:
        return False
    for p in itertools.combinations(range(V), 2):
        if not all(M & word(p, w, V) for w in range(4)):
            return False                                    # a tie (nothing is frozen: complements)
    ks = set(knots)
    for t in itertools.combinations(range(V), 3):
        if t in ks:
            continue
        if any(not (M & word(t, w, V)) for w in range(8)):
            return False
    return True


MAJ = {}
def strict_one_layer(knots):
    Ms = {t: nae_mask(t, 9) for t in knots}
    for blocks in PARTS:
        where = {x: i for i, b in enumerate(blocks) for x in b}
        if any(len({where[x] for x in t}) < 3 for t in knots):
            continue
        key = blocks
        if key not in MAJ:
            MAJ[key] = sum(1 << s for s in STATES if len({int(sum((s >> x) & 1 for x in b) >= 2) for b in blocks}) == 1)
        eq = MAJ[key]
        M = (1 << 512) - 1
        for t in knots:
            M &= Ms[t]
        if M & eq:
            continue
        ok = True
        for t in knots:
            Mi = (1 << 512) - 1
            for u in knots:
                if u != t:
                    Mi &= Ms[u]
            if not (Mi & eq):
                ok = False; break
        if ok:
            return True
    return False


def sample(rule, b, K, rng):
    knots = [(0, 1, 2)]; ks = {(0, 1, 2)}; V = 3
    pairs = {(0, 1), (0, 2), (1, 2)}
    for _ in range(K):
        if rule == 'pair':
            x, y = rng.choice(sorted(pairs))
            z = rng.randrange(V) if rng.random() < b else V
            t = (x, y, z); newV = max(V, z + 1)
        else:
            held = sorted({d for k in knots for d in k})
            x = rng.choice(held); nxt = V; others = []
            for _ in range(2):
                if rng.random() < b:
                    others.append(rng.randrange(V))
                else:
                    others.append(nxt); nxt += 1
            t = (x, *others); newV = nxt
        if len(set(t)) < 3:
            return False
        t = tuple(sorted(t))
        if t in ks or newV > 9:
            return False
        if not faithful(knots + [t], newV):
            return False
        knots.append(t); ks.add(t); V = newV
        pairs |= set(itertools.combinations(t, 2))
    return V == 9 and strict_one_layer(knots)


if __name__ == '__main__':
    N = int(sys.argv[1])
    t0 = time.time(); out = {}
    for rule in ('pair', 'one'):
        for K in (5, 6):
            for b in (0.3, 0.6):
                rng = random.Random(20261202 + 100 * K + int(10 * b) + (0 if rule == 'pair' else 7))
                hits = sum(sample(rule, b, K, rng) for _ in range(N))
                p = hits / N
                out[f'{rule} K={K} b={b}'] = {'samples': N, 'hits': hits, 'chance': p,
                                               'standard error': math.sqrt(p * (1 - p) / N)}
                print(rule, K, b, hits, round(time.time() - t0, 1), flush=True)
    out['seconds'] = round(time.time() - t0, 1)
    json.dump(out, open(HERE / 'out/onelayer.json', 'w'), indent=1)
    print(json.dumps(out, indent=1))
