"""sample2.py: one-pass deletion endpoints of the 189-law pool that keep all 27 distinctions and bind all seven
crossings, read against the strict form.  (Referee R1: an endpoint is not always least: 6,484 of 12,000 are least for
their binding alone; with connection kept, a later deletion can free an earlier law.)
STRICT-FORM-20261202-001.

Why.  The exact clause search (strict2.py) adds a clause of some 43 laws for each law found spare, about 12,000 clauses a
second, and would not finish within the memory cap (stopped at 1.6 million clauses; log in out/stopped/).  A strict
stage is a least stage binding all seven crossings (if a law could go with every crossing still bound, the top would
stay bound and the law would not be needed), and such least stages are what a deletion pass finds.  So: start from the
whole pool, or from a seeded random part of it that binds all seven crossings and holds all 27 distinctions; delete
laws in a seeded random order whenever every crossing stays bound and every distinction stays held ('keep connected':
also while the rest stays connected by shared pairs).  Read each least stage: laws; laws needed at the top (strict asks
all); laws forced by the rest (reading d allows them); connected by shared pairs; faithful (registered gate).
A sample, not a proof: each least stage is weighted by the chance that this deletion process reaches it.
Usage: sample2.py FIRST_SEED COUNT [connected]   (writes out/sample2_[conn_]FIRST.json)"""
import sys, json, random, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import strict2 as S2
from strict2 import POOL, SEL, MID, TOP, CROSS, IN, NBR, P, N
sys.path.insert(0, str(HERE.parents[1] / 'research/PAIR-TOWER-20261202-001'))
import order2


def binds_all(K):
    sel = [SEL[i] for i in K]
    return all(not IN.solve(assumptions=sel + [-MID[a], -MID[b], -MID[c]]) for (a, b, c) in CROSS)


def connected(K):
    Ks = set(K)
    if not Ks:
        return True
    start = next(iter(Ks)); seen = {start}; stack = [start]
    while stack:
        u = stack.pop()
        for v in NBR[u]:
            if v in Ks and v not in seen:
                seen.add(v); stack.append(v)
    return len(seen) == len(Ks)


def least(rng, keep_connected):
    K = list(range(P))
    held = {}
    for i in K:
        for x in POOL[i]:
            held[x] = held.get(x, 0) + 1
    for t in rng.sample(range(P), P):
        if any(held[x] == 1 for x in POOL[t]):
            continue
        rest = [i for i in K if i != t]
        if not binds_all(rest):
            continue
        if keep_connected and not connected(rest):
            continue
        K = rest
        for x in POOL[t]:
            held[x] -= 1
    return sorted(K)


def read(K):
    sel = [SEL[i] for i in K]
    out = {'laws': len(K)}
    need = forced = 0
    for l in K:
        rest = [SEL[i] for i in K if i != l]
        if IN.solve(assumptions=rest + [-t for t in TOP]):
            need += 1
        elif not IN.solve(assumptions=rest + [-(x + 1) for x in POOL[l]]):
            forced += 1
    out['needed at the top'] = need
    out['forced by the rest'] = forced
    out['strict'] = need == len(K)
    out['reading d'] = need + forced == len(K)
    out['connected'] = connected(K)
    out['faithful'] = order2.registered([POOL[i] for i in K])
    out['per crossing'] = [sum(1 for i in K if i // 27 == c) for c in range(7)]
    return out


if __name__ == '__main__':
    first, count = int(sys.argv[1]), int(sys.argv[2])
    conn = len(sys.argv) > 3 and sys.argv[3] == 'connected'
    res = []
    t0 = time.time()
    for seed in range(first, first + count):
        rng = random.Random(seed)
        K = least(rng, conn)
        r = read(K); r['seed'] = seed; r['stage'] = K
        res.append(r)
        print(json.dumps({k: v for k, v in r.items() if k != 'stage'}), flush=True)
        json.dump(res, open(HERE / ('out/sample2_%s%d.json' % ('conn_' if conn else '', first)), 'w'))
    print(json.dumps({'samples': len(res), 'strict': sum(r['strict'] for r in res), 'reading d': sum(r['reading d'] for r in res),
                      'connected': sum(r['connected'] for r in res), 'faithful': sum(r['faithful'] for r in res),
                      'strict, connected and faithful': sum(r['strict'] and r['connected'] and r['faithful'] for r in res),
                      'd, connected and faithful': sum(r['reading d'] and r['connected'] and r['faithful'] for r in res),
                      'seconds': round(time.time() - t0, 1)}), flush=True)
