"""Referee R1: attachability of a stage on an entrance pair (SELF-LAYER-LAW proof, Theorem part 2), by my own search.

H is attachable on (y, z) when there is an order of its knots with
  (i)   every prefix faithful as a stage by itself (all states enumerated);
  (ii)  no pair (i, j) of names other than y, z with both N(i,j,y) and N(i,j,z) in H;
  (iii) each write pays a pair held at its turn (a pair of an earlier knot of H) or the entrance pair, and has a fresh
        third (a name not yet present; the pair is then the two present names) or an old third reached from a name of
        the paid pair by a route of partners whose inner names are present (partners from the knots written so far;
        y and z count as present from the start).
Every name other than y and z must be born fresh, one per write at most.
Depth-first over knot sets (the future depends only on the set written), every dead set remembered.
Usage: .venv/bin/python -B ref_attach.py STAGES.json NAME[,NAME...] OUT.json  [pairs: all]
"""
from collections import deque
from itertools import combinations
import json
import sys
import time

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from ref_core import Small   # noqa: E402


def incidence(knots, y, z):
    ks = set(knots)
    others = sorted({v for k in knots for v in k} - {y, z})
    bad = [(i, j) for i, j in combinations(others, 2)
           if tuple(sorted((i, j, y))) in ks and tuple(sorted((i, j, z))) in ks]
    return bad


def route(written, pair, third, present):
    nb = {}
    for k in written:
        for v in k:
            nb.setdefault(v, set()).update(set(k) - {v})
    seen = set(pair)
    dq = deque(pair)
    while dq:
        v = dq.popleft()
        for w in nb.get(v, ()):
            if w == third:
                return True
            if w in present and w not in seen:
                seen.add(w); dq.append(w)
    return False


def search(knots, y, z, sm, stats):
    K = sorted(tuple(sorted(k)) for k in knots)
    m = len(K)
    full = (1 << m) - 1
    dead = set()
    faith = {}
    route_used = [0]

    def faithful(mask, A):
        if mask not in faith:
            faith[mask] = sm.faithful_mask(A, [K[i] for i in range(m) if mask >> i & 1])
        return faith[mask]

    def rec(mask, A):
        if mask == full:
            return []
        if mask in dead:
            return None
        stats['nodes'] += 1
        written = [K[i] for i in range(m) if mask >> i & 1]
        present = {y, z} | {v for k in written for v in k}
        held = {frozenset(p) for k in written for p in combinations(k, 2)} | {frozenset((y, z))}
        for i in range(m):
            if mask >> i & 1:
                continue
            k = K[i]
            new = [v for v in k if v not in present]
            if len(new) > 1:
                continue
            if new:
                pair = tuple(v for v in k if v != new[0])
                if frozenset(pair) not in held:
                    continue
            else:
                ok = False
                for p in combinations(k, 2):
                    if frozenset(p) in held:
                        third = next(v for v in k if v not in p)
                        if route(written, p, third, present):
                            ok = True; break
                        route_used[0] += 1   # a held pair whose third has no route (never expected)
                if not ok:
                    continue
            A2 = A & sm.knot_mask(k)
            if not faithful(mask | 1 << i, A2):
                continue
            r = rec(mask | 1 << i, A2)
            if r is not None:
                return [k] + r
        dead.add(mask)
        return None

    order = rec(0, sm.allowed([]))
    stats['routeless_held'] = route_used[0]
    stats['faith_calls'] = len(faith)
    return order


def verify_order(order, y, z, sm):
    """Re-check an order against (i)-(iii) step by step (used on my orders and on the study's)."""
    written = []
    present = {y, z}
    for k in order:
        k = tuple(sorted(k))
        held = {frozenset(p) for kk in written for p in combinations(kk, 2)} | {frozenset((y, z))}
        new = [v for v in k if v not in present]
        if len(new) > 1:
            return False, ('two fresh', k)
        if new:
            pair = tuple(v for v in k if v != new[0])
            if frozenset(pair) not in held:
                return False, ('fresh unpaid', k)
        else:
            if not any(frozenset(p) in held and route(written, p, next(v for v in k if v not in p), present)
                       for p in combinations(k, 2)):
                return False, ('old unpaid or routeless', k)
        written.append(k); present |= set(k)
        if not sm.faithful(written):
            return False, ('prefix not faithful', len(written))
    return True, None


def main():
    stages = {s['name']: s for s in json.load(open(sys.argv[1]))}
    names = sys.argv[2].split(',')
    out = {}
    for nm in names:
        st = stages[nm]
        K = [tuple(sorted(k)) for k in st['knots']]
        V = sorted({v for k in K for v in k})
        assert V == list(range(len(V)))
        sm = Small(len(V))
        A = sm.allowed(K)
        rec = {'knots': len(K), 'names': len(V), 'faithful': sm.faithful(K), 'states': int(A.sum()),
               'forced': sm.forced_xors(A), 'proj0123_even': sm.projection(A, (0, 1, 2, 3)) ==
               sorted(w for w in __import__('itertools').product((0, 1), repeat=4) if sum(w) % 2 == 0),
               'pairs': {}}
        t0 = time.time()
        for y, z in combinations(V, 2):
            bad = incidence(K, y, z)
            stats = {'nodes': 0}
            order = None if bad else search(K, y, z, sm, stats)
            ver = verify_order(order, y, z, sm) if order else None
            rec['pairs'][f'{y},{z}'] = {'incidence_ok': not bad, 'incidence_witness': bad[:2], 'attachable': order is not None,
                                        'order': order, 'verified': ver[0] if ver else None, 'stats': stats}
        rec['attachable_pairs'] = [p for p, e in rec['pairs'].items() if e['attachable']]
        rec['incidence_ok_pairs'] = sum(e['incidence_ok'] for e in rec['pairs'].values())
        rec['seconds'] = round(time.time() - t0, 1)
        out[nm] = rec
        print(nm, rec['knots'], 'knots', rec['names'], 'names; faithful', rec['faithful'], 'states', rec['states'],
              'forced', rec['forced'], 'even on 0-3', rec['proj0123_even'], '| attachable', len(rec['attachable_pairs']),
              'of', len(rec['pairs']), 'incidence ok', rec['incidence_ok_pairs'], rec['seconds'], 's',
              'max nodes', max(e['stats']['nodes'] for e in rec['pairs'].values()), flush=True)
    json.dump(out, open(sys.argv[3], 'w'), indent=1)


if __name__ == '__main__':
    main()
