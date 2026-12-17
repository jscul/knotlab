"""Claims 2 and 3: productions on (type, size), capped saturation, smallest case needing a larger
intermediate group, minimum derivation sizes (payments) and the linear bound.
Types: 0 even required, 1 odd required, 2 free.  A production is computed by pulling one
pattern back through core.pull (the pullback validated by check_theorem.py)."""
import sys, json, time
from functools import lru_cache
from itertools import product
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from core import *

TYPES = (0, 1, 2)


def set_partitions(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for part in set_partitions(rest):
        yield [[first]] + part
        for i in range(len(part)):
            yield part[:i] + [[first] + part[i]] + part[i + 1:]


def productions(f):
    """List of (result_type, E_children tuple of (type, size), D_children tuple of (type, |D|))."""
    q = len(f).bit_length() - 1
    fresh = tuple(1000 + j for j in range(q))
    prods = set()
    slots = list(range(q))
    for used_mask in range(1 << q):
        used = [j for j in slots if used_mask >> j & 1]
        for part in set_partitions(used):
            # each block: E (size >= 2) or D (size >= 1)
            kinds = [(('E', 'D') if len(b) >= 2 else ('D',)) for b in part]
            for ks in product(*kinds):
                for ts in product(TYPES, repeat=len(part)):
                    Q = []
                    E, D = [], []
                    for j, (b, k, t) in enumerate(zip(part, ks, ts)):
                        names = frozenset(fresh[s] for s in b)
                        if k == 'E':
                            Q.append((names, t))
                            E.append((t, len(b)))
                        else:
                            Q.append((names | {2000 + j}, t))
                            D.append((t, len(b)))
                    P = pull(frozenset(Q), 1, 2, fresh, f)
                    if P is None:
                        continue
                    (W, s), = [(g, s) for g, s in P if 1 in g]
                    prods.add((s, tuple(sorted(E)), tuple(sorted(D))))
    return sorted(prods)


def saturate(prods, cap):
    """Least sets attained[type] of sizes in 2..cap generated with every node of size <= cap."""
    att = {t: set() for t in TYPES}
    changed = True
    while changed:
        changed = False
        for res, E, D in prods:
            if any(sz > cap or sz not in att[t] for t, sz in E):
                continue
            sums = {2}
            for t, d in D:
                opts = [n - d for n in att[t] if n >= d + 1]
                sums = {s + o for s in sums for o in opts if s + o <= cap}
                if not sums:
                    break
            new = sums - att[res]
            if new:
                att[res] |= new
                changed = True
    return {t: sorted(v) for t, v in att.items()}


def min_trees(prods, cap):
    """Minimum number of payments (nodes) of a derivation of (type, size), all nodes <= cap."""
    INF = 10 ** 9
    m = {(t, n): INF for t in TYPES for n in range(2, cap + 1)}
    changed = True
    while changed:
        changed = False
        for res, E, D in prods:
            base = 1
            ok = True
            for t, sz in E:
                if sz > cap or m[(t, sz)] >= INF:
                    ok = False
                    break
                base += m[(t, sz)]
            if not ok:
                continue
            best = {2: base}           # size -> min cost
            for t, d in D:
                nb = {}
                for s, c in best.items():
                    for n in range(d + 1, cap + 1):
                        if m[(t, n)] >= INF:
                            continue
                        s2 = s + n - d
                        if s2 > cap:
                            break
                        c2 = c + m[(t, n)]
                        if c2 < nb.get(s2, INF):
                            nb[s2] = c2
                best = nb
                if not best:
                    break
            for s, c in best.items():
                if c < m[(res, s)]:
                    m[(res, s)] = c
                    changed = True
    return {k: v for k, v in m.items() if v < INF}


def B(q, s):
    b = 0
    for _ in range(s):
        b = 2 + q * b
    return b


if __name__ == '__main__':
    out = {}
    t0 = time.time()
    named = {'orig4': profile(original_rule(4)), 'orig6': profile(original_rule(6)),
             'orig2': profile(original_rule(2)), 'odd2': profile(pure_odd_rule(2)),
             'odd3': profile(pure_odd_rule(3)), 'odd4': profile(pure_odd_rule(4))}
    from check_theorem import asym_rule
    named['asym4'] = profile(asym_rule()[0])
    # the conflicting and agreeing offsets of binary.md and controls.md
    for conflict in (0, 1):
        f = []
        for y in range(16):
            lo, x, z = y & 3, y >> 2 & 1, y >> 3 & 1
            f.append((x ^ z) if lo == 0 else ((1 ^ x ^ z) if conflict else (x ^ z)) if lo == 3 else -1)
        named['offsets_conflict' if conflict else 'offsets_agree'] = tuple(f)
    CAP = 40
    rows = {}
    for name, f in named.items():
        pr = productions(f)
        att = saturate(pr, CAP)
        mt = min_trees(pr, CAP)
        ratio = max((c / n for (t, n), c in mt.items() if n <= 30), default=0)
        rows[name] = dict(productions=len(pr), attained={str(t): v for t, v in att.items()},
                          min_payments={f'{t}:{n}': c for (t, n), c in sorted(mt.items()) if n <= 12},
                          max_payments_per_size_upto30=ratio)
        # sizes that need an intermediate group larger than the requested one
        need = []
        for t in TYPES:
            for n in att[t]:
                if n > 12:
                    break
                if n not in saturate(pr, n)[t]:
                    need.append((t, n))
        rows[name]['need_larger_intermediate'] = need
    out['named'] = rows
    # first-pair even question on the offsets examples
    for nm in ('offsets_conflict', 'offsets_agree'):
        Q = frozenset({(frozenset({1000, 1001}), 0)})
        P = pull(Q, 1, 2, tuple(1000 + j for j in range(4)), named[nm])
        out[nm + '_even_first_pair'] = None if P is None else sorted((sorted(g), s) for g, s in P)
    # all profiles at q = 2 and q = 3: smallest case needing a larger intermediate group
    scan = {}
    for q in (2, 3):
        profs = alternating_profiles(q)
        cnt = 0
        examples = []
        for f in profs:
            pr = productions(f)
            att = saturate(pr, 16)
            hit = []
            for t in TYPES:
                for n in att[t]:
                    if n > 6:
                        break
                    if n not in saturate(pr, n)[t]:
                        hit.append((t, n))
            if hit:
                cnt += 1
                if len(examples) < 5 or min(n for _, n in hit) < min(min(n for _, n in e[1]) for e in examples):
                    examples.append((f, hit))
        scan[q] = dict(profiles=len(profs), profiles_needing_larger=cnt,
                       smallest_requested=min((n for _, h in examples for _, n in h), default=None),
                       examples=[dict(profile=f, needs=h) for f, h in examples[:6]])
    out['scan'] = scan
    out['B'] = {q: [B(q, s) for s in range(5)] for q in (2, 3, 4, 6)}
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1))
