"""Referee R1, checks 1-3: an independent recomputation of the name-200 census on whole histories.

For every pair of names 0-99 and both pins (a = b = 0; a = 0, b = 1) on the given histories: the forced space V with the
referee's own code (rcore.forced_space), its canonical analysis, and a comparison with the authors' recorded row (or with
extra 0 when no row was recorded). For every recorded graded set: missing words, every part free, implied by its parts,
recomputed from the allowed words of S (parts by projection, which is exact). For every positive pin of least width 3:
every width-3 parity and every choice of one name per tied class is graded, to count all five-name sets of the form
"pin forces x xor y xor z" with every part free (not only the authors' first representatives, at most four per pin).
The forced space is computed by rcore.PoolSolver (states pooled per history); 2% of pins are recomputed by the
fresh-sampling route rcore.forced_space and compared. Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/PINNED-PARITY-20261209-001/referee-R1/check2_census.py OUT.json A_s0 [W_s1 ...]
"""
from itertools import combinations, product
import json
import os
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcore as R  # noqa: E402  (the referee's own module)

OUTDIR = HERE.parent / 'out'


def words_allowed(st, S):
    return {w for w in product((0, 1), repeat=len(S)) if st.word_ok(dict(zip(S, w)))}


def grade(st, S, pin=None):
    S = sorted(S)
    A = words_allowed(st, S)
    n = len(S)
    parts = []
    for i in range(n):
        parts.append({w[:i] + w[i + 1:] for w in A})
    free = all(len(p) == 2 ** (n - 1) for p in parts)
    join = {w for w in product((0, 1), repeat=n) if all(w[:i] + w[i + 1:] in parts[i] for i in range(n))}
    out = {'set': S, 'missing': 2 ** n - len(A), 'parts_free': free, 'implied_by_parts': join == A}
    if pin is not None:
        a, b, kind = pin
        ia, ib = S.index(a), S.index(b)
        T = [i for i in range(n) if i not in (ia, ib)]
        par = {}
        for w in A:
            if (w[ia] == w[ib]) == (kind == 'eq'):
                par.setdefault((w[ia], w[ib]), set()).add(sum(w[i] for i in T) % 2)
        out['pinned_parity_constant'] = all(len(s) == 1 for s in par.values()) and len(par) == 2
        out['missing_words'] = sorted(''.join(map(str, w)) for w in product((0, 1), repeat=n) if w not in A)
    return out


def main():
    out_path = Path(sys.argv[1])
    res = {}
    for h in sys.argv[2:]:
        t0 = time.time()
        kn = R.knot_list(h)
        stage = R.prefix_at(kn, 200)
        st = R.Stage(stage)
        th = R.thirds_of(stage)
        PS = R.PoolSolver(st, random.Random(f'pool:{h}'))
        xrng = random.Random(f'cross:{h}')
        rec = json.loads((OUTDIR / f'{h}_r200.json').read_text())
        rows = {(tuple(r['pin']), r['kind']): r for r in rec['rows']}
        window = [v for v in st.names if 0 <= v < int(os.environ.get('HI', '100'))]
        tally = {'pins': 0, 'positive': 0, 'positive eq': 0, 'positive ne': 0, 'extra': {}, 'least width': {},
                 'forced mismatches': 0, 'row mismatches': [], 'zero pins recorded positive by me': [],
                 'least-set checks failed': [], 'max extra': 0, 'route cross-checks': 0, 'route disagreements': 0}
        graded_cmp = {'sets': 0, 'mismatch': []}
        free_mine = {}
        cand_graded = {}
        trunc = 0
        for a, b in combinations(window, 2):
            for kind in ('eq', 'ne'):
                tally['pins'] += 1
                pin = [(a, 0), (b, 0 if kind == 'eq' else 1)]
                Vb, x0 = PS.forced_space(pin)
                if xrng.random() < 0.02:   # cross-check the pooled route against the fresh-sampling route
                    V2, _ = R.forced_space(st, pin, random.Random(f'{h}:{a}:{b}:{kind}'))
                    A1, A2 = R.RREF(), R.RREF()
                    for v in Vb:
                        A1.add(v)
                    for v in V2:
                        A2.add(v)
                    tally['route cross-checks'] += 1
                    tally['route disagreements'] += A1.rows != A2.rows
                an = R.analyse(Vb, st.n)
                forced = {st.names[i] for i in an['forced']}
                want = {a, b} | (th.get((a, b), set()) if kind == 'eq' else set())
                if forced != want:
                    tally['forced mismatches'] += 1
                r = rows.get(((a, b), kind))
                if an['extra']:
                    tally['positive'] += 1; tally[f'positive {kind}'] += 1
                    tally['extra'][an['extra']] = tally['extra'].get(an['extra'], 0) + 1
                    tally['least width'][an['least_width']] = tally['least width'].get(an['least_width'], 0) + 1
                    tally['max extra'] = max(tally['max extra'], an['extra'])
                if r is None:
                    if an['extra']:
                        tally['zero pins recorded positive by me'].append([a, b, kind, an['extra']])
                    continue
                mine = {'dimV': an['dimV'], 'dimW': an['dimW'], 'extra': an['extra'], 'least_width': an['least_width'],
                        'tied_groups': an['tied_groups'], 'forced_names': len(an['forced']),
                        'widths': sorted([list(x) for x in an['widths'].items()])}
                theirs = {k: r[k] for k in mine}
                theirs['widths'] = sorted(r['widths'])
                if mine != theirs:
                    tally['row mismatches'].append({'pin': [a, b, kind], 'mine': mine, 'theirs': theirs})
                # their least sets: e_T must lie in V, with |T| = least width
                for T in r['least_sets']:
                    v = 0
                    for x in T:
                        v |= 1 << st.pos[x]
                    if an['V'].reduce(v) != 0 or len(T) != an['least_width']:
                        tally['least-set checks failed'].append([a, b, kind, T])
                # their graded sets, regraded
                for g in r['graded']:
                    graded_cmp['sets'] += 1
                    m = grade(st, g['set'])
                    if (m['missing'], m['parts_free'], m['implied_by_parts']) != (g['missing'], g['parts_free'], g['implied_by_parts']):
                        graded_cmp['mismatch'].append({'pin': [a, b, kind], 'set': g['set'], 'mine': m, 'theirs': g})
                # every five-name set at least width 3, all representatives
                if an['least_width'] == 3:
                    classes = an['classes']
                    for q in an['least_vectors']:
                        groups = [classes[g] for g in range(len(classes)) if q >> g & 1]
                        combos = 1
                        for gr in groups:
                            combos *= len(gr)
                        if combos > 5000:
                            trunc += 1
                            continue
                        for choice in product(*groups):
                            S = tuple(sorted({a, b} | {st.names[i] for i in choice}))
                            key = (S, a, b, kind)
                            if key in cand_graded:
                                continue
                            gg = grade(st, S, (a, b, kind))
                            cand_graded[key] = (gg['parts_free'], gg['implied_by_parts'])
                            if gg['parts_free']:
                                free_mine[key] = gg
        st.close(); PS.close()
        recorded_free = sorted({tuple(g['set']) for r in rec['rows'] for g in r['graded'] if g['parts_free']})
        mine_free_sets = sorted({k[0] for k in free_mine})
        res[h] = {'tally': tally, 'graded_regrade': graded_cmp, 'width3_candidates_graded': len(cand_graded),
                  'width3_candidate_sets_distinct': len({k[0] for k in cand_graded}),
                  'width3_candidate_sets_not_implied_by_parts': len({k[0] for k, v in cand_graded.items() if not v[1]}),
                  'width3_vectors_skipped_over_5000_choices': trunc,
                  'free_sets_mine': [{'set': list(k[0]), 'pin': [k[1], k[2], k[3]], **{x: v for x, v in g.items() if x != 'set'}}
                                     for k, g in sorted(free_mine.items())],
                  'free_sets_recorded': [list(s) for s in recorded_free],
                  'recorded_free_not_found_by_me': [list(s) for s in recorded_free if s not in set(mine_free_sets)],
                  'found_by_me_not_recorded': [list(s) for s in mine_free_sets if s not in set(recorded_free)],
                  'seconds': round(time.time() - t0, 1)}
        print(h, json.dumps({k: (v if k != 'free_sets_mine' else len(v)) for k, v in res[h].items()})[:1500], flush=True)
        out_path.write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
