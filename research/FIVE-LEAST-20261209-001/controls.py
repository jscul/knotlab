"""Controls for the encoding: known stages, their knots fixed, satisfy their own class's encoding and not the other two.

- The closure study's 14-name stage (`STOCK-CLOSURE-20261209-001/out/7.json`, reversed order, set {1, 10, 19, 25, 60}), with
  its set relabelled to names 0 to 4 in the order (a, b, x, y, z) of its pin.
- A 14-name stage built by hand: the 12-name even parity stage (21 knots), then (0, 8, 12) and (0, 12, 13), reading
  {12, 13, 1, 2, 3}.
- The first stage of each class's least satisfiable cell (CELLS.jsonl files given on the command line).
Each is checked with no symmetry clauses. Also:
- the class definitions: every allowed word differs in one name from a missed word (so "exactly 24 words" is the kind with
  every four-name part free), and each class is closed under the global flip;
- the reader (`sample_rate.kind_sets`) on the first stage of each least cell, and on the neq stage with names 0 and 1
  swapped, must find the set {0, 1, 2, 3, 4} with its class;
- the symmetry check: the eq_same 10-name stages found with no clauses (NOLEX.jsonl) must be exactly the images of the
  stages found with them under the outside renamings and the class-keeping renamings of S.
Run from the repository root:
  .venv/bin/python -B research/FIVE-LEAST-20261209-001/controls.py OUT.json NOLEX.jsonl CELL.jsonl [CELL.jsonl ...]
"""
from itertools import permutations
import random
from pathlib import Path
import json
import sys

from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kind_sat as KS   # noqa: E402
import sample_rate as SR   # noqa: E402

EVEN12 = [(0, 3, 10), (0, 3, 11), (0, 8, 11), (0, 8, 9), (0, 9, 10), (2, 9, 10), (1, 2, 9), (1, 2, 7), (1, 6, 9), (1, 6, 11),
          (1, 7, 11), (2, 5, 7), (2, 5, 10), (3, 4, 10), (3, 4, 6), (3, 4, 7), (3, 7, 11), (4, 5, 7), (4, 5, 10), (6, 8, 9),
          (6, 8, 11)]


def relabel(knots, first):
    names = sorted({v for k in knots for v in k})
    order = list(first) + [v for v in names if v not in first]
    m = {v: i for i, v in enumerate(order)}
    return [tuple(sorted(m[v] for v in k)) for k in knots], len(names)


def fits(knots, n, cls):
    e = KS.Enc(n, KS.allowed_words(cls), lex=False)
    have = {tuple(sorted(k)) for k in knots}
    units = [[e.k[t]] if t in have else [-e.k[t]] for t in e.T]
    with Solver(name='cadical153', bootstrap_with=e.clauses + units) as s:
        return s.solve()


def adjacency():
    out = {}
    for cls in ('eq_same', 'eq_opp', 'neq'):
        al = set(KS.allowed_words(cls)); miss = set(KS.WORDS) - al
        near = all(any(sum(p != q for p, q in zip(w, m)) == 1 for m in miss) for w in al)
        out[cls] = {'allowed': len(al), 'every_allowed_word_next_to_a_missed_one': near,
                    'flip_closed': all(KS.flip(w) in al for w in al)}
    return out


def reader(kn, n):
    X = KS.solutions(n, kn)
    return SR.kind_sets(list(range(n)), X, random.Random(1))[0]


def symcheck(nolex_path, lex_path):
    c0 = json.loads(Path(nolex_path).read_text().splitlines()[0])
    c1 = json.loads(Path(lex_path).read_text().splitlines()[0])
    n = c1['n']; al = set(KS.allowed_words(c1['class']))
    sperms = [p for p in permutations(range(5)) if {''.join(w[p.index(i)] for i in range(5)) for w in al} == al]
    outside = list(range(5, n))
    images = set()
    for st in c1['stages']:
        for sp in sperms:
            for op in permutations(outside):
                m = dict(zip(range(5), sp)); m.update(zip(outside, op))
                images.add(frozenset(tuple(sorted(m[v] for v in k)) for k in st['knots']))
    direct = {frozenset(tuple(k) for k in st['knots']) for st in c0['stages']}
    return {'class': c1['class'], 'n': n, 'with_clauses': len(c1['stages']), 'images': len(images),
            'without_clauses': len(direct), 'enumeration_complete': c0['enumeration_complete'], 'equal': images == direct,
            's_renamings_kept': len(sperms)}


def main():
    out = {'classes': adjacency(), 'fixed': [], 'reader': [], 'symcheck': None}
    print(out['classes'], flush=True)
    d = json.loads((ROOT / 'research/STOCK-CLOSURE-20261209-001/out/7.json').read_text())
    a, b = d['pin'][0], d['pin'][1]
    rest = [v for v in d['set'] if v not in (a, b)]
    cases = [('closure 14-name stage', *relabel([tuple(k) for k in d['reverse']['closed']], [a, b] + rest)),
             ('built 14-name stage', *relabel(EVEN12 + [(0, 8, 12), (0, 12, 13)], [12, 13, 1, 2, 3]))]
    for p in sys.argv[3:]:
        for line in Path(p).read_text().splitlines():
            c = json.loads(line)
            if c['stages']:
                kn = [tuple(k) for k in c['stages'][0]['knots']]
                cases.append((f"{c['class']} n={c['n']} stage 0", kn, c['n']))
                sets = reader(kn, c['n'])
                out['reader'].append({'case': f"{c['class']} n={c['n']} stage 0", 'found': sets,
                                      'ok': any(s['set'] == [0, 1, 2, 3, 4] and s['class'] == c['class'] for s in sets)})
                if c['class'] == 'neq':
                    sw = {0: 1, 1: 0}
                    sets = reader([tuple(sorted(sw.get(v, v) for v in k)) for k in kn], c['n'])
                    out['reader'].append({'case': 'neq with 0 and 1 swapped', 'found': sets,
                                          'ok': any(s['set'] == [0, 1, 2, 3, 4] and s['class'] == 'neq' for s in sets)})
                print(out['reader'][-1], flush=True)
    for name, kn, n in cases:
        r = {'case': name, 'n': n, 'knots': len(kn), 'faithful': KS.faithful_brute(n, kn),
             'fits': {cls: fits(kn, n, cls) for cls in ('eq_same', 'eq_opp', 'neq')}}
        out['fixed'].append(r); print(r, flush=True)
    lex10 = next((p for p in sys.argv[3:] if p.endswith('eq_same_10.jsonl')), None)
    if lex10 and Path(sys.argv[2]).exists():
        out['symcheck'] = symcheck(sys.argv[2], lex10)
        print(out['symcheck'], flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
