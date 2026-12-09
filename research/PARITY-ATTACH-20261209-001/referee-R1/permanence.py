"""Referee R1: is the full parity class permanent, or only the fixed parity? Offer each knot inside the four parity
names, on the stage alone (all states enumerated) and on planted whole stages (archived reader), and read what is left."""
import json, sys
from itertools import combinations, product
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth
from ref_core import Small, Big
st = {s['name']: s for s in json.load(open(HERE.parent / 'out/stages.json'))}
even = sorted(w for w in product((0, 1), repeat=4) if sum(w) % 2 == 0)
for nm in ('even12_21', 'even12_20'):
    K = [tuple(k) for k in st[nm]['knots']]
    sm = Small(12)
    for t in combinations((0, 1, 2, 3), 3):
        K2 = K + [t]; A = sm.allowed(K2)
        print(nm, '+', t, 'faithful', sm.faithful_mask(A, K2), 'forced', sm.forced_xors(A), 'words on 0-3', len(sm.projection(A, (0, 1, 2, 3))))
rec = json.load(open(HERE / 'plants_ref.json'))

# planted whole stages: rebuild two plants and offer each knot inside the four images to the archived reader
import gzip
ROOT = HERE.parents[2]
for name in ('even12_21_0_3_walk_s1_b300', 'even12_20_0_3_A_s8_b600'):
    r = next(x for x in rec if x['plant'] == name)
    law, seed, births = r['law'], r['seed'], r['births']
    path = (ROOT / f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{seed}_b1600.json.gz') if law == 'walk' else \
        (ROOT / f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{seed}_b3000.json.gz')
    h = json.loads(gzip.decompress(path.read_bytes()))
    ext = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted'][:births]]
    a, c, y, z = r['launch']
    stage = ext + [(a, c, y), tuple(sorted((a, y, z)))] + [tuple(x['knot']) for x in r['log']]
    img = r['image']
    print(name, 'images', img, 'knot inside the four already?', any(set(k) <= set(img) for k in stage))
    for t in combinations(img, 3):
        print('  offer', t, 'archived reader admits:', growth.faithful(stage + [t]))
