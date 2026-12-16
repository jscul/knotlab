"""Claim 5 (choice.md, seven.md), recomputed on decision diagrams without any pruning by
the mixed-survivor argument.  Start: one intact six 1-6 holding, at a fixed exterior,
all mixed even words (even entrance) or all odd words (odd entrance); q = 6; births
numbered 6k+1..6k+6 at payment k.  A tape is 'failed' if refused at either entrance;
otherwise its response at each entrance is whether some odd word on the last birth is
missing: clear (no, no), copy (no, yes), set (yes, yes), and (yes, no) would be an
inversion.  Census: every full-turnover tape up to renaming inside each origin (names
used in order within each origin), all lengths 3..7."""
import json, sys, time
from collections import Counter
from math import comb
import blaw

Q = 6
law = blaw.Law(Q)
B = law.B
NAMES0 = list(range(1, 7))
ENT = {
    0: law.from_words(NAMES0, [w for w in range(64) if bin(w).count('1') % 2 == 0 and w not in (0, 63)]),
    1: law.from_words(NAMES0, [w for w in range(64) if bin(w).count('1') % 2 == 1]),
}

def response(f, names):
    last = names[-6:]
    return B.AND(f, B.parity(last, 1)) != 0

def last_words(f, names):
    last = names[-6:]
    others = [x for x in names if x not in last]
    proj = B.exists(f, others)
    return B.count(proj, last), B.AND(proj, B.parity(last, 1)) != 0

def simulate(tape):
    res = {}
    for v in (0, 1):
        r = blaw.Run(law, NAMES0, ENT[v], 7)
        for a, b in tape:
            if not r.step(a, b):
                res[v] = None
                break
        else:
            res[v] = (response(r.f, r.names), last_words(r.f, r.names)[0])
    return res

def classify(res):
    if res[0] is None or res[1] is None:
        return 'failed'
    return {(False, False): 'clear', (False, True): 'copy', (True, True): 'set', (True, False): 'inversion'}[
        (res[0][0], res[1][0])]

def roles(tape):
    return tuple(tuple(sorted(((x - 1) // 6, (y - 1) // 6))) for x, y in tape)

def alternatives(tape, including_equal):
    used = {i for p in tape for i in p}
    live = set(range(7, 6 * len(tape) + 1)) - used
    for j, (a, b) in enumerate(tape[:-1]):
        for payer, old in ((a, b), (b, a)):
            if old <= 6:
                continue
            for spare in sorted(live):
                if spare > 6 * (j + 1):
                    break
                if not including_equal and (spare - 1) // 6 == (old - 1) // 6:
                    continue
                yield tape[:j] + (tuple(sorted((payer, spare))),) + tape[j + 1:]

def census(n):
    """DFS over origin schedules of length n with full turnover; both entrances share the
    prefix.  Returns {roles: (tape, multiplicity, used, class)}."""
    out = {}
    def rec(tape, used, mult, runs):
        if used[0] > 6 or used[0] + 2 * (n - len(tape)) < 6:
            return
        if len(tape) == n:
            res = {}
            for v in (0, 1):
                r = runs[v]
                res[v] = None if r is None else (response(r.f, r.names), None)
            out[roles(tape)] = (tape, mult, tuple(used), classify(res))
            return
        k = len(used)
        for i in range(k):
            for j in range(i, k):
                a, b = 6 - used[i], 6 - used[j]
                factor = comb(a, 2) if i == j else a * b
                if not factor:
                    continue
                t = (6 * i + used[i] + 1, 6 * j + used[j] + 1 + (i == j))
                new = used + [0]
                new[i] += 1; new[j] += 1
                nruns = {}
                for v in (0, 1):
                    r = runs[v]
                    if r is None:
                        nruns[v] = None
                    else:
                        r2 = r.copy()
                        nruns[v] = r2 if r2.step(*t) else None
                rec(tape + (t,), new, mult * factor, nruns)
    rec((), [0], 1, {v: blaw.Run(law, NAMES0, ENT[v], 7) for v in (0, 1)})
    return out

if __name__ == '__main__':
    t0 = time.time()
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    out = {}
    control = ((1, 2), (3, 4), (5, 6), (7, 13), (8, 14), (9, 15), (10, 11))
    res = simulate(control)
    out['control'] = dict(cls=classify(res), last_words_even=res[0][1] if res[0] else None,
                          last_words_odd=res[1][1] if res[1] else None)
    alts = list(alternatives(control, True))
    cnt = Counter(); detail = []
    for t in alts:
        c = classify(simulate(t))
        cnt[c] += 1
    out['control_alternatives'] = dict(literal=len(alts), classes=dict(cnt))
    pair = (((1, 2), (3, 4), (5, 6), (7, 8), (9, 13), (10, 25), (11, 12)),
            ((1, 2), (3, 4), (5, 6), (7, 8), (13, 19), (10, 25), (11, 12)))
    out['witness_pair'] = {}
    for name, t in zip(('clear_with_9', 'copy_with_19'), pair):
        r = simulate(t)
        out['witness_pair'][name] = dict(cls=classify(r), last_words_even=r[0][1] if r[0] else None,
                                         last_words_odd=r[1][1] if r[1] else None)
    levels = {}
    for n in range(3, maxn + 1):
        tn = time.time()
        cen = census(n)
        cls = Counter(v[3] for v in cen.values())
        clears = [v for v in cen.values() if v[3] == 'clear']
        # pruning used by the authors: tapes leaving >= 2 names in every earlier birth
        pruned_clear = sum(1 for v in clears if max(v[2][1:]) < 5)
        thin = sum(1 for v in cen.values() if max(v[2][1:]) >= 5)
        rival_cache = {}
        alt_roles = Counter(); copy_pairs = []; copy_named = 0
        for tape, mult, used, c in clears:
            seen = {}
            lit = Counter()
            for t in alternatives(tape, False):
                rr = roles(t)
                if rr not in rival_cache:
                    rival_cache[rr] = classify(simulate(t))
                seen[rr] = rival_cache[rr]
                lit[rival_cache[rr]] += 1
            alt_roles.update(seen.values())
            copy_named += mult * lit['copy']
            for rr, c2 in seen.items():
                if c2 == 'copy' and len(copy_pairs) < 3:
                    copy_pairs.append([list(map(list, tape)), list(map(list, rr))])
        levels[n] = dict(origin_tapes=len(cen), multiplicity=sum(v[1] for v in cen.values()),
                         classes=dict(cls), thin_earlier_birth=thin,
                         clear_among_tapes_with_two_left_everywhere=pruned_clear,
                         distinct_rival_roles_by_class=dict(alt_roles),
                         copy_rivals_named=copy_named, examples=copy_pairs,
                         seconds=round(time.time() - tn, 1))
        print(n, {k: v for k, v in levels[n].items() if k != 'examples'}, file=sys.stderr, flush=True)
    out['levels'] = levels
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1, default=str))
