"""Referee R1: is the authors' symmetry clause (a used outside name comes before an unused one) sound?
Enumerate every stage with and without the clause (my encoding), close the restricted set under all permutations of
the outside names, and compare with the full set. Run from the repository root."""
from itertools import permutations
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref

res = []
for cls, n in (('threematch', 6), ('threematch', 7), ('b394', 8)):
    full, t1, _, _ = ref.solve(n, cls, solver='cadical153', enumerate_all=True)
    sym, t2, _, _ = ref.solve(n, cls, solver='cadical153', enumerate_all=True, symmetry=True)
    fullset = {tuple(sorted(st)) for st in full}
    closure = set()
    outs = list(range(4, n))
    for st in sym:
        for p in permutations(outs):
            m = dict(zip(outs, p)); m.update({v: v for v in range(4)})
            closure.add(tuple(sorted(tuple(sorted(m[v] for v in t)) for t in st)))
    # my lex-leader clauses: close under the group they break (outside names, and S when the class allows it)
    lexs, _, _, _ = ref.solve(n, cls, solver='cadical153', enumerate_all=True, lex=True)
    Sperm = list(permutations(range(4))) if cls != 'b394' else [tuple(range(4))]
    lclosure = set()
    for st in lexs:
        for q in Sperm:
            for p in permutations(outs):
                m = dict(zip(outs, p)); m.update(dict(zip(range(4), q)))
                lclosure.add(tuple(sorted(tuple(sorted(m[v] for v in t)) for t in st)))
    rec = {'class': cls, 'n': n, 'all_stages': len(fullset), 'with_clause': len(sym),
           'closure_of_clause_set': len(closure), 'closure_equals_all': closure == fullset,
           'clause_set_subset_of_all': all(tuple(sorted(st)) in fullset for st in sym),
           'with_my_lex': len(lexs), 'lex_closure_equals_all': lclosure == fullset}
    print(json.dumps(rec), flush=True)
    res.append(rec)
(Path(__file__).resolve().parent / 'out' / 'symcheck.json').write_text(json.dumps(res, indent=1) + '\n')
