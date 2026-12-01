"""chain_sign.py: the bare chain (f_{t-1}, f_{t-3}, f_t), the pattern a lone chain of one-parent births settles into
under the newest choice, read at lengths 7 to 40 with the fast exact reader: strict bound triples, sign pairs (two
sharing exactly one block, the rest apart), and the seeded two-layer search.  ONE-BLOCK-20261201-001."""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import reader as RD, screen_seeded as SS
res = {}
for L in list(range(7, 31)) + [35, 40]:
    st = tuple(tuple(sorted((t - 1, t - 3, t))) for t in range(3, 3 + L))
    t0 = time.time(); r = RD.read_stage(st, 0)
    T = list(dict.fromkeys(tuple(sorted((frozenset(b) for b in h['blocks']), key=sorted)) for h in r['hits']))
    s = SS.seeded(T, budget=1_000_000)
    res[L] = {'triples': len(T), 'sign pairs': r['sign_pairs'], **s, 'seconds': round(time.time() - t0, 1)}
    print(L, res[L], flush=True)
(Path(__file__).parent / 'out/chain_sign.json').write_text(json.dumps(res, indent=1))
