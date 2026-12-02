"""lean_layered.py: the layered reading on a lean pool.  LEAN-THIRD-20261202-001.
On the 'upper' pools of lean.py (the 35- or 40-law stage as the upper two layers, a full T7 cover under each law), keep
bound every crossing triple the pool binds (for the 40-law stage: its 40 first-layer crossings and all seven
second-layer ones, which alone bind the top), and remove laws in groups as third3.py does until no self-forcing set
remains; then a birth order.  Seeds 0 to 7.  Also the 'lower' pool (POOL argument).  Usage: lean_layered.py NAME [POOL]   (writes out/lean_layered_NAME[_POOL].json)"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import third3, lean

name = sys.argv[1]; kind = sys.argv[2] if len(sys.argv) > 2 else 'upper'
K = lean.pool(lean.LEAN[name], kind)
assert not lean.forced_outside(K)
R = third3.R
B = frozenset(t for _, t in R.cross if R.bound(K, t))
out = {'lean stage': name, 'pool': kind, 'pool laws': len(K), 'crossings kept bound': len(B), 'runs': []}
for seed in range(8):
    res, data = third3.run(seed, B, K)
    res['mode'] = 'all %d pool crossings' % len(B)
    if not res['stuck'] and 'order' in data:
        res.update({k: v for k, v in lean.readings(data['kept']).items() if k not in res})
        res['order'] = data['order']
    out['runs'].append(res)
    print(json.dumps({k: v for k, v in res.items() if k != 'order'}), flush=True)
    json.dump(out, open(HERE / ('out/lean_layered_%s%s.json' % (name, '' if kind == 'upper' else '_' + kind)), 'w'))
