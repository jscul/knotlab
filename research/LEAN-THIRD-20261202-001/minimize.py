"""minimize.py: shed the spare laws of a grown three-layer stage, one at a time, while it stays faithful, growable and
three-layered; does it reach a stage with every law needed at the top (A339's joint reading)?  LEAN-THIRD-20261202-001.

A law t of a grown stage K may go when: the rest does not force it (otherwise the smaller stage forces a relation it
does not hold; laws removed earlier stay unforced, since forcing only weakens as laws go); the top stays bound without
it (it is spare at the top); all 81 distinctions stay held; every reading at both middle layers stays in some bound
crossing triple; and the rest stays connected by shared pairs.  Removing laws cannot make a self-forcing set, so the
backward peel still finds a birth order; it is rebuilt at the end and checked forwards with the fast gate on every
prefix and with the registered gate on sampled prefixes (verify3.py checks every prefix).  Seeded random choice.
Mode 'keep' (third argument): instead of the middle readings' cover and the top, every crossing triple bound in the
input stage must stay bound (the layered reading), and a law may go even if the top needs it, so long as they stay bound.
Option 'groups' (fourth argument): when no single law can go, try groups of laws that are each idle for the binding.
Usage: minimize.py INPUT.json[:RUN] SEED [keep|joint] [groups]   (INPUT holds 'kept' or 'order', or a list of runs under 'runs';
writes out/min_<input stem>[_<run>][_keep]_<seed>.json)"""
import sys, json, random, time, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import third3, tower, order2, peelorder

laws, G, R = third3.laws, third3.G, third3.R


def shed(K, rng, keep=None, groups=False):
    """groups: when no single law can go, try groups of two to four laws each of which could go alone as far as the
    binding is concerned, removed together so that the rest forces none of them (as third3.py breaks self-forcing sets)"""
    K = list(K)
    held = {}
    for i in K:
        for x in laws[i]:
            held[x] = held.get(x, 0) + 1
    adj = {i: {j for j in K if j != i and len(set(laws[i]) & set(laws[j])) == 2} for i in K}

    def binds(rest):
        if keep is None:
            return R.bound(rest, R.top) and R.ok(rest, 'joint')
        return R.bound(rest, R.top) and all(R.bound(rest, x) for x in keep)

    while True:
        gone = None
        for t in rng.sample(K, len(K)):
            if any(held[x] == 1 for x in laws[t]):
                continue
            rest = [i for i in K if i != t]
            if G.implied(rest, t) or not binds(rest) or not peelorder.connected(rest, adj):
                continue
            gone = (t,)
            break
        if gone is None and groups:
            idle = [t for t in K if binds([i for i in K if i != t])]
            cands = [g for size in (2, 3, 4) for g in itertools.combinations(idle, size)]
            rng.shuffle(cands)
            for grp in cands[:3000]:
                if any(held[x] <= sum(1 for i in grp if x in laws[i]) for i in grp for x in laws[i]):
                    continue
                rest = [i for i in K if i not in grp]
                if third3.forces_any(rest, grp) or not binds(rest) or not peelorder.connected(rest, adj):
                    continue
                gone = grp
                break
        if gone is None:
            return K
        K = [i for i in K if i not in gone]
        for t in gone:
            for x in laws[t]:
                held[x] -= 1


def order_of(K, rng):
    adj = {i: {j for j in K if j != i and len(set(laws[i]) & set(laws[j])) == 2} for i in K}
    P = list(K); removed = []
    while len(P) > 1:
        prog = False
        for t in rng.sample(P, len(P)):
            rest = [i for i in P if i != t]
            if not (adj[t] & set(rest)) or not peelorder.connected(rest, adj):
                continue
            D = {x for i in rest for x in laws[i]}
            if set(laws[t]) <= D and G.implied(rest, t):
                continue
            P = rest; removed.append(t); prog = True
            break
        if not prog:
            return None
    return P + removed[::-1]


if __name__ == '__main__':
    src, seed = sys.argv[1], int(sys.argv[2])
    mode = sys.argv[3] if len(sys.argv) > 3 else 'joint'
    groups = len(sys.argv) > 4 and sys.argv[4] == 'groups'
    path, _, run = src.partition(':')
    d = json.load(open(HERE / path))
    if run:
        d = d['runs'][int(run)]
    K0 = sorted(d['kept'] if isinstance(d.get('kept'), list) else d['order'])
    keep = frozenset(t for _, t in R.cross if R.bound(K0, t)) if mode == 'keep' else None
    rng = random.Random(seed); t0 = time.time()
    K = shed(K0, rng, keep, groups)
    res = {'input': src, 'mode': mode + (' with groups' if groups else ''), 'seed': seed, 'laws before': len(K0), 'laws after': len(K),
           'distinctions held': len({x for i in K for x in laws[i]})}
    res['top bound'] = R.bound(K, R.top)
    res['joint layers'] = R.ok(K, 'joint')
    res['laws needed at the top'] = sum(not R.bound([j for j in K if j != i], R.top) for i in K)
    for li in (1, 2):
        ts = [t for l, t in R.cross if l == li]
        res['layer %d crossings bound' % li] = '%d of %d' % (sum(R.bound(K, t) for t in ts), len(ts))
    order = order_of(K, rng)
    res['birth order found'] = order is not None
    if keep is not None:
        res['crossings kept bound'] = '%d of %d' % (sum(R.bound(K, x) for x in keep), len(keep))
        res['laws needed for no kept crossing nor the top'] = sum(
            all(R.bound([j for j in K if j != i], x) for x in list(keep) + [R.top]) for i in K)
    if order:
        bad = 0
        for k in range(1, len(order) + 1):
            pre = order[:k]; Ps = set(pre); Dd = {x for i in pre for x in laws[i]}
            absent = [t for t in range(len(laws)) if t not in Ps and set(laws[t]) <= Dd]
            bad += not G.ok(pre, absent)
        res['prefixes failing the fast gate'] = bad
        ks = sorted(set(list(range(1, len(order) + 1, 20)) + [len(order)]))
        res['registered gate on sampled prefixes'] = '%d of %d' % (sum(order2.registered([laws[i] for i in order[:k]]) for k in ks), len(ks))
        seq, _ = tower.relabel(laws, order)
        res['illegal steps'] = len(tower.legal_steps(seq))
    res['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(res), flush=True)
    json.dump({**res, 'kept': sorted(K), 'order': order}, open(HERE / ('out/min_%s%s%s_%d.json' % (Path(path).stem, '_' + run if run else '', ('_keep' if keep is not None else '') + ('_groups' if groups else ''), seed)), 'w'))
