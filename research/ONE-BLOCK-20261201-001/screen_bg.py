"""screen_bg.py: the seeded two-layer search (screen_seeded.seeded) on every background-check stage with the sign
(out/bg/, read before the 90-minute cut).  ONE-BLOCK-20261201-001."""
import sys, gzip, json, glob, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import screen_seeded as SS
rows = []
for fn in sorted(glob.glob(str(HERE / 'out/bg/read_*.jsonl.gz'))):
    try:
        with gzip.open(fn, 'rt') as f:
            for l in f:
                try: d = json.loads(l)
                except Exception: break
                if not d['sign_pairs']: continue
                T = list(dict.fromkeys(tuple(sorted((frozenset(b) for b in h['blocks']), key=sorted)) for h in d['hits']))
                t0 = time.time(); r = SS.seeded(T, budget=5_000_000)
                r.update(key=[d['form'], d['start'], d['round']], triples=len(T), seconds=round(time.time() - t0, 1))
                rows.append(r); print(r, flush=True)
    except EOFError:
        pass
(HERE / 'out/screen_bg.json').write_text(json.dumps(rows, indent=1))
