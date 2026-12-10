"""Referee R2, point 1: the same 150-name law-A stage read in other orders of my own drawing.

Per stage: the kinds (my exact reader), each kind's eight missing words, and its forcing core (the knots whose removal
from the whole stage gives back a missing word; every forcing prefix holds all of them); whether the core alone forces
the eight words. Orders: the law's, NPEEL reversed uniform peelings, NPAIR forward pair-rule orders, and NUNI uniform
shuffles of the knots (no gate; a baseline for the rank-knots correlation only). Every prefix of every gated order is
checked with the archived gate (growth.ModelBank.check) and for a held pair. Per order: the rank-knots Spearman
correlation (birth rank against minus knots, as the study reads it), the first ten names, the kinds holding one of
them, and per kind the first-forcing write, with a check that it is the core's last-written knot when the core forces.
Run from the repository root:  .venv/bin/python -B .../referee-R2/p1_orders.py OUT.json NAME [NAME ...]
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys
import time

from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2lib as R  # noqa: E402

NPEEL, NPAIR, NUNI = 8, 8, 4


def core_of(K, S, missing):
    st = R.SelStage(K)
    alive = set(st.K)
    core = []
    for k in st.K:
        others = alive - {k}
        ass = [-st.sel[x] for x in others] + [st.sel[k]]
        back = False
        for w in missing:
            if st.s.solve(assumptions=ass + [R.L(v, b) for v, b in zip(S, w)]):
                back = True
                break
        if back:
            core.append(k)
    st.delete()
    # does the core alone force the missing words?
    pres = R.names_of(core)
    s = R.solver_for(core)
    forces = all(not s.solve(assumptions=[R.L(v, b) for v, b in zip(S, w) if v in pres]) for w in missing)
    s.delete()
    return core, forces


def spear(order):
    rank = R.birth_rank(order)
    deg = Counter(v for k in order for v in k)
    nm = sorted(rank)
    return float(spearmanr([rank[v] for v in nm], [-deg[v] for v in nm]).correlation)


def main():
    out = {}
    outp = Path(sys.argv[1])
    for name in sys.argv[2:]:
        t0 = time.time()
        K = R.prefix_names(R.load(name), 150)
        seed = int(name.split('_')[1])
        kinds, graded = R.kinds_exact(K, seed=seed)
        kd = []
        for S in kinds:
            miss = sorted(R.missing_words(K, S))
            core, forces = core_of(K, S, miss)
            kd.append({'set': list(S), 'missing': [list(w) for w in miss], 'core': [list(k) for k in core],
                       'core_forces': forces})
        orders = {'law': list(K)}
        for i in range(NPEEL):
            orders[f'peel{i}'] = R.peel_order(K, random.Random(f'r2-peel-{seed}-{i}'))
        for i in range(NPAIR):
            orders[f'pair{i}'] = R.pair_order(K, random.Random(f'r2-pair-{seed}-{i}'))
        for i in range(NUNI):
            o = list(K)
            random.Random(f'r2-uni-{seed}-{i}').shuffle(o)
            orders[f'uni{i}'] = o
        rec = {'knots': len(K), 'kinds': kd, 'graded_candidates': graded, 'orders': {}}
        for oname, order in orders.items():
            if order is None:
                rec['orders'][oname] = None
                continue
            assert sorted(order) == sorted(K)
            r = {'spearman': spear(order)}
            rank = R.birth_rank(order)
            first10 = {v for v, x in rank.items() if x < 10}
            r['first10'] = sorted(first10)
            r['kinds_on_first10'] = sum(1 for k in kinds if set(k) & first10)
            if not oname.startswith('uni'):
                fails, unheld = R.gate_every_prefix(order)
                r['gate_failed_prefixes'] = len(fails)
                r['unheld_positions'] = len(unheld)
                pos = {k: i for i, k in enumerate(order)}
                ff = []
                for k in kd:
                    S = tuple(k['set'])
                    miss = {tuple(w) for w in k['missing']}
                    Lp = R.first_forcing(order, S, miss)
                    last_core = max(pos[tuple(c)] for c in k['core']) if k['core'] else None
                    w = order[Lp - 1]
                    before = R.names_of(order[:Lp - 1])
                    ff.append({'index': Lp - 1, 'knot': list(w), 'fresh': not set(w) <= before,
                               'new_names': sorted(set(w) - before), 'core_last': last_core,
                               'is_core_last': last_core == Lp - 1})
                r['forcing'] = ff
            rec['orders'][oname] = r
        rec['seconds'] = round(time.time() - t0, 1)
        out[name] = rec
        print(name, len(K), 'kinds', len(kinds), 'sec', rec['seconds'], flush=True)
        outp.write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
