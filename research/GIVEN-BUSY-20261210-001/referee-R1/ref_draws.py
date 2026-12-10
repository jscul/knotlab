"""Referee R1: redo the scan's choice of names (instrument.md, Reads) from the stage, and compare with the stored lists."""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_measure import load_stage, S
D = Path(__file__).resolve().parents[1]
LK = D.parents[0] / 'LATE-KINDS-20261209-001' / 'histories'
for key in sys.argv[1:]:
    h, knots, names = load_stage(LK / f'{key}.json.gz')
    deg = {}
    for k in knots:
        for v in k:
            deg[v] = deg.get(v, 0) + 1
    Ss = set(S)
    one = sorted({u for k in knots if Ss & set(k) for u in k} - Ss)
    farther = [v for v in sorted(names) if v not in Ss and v not in set(one)]
    top = sorted(one, key=lambda v: (-deg[v], v))[:40]
    rest = [v for v in one if v not in set(top)]
    rng = random.Random(h['seed'] * 7 + 3)
    eq = rng.sample(rest, min(40, len(rest))); fa = rng.sample(farther, min(20, len(farther)))
    stored = json.loads((D / 'out' / f'x_{key}.json').read_text())['scan']
    got = {x['name']: x['chosen'] for x in stored}
    mine = {**{v: 'top one-step' for v in top}, **{v: 'equal one-step' for v in eq}, **{v: 'farther' for v in fa}}
    bo = min((v for v in names if v < 100), key=lambda v: (-deg[v], v))
    mine.setdefault(bo, 'busiest old')
    print(key, 'one-step names', len(one), 'farther', len(farther), 'same choice', mine == got, 'knots agree', all(deg[x['name']] == x['knots'] for x in stored))
