"""Check stages with the referee's own tools: class on names 0..4 and faithfulness by brute force, a pair-rule order
(own search, own brute-force gate; found orders re-checked prefix by prefix with the archived growth.faithful), and a
canonical form under the outside renamings and the class-keeping renamings of names 0..4 (for orbit counts).

Usage: ref_stages.py IN.jsonl OUT.json [--orders] [--canon] [--attach] [--which mine|theirs]
"""
from itertools import combinations, permutations
from pathlib import Path
import argparse
import json
import sys
import time

import numpy as np

from ref_common import TEMPLATE, classify, solutions, words_on, faithful_states, pair_rule_order, attach_order

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402  (the archived gate, allowed by the brief)


def s_group(cls):
    t = TEMPLATE[cls]
    out = []
    for p in permutations(range(5)):
        img = frozenset(tuple(w[p.index(j)] for j in range(5)) for w in t)
        if img == t:
            out.append(p)
    return out


class Canon:
    def __init__(self, cls, n):
        self.trip = list(combinations(range(n), 3))
        self.idx = {t: i for i, t in enumerate(self.trip)}
        perms = []
        for sp in s_group(cls):
            for op in permutations(range(5, n)):
                m = list(sp) + list(op)
                perms.append(m)
        P = np.array([[self.idx[tuple(sorted(m[v] for v in t))] for t in self.trip] for m in perms], dtype=np.int32)
        # image vector u = v relabelled: u[P[g, i]] = v[i]; so u = v[Pinv[g]]
        self.Pinv = np.argsort(P, axis=1).astype(np.int32)
        self.size = len(perms)

    def form(self, knots):
        v = np.zeros(len(self.trip), dtype=np.uint8)
        for k in knots:
            v[self.idx[tuple(sorted(k))]] = 1
        imgs = v[self.Pinv]                      # group x triples
        packed = np.packbits(imgs, axis=1)
        best = min(bytes(r) for r in packed)     # lexicographic least image
        return best.hex()


def check_archived(order):
    return all(growth.faithful(sorted(order[:i])) for i in range(1, len(order) + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--orders', action='store_true'); ap.add_argument('--canon', action='store_true')
    ap.add_argument('--attach', action='store_true'); ap.add_argument('--which', default='mine')
    ap.add_argument('--maxstages', type=int, default=10**9)
    a = ap.parse_args()
    rows = []
    t0 = time.time()
    for line in Path(a.inp).read_text().splitlines():
        rec = json.loads(line)
        cls, n = rec['class'], rec['n']
        stages = rec['stages'] if a.which == 'mine' else [s['knots'] for s in rec['stages']]
        canon = Canon(cls, n) if a.canon else None
        for i, st in enumerate(stages[:a.maxstages]):
            kn = [tuple(sorted(k)) for k in st]
            X = solutions(n, kn)
            r = {'class': cls, 'n': n, 'i': i, 'knots': len(kn), 'names_used': len({v for k in kn for v in k}),
                 'classes_on_S': classify(words_on(X, range(5)), [0, 1, 2, 3, 4]),
                 'faithful': bool(faithful_states(X, range(n), kn))}
            if a.orders:
                o = pair_rule_order(kn)
                r['ordered'] = o is not None
                r['order'] = [list(k) for k in o] if o else None
                r['order_archived_gate_ok'] = check_archived(o) if o else None
                held = {tuple(sorted(p)) for k in kn for p in combinations(k, 2)}
                # joined by shared pairs
                comp = {0}; todo = [0]
                while todo:
                    x = todo.pop()
                    px = set(combinations(kn[x], 2))
                    for y in range(len(kn)):
                        if y not in comp and px & set(combinations(kn[y], 2)):
                            comp.add(y); todo.append(y)
                r['pair_joined'] = len(comp) == len(kn)
                r['held_pairs'] = len(held)
            if a.attach and r.get('ordered'):
                held = sorted({tuple(sorted(p)) for k in kn for p in combinations(k, 2)})
                att = []
                for y, z in held:
                    o = attach_order(kn, y, z)
                    if o:
                        att.append([y, z])
                r['attachable_pairs'] = att
            if canon:
                r['canon'] = canon.form(kn)
            r['stage'] = [list(k) for k in kn]
            rows.append(r)
    Path(a.out).write_text(json.dumps(rows) + '\n')
    summ = {}
    for r in rows:
        key = (r['class'], r['n'])
        s = summ.setdefault(key, {'stages': 0, 'class_ok': 0, 'faithful': 0, 'ordered': 0, 'knots': {}, 'ordered_knots': {},
                                  'orbits': set(), 'ordered_orbits': set()})
        s['stages'] += 1
        s['class_ok'] += r['classes_on_S'] == [(r['class'], 0, 1)] or [list(x) for x in r['classes_on_S']] == [[r['class'], 0, 1]]
        s['faithful'] += r['faithful']
        s['knots'][r['knots']] = s['knots'].get(r['knots'], 0) + 1
        if r.get('ordered'):
            s['ordered'] += 1
            s['ordered_knots'][r['knots']] = s['ordered_knots'].get(r['knots'], 0) + 1
        if 'canon' in r:
            s['orbits'].add(r['canon'])
            if r.get('ordered'):
                s['ordered_orbits'].add(r['canon'])
    for k, s in summ.items():
        s['orbits'] = len(s['orbits']); s['ordered_orbits'] = len(s['ordered_orbits'])
        print(k, s, flush=True)
    print('seconds', round(time.time() - t0, 1))


if __name__ == '__main__':
    main()
