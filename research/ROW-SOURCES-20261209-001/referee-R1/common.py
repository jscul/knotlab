"""Referee R1 for ROW-SOURCES-20261209-001: shared helpers, written independently of the study's code.

Own stage loader, own NAE encoding (Minisat22, not the study's CaDiCaL), own word reading. Nothing is imported from
rowmark.py, depth.py or copyup.py. Words on a name list are read in the list's own order (the study reads them in
increasing-name order; every list passed here is sorted, so the two agree).
"""
from itertools import product
from pathlib import Path
import gzip
import json

from pysat.solvers import Minisat22

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
STUDY = HERE.parent

STAGES = {'A_c0.9_s%d' % s: 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s%d_b3000.json.gz' % s
          for s in (0, 2, 6, 8, 9, 10, 15, 16)}
STAGES.update({'A_c0.5_s%d' % s: 'research/ONE-LAW-CHANCE-20261208-001/histories/A_c0.5_s%d_b1200.json.gz' % s
               for s in range(8)})
STAGES.update({'l94_%s_s%d' % (a, s): 'research/MISSING-CELLS-20261208-001/tapes/l94_%s_s%d.json' % (a, s)
               for a in ('open', 'closed') for s in range(9, 17)})


def load(name):
    """(lower, upper) as lists of sorted triples."""
    p = ROOT / STAGES[name]
    if p.name.endswith('.json.gz'):
        h = json.loads(gzip.decompress(p.read_bytes()))
        return [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]
    t = json.loads(p.read_text())
    assert t.get('base'), 'tape without base'
    return [tuple(sorted(k)) for k in t['base']], [tuple(sorted(k)) for k, _ in t['accepted']]


def census_rows(name):
    return json.loads((ROOT / 'research/SIXTEEN-TWELVE-20261208-001/exactness' / (name + '.json')).read_text())['rows']


def L(v, b):
    return (v + 1) if b else -(v + 1)


class Sat:
    def __init__(self, knots, extra=()):
        self.s = Minisat22()
        for k in knots:
            self.s.add_clause([v + 1 for v in k])
            self.s.add_clause([-(v + 1) for v in k])
        for c in extra:
            self.s.add_clause(list(c))

    def ok(self, pairs):
        return self.s.solve(assumptions=[L(v, b) for v, b in pairs])

    def word_ok(self, S, w):
        return self.ok(zip(S, map(int, w)))

    def missing(self, S):
        return sorted(''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not self.ok(zip(S, w)))

    def free(self, S):
        return all(not self.missing([v for v in S if v != u]) for u in S)

    def close(self):
        self.s.delete()


def forbid(S, words):
    return [[-L(v, int(b)) for v, b in zip(S, w)] for w in words]


FLIP = str.maketrans('01', '10')


def signed_class(miss):
    reps = sorted({min(w, w.translate(FLIP)) for w in miss})
    return tuple(sorted(min(w.count('1'), 4 - w.count('1')) for w in reps))


def rows02(name):
    """The census rows of signed class (0, 2) with no missing pair before and two after."""
    out = []
    for r in census_rows(name):
        if r['pairs_before'] == 0 and r['pairs_after'] == 2 and signed_class(r['missing_after']) == (0, 2):
            out.append(r)
    return out
