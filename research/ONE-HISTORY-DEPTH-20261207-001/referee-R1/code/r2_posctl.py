"""Referee R1: positive control for this referee's reader re-implementation on the archived 139-name paid history
(data file research/ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/actual_three_full.json.gz, read directly).
Expected (direction 1's archived check): old births 4, 8, 10, 14, 18, 20, 22 credited at depths 1, 1, 2, 1, 1, 2, 3."""
import gzip, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from myreader import Reader
ROOT = Path(__file__).resolve().parents[4]
d = json.loads(gzip.decompress((ROOT / 'research/ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/actual_three_full.json.gz').read_bytes()))
R = Reader([tuple(k) for k in d['lower']], 139)
got = {}
for i, (pair, third, fresh) in enumerate(d['physical_upper'], 1):
    out = R.write(tuple(sorted((*pair, third))), fresh)
    if out is not None:
        got[i] = (out['depth'], len(out.get('causes', [])), sorted({abs(x) - 1 for x in out.get('word', [])}))
print(json.dumps(got))
exp = {4: 1, 8: 1, 10: 2, 14: 1, 18: 1, 20: 2, 22: 3}
print('matches expected depths:', {k: v[0] for k, v in got.items()} == exp)
(Path(__file__).resolve().parents[1] / 'results/r2_posctl.json').write_text(json.dumps({'got': got, 'expected': exp}, indent=1) + '\n')
