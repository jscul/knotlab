"""Archived controls for the closing reader. Run from the repository root:
  .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/reader/controls.py
"""
from collections import Counter
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import same_payer_replay as old          # noqa: E402
from closings import Census              # noqa: E402

LOCAL = {(47, 4): 1, (47, 8): 1, (47, 10): 2, (139, 4): 1, (139, 8): 1, (139, 10): 2,
         (139, 14): 1, (139, 18): 1, (139, 20): 2, (139, 22): 3}


def replay(src, upto):
    C = Census(src.base, src.n)
    for pair, third, fresh in src.tape[:upto]:
        C.write((*pair, third), fresh)
    return C


def main():
    t0 = time.time()
    src = old.sources()
    out = {'archived': [], 'substitutes': [], 'second_closing': {}}
    # 1. every archived old birth, at its local depth, with the archived reading's names
    expected = {}
    for n, s in src.items():
        for leaf in s.leaves:
            for start, stop, axes, words, cuts in leaf.leaf_checks:
                expected.setdefault((n, stop), set()).add(frozenset(axes))
            expected.setdefault((n, leaf.mark), set()).add(frozenset(leaf.axes))
        if s.root:
            expected.setdefault((n, len(s.tape)), set()).add(frozenset(s.root['axes']))
    for n, s in src.items():
        C = Census(s.base, n)
        for i, (pair, third, fresh) in enumerate(s.tape, 1):
            r = C.write((*pair, third), fresh)
            if r is None:
                continue
            # leaf names on the 139 tape are relabelled; compare on originals plus the free name
            ok = r['credited'] and r['depth'] == LOCAL[(n, i)]
            out['archived'].append({'n': n, 'birth': i, 'credited': r['credited'], 'depth': r.get('depth'),
                                    'axes': r.get('axes'), 'expected_depth': LOCAL[(n, i)], 'passes': ok})
    # 2. every legal substitute at the ten births, read at once
    menu = json.loads((ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json').read_text())['rows']
    for row in menu:
        n, age = row['lower_names'], row['age']
        s = src[n]
        C = replay(s, age - 1)
        (x, h), y, _ = s.tape[age - 1]
        for z in row['other_legal_old_thirds']:
            r = C.probe((x, h, z))
            out['substitutes'].append({'n': n, 'age': age, 'third': z, 'credited': r['credited'],
                                       'depth': r.get('depth'), 'local_depth': LOCAL[(n, age)]})
    # 3. the second closing of the same two parts on 47 originals, and the 46 present names
    s = src[47]
    C = replay(s, 10)
    C.write((49, 53, 54), True)
    r = C.probe((49, 52, 54))
    out['second_closing']['fresh_54'] = {k: r.get(k) for k in ('credited', 'depth', 'held_before', 'axes', 'word')}
    C = replay(s, 10)
    present = Counter()
    for g in range(54):
        if g in (49, 52) or g in (3, 4, 7, 13, 19, 21):
            continue
        if tuple(sorted((49, 52, g))) in {tuple(sorted(k)) for k in C.base} or g == 53:
            continue
        present[C.probe((49, 52, g))['credited']] += 1
    out['second_closing']['present_names'] = dict(present)
    out['seconds'] = round(time.time() - t0, 2)
    (HERE / 'controls.json').write_text(json.dumps(out, indent=1) + '\n')
    print('archived', [(a['n'], a['birth'], a['depth'], a['passes']) for a in out['archived']])
    agg = Counter((x['n'], x['age'], x['credited'], x['depth']) for x in out['substitutes'])
    for k in sorted(agg, key=str):
        print('substitutes', k, agg[k])
    print('second', out['second_closing'], out['seconds'])


if __name__ == '__main__':
    main()
