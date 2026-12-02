"""grownfirst.py: a second choice of where the first cover comes from: a first layer grown by one-distinction births,
its three blocks read from the stage.  COPY-COVER-20261202-001.

Weighting W_one(b), ONE-HELD's (onelayer.py): from the founder, K births, each a held distinction drawn uniformly, then
two more one after the other, each old with probability b or the next new one; a refused or invalid birth ends the
sample.  A sample is a first cover when its nine distinctions split into three blocks of three, each knot holding one
member of each block, with the block majorities bound and every knot needed (strict at height 1).  Every such split is
read (the blocks are read from the stage, not told) and its pattern classed up to relabelling (ONE-HELD's `canon`); a
sample counts as a strict-tower start when some split's class is one of the four strict classes grown by
one-distinction births through height 3.  The copying rule from a cover of class R lays R^r (proof.md, Theorem 1), so
the tower that follows is that class's.  Seeds as onelayer.py's, so the hits are the same samples.
Usage: grownfirst.py SAMPLES"""
import sys, json, time, random, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/ONE-HELD-20261202-001'))
_argv = sys.argv[:]
import onelayer as OL
import strict_open as SO
from firstcover import GROWN
sys.argv = _argv


def strict_splits(knots):
    """the classes of every split of the nine distinctions into three blocks under which the layer is strict"""
    Ms = {t: OL.nae_mask(t, 9) for t in knots}
    out = []
    for blocks in OL.PARTS:
        where = {x: (i, b.index(x)) for i, b in enumerate(blocks) for x in b}
        if any(len({where[x][0] for x in t}) < 3 for t in knots):
            continue
        eq = sum(1 << s for s in OL.STATES if len({int(sum((s >> x) & 1 for x in b) >= 2) for b in blocks}) == 1)
        M = (1 << 512) - 1
        for t in knots:
            M &= Ms[t]
        if M & eq:
            continue
        need = True
        for t in knots:
            Mi = (1 << 512) - 1
            for u in knots:
                if u != t:
                    Mi &= Ms[u]
            if not (Mi & eq):
                need = False; break
        if need:
            T = [tuple(sorted(3 * where[x][0] + where[x][1] for x in t)) for t in knots]
            out.append(SO.canon(T))
    return out


def sample(b, K, rng):
    """onelayer.sample's 'one' rule, returning the knots of a full nine-distinction sample (else None)"""
    knots = [(0, 1, 2)]; ks = {(0, 1, 2)}; V = 3
    for _ in range(K):
        held = sorted({d for k in knots for d in k})
        x = rng.choice(held); nxt = V; others = []
        for _ in range(2):
            if rng.random() < b:
                others.append(rng.randrange(V))
            else:
                others.append(nxt); nxt += 1
        t = (x, *others); newV = nxt
        if len(set(t)) < 3:
            return None
        t = tuple(sorted(t))
        if t in ks or newV > 9:
            return None
        if not OL.faithful(knots + [t], newV):
            return None
        knots.append(t); ks.add(t); V = newV
    return knots if V == 9 else None


if __name__ == '__main__':
    N = int(sys.argv[1])
    t0 = time.time(); out = {}
    for K in (4, 5, 6):
        for b in (0.3, 0.6):
            rng = random.Random(20261202 + 100 * K + int(10 * b) + 7)          # onelayer.py's seed for rule 'one' (K = 4 is new: F5's size)
            hits = grown = 0; classes = {}
            for _ in range(N):
                kn = sample(b, K, rng)
                if kn is None:
                    continue
                cs = strict_splits(kn)
                if not cs:
                    continue
                hits += 1
                g = any(c in GROWN for c in cs)
                grown += g
                key = json.dumps(sorted({json.dumps(c) for c in cs}))
                classes[key] = classes.get(key, 0) + 1
            out[f'one K={K} b={b}'] = {'samples': N, 'strict first covers': hits, 'of which a grown strict class': grown,
                                       'chance of a strict tower start': grown / N,
                                       'standard error': math.sqrt(grown / N * (1 - grown / N) / N),
                                       'classes (splits) with counts': classes}
            print(K, b, hits, grown, round(time.time() - t0, 1), flush=True)
    out['seconds'] = round(time.time() - t0, 1)
    json.dump(out, open(HERE / 'out/grownfirst.json', 'w'), indent=1)
    print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != 'classes (splits) with counts'} if isinstance(v, dict) else v)
                      for k, v in out.items()}, indent=1))
