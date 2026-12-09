"""Referee R1, item 1: 20 listed kinds checked directly by their 32 words (Minisat22, own grading), plus the stored
words_before / words_after / words_own counts of each re-derived.
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_words20.py
"""
import glob, gzip, json, math, random, sys
from itertools import product
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_reader import stage_at
from ref_rest import gives
D = 'research/LATE-KINDS-20261209-001'
rng = random.Random(77)
cands = []
for f in sorted(glob.glob(f'{D}/out/read_big_A_*.json')):
    r = json.load(open(f))
    for N, rd in r['reads'].items():
        for x in rd['kinds']:
            cands.append((r['seed'], int(N), x))
late = [c for c in cands if min(c[2]['set']) >= math.ceil(c[1] / 16)]
two = [c for c in cands if c[2]['family'] == 'two_step']
pick = rng.sample(late, 10) + rng.sample([c for c in cands if c not in late], 7) + rng.sample(two, min(3, len(two)))
hist = {}
rows = []
for seed, N, x in pick:
    h = hist.setdefault(seed, json.loads(gzip.decompress(open(f'{D}/histories/A_{seed}.json.gz', 'rb').read())))
    kn = stage_at(h, N)
    ok, w = gives(kn, x)
    row = {'seed': seed, 'N': N, 'set': x['set'], 'class': x['class'], 'pair': x['pair'], 'family': x['family'],
           'kind (mine)': ok, 'words': w}
    for tag, M in (('before', N // 2), ('after', 2 * N)):
        if f'words_{tag}' in x:
            ok2, w2 = gives(stage_at(h, M), x)
            row[tag] = [w2, x[f'words_{tag}'], ok2, x[f'kind_{tag}']]
    ok3, w3 = gives([k for k in kn if k[0] >= min(x['set'])], x)
    row['own'] = [w3, x['words_own'], ok3, x['kind_own']]
    rows.append(row); print(json.dumps(row), flush=True)
json.dump(rows, open(f'{D}/referee-R1/ref_words20.json', 'w'), indent=1)
bad = [r for r in rows if not r['kind (mine)'] or any(r[t][0] != r[t][1] or r[t][2] != r[t][3] for t in ('before', 'after', 'own') if t in r)]
print('disagreements', len(bad))
