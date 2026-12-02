"""third2.py: break every self-forcing set, not only the eight-law ones.  LEAN-THIRD-20261202-001.

From the 343-law height-3 tower stage, repeatedly: find the largest self-forcing subset of the kept laws (core.py); if it
is empty, test growth (the backward peel with shared pairs, as in third.py); otherwise remove one of its laws whose
removal keeps every one of the 81 distinctions held and the three layers (third.py's 'crossings' or 'joint'), and repeat.
It stops at a growable stage, or at a core none of whose laws can go without losing a layer.
Usage: third2.py MODE SEED"""
import sys, json, random, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import third, core, tower, order2, peelorder

if __name__ == '__main__':
    mode, seed = sys.argv[1], int(sys.argv[2])
    laws, n = tower.stage(3)
    R = third.Reader(laws, 3)
    rng = random.Random(seed)
    keep = set(range(len(laws)))
    held = {}
    for l in laws:
        for x in l:
            held[x] = held.get(x, 0) + 1
    t0 = time.time(); rounds = 0
    while True:
        rounds += 1
        C = core.largest_closed(sorted(keep))
        if not C:
            break
        done = False
        for i in rng.sample(C, len(C)):
            if any(held[x] == 1 for x in laws[i]):
                continue
            trial = keep - {i}
            if R.ok(sorted(trial), mode):
                keep = trial
                for x in laws[i]:
                    held[x] -= 1
                done = True
                break
        if not done:
            break
    res = {'mode': mode, 'seed': seed, 'laws kept': len(keep), 'core left': len(C), 'rounds': rounds,
           'seconds': round(time.time() - t0, 1)}
    data = {'kept': sorted(keep), 'core': C}
    if not C:
        sub = sorted(keep)
        adj = {i: {j for j in sub if j != i and len(set(laws[i]) & set(laws[j])) == 2} for i in sub}
        res['kept laws connected by shared pairs'] = peelorder.connected(sub, adj)
        G = core.G
        P = list(sub); removed = []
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
                break
        res['peel left'] = len(P)
        if len(P) == 1:
            order = P + removed[::-1]
            seq, _ = tower.relabel(laws, order)
            res['illegal steps'] = tower.legal_steps(seq)
            bad = 0
            for k in range(1, len(order) + 1):
                pre = order[:k]; Ps = set(pre); D = {x for i in pre for x in laws[i]}
                if not G.ok(pre, [t for t in sub if t not in Ps and set(laws[t]) <= D]):
                    bad += 1
            res['prefixes failing the fast gate'] = bad
            ks = sorted(set(list(range(1, len(order) + 1, 20)) + [len(order)]))
            res['registered gate on sampled prefixes'] = '%d of %d' % (sum(order2.registered([laws[i] for i in order[:k]]) for k in ks), len(ks))
            res['laws needed at the top'] = sum(not R.bound(sorted(set(sub) - {i}), R.top) for i in sub)
            res['all 49 + 7 crossings bound'] = all(R.bound(sub, t) for _, t in R.cross)
            data['order'] = order
    print(json.dumps(res), flush=True)
    json.dump({**res, **data}, open(HERE / ('out/third2_%s_%d.json' % (mode, seed)), 'w'))
