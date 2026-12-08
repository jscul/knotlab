"""Shorter controls for the frozen reader (the full 1,110-probe run outlived its time limit on a loaded
machine). Probes every legal substitute at 47/4, 47/8, 47/10 and 139/22, and the second closing.
Run from the repository root: .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/reader/controls_short.py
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
import same_payer_replay as old   # noqa: E402
from closings import Census       # noqa: E402

LOCAL = {(47, 4): 1, (47, 8): 1, (47, 10): 2, (139, 22): 3}


def replay(src, upto):
    C = Census(src.base, src.n)
    for pair, third, fresh in src.tape[:upto]:
        C.write((*pair, third), fresh)
    return C


def main():
    t0 = time.time()
    src = old.sources()
    menu = json.loads((ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json').read_text())['rows']
    out = {'substitutes': [], 'second_closing': {}}
    for row in menu:
        n, age = row['lower_names'], row['age']
        if (n, age) not in LOCAL:
            continue
        s = src[n]
        C = replay(s, age - 1)
        (x, h), y, _ = s.tape[age - 1]
        for z in row['other_legal_old_thirds']:
            r = C.probe((x, h, z))
            out['substitutes'].append({'n': n, 'age': age, 'third': z, 'credited': r['credited'], 'depth': r.get('depth')})
        print(n, age, Counter((v['credited'], v['depth']) for v in out['substitutes'] if (v['n'], v['age']) == (n, age)), round(time.time() - t0), flush=True)
    s = src[47]
    C = replay(s, 10)
    C.write((49, 53, 54), True)
    r = C.probe((49, 52, 54))
    out['second_closing']['fresh_54'] = {k: r.get(k) for k in ('credited', 'depth', 'held_before', 'axes', 'word')}
    C = replay(s, 10)
    present = Counter()
    for g in range(54):
        if g in (49, 52, 53, 3, 4, 7, 13, 19, 21):
            continue
        present[(C.probe((49, 52, g))['credited'])] += 1
    out['second_closing']['present_names'] = {str(k): v for k, v in present.items()}
    out['seconds'] = round(time.time() - t0, 1)
    (HERE / 'controls_short.json').write_text(json.dumps(out, indent=1) + '\n')
    print(out['second_closing'], out['seconds'])


if __name__ == '__main__':
    main()
