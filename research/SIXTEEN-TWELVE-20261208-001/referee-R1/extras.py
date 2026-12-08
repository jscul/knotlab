"""Item 4 extras, read from the stored outputs and the referee's own part1.json:
 - for every kept Part 2 row, how many births before the write each of its two write names was born (B394's construction
   passes an older reading through two names born just before the closing);
 - whether any of the 121 Part 1 sets appears in any Part 2 list, and at which write;
 - where the three named native sets of B394's class fall.
Run from the repository root after part1.py:
  .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/referee-R1/extras.py
"""
from collections import Counter
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import ROOT, load_tape, load_history   # noqa: E402

HERE = Path(__file__).resolve().parent
STUDY = ROOT / 'research/SIXTEEN-TWELVE-20261208-001'


def main():
    jobs = [l.split() for l in (STUDY / 'jobs.txt').read_text().splitlines() if l.strip()]
    ages = Counter()
    youngest_pair = Counter()
    both_upper_born = Counter()
    p2_sets = {}
    for tape, births, out in jobs:
        base, upper = load_history(tape) if tape.endswith('.json.gz') else load_tape(tape)[1:]
        born = {v: -1 for k in base for v in k}
        for i, k in enumerate(upper):
            for v in k:
                born.setdefault(v, i)
        d = json.loads((ROOT / out).read_text())
        arm = 'closed 94' if 'closed' in out else 'open 94' if 'open' in out else 'one law 9/10' if 'c0.9' in out else 'one law 1/2'
        for r in d['falls']:
            if not r['kept']:
                continue
            ag = sorted(r['birth'] - born[v] if born[v] >= 0 else 10 ** 6 for v in r['pair'])
            youngest_pair[(arm, 'le5' if ag[1] <= 5 else 'le20' if ag[1] <= 20 else 'le100' if ag[1] <= 100 else 'gt100')] += 1
            both_upper_born[(arm, tuple(r['signed_class']), all(born[v] >= 0 for v in r['pair']))] += 1
            p2_sets[(Path(out).stem, tuple(r['set']))] = (r['birth'], r['write'])
    # Part 1 sets against Part 2 lists
    p1 = json.loads((HERE / 'part1.json').read_text())['sets']
    hits = []
    for r in p1:
        fam, seed, read = r['cid']
        key = f'{fam}_s{seed}' if fam.startswith('A_') else f'{fam}_s{seed}'
        if (key, tuple(r['set'])) in p2_sets:
            hits.append({'stage': key, 'set': r['set'], 'part2': p2_sets[(key, tuple(r['set']))],
                         'part1_fall': {w: (f['index'], f['knot']) for w, f in r['falls'].items()}})
    named = [((('l94_open', 13, 300)), (19, 20, 21, 87)), (('l94_open', 14, 300), (13, 15, 22, 50)), (('A_c0.9', 16, 300), (3, 22, 42, 123))]
    named_out = []
    for cid, S in named:
        rs = [r for r in p1 if tuple(r['cid']) == cid and tuple(r['set']) == S]
        named_out.append({'cid': cid, 'set': S, 'found': len(rs), 'class': rs[0]['class'] if rs else None,
                          'one_knot': rs[0]['one_knot'] if rs else None, 'pair_falls': rs[0]['pair_falls'] if rs else None,
                          'fall_knots': {w: f['knot'] for w, f in rs[0]['falls'].items()} if rs else None})
    res = {'births_since_the_older_write_name_was_born_bins': {f'{a} {b}': n for (a, b), n in sorted(youngest_pair.items())},
           'pair_names_both_upper_born_by_class': {f'{a} {c} {u}': n for (a, c, u), n in sorted(both_upper_born.items())},
           'part1_sets_in_part2_lists': hits, 'named_b394_class_sets': named_out}
    (HERE / 'extras.json').write_text(json.dumps(res, indent=1, default=list) + '\n')
    print(json.dumps(res, indent=1, default=list))


if __name__ == '__main__':
    main()
