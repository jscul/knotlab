"""Referee R1: first forced birth, making birth, founder and its first change for relations, with my own readers.

For each relation (from my refcmp output for the history, or one pin read here for named relations):
- F = the first birth at which its parity is forced, under its pin, on some triple of its classes' names present then
  (bisection, valid since a forced parity stays forced and names only arrive), then confirmed: forced at F, not at F - 1;
- M = the first birth at which some member (a kind at the read) is a kind: a member's words shrink with births and equal
  the kind's 24 at the read, so "words within the kind's 24" is monotone and holds exactly from its making birth;
- the founder: among members made at M, the one whose first change (first birth its 32 words shrink) is earliest.
Usage: refforced.py LAW SEED CMP.json OUT.json [KEY;KEY...]   (keys a,b,rel,c1,c2,c3 to read single pins at 650)
"""
from itertools import product
from pathlib import Path
import json
import random
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refrel as RR  # noqa: E402

STUDY = RR.ROOT / 'research/RELATION-ROUTES-20261209-001'


def words_at(P, m, S):
    s = P.solver(m)
    return frozenset(w for w in product((0, 1), repeat=5)
                     if s.solve(assumptions=[RR.L(v, b) for v, b in zip(S, w)]))


def first_m(pred, lo, hi):
    """Least m in (lo, hi] with pred(m), given pred monotone and pred(hi) true; lo may be -1 meaning pred(0) is tested."""
    if pred(0):
        return 0
    L, H = 0, hi
    while H - L > 1:
        mid = (L + H) // 2
        if pred(mid):
            H = mid
        else:
            L = mid
    return H


def describe(P, fresh, born, pin, classes, members, T):
    t0 = time.time()
    a, b, rel = pin
    F = P.first_forced(pin, classes, T)
    ok_F = F is not None and P.forced_at(F, pin, classes) and (F == 0 or not P.forced_at(F - 1, pin, classes))
    W = {S: words_at(P, T, S) for S in members}
    M = first_m(lambda m: any(words_at(P, m, S) <= W[S] for S in members), 0, T)
    made_here = [S for S in members if words_at(P, M, S) <= W[S]]
    assert all(words_at(P, M, S) == W[S] for S in made_here)
    fc = {S: first_m(lambda m: len(words_at(P, m, S)) < 32, 0, T) for S in made_here}
    f = min(made_here, key=lambda S: (fc[S], S))
    d = {'pin': list(pin), 'classes': classes, 'members': len(members), 'F': F, 'F_confirmed': ok_F,
         'F_write': 'newborn' if F in fresh else 'old write', 'M': M, 'M_write': 'newborn' if M in fresh else 'old write',
         'founders_at_M': len(made_here), 'founder': list(f), 'founder_first_change': fc[f],
         'begun_at_a_newborn': fc[f] in fresh,
         'begun_at_a_newborn_any_founder': any(fc[S] in fresh for S in made_here),
         'seconds': round(time.time() - t0, 1)}
    if F in fresh:
        n = born[F]
        d['F_newborn'] = n
        d['F_newborn_place'] = 'pin' if n in pin[:2] else ('class' if any(n in c for c in classes) else 'neither')
    return d


def main():
    law, sd, cmpf, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    extra = [tuple(int(x) for x in k.split(',')) for k in sys.argv[5].split(';')] if len(sys.argv) > 5 else []
    h, start, acc = RR.regrow(law, sd)
    seen = {v for k in start for v in k}
    fresh, born = set(), {}
    for i, k in enumerate(acc, 1):
        for v in k:
            if v not in seen:
                fresh.add(i); born[i] = v; seen.add(v)
    P = RR.Prefix(start, acc)
    theirs = json.loads((STUDY / f'out/rr_{law}_{sd}.json').read_text())[0]
    tE = {tuple(x['relation']): x for x in theirs['relations_end']}
    t150 = {tuple(x['relation']): x for x in theirs['relations_150']}
    b150 = theirs['b150']
    out = []
    jobs = []
    if cmpf != '-':
        mine = [r for r in json.loads(Path(cmpf).read_text()) if r['seed'] == sd][0]
        for r in mine['relations_end']:
            if not r['old']:
                jobs.append(('end', tuple(r['key']), r['classes'], [tuple(S) for S in r['kinds']], 650))
        for r in mine['relations_150']:
            jobs.append(('150', tuple(r['key']), r['classes'], [tuple(S) for S in r['kinds']], b150))
    if extra:
        st = RR.Stage(start + acc)
        for key in extra:
            res = RR.read_pin(st, *key[:3], random.Random(sd))
            r = [x for x in res['triples'] if tuple(sorted(c[0] for c in x['classes'])) == tuple(key[3:])]
            assert len(r) == 1, key
            jobs.append(('end', key, r[0]['classes'], [tuple(S) for S in r[0]['kinds']], 650))
        st.close()
    for read, key, classes, members, T in jobs:
        d = describe(P, fresh, born, key[:3], classes, members, T)
        th = (tE if read == 'end' else t150).get(key, {})
        d.update(read=read, key=list(key),
                 theirs={k: th.get(k) for k in ('first_forced', 'made_at', 'first_change', 'made_by', 'forced_by',
                                                 'begun_at_a_newborn', 'old')})
        d['agree'] = (d['F'] == th.get('first_forced') and d['M'] == th.get('made_at')
                      and d['founder_first_change'] == th.get('first_change') and d['begun_at_a_newborn'] == th.get('begun_at_a_newborn'))
        out.append(d)
        print(read, key, 'F', d['F'], d['F_write'], 'M', d['M'], 'fc', d['founder_first_change'], 'theirs',
              th.get('first_forced'), th.get('made_at'), th.get('first_change'), 'agree', d['agree'], d['F_confirmed'], d['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
