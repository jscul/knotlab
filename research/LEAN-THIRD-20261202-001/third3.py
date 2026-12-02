"""third3.py: the advisor's plan done right: remove laws from the height-3 tower stage in groups that leave nothing
forced, until no self-forcing set remains, keeping the three layers; then test growth.  LEAN-THIRD-20261202-001.

A kept set K of the 343 laws is faithful exactly when K forces none of the removed laws (the fast gate against the
whole faithful stage).  A self-forcing set cannot be broken by removing one of its laws (the others still force it),
so each step removes a group R of laws of a self-forcing set such that K minus R forces none of R; laws removed earlier
stay unforced, because forcing only weakens as laws go.  Groups tried: pairs, then triples, from an inclusion-minimal
self-forcing set found inside the current core (core.py).  Each removal must keep all 81 distinctions held and the
mode's condition: 'crossings', all 49 first and 7 second crossing triples and the top bound; 'joint', the top bound
and every middle reading in a bound crossing triple; 'top', the top bound; a frozenset, those crossing triples bound.
The run stops ('stuck') when no group inside the selected set passes; other sets are not tried (referee R1).  At the end: the backward peel with
shared pairs (growth), checked forwards with the fast gate and on sampled prefixes with the registered gate.
Usage: third3.py SEED [MODE]   MODE crossings (default), joint, or top (the top bound only)"""
import sys, json, random, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import tower, order2, third, core, peelorder

laws, n = tower.stage(3)
G = core.G
R = third.Reader(laws, 3)


def forces_any(K, group):
    D = {x for i in K for x in laws[i]}
    return any(set(laws[t]) <= D and G.implied(K, t) for t in group)


def run(seed, mode='crossings', K0=None):
    """K0: the starting sub-collection (default all 343 laws); it must be faithful, i.e. force none of the others"""
    rng = random.Random(seed)
    K = set(range(len(laws))) if K0 is None else set(K0)
    held = {}
    for i in K:
        for x in laws[i]:
            held[x] = held.get(x, 0) + 1
    steps = 0; t0 = time.time()
    while True:
        C = core.largest_closed(sorted(K))
        if not C:
            break
        M = core.minimal_closed(C, rng)
        done = False
        for size in (2, 3):
            groups = list(itertools.combinations(M, size)); rng.shuffle(groups)
            for grp in groups[:2000]:
                if any(held[x] <= sum(1 for i in grp if x in laws[i]) for i in grp for x in laws[i]):
                    continue
                K2 = sorted(K - set(grp))
                if forces_any(K2, grp):
                    continue
                if not R.ok(K2, mode):
                    continue
                K = set(K2); steps += 1
                for i in grp:
                    for x in laws[i]:
                        held[x] -= 1
                done = True
                break
            if done:
                break
        if not done:
            return {'seed': seed, 'stuck': True, 'kept': len(K), 'core': len(C), 'smallest self-forcing set': len(M),
                    'removal steps': steps, 'seconds': round(time.time() - t0, 1)}, {'kept': sorted(K), 'core': C, 'minimal': M}
    res = {'seed': seed, 'stuck': False, 'kept': len(K), 'removal steps': steps, 'seconds': round(time.time() - t0, 1)}
    sub = sorted(K)
    adj = {i: {j for j in sub if j != i and len(set(laws[i]) & set(laws[j])) == 2} for i in sub}
    P = list(sub); removed = []
    while len(P) > 1:
        prog = False
        for t in rng.sample(P, len(P)):
            rest = [i for i in P if i != t]
            if not (adj[t] & set(rest)) or not peelorder.connected(rest, adj):
                continue
            Dd = {x for i in rest for x in laws[i]}
            if set(laws[t]) <= Dd and G.implied(rest, t):
                continue
            P = rest; removed.append(t); prog = True
            break
        if not prog:
            break
    res['peel left'] = len(P)
    data = {'kept': sub}
    if len(P) == 1:
        order = P + removed[::-1]
        bad = 0
        for k in range(1, len(order) + 1):
            pre = order[:k]; Ps = set(pre); Dd = {x for i in pre for x in laws[i]}
            absent = [t for t in range(len(laws)) if t not in Ps and set(laws[t]) <= Dd]
            if not G.ok(pre, absent):
                bad += 1
        res['prefixes failing the fast gate'] = bad
        ks = sorted(set(list(range(1, len(order) + 1, 20)) + [len(order)]))
        res['registered gate on sampled prefixes'] = '%d of %d' % (sum(order2.registered([laws[i] for i in order[:k]]) for k in ks), len(ks))
        seq, _ = tower.relabel(laws, order)
        res['illegal steps'] = len(tower.legal_steps(seq))
        res['laws needed at the top'] = sum(not R.bound([j for j in sub if j != i], R.top) for i in sub)
        data['order'] = order
    return res, data


if __name__ == '__main__':
    seed = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else 'crossings'
    res, data = run(seed, mode)
    res['mode'] = mode
    print(json.dumps(res), flush=True)
    json.dump({**res, **data}, open(HERE / ('out/third3_%s_%d.json' % (mode, seed)), 'w'))
