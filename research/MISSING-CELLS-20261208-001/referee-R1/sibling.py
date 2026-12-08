"""Referee R1: the complete-original sibling, with referee code, on every pairing that passes all six tests in the
referee ladder (out_cells/ and out_unpaid/), compared with the authors' stored 'sibling' for the reported pairing.
Sibling (the archived readout's transfer_fixed_original, as its source reads): with z the free name and the sibling
word the word with z flipped, some complete original (all names < V) has a state with the word before the write and
a state with the sibling word after it. Encoding: two copies sharing names < V, upper names renamed apart.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/MISSING-CELLS-20261208-001/referee-R1/sibling.py
"""
from pathlib import Path
import glob
import json
import sys

from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refcore import ROOT, SOLVER, nae, load_tape   # noqa: E402

HERE = Path(__file__).resolve().parent


def sibling(V, before, after, axes, word):
    z = axes[-1]
    sib = word[:-1] + ('1' if word[-1] == '0' else '0')
    top = max(max(k) for k in after) + 1
    span = top - V
    cls = []
    for c, (stage, w) in enumerate(((before, word), (after, sib))):
        r = (lambda v, c=c: v + 1 if v < V else top + 1 + c * span + (v - V))
        cls += nae(stage, r)
        cls += [[r(v) if ch == '1' else -r(v)] for v, ch in zip(axes, w)]
    with Solver(name=SOLVER, bootstrap_with=cls) as s:
        return s.solve()


def main():
    out = []
    for folder, authors in (('out_cells', 'research/MISSING-CELLS-20261208-001/rows'),
                            ('out_unpaid', 'research/UNPAID-READINGS-20261208-001/rows_v2')):
        for f in sorted(glob.glob(str(HERE / folder / '*.json'))):
            d = json.loads(Path(f).read_text())
            rows = [r for r in d['rows'] if r['paid']]
            if not rows:
                continue
            V, base, upper, _ = load_tape(d['tape'])
            theirs = {r['birth']: r for r in json.loads((ROOT / authors / Path(f).name).read_text())['rows']}
            for r in rows:
                b = r['birth']
                before, after = base + upper[:b - 1], base + upper[:b]
                res = []
                for p in r['paid']:
                    res.append({'operands': p['operands'], 'free': p['free'], 'parents': p['parents'], 'axes': p['axes'],
                                'word': p['word'], 'z_upper_born': p['free'] >= V,
                                'sibling': sibling(V, before, after, p['axes'], p['word'])})
                t = theirs[b]['best']
                mine_for_theirs = [x['sibling'] for x in res if x['axes'] == t['axes'] and x['word'] == t['word']
                                   and x['parents'] == t['parents']]
                rec = {'file': f'{folder}/{Path(f).name}', 'birth': b, 'pairings_passing_six': len(res),
                       'passing_sibling': sum(x['sibling'] for x in res), 'authors_best_sibling': t.get('sibling'),
                       'referee_on_authors_best': mine_for_theirs, 'pairings': res}
                out.append(rec)
                print(rec['file'], b, len(res), rec['passing_sibling'], t.get('sibling'), mine_for_theirs, flush=True)
    (HERE / 'sibling.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
