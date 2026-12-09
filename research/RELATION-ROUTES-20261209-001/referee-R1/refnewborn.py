"""Referee R1: every case the study counts at a newborn's birth, read with my own code.

(1) Each new kind the study lists as made at a newborn's birth: made exactly there (a kind at m, not at m - 1), holds the
    newborn; its pin from words; under the pin at m (exact hull) the newborn's class and whether both parents are in it;
    copies: S - n + x a kind at m - 1 for x a follower of the pair (a held knot (p, q, x)), or for x a parent.
(2) Each relation whose parity the study finds first forced at a newborn's birth (newborn in the pin (v, n, rel)): the
    parents; when v is a parent and rel is "=", the same triple's parity under the old pin (v, other parent, !=) at m - 1
    (the lemma's reading) and the first birth it is forced there.
Usage: refnewborn.py LAW SEED OUT.json
"""
from itertools import product
from pathlib import Path
import json
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refrel as RR  # noqa: E402

STUDY = RR.ROOT / 'research/RELATION-ROUTES-20261209-001'


def words_at(P, m, S):
    s = P.solver(m)
    return frozenset(w for w in product((0, 1), repeat=len(S)) if s.solve(assumptions=[RR.L(v, b) for v, b in zip(S, w)]))


def main():
    law, sd, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    h, start, acc = RR.regrow(law, sd)
    P = RR.Prefix(start, acc)
    seen = {v for k in start for v in k}
    born, parents = {}, {}
    for i, k in enumerate(acc, 1):
        nv = [v for v in k if v not in seen]
        if nv:
            born[i] = nv[0]; seen.add(nv[0]); parents[i] = sorted(v for v in k if v != nv[0])
    theirs = json.loads((STUDY / f'out/rr_{law}_{sd}.json').read_text())[0]
    out = {'seed': sd, 'kinds': [], 'relations': []}
    for e in theirs['new_kinds']:
        if e['made_by'] != 'newborn':
            continue
        S = tuple(sorted(e['set'])); m = e['made_at']; n = born[m]; p, q = parents[m]
        wm, wm1 = words_at(P, m, S), words_at(P, m - 1, S)
        pin = RR.pin_of_words(S, wm)
        st = RR.Stage(start + acc[:m])
        res = RR.read_pin(st, *pin, random.Random(sd), kinds_needed=False)
        st.close()
        ncls = next((c for c in res['classes'] if n in c), None)
        held = {tuple(sorted(k)) for k in start + acc[:m - 1]}
        followers = sorted({x for k in held if p in k and q in k for x in k if x not in (p, q)})
        twin_of = []
        for x in followers + [p, q]:
            if x in S:
                continue
            T = tuple(sorted(set(S) - {n} | {x}))
            if RR.pin_of_words(T, words_at(P, m - 1, T)) is not None:
                twin_of.append((x, 'parent' if x in (p, q) else 'follower'))
        d = {'set': list(S), 'made_at': m, 'newborn': n, 'parents': [p, q], 'kind_at_m': RR.pin_of_words(S, wm) is not None,
             'kind_at_m_minus_1': RR.pin_of_words(S, wm1) is not None, 'pin': list(pin), 'newborn_in_set': n in S,
             'place': 'pin' if n in pin[:2] else ('class' if ncls else ('forced' if n in res['forced'] else 'not in the kind')),
             'class_at_m': ncls, 'both_parents_in_class': bool(ncls) and p in ncls and q in ncls,
             'twin_of': twin_of, 'study': {k: e.get(k) for k in ('newborn_place', 'copy', 'role', 'relation')}}
        out['kinds'].append(d)
        print('kind', d['set'], 'm', m, 'n', n, 'parents', (p, q), 'pin', pin, d['place'], 'both parents', d['both_parents_in_class'],
              'made exactly', d['kind_at_m'] and not d['kind_at_m_minus_1'], 'twin_of', twin_of, 'study', d['study'], flush=True)
    rels = [(x, 'end') for x in theirs['relations_end'] if x.get('forced_by') == 'newborn'] + \
           [(x, '150') for x in theirs['relations_150'] if x.get('forced_by') == 'newborn']
    for x, read in rels:
        key = tuple(x['relation']); F = x['first_forced']; n = born[F]; p, q = parents[F]
        a, b, rel = key[:3]
        v = a if b == n else b
        st = RR.Stage(start + acc[:F])
        res = RR.read_pin(st, a, b, rel, random.Random(sd))
        st.close()
        r = [t for t in res['triples'] if tuple(sorted(c[0] for c in t['classes'])) == key[3:]]
        d = {'read': read, 'key': list(key), 'F': F, 'newborn': n, 'parents': [p, q], 'other_pin_name': v,
             'other_is_parent': v in (p, q), 'rel': rel, 'found_at_F': len(r) == 1,
             'classes_at_F': r[0]['classes'] if r else None, 'kinds_at_F': r[0]['kinds'] if r else None}
        if v in (p, q) and rel == 0:
            w = q if v == p else p
            pin2 = (min(v, w), max(v, w), 1)
            trip = [c[0] for c in r[0]['classes']] if r else list(key[3:])
            cls1 = [[c] for c in trip]
            d['old_pin'] = list(pin2)
            d['forced_under_old_pin_at_F_minus_1'] = P.forced_at(F - 1, pin2, cls1)
            F2 = P.first_forced(pin2, cls1, F - 1) if d['forced_under_old_pin_at_F_minus_1'] else None
            d['first_forced_under_old_pin'] = F2
            d['first_forced_under_old_pin_write'] = None if F2 is None else ('newborn' if F2 in born else 'old write')
            if F2 is not None and F2 in born:
                d['newborn_at_F2'] = born[F2]
            # was there a kind under the old pin with that triple, at F - 1?
            st = RR.Stage(start + acc[:F - 1])
            res2 = RR.read_pin(st, *pin2, random.Random(sd))
            st.close()
            hit = [t for t in res2['triples'] if any(any(u in c for c in t['classes']) for u in trip)
                   and all(any(u in c for c in t['classes']) for u in trip)]
            d['old_pin_relation_at_F_minus_1'] = [{'classes': t['classes'], 'kinds': t['kinds']} for t in hit]
        out['relations'].append(d)
        print('relation', d, flush=True)
    Path(outp).write_text(json.dumps(out, default=list) + '\n')


if __name__ == '__main__':
    main()
