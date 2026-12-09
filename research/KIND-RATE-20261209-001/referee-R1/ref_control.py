"""Referee R1: the known answer with the referee's own exact reader. On stored histories at read 200 (the stage just before
name 200 is born), list every set of the kind and compare with the 219 native sets (FIVE-LEAST out/native.json) and with
the study's control counts (out/control_<h>.json).
Usage (repository root): .venv/bin/python -B research/KIND-RATE-20261209-001/referee-R1/ref_control.py H1,H2,... OUT.json
"""
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from ref_rate import Reader   # noqa: E402
from ref_native import load, before   # noqa: E402


def main():
    hs, outp = sys.argv[1].split(','), sys.argv[2]
    nat = json.loads((ROOT / 'research/FIVE-LEAST-20261209-001/out/native.json').read_text())
    res = []
    for h in hs:
        t0 = time.time()
        kn = before(load(h), 200)
        rd = Reader(kn, random.Random('ref-control-' + h))
        found, stats = rd.read()
        rd.close()
        mine = {tuple(x['set']): x for x in found}
        native = {tuple(r['set']): r for r in nat if r['history'] == h}
        theirs = json.loads((ROOT / f'research/KIND-RATE-20261209-001/out/control_{h}.json').read_text())
        extra = [mine[s] for s in sorted(set(mine) - set(native))]
        rec = {'history': h, 'native': len(native), 'native_found': sum(s in mine for s in native),
               'class_agrees': sum(1 for s in native if s in mine and [mine[s]['class'], *mine[s]['pair']] == native[s]['classes'][0]),
               'listed': len(mine), 'their_listed': theirs['listed'], 'extra': extra,
               'extra_pins_ge_100': sum(1 for x in extra if max(x['pair']) >= 100), 'stats': stats,
               'seconds': round(time.time() - t0, 1)}
        res.append(rec)
        print(h, {k: v for k, v in rec.items() if k not in ('extra', 'stats')}, stats, flush=True)
        Path(outp).write_text(json.dumps(res) + '\n')


if __name__ == '__main__':
    main()
