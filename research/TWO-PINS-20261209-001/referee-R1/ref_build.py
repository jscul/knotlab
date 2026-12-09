"""Referee R1, Part 1 and its refusal control, with own laying and own readers.

Least stages are read as data from FIVE-LEAST out/checks. For each second stage G an attachable order through (0, 1) is
found by the referee's own search (ref_lib.find_order, gate = brute-force faithfulness) and the study's stored G order is
checked against conditions (i)-(iii). Each build lays G's order onto a held pair of F (G's 0 and 1 onto the pair, every
other name fresh), and every write is judged by the archived gate growth.faithful AND by brute-force faithfulness. The
readings are brute force on the whole built stage.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/TWO-PINS-20261209-001/referee-R1/ref_build.py OUT.json [all|sample]
"""
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import ref_lib as R          # noqa: E402
import growth                # noqa: E402  (the archived gate, allowed by the brief)

FL = ROOT / 'research/FIVE-LEAST-20261209-001'
CLASS_MISS = {
    'eq_same': lambda w: w[0] == w[1] and (w[2] ^ w[3] ^ w[4]) != w[0],
    'eq_opp': lambda w: w[0] == w[1] and (w[2] ^ w[3] ^ w[4]) == w[0],
    'neq': lambda w: w[0] != w[1] and (w[2] ^ w[3] ^ w[4]) != w[0],
}


def class_words(cls):
    return {''.join(map(str, w)) for w in product((0, 1), repeat=5) if not CLASS_MISS[cls](w)}


def load(cell, idx):
    rows = [r for p in sorted((FL / 'out/checks').glob(f'{cell}_p*.json')) for r in json.loads(p.read_text())]
    got = {r['stage']: [tuple(sorted(k)) for k in r['stage_knots']] for r in rows if r['stage'] in idx}
    assert set(got) == set(idx), (cell, idx, set(got))
    return got


def stages():
    F, G = {}, {}
    for k, v in load('eq_same_10', {6, 9, 20}).items():
        F[f'eq_same_10#{k}'] = ('eq_same', v); G[f'eq_same_10#{k}'] = ('eq_same', v)
    for k, v in load('eq_opp_11', {1241, 1467, 2262}).items():
        F[f'eq_opp_11#{k}'] = ('eq_opp', v)
    for k, v in load('neq_11', {4468, 7131}).items():
        F[f'neq_11#{k}'] = ('neq', v)
    for k, v in load('eq_opp_11', {162, 171, 237}).items():
        G[f'eq_opp_11#{k}'] = ('eq_opp', v)
    for k, v in load('neq_11', {3642, 6409}).items():
        G[f'neq_11#{k}'] = ('neq', v)
    return F, G


def pattern(words7):
    """(s1, s2, c) when the missed words on (a, b, x, y, x', y', z') are exactly a^b=s1, x^y=s2, x'^y'^z'^a=c."""
    miss = R.full_words(range(7)) - set(words7)
    for s1, s2, c in product((0, 1), repeat=3):
        want = {w for w in R.full_words(range(7)) if (int(w[0]) ^ int(w[1])) == s1 and (int(w[2]) ^ int(w[3])) == s2
                and (int(w[4]) ^ int(w[5]) ^ int(w[6]) ^ int(w[0])) == c}
        if miss == want:
            return [s1, s2, c]
    return None


def conditions(words, S):
    """The missed words as the set of parity conditions they satisfy jointly: return the list of (names, value) of
    every affine condition constant on the missed words (a small decomposition aid)."""
    miss = R.full_words(S) - set(words)
    out = []
    for r in range(1, len(S) + 1):
        for T in combinations(range(len(S)), r):
            vals = {sum(int(w[i]) for i in T) & 1 for w in miss}
            if len(vals) == 1:
                out.append(([S[i] for i in T], vals.pop()))
    return out


def words_on(knots, S):
    """Words on S of a stage given by knots (names of S outside the stage are free)."""
    names, ix, sol = R.brute(knots)
    inside = [v for v in S if v in ix]
    w_in = R.words_from(sol, ix, inside)
    out = set()
    for wi in w_in:
        d = dict(zip(inside, wi))
        free = [v for v in S if v not in ix]
        for tail in product('01', repeat=len(free)):
            d2 = dict(d); d2.update(zip(free, tail))
            out.add(''.join(d2[v] for v in S))
    return out


def lay(base, order, onto):
    stage = list(base)
    m = {0: onto[0], 1: onto[1]}
    nxt = max(v for k in stage for v in k) + 1
    held = {frozenset(p) for k in stage for p in combinations(k, 2)}
    present = {v for k in stage for v in k}
    for j, k in enumerate(order):
        for v in k:
            if v not in m:
                m[v] = nxt; nxt += 1
        t = tuple(sorted(m[v] for v in k))
        fresh = [v for v in t if v not in present]
        pays = [p for p in combinations(t, 2) if frozenset(p) in held and not set(p) & set(fresh)]
        assert len(fresh) <= 1 and pays, ('illegal write', j, t)
        stage.append(t)
        g = growth.faithful(sorted(stage))
        b = R.faithful_brute(stage)
        if g != b:
            return None, f'gate disagreement at write {j}: growth {g} brute {b}', m
        if not g:
            return None, f'refused at write {j}', m
        held |= {frozenset(p) for p in combinations(t, 2)}
        present |= set(t)
    return stage, None, m


def main():
    out_path = Path(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else 'sample'
    t0 = time.time()
    F, G = stages()
    report = {'stages': {}, 'G_orders': {}, 'builds': [], 'refusal': []}
    for nm, (cls, kn) in list(F.items()) + list(G.items()):
        names, ix, sol = R.brute(kn)
        report['stages'][nm] = {'class': cls, 'knots': len(kn), 'names': len(names), 'faithful': R.faithful_brute(kn),
                                'class_ok': R.words_from(sol, ix, [0, 1, 2, 3, 4]) == class_words(cls),
                                'holds_01': (0, 1) in {(k[i], k[j]) for k in kn for i, j in ((0, 1), (0, 2), (1, 2))}}
    stored = {}
    for r in json.loads((ROOT / 'research/TWO-PINS-20261209-001/out/build.json').read_text()):
        if r.get('G_order'):
            stored[r['G']] = [tuple(k) for k in r['G_order']]
    own = {}
    for gn, (gc, gk) in G.items():
        o = R.find_order(gk, 0, 1, R.faithful_brute)
        own[gn] = o
        ok_st = R.attachable(stored[gn], 0, 1, R.faithful_brute) if gn in stored else None
        ok_own = R.attachable(o, 0, 1, R.faithful_brute) if o else None
        report['G_orders'][gn] = {'own_found': o is not None, 'own_ok': ok_own, 'stored_ok': ok_st,
                                  'stored_is_G': sorted(stored[gn]) == sorted(gk) if gn in stored else None,
                                  'own_equals_stored': o == stored.get(gn)}
        print('G order', gn, report['G_orders'][gn], flush=True)
    # choices
    choices = []
    for fn, (fc, fk) in F.items():
        held = {frozenset(p) for k in fk for p in combinations(k, 2)}
        for gn in G:
            for lay_kind, (p, q) in [('pin-triple', pq) for pq in product((0, 1), (2, 3, 4))] + \
                                    [('triple-triple', pq) for pq in combinations((2, 3, 4), 2)]:
                for onto in ((p, q), (q, p)):
                    choices.append((fn, gn, lay_kind, onto, frozenset((p, q)) in held))
    report['choices'] = len(choices); report['held_choices'] = sum(c[4] for c in choices)
    held_choices = [c for c in choices if c[4]]
    if mode == 'sample':
        rng = random.Random(20261209)
        pick = []
        groups = {}
        for c in held_choices:
            groups.setdefault((F[c[0]][0], G[c[1]][0], c[2], c[3][0] in (0, 1)), []).append(c)
        for key in sorted(groups):
            pick.append(rng.choice(groups[key]))
        todo = pick
    else:
        todo = held_choices
    for fn, gn, lay_kind, onto, _ in todo:
        fc, fk = F[fn]; gc, gk = G[gn]
        for order_name, order in (('stored', stored[gn]), ('own', own[gn])):
            if order_name == 'own' and (own[gn] == stored[gn] or mode != 'sample'):
                continue
            rec = {'F': fn, 'G': gn, 'laying': lay_kind, 'onto': list(onto), 'order': order_name,
                   'incidence_F': R.incidence(fk, *onto)}
            stage, why, m = lay(fk, order, onto)
            if stage is None:
                rec['result'] = why; report['builds'].append(rec); print(rec, flush=True); continue
            q = onto[1]
            if lay_kind == 'pin-triple':
                mid = onto[1] if onto[1] in (2, 3, 4) else onto[0]
                S7 = [0, 1] + [v for v in (2, 3, 4) if v != mid]
            else:
                mid = onto[1]
                S7 = [v for v in (0, 1, 2, 3, 4) if v != mid]
            S7 = S7 + [m[2], m[3], m[4]]
            names, ix, sol = R.brute(stage)
            w7 = R.words_from(sol, ix, S7)
            parts = [len(R.words_from(sol, ix, [u for u in S7 if u != x])) for x in S7]
            gpart = stage[len(fk):]
            S8 = sorted(set([0, 1, 2, 3, 4] + [m[v] for v in range(5)]))
            w8 = R.words_from(sol, ix, S8)
            _, fix, fsol = R.brute(fk)
            _, gix, gsol = R.brute(gk)
            fw = R.words_from(fsol, fix, [0, 1, 2, 3, 4])
            gw = R.words_from(gsol, gix, [0, 1, 2, 3, 4])
            join = set()
            pos = {v: i for i, v in enumerate(S8)}
            for a in fw:
                for b in gw:
                    word = [None] * len(S8); ok = True
                    for v, ch in zip(range(5), a):
                        word[pos[v]] = ch
                    for v, ch in zip(range(5), b):
                        i = pos[m[v]]
                        if word[i] is not None and word[i] != ch:
                            ok = False; break
                        word[i] = ch
                    if ok:
                        join.add(''.join(word))
            # names shared between F's names and G's image
            fnames = {v for k in fk for v in k}; gnames = {m[v] for k in gk for v in k}
            rec.update(result='built', knots=len(stage), names=len(names), seven=S7, allowed=len(w7), parts=parts,
                       parts_free=all(x == 64 for x in parts),
                       pattern=pattern(sorted(w7)) if lay_kind == 'pin-triple' else None,
                       conditions=[c for c in conditions(sorted(w7), S7) if len(c[0]) <= 4],
                       without_F=len(words_on(gpart, S7)), without_G=len(words_on(fk, S7)),
                       join_equal=(w8 == join), shared=sorted(fnames & gnames), solutions=len(sol))
            report['builds'].append(rec)
            print({k: rec[k] for k in ('F', 'G', 'laying', 'onto', 'order', 'allowed', 'parts_free', 'pattern', 'without_F',
                                       'without_G', 'join_equal', 'shared')}, flush=True)
    # refusal control: eq_same 6 on every held pair of F failing incidence (stored order)
    for fn, (fc, fk) in F.items():
        for pr in sorted({tuple(sorted(p)) for k in fk for p in combinations(k, 2)}):
            if R.incidence(fk, *pr):
                continue
            stage, why, m = lay(fk, stored['eq_same_10#6'], pr)
            rec = {'F': fn, 'onto': list(pr), 'result': why or 'built'}
            if why and 'refused at write 0' in why:
                # the refusal's witness: the two knots of F on (i, j, p) and (i, j, q)
                have = set(fk)
                rec['witness_ij'] = [list(ij) for ij in combinations(sorted({v for k in fk for v in k} - set(pr)), 2)
                                     if tuple(sorted(ij + (pr[0],))) in have and tuple(sorted(ij + (pr[1],))) in have]
            report['refusal'].append(rec)
            print('refusal', rec, flush=True)
    report['seconds'] = round(time.time() - t0, 1)
    out_path.write_text(json.dumps(report, indent=1) + '\n')
    print('done', report['seconds'])


if __name__ == '__main__':
    main()
