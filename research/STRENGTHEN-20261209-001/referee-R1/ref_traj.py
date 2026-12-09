"""Referee R1: an independent trajectory reader for STRENGTHEN-20261209-001 (does not import trajectory.py or analyze_st.py).

Method (different from the authors' bisection): one linear pass over the births with two incremental MiniSat solvers
(prefix m-1 and prefix m). Each allowed word of a tracked set keeps a full witness model; after a knot is written only the
words whose witness breaks the knot (all three names equal) are re-solved. A word is lost at birth m exactly when the
re-solve is UNSAT. Part states are computed by projecting the set's allowed words (not by fresh SAT calls), and the affine
test is my own span computation. The set-plus-writing-knot state is read on the prefix-(m-1) solver; deletions at the
150-name read use fresh solvers.

Run from the repository root, one law per process:
  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/ref_traj.py LAW SEEDS OUT.json
"""
from itertools import combinations, product
from pathlib import Path
import json
import sys
import time

from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
RATE = ROOT / 'research/KIND-RATE-20261209-001/out'


def regrow(law, seed):
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        h = grow_walk.grow(seed, 650, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        h = grow_chance.grow(seed, 650, 0.9)
    return [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]


def add_knot(s, k):
    s.add_clause([v + 1 for v in k])
    s.add_clause([-(v + 1) for v in k])


def assume(S, w):
    return [(v + 1) if b else -(v + 1) for v, b in zip(S, w)]


def allowed_with_witness(s, S):
    out = {}
    for w in product((0, 1), repeat=len(S)):
        if s.solve(assumptions=assume(S, w)):
            out[w] = set(x for x in s.get_model() if x > 0)   # positive literals of the witness
    return out


def allowed(s, S):
    return {w for w in product((0, 1), repeat=len(S)) if s.solve(assumptions=assume(S, w))}


def witness_ok(pos, k):
    vals = [(v + 1) in pos for v in k]
    return not (vals[0] == vals[1] == vals[2])


def project(words, keep):
    return {tuple(w[i] for i in keep) for w in words}


def parts_free(words, n):
    return all(len(project(words, [i for i in range(n) if i != j])) == 2 ** (n - 1) for j in range(n))


def affine_k(words, n):
    miss = [w for w in product((0, 1), repeat=n) if w not in words]
    if not miss:
        return 0
    m = len(miss)
    if m & (m - 1):
        return None
    vec = [int(''.join(map(str, w)), 2) for w in miss]
    b = vec[0]
    diffs = {x ^ b for x in vec}
    # closed under xor (a linear subspace) iff the missed set is an affine subspace
    if any((x ^ y) not in diffs for x in diffs for y in diffs):
        return None
    return n - (m.bit_length() - 1)


def describe(words, n):
    return {'allowed': len(words), 'implied_knot': len(words) < 2 ** n and parts_free(words, n),
            'conditions': affine_k(words, n)}


def trace_sets(start, acc, sets):
    """Linear pass: changes of every set in `sets` over births 1..len(acc)."""
    names_upto = []          # names present after prefix m
    s_prev, s_cur = Solver(name='m22'), Solver(name='m22')
    for k in start:
        add_knot(s_prev, k); add_knot(s_cur, k)
    track = {tuple(S): allowed_with_witness(s_cur, S) for S in sets}
    init = {S: len(w) for S, w in track.items()}
    changes = {S: [] for S in track}
    present = {v for k in start for v in k}
    for m in range(1, len(acc) + 1):
        k = acc[m - 1]
        broken = {S: [w for w, pos in track[S].items() if not witness_ok(pos, k)] for S in track}
        add_knot(s_cur, k)
        for S, ws in broken.items():
            if not ws:
                continue
            lost = []
            for w in ws:
                if s_cur.solve(assumptions=assume(S, w)):
                    track[S][w] = set(x for x in s_cur.get_model() if x > 0)
                else:
                    lost.append(w)
            if lost:
                for w in lost:
                    del track[S][w]
                U = tuple(sorted(set(S) | set(k)))
                ub = describe(allowed(s_prev, U), len(U))
                st = describe(set(track[S]), len(S))
                st.update(birth=m, lost=len(lost), knot=list(k), knot_in_set=len(set(k) & set(S)),
                          fresh_birth=any(v not in present for v in k), union_before={'names': len(U), **ub})
                changes[S].append(st)
        add_knot(s_prev, k)
        present |= set(k)
    s_prev.delete(); s_cur.delete()
    return init, changes


def count_at(init, ch, b):
    c = init
    for t in ch:
        if t['birth'] <= b:
            c = t['allowed']
    return c


def main():
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    rows = {}
    for f in RATE.glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            rows[r['seed']] = r
    out = []
    for sd in seeds:
        t0 = time.time()
        start, acc = regrow(law, sd)
        r150 = rows[sd]['reads']['150']
        b150 = r150['births']
        kn150 = start + acc[:b150]
        names150 = {v for k in kn150 for v in k}
        stage_ok = len(names150) == r150['names'] and len(kn150) == r150['knots']
        sets = [tuple(x['set']) for x in r150['sets']]
        init, ch = trace_sets(start, acc, sets)
        rec = {'law': law, 'seed': sd, 'births': len(acc), 'b150': b150, 'stage_ok': stage_ok, 'sets': []}
        for S in sets:
            direct = {N: count_at(init[S], ch[S], v['births']) for N, v in rows[sd]['reads'].items() if 'births' in v}
            stored = {N: rows[sd].get('direct', {}).get(N, {}).get(' '.join(map(str, S))) for N in direct}
            # deletions at the 150-name read, fresh solvers
            s = Solver(name='m22')
            for kk in kn150:
                add_knot(s, kk)
            w150 = allowed(s, S)
            s.delete()
            dels = []
            for t in ch[S]:
                if t['birth'] > b150:
                    continue
                k = tuple(t['knot'])
                s = Solver(name='m22')
                for kk in kn150:
                    if kk != k:
                        add_knot(s, kk)
                back = len(allowed(s, S)) - len(w150)
                s.delete()
                dels.append({'birth': t['birth'], 'words_back': back, 'own_loss': t['lost']})
            rec['sets'].append({'set': list(S), 'initial_allowed': init[S], 'trajectory': ch[S], 'count_at_reads': direct,
                                'stored_direct': stored, 'deletions_at_150': dels, 'allowed_at_150_fresh': len(w150)})
        rec['seconds'] = round(time.time() - t0, 1)
        out.append(rec)
        print(sd, len(sets), rec['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
