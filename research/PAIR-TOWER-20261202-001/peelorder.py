"""peelorder.py: a legal, faithful birth order for the height-H tower stage, found backwards.  PAIR-TOWER-20261202-001.

Read an order backwards: the last birth t leaves the stage P = S minus t.  By the fast gate (order2.py) P must not imply
t, and every earlier prefix must not imply any law it lacks.  Implication only weakens as laws are removed, so a law not
implied by the rest stays so.  The search removes, one at a time, a law that (a) the remaining laws do not imply and (b)
shares a pair of distinctions with a remaining law, leaving the remaining laws connected by shared pairs (so they have
an order of their own).  Ties are broken by a seed.  If it empties the stage down to one law, the reverse is a legal
order whose every prefix passes the gate; it is then re-checked forwards with the fast gate and, on sampled prefixes,
with the registered `read_law_sat`.
Usage: peelorder.py H SEED"""
import sys, json, random, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tower, order2


def connected(idx, adj):
    idx = set(idx)
    if not idx:
        return True
    start = next(iter(idx)); seen = {start}; stack = [start]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v in idx and v not in seen:
                seen.add(v); stack.append(v)
    return seen == idx


def peel(h, seed):
    laws, n = tower.stage(h)
    G = order2.Gate(laws)
    rng = random.Random(seed)
    adj = {i: {j for j in range(len(laws)) if j != i and len(set(laws[i]) & set(laws[j])) == 2} for i in range(len(laws))}
    P = list(range(len(laws))); removed = []
    t0 = time.time()
    while len(P) > 1:
        cands = rng.sample(P, len(P))
        done = False
        for t in cands:
            rest = [i for i in P if i != t]
            if not (adj[t] & set(rest)):
                continue
            D = {x for i in rest for x in laws[i]}
            if set(laws[t]) <= D and G.implied(rest, t):
                continue
            if not connected(rest, adj):
                continue
            P = rest; removed.append(t); done = True
            break
        if not done:
            return {'height': h, 'seed': seed, 'found': False, 'left': len(P), 'removed': len(removed),
                    'gate SAT calls': G.calls, 'seconds': round(time.time() - t0, 1)}, None
    order = P + removed[::-1]
    return {'height': h, 'seed': seed, 'found': True, 'gate SAT calls': G.calls, 'seconds': round(time.time() - t0, 1)}, order


def forward_check(h, order):
    laws, n = tower.stage(h)
    G = order2.Gate(laws)
    bad = []
    for k in range(1, len(order) + 1):
        P = order[:k]; Ps = set(P); D = {x for i in P for x in laws[i]}
        absent = [t for t in range(len(laws)) if t not in Ps and set(laws[t]) <= D]
        if not G.ok(P, absent):
            bad.append(k)
    return bad


if __name__ == '__main__':
    h, seed = int(sys.argv[1]), int(sys.argv[2])
    res, order = peel(h, seed)
    if order:
        laws, n = tower.stage(h)
        seq, _ = tower.relabel(laws, order)
        res['illegal steps'] = tower.legal_steps(seq)
        res['prefixes failing the fast gate'] = forward_check(h, order)
        ks = sorted(set(list(range(1, len(order) + 1, 20)) + list(range(len(order) - 5, len(order) + 1))))
        reg = {k: order2.registered([laws[i] for i in order[:k]]) for k in ks}
        res['registered gate on sampled prefixes'] = {'checked': len(reg), 'faithful': sum(reg.values())}
    print(json.dumps(res), flush=True)
    json.dump({**res, 'order': order}, open(HERE / ('out/peelorder_h%d_%d.json' % (h, seed)), 'w'))
