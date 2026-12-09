"""Referee R1: my own order search (pair law, cadence one) for the control stages.

An order k1, ..., km is grown when each later knot holds a pair of names already held together in an earlier knot and
every prefix passes the gate (faithful on the names it uses). The gate is read by bitmasks over all states up to the
global flip (names in no knot of the prefix are free, which does not change any class of a triple of used names).
Checks: the three-matchings stage at 5 names, and every B394 stage at 8 names (does any have a grown order?).
A sample of prefix verdicts is compared with growth.faithful. Run from the repository root.
"""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json
import random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref


def make_reader(n):
    N = 1 << (n - 1)
    bit = lambda s, v: 0 if v == 0 else (s >> (v - 1)) & 1
    pat = {}
    for t in combinations(range(n), 3):
        ms = [0, 0, 0, 0]
        for s in range(N):
            a, b, c = (bit(s, v) for v in t)
            ms[((a ^ b) << 1) | (a ^ c)] |= 1 << s
        pat[t] = ms
    full = (1 << N) - 1

    @lru_cache(maxsize=None)
    def faithful(stage):
        killed = 0
        for t in stage:
            killed |= pat[t][0]
        live = full & ~killed
        if not live:
            return False
        names = sorted({v for t in stage for v in t})
        held = set(stage)
        for t in combinations(names, 3):
            for p in range(4):
                if p == 0 and t in held:
                    continue
                if not pat[t][p] & live:
                    return False
        return True
    return faithful


def grown_order(stage, faithful):
    stage = [tuple(sorted(t)) for t in stage]
    dead = set()

    def pairs(t):
        return {frozenset(p) for p in combinations(t, 2)}

    def dfs(prefix, rest, held):
        if not rest:
            return list(prefix)
        key = frozenset(prefix)
        if key in dead:
            return None
        for k in sorted(rest):
            if not pairs(k) & held:
                continue
            nxt = tuple(sorted(prefix + (k,)))
            if faithful(nxt):
                r = dfs(prefix + (k,), rest - {k}, held | pairs(k))
                if r:
                    return r
        dead.add(key)
        return None

    for k0 in sorted(stage):
        r = dfs((k0,), frozenset(stage) - {k0}, pairs(k0))
        if r:
            return r
    return None


if __name__ == '__main__':
    out = {}
    f5 = make_reader(5)
    tm5, _, _, _ = ref.solve(5, 'threematch', solver='cadical153', enumerate_all=True)
    out['threematch_5'] = [{'stage': st, 'order': grown_order(st, f5)} for st in tm5]
    f8 = make_reader(8)
    b8, _, _, _ = ref.solve(8, 'b394', solver='cadical153', enumerate_all=True)
    with_order = []
    for st in b8:
        o = grown_order(st, f8)
        if o:
            with_order.append({'stage': st, 'order': o})
    # cross-check the bitmask reader against growth.faithful on a seeded sample of prefixes
    rng = random.Random(8)
    agree = dis = 0
    for st in rng.sample(b8, 60):
        for r in range(1, len(st) + 1):
            sub = tuple(sorted(rng.sample(st, r)))
            if f8(sub) == ref.gate_faithful(sub):
                agree += 1
            else:
                dis += 1
    out['b394_8'] = {'stages': len(b8), 'knot_counts': sorted({len(s) for s in b8}),
                     'with_grown_order': len(with_order), 'examples': with_order[:3], 'all_orders': [w['order'] for w in with_order],
                     'reader_vs_gate_prefixes': {'agree': agree, 'disagree': dis}}
    # every found order, prefix by prefix, re-read by the archived gate and the pair condition
    bad = 0
    for o in out['b394_8']['all_orders'] + [out['threematch_5'][0]['order']]:
        held = set()
        for i, k in enumerate(o):
            if i and not any(frozenset(p) in held for p in combinations(k, 2)):
                bad += 1; break
            held |= {frozenset(p) for p in combinations(k, 2)}
            if not ref.gate_faithful([tuple(t) for t in o[:i + 1]]):
                bad += 1; break
    out['orders_rechecked_by_gate'] = {'orders': len(out['b394_8']['all_orders']) + 1, 'failing': bad}
    print(json.dumps({k: v for k, v in out.items() if k != 'b394_8'}), json.dumps({k: v for k, v in out['b394_8'].items() if k != 'all_orders'})[:1500])
    (Path(__file__).resolve().parent / 'out' / 'orders_ref.json').write_text(json.dumps(out, indent=1) + '\n')
