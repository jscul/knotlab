"""The stages read by Part 1: the 21-knot stage, its 20-knot form, and further even-class stages on 12 names (and the first on
13) found by the PARITY-STAGE referee's independent encoding (referee-R1/ref.py) under two symmetry choices: lex-leader on
every swap ('lex') and on outside names only ('lexout'), each enumerated with blocking up to a limit. Each is checked by the
archived gate and for the class before it is kept. Each mode writes its own file, so a mode stopped by its time limit loses only itself. Run from the repository root:
  .venv/bin/python -B research/PARITY-ATTACH-20261209-001/stages.py MODE OUT   (MODE: base, lex, lexout, n13, merge)
"""
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/PARITY-STAGE-20261208-001/referee-R1'))
import ref   # noqa: E402

BASE = [(0, 3, 10), (0, 3, 11), (0, 8, 11), (0, 8, 9), (0, 9, 10), (2, 9, 10), (1, 2, 9), (1, 2, 7), (1, 6, 9), (1, 6, 11), (1, 7, 11),
        (2, 5, 7), (2, 5, 10), (3, 4, 10), (3, 4, 6), (3, 4, 7), (3, 7, 11), (4, 5, 7), (4, 5, 10), (6, 8, 9), (6, 8, 11)]


def keep(st, n):
    sol = ref.solutions(n, st)
    return ref.gate_faithful(st) and ref.projection(sol, (0, 1, 2, 3)) == sorted(ref.CLASSES['even'])


def main():
    mode, out = sys.argv[1], Path(sys.argv[2])
    if mode == 'merge':
        allst, seen = [], set()
        for f in sys.argv[3:]:
            if Path(f).exists():
                for st in json.loads(Path(f).read_text()):
                    key = frozenset(tuple(k) for k in st['knots'])
                    if key not in seen:
                        seen.add(key); allst.append(st)
        out.write_text(json.dumps(allst, indent=1) + '\n'); print(len(allst), [s_['name'] for s_ in allst]); return
    stages = []
    if mode == 'base':
        stages = [{'name': 'even12_21', 'knots': BASE, 'source': 'the referee'},
                  {'name': 'even12_20', 'knots': [k for k in BASE if k != (3, 4, 6)], 'source': 'the advisor (without (3,4,6))'}]
    else:
        n, lex_S, lim = {'lex': (12, True, 10), 'lexout': (12, False, 5), 'n13': (13, True, 1)}[mode]
        res, secs, _, _ = ref.solve(n, 'even', solver='cadical153', lex=True, lex_S=lex_S, enumerate_all=lim > 1, limit=lim)
        for i, st in enumerate(res):
            if frozenset(st) != frozenset(BASE) and keep(st, n):
                stages.append({'name': f'even{n}_{mode}_{i}', 'knots': [list(t) for t in st], 'source': f'ref.py {mode}, {secs} s for {len(res)}'})
    out.write_text(json.dumps(stages, indent=1) + '\n')
    print(mode, len(stages))


if __name__ == '__main__':
    main()
