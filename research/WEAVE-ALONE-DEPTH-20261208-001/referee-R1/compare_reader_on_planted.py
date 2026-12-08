"""COMPARISON ONLY (runs the frozen reader of research/ONE-HISTORY-DEPTH-20261207-001/census.py, not the referee's code):
which of the planted eight births the frozen reader credits, on the planted tapes of results/construct_many.json.
The referee's verdict does not rest on this script."""
from pathlib import Path
import json, sys, gzip
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001'))
import census as C  # author's (direction 1) census, for comparison only
d = json.load(open(HERE / 'results/construct_many.json'))
SAMPLES = ROOT / 'research/ROUGH-WEAVE-20261206-001A/samples'
out = []
for key, recs in d['records'].items():
    seed, W = int(key.split('_')[0][1:]), int(key.split('_W')[1])
    data = json.loads(gzip.decompress((SAMPLES / f'seed_{seed:02d}.json.gz').read_bytes()))
    knots = [tuple(k) for k in data['knots']]
    first = next(i for i, k in enumerate(knots) if max(k) >= W)
    for r in recs:
        if not (all(r['legal']) and len(r['legal']) == 8):
            continue
        births = [tuple(b) for b in r['births']]
        C.tape = lambda law, s, _k=knots[:first], _b=births: ([_k[0]], list(_k[1:]) + _b)
        res = C.census('R', seed, W, 'frozen')
        cred = [(e['after_prefix'], e['free'], e['operands'], e['depth']) for e in res['closings']]
        out.append({'case': key, 'stretch': r['stretch'], 'reader_credits': cred,
                    'referee_parts': [bool(r.get('part_a')), bool(r.get('part_b'))], 'referee_last': r.get('last_close')})
        print(out[-1], flush=True)
(HERE / 'results/compare_reader_on_planted.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
