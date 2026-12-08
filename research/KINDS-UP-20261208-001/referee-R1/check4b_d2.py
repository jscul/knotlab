"""Item 4: what the D2 split holds. For every original-only implied knot in implied_knots.json, read the bare lower on the
same names: nothing missed (a fact wholly new), a nonempty part of the stage's missed words (a lower fact the upper
changed), or the same words (D2 lower). For changed lower facts, whether the set was an implied knot on the lower and how
many pairs it missed there. Also: on the one-law histories, how many upper knots lie wholly on originals (A466's frozen vs
growing reading), and the hits distribution (is discovery in the linear regime the 1/pairs weighting assumes?).
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check4b_d2.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R   # noqa: E402

ROWS = json.loads((HERE.parent / 'implied_knots.json').read_text())


def main():
    specs = {name: (arm, spec) for arm, name, spec in R.stage_specs()}
    by_stage = defaultdict(list)
    for r in ROWS:
        if r['d1'] == 'lower':
            by_stage[r['stage']].append(r)
    tab = defaultdict(Counter)
    grew = defaultdict(Counter)
    knots_on_originals = {}
    for st, rs in by_stage.items():
        arm, spec = specs[st]
        V, base, stage, upper = R.load_spec(spec)
        knots_on_originals[st] = {'upper_knots': len(upper), 'wholly_on_originals': sum(1 for k in upper if max(k) < V)}
        L = R.Board(base)
        for r in rs:
            lm = L.missing(r['set'])
            if lm == sorted(r['missing']):
                tab[arm]['same (D2 lower)'] += 1
                assert r['d2'] == 'lower'
            elif not lm:
                tab[arm]['lower misses nothing (new fact)'] += 1
                assert r['d2'] == 'upper'
            else:
                assert set(lm) < set(r['missing']) and r['d2'] == 'upper'
                ik = R.is_implied_knot(lm)
                tab[arm]['lower misses a part (changed fact)'] += 1
                grew[arm][f"size {r['size']}: lower {'implied knot' if ik else 'not an implied knot'} {len(lm)//2} pair(s) -> stage {r['pairs']} pairs"] += 1
        L.close()
    hits = Counter(min(r['hits'], 5) for r in ROWS)
    hits_by_pairs = {p: Counter(min(r['hits'], 5) for r in ROWS if r['pairs'] == p) for p in sorted({r['pairs'] for r in ROWS})}
    out = {'original_only_sets_by_bare_lower_reading': tab, 'changed_lower_facts': grew,
           'upper_knots_wholly_on_originals': knots_on_originals,
           'hits_distribution_capped_at_5': hits, 'hits_by_pairs': hits_by_pairs}
    (HERE / 'check4b_d2.json').write_text(json.dumps(out, indent=1, default=dict) + '\n')
    for arm in tab:
        print(arm, dict(tab[arm]))
        for k, v in sorted(grew[arm].items()):
            print('    ', k, v)
    agg = defaultdict(lambda: [0, 0])
    for st, d in knots_on_originals.items():
        a = specs[st][0]
        agg[a][0] += d['wholly_on_originals']; agg[a][1] += d['upper_knots']
    print('upper knots wholly on originals by arm:', dict(agg))
    print('hits:', dict(hits))
    print('hits by pairs:', {p: dict(c) for p, c in hits_by_pairs.items()})


if __name__ == '__main__':
    main()
