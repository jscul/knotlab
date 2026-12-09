"""Post-run checks (written after the run, not frozen): the advisor's structural predictions, and the causes of the sets
the short-history sample found. Run from the repository root:
  .venv/bin/python -B research/FIVE-LEAST-20261209-001/post_checks.py OUT.json

- {2, 3, 4, 9} on the 32 eq_same 10-name stages: its missed words.
- (0, 1) held, and a pair knotted with both 0 and 1, on the eq_opp and neq 11-name stages.
- The mended reader on the 32 eq_same 10-name stages: every kind set it finds, by class.
- For each sample history with the kind: a deletion-minimal cause of each found set at its first read (knots deleted one at
  a time, latest first, then earliest first, keeping a knot whenever its deletion changes the set's allowed words), with
  its names and knots, and whether the cause passes the archived gate.
"""
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402
sys.path.insert(0, str(HERE))
import kind_sat as KS   # noqa: E402
import sample_rate as SR   # noqa: E402


def brute_words(knots, S):
    """The allowed words on S, by SAT (one call per word)."""
    s = Cadical195()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    out = [''.join(map(str, w)) for w in product((0, 1), repeat=len(S))
           if s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)])]
    s.delete()
    return out


def cause(knots, S, order):
    want = brute_words(knots, S)
    keep = list(knots)
    for k in (reversed(knots) if order == 'latest' else list(knots)):
        trial = [x for x in keep if x != k]
        if trial and brute_words(trial, S) == want:
            keep = trial
    names = sorted({v for k in keep for v in k})
    return {'knots': len(keep), 'names': len(names), 'faithful': bool(growth.faithful(sorted(keep))), 'cause': [list(k) for k in keep]}


def main():
    out = {}
    c10 = json.loads((HERE / 'out/cells/eq_same_10.jsonl').read_text().splitlines()[0])
    out['eq_same_10_2349'] = [brute_words([tuple(k) for k in s['knots']], [2, 3, 4, 9]) for s in c10['stages']]
    sets = []
    for s in c10['stages']:
        kn = [tuple(k) for k in s['knots']]
        sets.append(SR.kind_sets(list(range(10)), KS.solutions(10, kn), random.Random(1))[0])
    out['eq_same_10_reader_classes'] = sorted({x['class'] for ss in sets for x in ss})
    out['eq_same_10_reader_sets_per_stage'] = [len(ss) for ss in sets]
    for cls in ('eq_opp', 'neq'):
        c = json.loads((HERE / f'out/cells/{cls}_11.jsonl').read_text().splitlines()[0])
        held01 = both01 = 0
        for s in c['stages']:
            ks = {tuple(k) for k in s['knots']}
            held01 += any(0 in k and 1 in k for k in ks)
            both01 += any(tuple(sorted((i, j, 0))) in ks and tuple(sorted((i, j, 1))) in ks for i, j in combinations(range(2, 11), 2))
        out[f'{cls}_11'] = {'stages': len(c['stages']), 'pair_01_held': held01, 'a_pair_knotted_with_both_0_and_1': both01}
    found = []
    for f in sorted((HERE / 'out/sample').glob('*.json')):
        d = json.loads(f.read_text())
        for r in d['histories_with_kind']:
            first = min(int(k) for k, v in r['reads'].items() if v.get('sets'))
            v = r['reads'][str(first)]
            kn = [tuple(k) for k in r['knots']][:len(r['knots']) - (r['births'] - v['birth'])]
            for s in v['sets']:
                rec = {'law': d['law'], 'seed': r['seed'], 'read': first, 'names': v['names'], 'set': s['set'], 'class': s['class'],
                       'causes': {o: cause(kn, s['set'], o) for o in ('latest', 'earliest')}}
                found.append(rec)
                print(rec['seed'], s['set'], s['class'], {o: (c['names'], c['knots'], c['faithful']) for o, c in rec['causes'].items()}, flush=True)
    out['sample_causes'] = found
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
    print({k: v for k, v in out.items() if k != 'sample_causes'})


if __name__ == '__main__':
    main()
