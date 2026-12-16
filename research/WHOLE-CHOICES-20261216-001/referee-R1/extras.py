"""Two further checks.

  inclusion  for whole openings with the same N and h (all relabellings): the minimum
             words of S lie among those of R exactly when S lies in R (counts.md,
             "Inclusions of minimum sets and of whole tables are consequently equivalent")
  ten        the review's ten-name checks: m = 10, pay two original names issuing six,
             then an old-plus-fresh pair and a fresh pair issuing four, at k = 1 and k = 5
Usage: python extras.py inclusion|ten
"""
import sys, json, itertools
import numpy as np
import law
from futures import whole_openings, orbit, key


def inclusion(N):
    reps = whole_openings(N)
    byh = {}
    for r in reps:
        byh.setdefault(r['h'], []).append(r)
    out = {}
    pc = law.popcount(N)
    for h, rs in sorted(byh.items()):
        tables = {}
        for r in rs:
            for U in orbit(r['T'], N):
                tables.setdefault(key(U), U)
        tl = list(tables.values())
        Ms = [U & (pc == h) for U in tl]
        pairs = agree = 0
        bad = []
        for i, j in itertools.permutations(range(len(tl)), 2):
            pairs += 1
            a = not (Ms[i] & ~Ms[j]).any()
            b = not (tl[i] & ~tl[j]).any()
            if a == b:
                agree += 1
            else:
                bad.append((i, j))
        out[str(h)] = dict(tables=len(tl), ordered_pairs=pairs, agree=agree, disagree=len(bad))
    return out


def ten():
    res = {}
    for k in (1, 5):
        T, n = law.pay(law.seed(10, k), 10, 0, 1, 6)     # 14 names: old 0..7, fresh 8..13
        row = {}
        for name, pair in (('old+fresh', (0, 8)), ('fresh', (8, 9))):
            if not law.legal(T, n, *pair):
                row[name] = 'refused'
                continue
            U, n2 = law.pay(T, n, pair[0], pair[1], 4)
            h = law.min_weight(U, n2)
            M = U & (law.popcount(n2) == h)
            off = law.offers(U, n2)
            idx = np.arange(1 << n2)
            witnessed = 0
            for a, b in off:
                t = (1 << a) | (1 << b)
                # opposite witnesses: two minimum words differing on the pair, with
                # the pair taking 01 and 10
                opp = M & M[idx ^ t] & ((((idx >> a) ^ (idx >> b)) & 1) == 1)
                witnessed += bool(opp.any())
            row[name] = dict(n=n2, h=h, minimum_words=int(M.sum()), offers=len(off),
                             pairs=n2 * (n2 - 1) // 2, opposite_min_witnessed=witnessed)
        res[str(k)] = row
    return res


if __name__ == '__main__':
    out = {}
    if sys.argv[1] == 'inclusion':
        for N in (6, 8):
            out[str(N)] = inclusion(N)
    elif sys.argv[1] == 'ten':
        out = ten()
    else:
        out = None
    if out is not None:
        print(json.dumps(out))
        json.dump(out, open(f'extras_{sys.argv[1]}.json', 'w'), indent=1)


def receipt():
    """Recompute the authors' counts.json entries (sizes, minimum words, offers, totals,
    refusals) with the referee's own rule, following the same named proposals."""
    import json as _j
    theirs = _j.load(open('../counts.json'))
    res = dict(compared=0, mismatches=[])

    def info(T, n, h):
        pc = law.popcount(n)
        return dict(size=n, h=h, minimum=int((T & (pc == h)).sum()), offers=len(law.offers(T, n)),
                    pairs=n * (n - 1) // 2, total=int(T.sum()))

    def cmp(a, b, where):
        res['compared'] += 1
        for kk in ('size', 'h', 'minimum', 'offers', 'pairs', 'total'):
            if a[kk] != b[kk]:
                res['mismatches'].append((where, kk, a[kk], b[kk]))
    for n0 in (4, 6, 8):
        for k in range(1, n0 // 2 + 1):
            H = law.seed(n0, k)
            t = theirs[str((n0, k))]
            cmp(info(H, n0, k), t['before'], (n0, k, 'before'))
            for q, r in [(4, 6), (6, 4)]:
                mid, l = law.pay(H, n0, 0, 1, q)
                cmp(info(mid, l, k + 1), t['changes'][str(q)]['first'], (n0, k, q, 'first'))
                for idx_, ij in enumerate([(0, 1), (0, n0 - 2), (n0 - 2, n0 - 1)]):
                    K, l2 = law.pay(mid, l, ij[0], ij[1], r)
                    th = t['changes'][str(q)]['second'][idx_]
                    if not K.any():
                        res['compared'] += 1
                        if th != 'refusal':
                            res['mismatches'].append(((n0, k, q, ij), 'refusal', 'refusal', th))
                    else:
                        if th == 'refusal':
                            res['mismatches'].append(((n0, k, q, ij), 'refusal', 'paid', th))
                        else:
                            cmp(info(K, l2, k + 2), th, (n0, k, q, ij))
    res['mismatches'] = len(res['mismatches']) and res['mismatches']
    return res


if __name__ == '__main__' and sys.argv[1] == 'receipt':
    out = receipt()
    print(json.dumps(out))
    json.dump(out, open('extras_receipt.json', 'w'), indent=1)


def triples():
    """counts.md: two mixed triples with odd total on six names versus all odd words on
    six names: their minimum weights (stated three and one)."""
    idx = np.arange(64)
    pc = law.popcount(6).astype(int)
    a, b = idx & 7, idx >> 3
    mixed = lambda x: (x != 0) & (x != 7)
    two = mixed(a) & mixed(b) & (pc % 2 == 1)
    odd = pc % 2 == 1
    return dict(two_mixed_triples_min=int(pc[two].min()), whole_odd_six_min=int(pc[odd].min()),
                two_erasure=law.one_letter_erasure(two, 6), odd_erasure=law.one_letter_erasure(odd, 6))


if __name__ == '__main__' and sys.argv[1] == 'triples':
    out = triples()
    print(json.dumps(out))
    json.dump(out, open('extras_triples.json', 'w'), indent=1)


def advisor_checks():
    """Checks of three claims the advisor made (each treated as unverified):
      lock4   a private tape the advisor proposed to lock four opening names at size four
              (names numbered by birth from 1): sign zero only, i.e. a nontrivial test of (a)
      pooled  for equal N and h, every rival table has some relabelling sharing a common
              pair product with S (so the pooled criterion of counts.md always holds)
      eight   the advisor's eight-name versions of fixes 1 and 2"""
    from futures import whole_openings, orbit, key, common_Q, permute
    out = {}
    tape = [(1, 2), (3, 5), (4, 6), (7, 8), (9, 10), (11, 12), (21, 25), (13, 14), (15, 16), (33, 37)]
    signs = []
    for t in (0, 1):
        P = law.parity_class(4, t)
        nm = [1, 2, 3, 4]
        nxt = 5
        for (u, v) in tape:
            P, _ = law.pay(P, len(nm), nm.index(u), nm.index(v), 4)
            nm = [x for x in nm if x not in (u, v)] + list(range(nxt, nxt + 4))
            nxt += 4
        signs.append(dict(sign=t, available=bool(P.any()), words=int(P.sum()), living=len(nm)))
    out['lock4'] = signs
    pooled = {}
    for N in (6, 8):
        reps = whole_openings(N)
        byh = {}
        for r in reps:
            byh.setdefault(r['h'], []).append(r)
        for h, rs in byh.items():
            ok = tot = 0
            for S in rs:
                for R in rs:
                    tot += 1
                    if any(common_Q(S['T'], U, N, h) is not None for U in orbit(R['T'], N)):
                        ok += 1
            pooled[f'N{N} h{h}'] = f'{ok}/{tot}'
    out['pooled_some_relabelling_has_common_Q'] = pooled
    return out


if __name__ == '__main__' and sys.argv[1] == 'advisor':
    out = advisor_checks()
    print(json.dumps(out))
    json.dump(out, open('extras_advisor.json', 'w'), indent=1)
