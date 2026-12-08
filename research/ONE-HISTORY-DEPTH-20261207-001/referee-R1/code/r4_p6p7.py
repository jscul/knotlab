"""Referee R1: P6 (late-cause share on the growing lower) and P7 (caps) recomputed from the run files."""
import gzip, json
from pathlib import Path
STUDY = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / 'results'
def load(p): return json.loads(gzip.decompress(Path(p).read_bytes()))
res = {'P6': {}, 'P7': {}}
for p in sorted((STUDY / 'runs').glob('*_growing.json.gz')):
    d = load(p); W = d['W']
    for top in (2, 3):
        cl = [c for c in d['closings'] if c['names'] <= top * W]
        fz = load(STUDY / 'runs' / p.name.replace('growing', 'frozen'))
        fcl = [c for c in fz['closings'] if c['names'] <= top * W]
        share = sum(bool(c['late_causes']) for c in cl) / len(cl) if cl else 0
        lim = 0.10 if W <= 100 else 0.30
        res['P6'].setdefault(p.name[:-8], {})[f'le{top}W'] = {'credited': len(cl), 'late_share': round(share, 3),
            'within_limit': share <= lim, 'depth': max((c['depth'] for c in cl), default=0),
            'frozen_depth': max((c['depth'] for c in fcl), default=0), 'frozen_credited': len(fcl)}
for p in sorted((STUDY / 'runs').glob('*_cap36.json.gz')) + sorted((STUDY / 'runs').glob('*_ko6.json.gz')):
    d = load(p); W = d['W']
    fz = load(STUDY / 'runs' / (p.name.split('_frozen')[0] + '_frozen.json.gz'))
    for top in (2, 3):
        a = len([c for c in d['closings'] if c['names'] <= top * W]); b = len([c for c in fz['closings'] if c['names'] <= top * W])
        res['P7'].setdefault(p.name[:-8], {})[f'le{top}W'] = {'credited': a, 'frozen_credited': b, 'change': round(abs(a - b) / b, 3),
            'depth': max((c['depth'] for c in d['closings']), default=0)}
for k, v in res['P6'].items(): print(k, v)
for k, v in res['P7'].items(): print(k, v)
print('P6 cells outside at <=2W:', sum(not v['le2W']['within_limit'] for v in res['P6'].values()), 'of', len(res['P6']))
(OUT / 'r4_p6p7.json').write_text(json.dumps(res, indent=1) + '\n')
