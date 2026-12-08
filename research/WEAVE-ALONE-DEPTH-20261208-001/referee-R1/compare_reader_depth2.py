"""COMPARISON ONLY: rerun the frozen reader (ONE-HISTORY-DEPTH census.py, the author's instrument) on the two planted
tapes where it credited depth two at the last close, and keep its full closing records as data for the referee's own
checks (planted_depth2_check.py)."""
from pathlib import Path
import json, sys, gzip
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001'))
import census as C
d = json.load(open(HERE / 'results/construct_many.json'))
SAMPLES = ROOT / 'research/ROUGH-WEAVE-20261206-001A/samples'
want = {('s15_W100', (83, 52, 34, 51, 41, 56)), ('s10_W200', (197, 85, 45, 83, 91, 125))}
out = []
for key, recs in d['records'].items():
    seed, W = int(key.split('_')[0][1:]), int(key.split('_W')[1])
    for r in recs:
        if (key, tuple(r['stretch'])) not in want:
            continue
        data = json.loads(gzip.decompress((SAMPLES / f'seed_{seed:02d}.json.gz').read_bytes()))
        knots = [tuple(k) for k in data['knots']]
        first = next(i for i, k in enumerate(knots) if max(k) >= W)
        births = [tuple(b) for b in r['births']]
        C.tape = lambda law, s, _k=knots[:first], _b=births: ([_k[0]], list(_k[1:]) + _b)
        res = C.census('R', seed, W, 'frozen')
        out.append({'case': key, 'seed': seed, 'W': W, 'stretch': r['stretch'], 'births': births,
                    'closings': res['closings'], 'old_writes': res['old_writes']})
        print(key, r['stretch'], [(e['after_prefix'], e['free'], e['operands'], e['depth'], e['axes'], e['word'], e['causes']) for e in res['closings']])
(HERE / 'results/compare_reader_depth2.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
