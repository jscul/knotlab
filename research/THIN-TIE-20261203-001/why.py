"""why.py: why each thinning run stops.  THIN-TIE-20261203-001.

For every end stage of thin.py (out/thin_*.json): each knot spare at the top is read for the reason it could not be
dropped: it frees a crossing (layer 1 or 2) when removed, or the rest forces it, or both.
Usage: why.py"""
import sys, json, glob, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import thin as TH
TE = TH.TE
out = {}
for f in sorted(glob.glob(str(HERE / 'out/thin_*.json'))):
    d = json.load(open(f)); c = collections.Counter()
    for r in d['rows']:
        special = [tuple(s) for s in r['special']]
        K3, pm = TE.lay(TH.S2, 2, set(special))
        dropped = {tuple(x['dropped']) for x in r['drops']}
        K = [k for k in K3 if k not in dropped]
        tw, rd = TH.needed(K)
        for i in range(len(K)):
            act = tw.sel[:i] + tw.sel[i + 1:]
            if not tw.bound(tw.top, act):
                continue
            frees = not TH.crossings_bound_without(tw, i)
            c[('frees a crossing' if frees else 'keeps every crossing') + (', forced' if TH.forced(tw, i) else ', not forced')] += 1
    out[Path(f).name] = dict(c)
    print(Path(f).name, dict(c), flush=True)
json.dump(out, open(HERE / 'out/why.json', 'w'), indent=1)
