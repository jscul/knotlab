"""sample3.py: one-pass deletion endpoints of the 189-law pool that keep all 27 distinctions and bind the top (3,072 of
5,010 are least for that, referee R1).  The saved flag 'strict' means only "all seven crossings bound"; individual need
is not rechecked there (it had zero hits).
STRICT-FORM-20261202-001.

A stage that binds the top and from which no law can go without freeing it has every law needed at the top.  If it also
binds all seven of T7's crossings, its crossings alone bind the top, and it is a strict stage (A339).  So: from the
whole pool, delete laws in a seeded random order whenever the top stays bound and all 27 distinctions stay held
('connected': also while the rest stays connected by shared pairs).  Read each least stage:
  crossings bound (7 means strict), connected by shared pairs, faithful (registered gate);
  the extra bonds (non-law triples kept from taking all eight words): when all are exactly not-all-equal, the closed
  stage (those triples added as knots, which reading d allows as laws the rest forces) and its faithfulness,
  connection and reading d (every law needed at the top or forced by the rest).
A sample, not a proof, weighted by this deletion process.
Usage: sample3.py FIRST_SEED COUNT [connected]   (writes out/sample3_[conn_]FIRST.json)"""
import sys, json, random, time, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'research/PAIR-TOWER-20261202-001'))
import strict2 as S2, closure, order2
from strict2 import POOL, SEL, MID, TOP, CROSS, IN, P
from sample2 import connected
from pysat.solvers import Solver


def top_bound(K):
    return not IN.solve(assumptions=[SEL[i] for i in K] + [-t for t in TOP])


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
        if not top_bound(rest) or (keep_connected and not connected(rest)):
            continue
        K = rest
        for x in POOL[t]:
            held[x] -= 1
    return sorted(K)


def read_d(laws):
    cl = []
    for B in range(9):
        S2.maj(cl, *[x + 1 for x in S2.BLOCK[B]], MID[B])
    for g in range(3):
        S2.maj(cl, *MID[3 * g:3 * g + 3], TOP[g])
    sel = []
    for i, (x, y, z) in enumerate(laws):
        s_ = 1000 + i; sel.append(s_)
        cl.append([-s_, x + 1, y + 1, z + 1]); cl.append([-s_, -(x + 1), -(y + 1), -(z + 1)])
    s = Solver(name='g4', bootstrap_with=cl)
    need = forced = 0
    for i, l in enumerate(laws):
        rest = [sel[j] for j in range(len(laws)) if j != i]
        if s.solve(assumptions=rest + [-t for t in TOP]):
            need += 1
        elif not s.solve(assumptions=rest + [-(x + 1) for x in l]):
            forced += 1
    return need, forced


def read(K):
    laws = [POOL[i] for i in K]
    sel = [SEL[i] for i in K]
    out = {'laws': len(K)}
    out['crossings bound'] = sum(not IN.solve(assumptions=sel + [-MID[a], -MID[b], -MID[c]]) for (a, b, c) in CROSS)
    out['strict'] = out['crossings bound'] == 7
    out['connected'] = connected(K)
    out['faithful'] = order2.registered(laws)
    if out['strict'] or out['connected']:
        eb, _ = closure.extra_bonds(laws)
        out['extra bonds'] = len(eb)
        out['extra bonds all not-all-equal'] = all(set(m) == {(0, 0, 0), (1, 1, 1)} for _, m in eb)
        if out['extra bonds all not-all-equal']:
            closed = laws + [t for t, _ in eb]
            out['closed laws'] = len(closed)
            out['closed faithful'] = order2.registered(closed)
            c, size = closure.connected(closed)
            out['closed connected'] = c
            out['closed largest part from the first law'] = size
            need, forced = read_d(closed)
            out['closed: needed at the top'] = need
            out['closed: forced by the rest'] = forced
            out['closed reading d'] = need + forced == len(closed)
    return out


if __name__ == '__main__':
    first, count = int(sys.argv[1]), int(sys.argv[2])
    conn = len(sys.argv) > 3 and sys.argv[3] == 'connected'
    res = []; t0 = time.time()
    for seed in range(first, first + count):
        K = least(random.Random(seed), conn)
        r = read(K); r['seed'] = seed; r['stage'] = K
        res.append(r)
        print(json.dumps({k: v for k, v in r.items() if k != 'stage'}), flush=True)
        json.dump(res, open(HERE / ('out/sample3_%s%d.json' % ('conn_' if conn else '', first)), 'w'))
    keys = ['strict', 'connected', 'faithful', 'closed faithful', 'closed connected', 'closed reading d']
    tot = {k: sum(bool(r.get(k)) for r in res) for k in keys}
    tot['strict, closed, faithful, connected and reading d'] = sum(bool(r['strict'] and r.get('closed faithful') and r.get('closed connected') and r.get('closed reading d')) for r in res)
    tot['strict, connected and faithful'] = sum(bool(r['strict'] and r['connected'] and r['faithful']) for r in res)
    print(json.dumps({'samples': len(res), **tot, 'seconds': round(time.time() - t0, 1)}), flush=True)
