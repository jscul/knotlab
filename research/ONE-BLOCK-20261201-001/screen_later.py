"""screen_later.py: on every later-round stage with two bound triples sharing exactly one block (the sign), run the
outside-take study's two-layer screen (covering and Pasch classes, crossing reading, A334) on the stage's strict bound
triples, and check every covering candidate exactly.  ONE-BLOCK-20261201-001."""
import sys, gzip, json, glob, time, signal
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/OUTSIDE-TAKE-20261201-001'))
sys.argv = sys.argv[:1]
import outside_take as OT
stages = {}
with gzip.open(Path(__file__).parent / 'out/later_stages.jsonl.gz', 'rt') as f:
    for l in f:
        d = json.loads(l); stages[(d['form'], d['start'], d['round'])] = (tuple(tuple(k) for k in d['stage']), d['n_start'])
rows = []
for fn in sorted(glob.glob(str(Path(__file__).parent / 'out/later/read_*.jsonl.gz'))):
    with gzip.open(fn, 'rt') as f:
        for l in f:
            try: d = json.loads(l)
            except Exception: break
            if not d['sign_pairs']: continue
            stage, n_start = stages[(d['form'], d['start'], d['round'])]
            hits = [{'blocks': h['blocks']} for h in d['hits']]
            t0 = time.time(); signal.alarm(600)
            try:
                sc = OT.two_layer_screen(hits)
                checks = [dict(c, check=OT.two_layer_check(stage, n_start, c)) for c in sc['candidates']]
                row = {'key': [d['form'], d['start'], d['round']], 'triples': len(hits), 'sign pairs': d['sign_pairs'],
                       'covering': len(sc['candidates']), 'Pasch': len(sc['pasch']), 'finished': sc['finished'],
                       'hits': sum(1 for c in checks if c['check'].get('hit')), 'checks': checks[:5],
                       'Pasch examples': sc['pasch'][:3]}
            except TimeoutError:
                row = {'key': [d['form'], d['start'], d['round']], 'triples': len(hits), 'sign pairs': d['sign_pairs'],
                       'screen': 'time'}
            finally:
                signal.alarm(0)
            row['seconds'] = round(time.time() - t0, 1); rows.append(row)
            print({k: row[k] for k in row if k not in ('checks', 'Pasch examples')}, flush=True)
(Path(__file__).parent / 'out/screen_later.json').write_text(json.dumps(rows, indent=1, default=list))
