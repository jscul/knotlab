"""Referee R1: regrow one history with the frozen growers and save its knots (start, accepted, payers).
Usage: regrow.py LAW|arm:CHANCE|arm:wCHANCE SEED OUTDIR"""
import gzip, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
law, seed, outd = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
t0 = time.time()
if law in ('A', 'walk'):
    chance, walk = 0.9, law == 'walk'
else:
    c = law.split(':')[1]
    walk = c.startswith('w'); chance = float(c.lstrip('w'))
if walk:
    sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001')); import grow_walk
    h = grow_walk.grow(seed, 650, chance, 0.5)
else:
    sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001')); import grow_chance
    h = grow_chance.grow(seed, 650, chance)
out = {'law': law, 'seed': seed, 'start': h['start'], 'accepted': h['accepted'], 'payers': h['payers'],
       'stalled_after_births': h['stalled_after_births'], 'seconds': round(time.time() - t0, 1)}
(outd / f"{law.replace(':', '_')}_{seed}.json.gz").write_bytes(gzip.compress(json.dumps(out).encode()))
print(law, seed, len(h['accepted']), h['stalled_after_births'], out['seconds'], flush=True)
