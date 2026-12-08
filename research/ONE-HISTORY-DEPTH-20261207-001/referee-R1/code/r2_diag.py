"""Referee R1, claim 2 (and a reproduction check): replay one frozen case with this referee's reader
re-implementation, compare every old-write row with the author's run file, and before each old write on an
upper-born name list the pairs the reader would rank at depth two and classify them with this referee's own SAT calls.

Usage: r2_diag.py LAW SEED W STOP [CAP] [live]
"""
import gzip
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from myreader import L, Reader  # noqa: E402
from pysat.solvers import Solver  # noqa: E402
import os
CREATION = bool(os.environ.get('CREATION'))
from satstage import STUDY, load, prefix_split, tape  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'results'


def main():
    law, seed, W, stop = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    cap = int(sys.argv[5]) if len(sys.argv) > 5 else 12
    live = len(sys.argv) > 6 and sys.argv[6] == 'live'
    start, births = tape(law, seed)
    knots, first = prefix_split(start, births, W)
    R = Reader(knots[:first], W, cap=cap, live_only=live)
    rows, diag = [], []
    tot = Counter()
    t0 = time.time()

    def before(r, knot):
        if max(knot) < W:
            return
        cands = r.candidates(knot, min_depth=1)
        if not cands:
            return
        c = Counter()
        sides = []
        for nd, _, f, s, pp, pq, S in cands:
            fn = knot[f]
            wf = min(len(pp.low), len(pq.low)) >= 2
            tag = 'wf' if wf else 'thin'
            c[tag] += 1
            word = [L(o, b) for o, b in sorted(S)] + [L(fn, s)]
            Sp = [L(o, b) for o, b in sorted(pp.S)]
            Sq = [L(o, b) for o, b in sorted(pq.S)]
            dead_p = not r.sat(Sp, with_new=False)
            dead_q = not r.sat(Sq, with_new=False)
            if dead_p or dead_q:
                c[tag + ':a_part_dead'] += 1
                if wf and CREATION:
                    # was the dead part's reading alive on the stage where the part was made?
                    for dead, part in ((dead_p, pp), (dead_q, pq)):
                        if not dead:
                            continue
                        stage = r.lower + r.upper[:part.born]
                        with Solver(name='m22', bootstrap_with=[[sg * (v + 1) for v in k] for k in stage for sg in (1, -1)]) as old:
                            alive_then = old.solve(assumptions=[L(o, b) for o, b in sorted(part.S)])
                        c['wf:dead_part_' + ('alive_at_creation' if alive_then else 'dead_at_creation')] += 1
                if wf and dead_p and dead_q:
                    c['wf:both_parts_dead'] += 1
            if not r.sat(word, with_new=False):
                c[tag + ':word_not_allowed_before'] += 1
                if not (dead_p or dead_q):
                    c[tag + ':not_allowed_but_parts_alive'] += 1
                continue
            if r.sat(word):
                c[tag + ':not_lost'] += 1
                continue
            if not all(r.sat(word[:i] + word[i + 1:]) for i in range(len(word))):
                c[tag + ':not_prime'] += 1
                continue
            if not r.table_ok(word):
                c[tag + ':table'] += 1
                continue
            cp = {k for k in pp.low if r.sat(word, omit=k)}
            cq = {k for k in pq.low if r.sat(word, omit=k)}
            sides.append([len(cp), len(cq), len(cp | cq)])
            if len(cp) >= 2 and len(cq) >= 2 and len(cp | cq) >= 4:
                c[tag + ':passes_depth2_causes'] += 1
            else:
                c[tag + ':too_few_causes'] += 1
        tot.update(c)
        diag.append({'birth': r.births, 'n': r.n, 'candidates': len(cands), 'counts': dict(c), 'sides': sides})

    for i in range(first, len(knots)):
        k = knots[i]
        if max(k) >= R.n and R.n + 1 > stop * W:
            break
        fresh = max(k) == R.n
        out = R.write(k, fresh, before=before)
        if out is None:
            continue
        rows.append([i - first + 1, R.n, sum(v < W for v in k), out['candidates'], out['tried'], int(out['credited']),
                     out['depth'], [out['fails'].get(x, 0) for x in ('not_lost', 'not_prime', 'table', 'causes')]])
    # compare with the author's run file (same reader caps), rows up to the same point
    tagname = f'{law}_s{seed}_W{W}_frozen' + (f'_cap{cap}' if cap != 12 else '')
    ref = None
    rp = STUDY / 'runs' / f'{tagname}.json.gz'
    if rp.exists() and not live:
        ref = load(rp)['old_writes'][:len(rows)]
    same = None if ref is None else [r == x for r, x in zip(rows, ref)]
    res = {'law': law, 'seed': seed, 'W': W, 'stop': stop, 'cap': cap, 'live_only': live, 'final_names': R.n,
           'old_writes': len(rows), 'credited': sum(r[5] for r in rows),
           'by_depth': dict(Counter(r[6] for r in rows if r[5])),
           'rows_identical_to_author': None if same is None else (all(same) and len(ref) == len(rows)),
           'first_row_difference': None if same is None else next((j for j, x in enumerate(same) if not x), None),
           'writes_with_deep_candidates': len(diag), 'deep_candidates': sum(d['candidates'] for d in diag),
           'totals': dict(tot), 'seconds': round(time.time() - t0, 1), 'diag_rows': diag}
    name = f'r2_diag_{tagname}_to{stop:g}W' + ('_live' if live else '')
    (OUT / f'{name}.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'diag_rows'}))


if __name__ == '__main__':
    main()
