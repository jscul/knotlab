"""Coordinator's check of the sentence "pure parity tests fewer questions than the original rule".

Own code, written from the general update of the theorem note (equation 1):
a start is a nonempty set H of missing words on n names in which no two words differ in one letter;
a rule is a partial sign function f on the fresh words; after the payment of two names, the word
(s, y) is missing exactly when f(y) is defined and (s, p) was missing for both payer fillings p of
parity f(y).  A payment is legal when the new list is not empty.  The question of a named sequence
is the set of starts on which every payment in it is legal.

Mode `closure` (two fresh names, four names): every sequence of every length, by closing the set of
joint states of all 742 starts under the six payments.  Mode `bounded <names> <fresh> <longest>`:
every sequence up to a given length.  With no argument both are run: the closure, then three names
with four fresh names up to four payments, four names with four fresh names up to three payments,
and three names with six fresh names up to three payments.  The questions found are matched to the
families of the theorem (disjoint groups of at least two names, each even, odd or free) computed
from their definition.

    prlimit --as=8589934592 python3 -B coordinator_questions.py > out/coordinator_questions.json
"""
import sys, json, time
from itertools import combinations, product


def starts(n):
    out = []

    def rec(w, cur, banned):
        if w == 1 << n:
            if cur:
                out.append(frozenset(cur))
            return
        rec(w + 1, cur, banned)
        if w not in banned:
            rec(w + 1, cur + [w], banned | {w ^ (1 << k) for k in range(n)})
    rec(0, [], frozenset())
    return out


def pay(H, n, i, j, f):
    """Pay positions i<j of an n-name list; survivors keep their order, fresh names go last."""
    surv = [k for k in range(n) if k != i and k != j]
    cls = {}
    for w in H:
        s = 0
        for t, k in enumerate(surv):
            s |= ((w >> k) & 1) << t
        cls.setdefault(s, set()).add(((w >> i) & 1) | (((w >> j) & 1) << 1))
    out = set()
    sh = n - 2
    for s, ps in cls.items():
        for t, C in ((0, (0, 3)), (1, (1, 2))):
            if C[0] in ps and C[1] in ps:
                for y in f[t]:
                    out.add(s | (y << sh))
    return frozenset(out)


def by_sign(f):
    return {0: [y for y, v in f.items() if v == 0], 1: [y for y, v in f.items() if v == 1]}


def parity(x):
    return bin(x).count('1') & 1


def original(q):
    return {y: 1 ^ parity(y) for y in range(1 << q) if 0 < y < (1 << q) - 1}


def pure(q):
    return {y: 1 ^ parity(y) for y in range(1 << q)}


def profiles(q):
    """Every partial sign function that changes sign on each one-letter change inside its domain."""
    res = []
    ys = list(range(1 << q))
    for vals in product((None, 0, 1), repeat=len(ys)):
        f = {y: v for y, v in zip(ys, vals) if v is not None}
        if all(not (y in f and (y ^ (1 << k)) in f and f[y] == f[y ^ (1 << k)]) for y in ys for k in range(q)):
            res.append(f)
    return res


def families(n):
    """Disjoint groups of size at least two on n positions, each with a sign 0, 1 or 'f' (free)."""
    shapes = set()

    def rec(rest, groups):
        shapes.add(tuple(sorted(groups)))
        for size in range(2, len(rest) + 1):
            for g in combinations(rest, size):
                if groups and g < groups[-1]:
                    continue
                rec(tuple(k for k in rest if k not in g), groups + [g])
    rec(tuple(range(n)), [])
    out = []
    for sh in sorted(shapes):
        for signs in product((0, 1, 'f'), repeat=len(sh)):
            out.append(tuple(zip(sh, signs)))
    return out


def holds(H, n, fam):
    used = {k for g, _ in fam for k in g}
    ext = [k for k in range(n) if k not in used]
    fills = {}
    for g, _ in fam:
        for h in (0, 1):
            fills[(g, h)] = [sum(b << k for k, b in zip(g, x)) for x in product((0, 1), repeat=len(g)) if sum(x) % 2 == h]
    for sb in product((0, 1), repeat=len(ext)):
        base = sum(b << k for k, b in zip(ext, sb))
        for signs in product(*[((0, 1) if s == 'f' else (s,)) for _, s in fam]):
            if all(base | sum(parts) in H for parts in product(*[fills[(g, h)] for (g, _), h in zip(fam, signs)])):
                return True
    return False


def name(fam):
    if not fam:
        return 'nonempty'
    return ' and '.join(''.join(str(k + 1) for k in g) + {0: ' even', 1: ' odd', 'f': ' free'}[s] for g, s in fam)


def family_table(S, n):
    table = {}
    for fam in families(n):
        v = tuple(holds(H, n, fam) for H in S)
        table.setdefault(v, []).append(name(fam))
    return table


def closure(f, S, n, cap=400000):
    """All questions of all sequences when the number of names stays n (two fresh names)."""
    F = by_sign(f)
    memo = {}
    pairs = list(combinations(range(n), 2))

    def step(H, pr):
        key = (H, pr)
        if key not in memo:
            memo[key] = pay(H, n, pr[0], pr[1], F) if H else H
        return memo[key]
    start = tuple(S)
    seen = {start}
    frontier = [start]
    preds = {tuple(bool(H) for H in start)}
    depth = 0
    depth_of_last_new = 0
    while frontier and len(seen) < cap:
        depth += 1
        nxt = []
        for vec in frontier:
            for pr in pairs:
                new = tuple(step(H, pr) for H in vec)
                if new not in seen:
                    seen.add(new)
                    nxt.append(new)
                    p = tuple(bool(H) for H in new)
                    if p not in preds:
                        preds.add(p)
                        depth_of_last_new = depth
        frontier = nxt
    return preds, dict(joint_states=len(seen), closed=not frontier, longest_needed=depth_of_last_new, rounds=depth)


def bounded(f, S, n, q, L):
    F = by_sign(f)
    preds = {}

    def rec(vec, m, depth):
        p = tuple(bool(H) for H in vec)
        if p not in preds:
            preds[p] = depth
        if depth == L or not any(p):
            return
        for i, j in combinations(range(m), 2):
            rec(tuple(pay(H, m, i, j, F) if H else H for H in vec), m - 2 + q, depth + 1)
    rec(tuple(S), n, 0)
    return preds


def describe(preds, table):
    names = []
    unmatched = 0
    for p in preds:
        if not any(p):
            names.append('never')
        elif p in table:
            names.append(' = '.join(table[p]))
        else:
            unmatched += 1
    return sorted(names), unmatched


def run_closure():
    n, q = 4, 2
    S = starts(n)
    table = family_table(S, n)
    out = dict(starts=len(S), families=sum(len(v) for v in table.values()), distinct_family_questions=len(table))
    rows = {}
    for label, f in (('original', original(q)), ('pure', pure(q))):
        preds, info = closure(f, S, n)
        names, unmatched = describe(preds, table)
        rows[label] = dict(info, questions=len(preds), never_legal=('never' in names),
                           questions_some_start_passes=len(preds) - ('never' in names),
                           unmatched=unmatched, names=names)
    out['rules'] = rows
    dist = {}
    allp = []
    for f in profiles(q):
        preds, info = closure(f, S, n)
        names, unmatched = describe(preds, table)
        k = len(preds) - ('never' in names)
        dist[k] = dist.get(k, 0) + 1
        allp.append(dict(profile=''.join('-' if y not in f else str(f[y]) for y in range(1 << q)),
                         questions=k, never=('never' in names), closed=info['closed'],
                         joint_states=info['joint_states'], longest_needed=info['longest_needed'], unmatched=unmatched))
    out['profiles'] = len(allp)
    out['questions_to_profiles'] = {str(k): v for k, v in sorted(dist.items())}
    out['all_closed'] = all(r['closed'] for r in allp)
    out['all_matched'] = all(r['unmatched'] == 0 for r in allp)
    out['longest_needed_over_profiles'] = max(r['longest_needed'] for r in allp)
    out['rows'] = allp
    return out


def run_bounded(n, q, L):
    S = starts(n)
    table = family_table(S, n)
    a = bounded(original(q), S, n, q, L)
    b = bounded(pure(q), S, n, q, L)
    na, ua = describe(a, table)
    nb, ub = describe(b, table)
    return dict(names=n, fresh=q, longest=L, starts=len(S), original=len(a), pure=len(b),
                pure_inside_original=set(b) <= set(a), only_original=len(set(a) - set(b)),
                only_pure=len(set(b) - set(a)), unmatched=[ua, ub],
                original_names=na, pure_names=nb,
                first_length={'original': sorted(set(a.values())), 'pure': sorted(set(b.values()))})


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    t0 = time.time()
    if mode == 'closure':
        out = run_closure()
    elif mode == 'bounded':
        out = run_bounded(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    else:
        out = dict(two_fresh_names_every_length=run_closure(),
                   bounded=[run_bounded(3, 4, 4), run_bounded(4, 4, 3), run_bounded(3, 6, 3)])
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1))
