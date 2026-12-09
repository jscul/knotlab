"""Referee check of the fewest-knot ordered stages and their attachable pairs (brief item 1), with the referee's own
order and attachability searches (ref_common), on the stages the authors list in out/attach/<cell>.json.
For each listed stage: brute-force class and faithfulness, an order of my own (re-checked with growth.faithful), and the
attachable pairs among ALL pairs of its names (not only held ones), compared with the authors' list.
Usage: ref_attach.py CELL OUT.json   (CELL e.g. eq_opp_11)
"""
from itertools import combinations
from pathlib import Path
import json
import sys
import time

from ref_common import classify, solutions, words_on, faithful_states, pair_rule_order, attach_order
from ref_stages import check_archived

HERE = Path(__file__).resolve().parent


def main():
    cell, outp = sys.argv[1], sys.argv[2]
    att = json.loads((HERE.parent / f'out/attach/{cell}.json').read_text())
    rows = {}
    for p in sorted((HERE.parent / 'out/checks').glob(f'{cell}_p*.json')):
        for r in json.loads(p.read_text()):
            rows[r['stage']] = r
    n = att['cell'][1]
    out = []
    t0 = time.time()
    for s in att['stages']:
        kn = [tuple(sorted(k)) for k in rows[s['stage']]['stage_knots']]
        X = solutions(n, kn)
        names = sorted({v for k in kn for v in k})
        held = {tuple(sorted(p)) for k in kn for p in combinations(k, 2)}
        o = pair_rule_order(kn)
        mine = []
        for y, z in combinations(names, 2):
            if attach_order(kn, y, z):
                mine.append([y, z])
        theirs = sorted(p['pair'] for p in s['attachable_pairs'])
        rec = {'stage': s['stage'], 'knots': len(kn), 'class': classify(words_on(X, range(5)), [0, 1, 2, 3, 4]),
               'faithful': faithful_states(X, range(n), kn), 'order': o is not None,
               'order_archived_ok': check_archived(o) if o else None, 'held_pairs': len(held),
               'attachable_all_pairs': len(mine), 'attachable_unheld': [p for p in mine if tuple(p) not in held],
               'agree_on_held': sorted(p for p in mine if tuple(p) in held) == theirs, 'theirs': len(theirs)}
        out.append(rec)
        print(rec, round(time.time() - t0, 1), flush=True)
    Path(outp).write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
