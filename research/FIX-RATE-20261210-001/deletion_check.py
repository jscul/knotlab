"""After the freeze (the stand-in advisor's close test): can S hold half its final bits without the knots of the names it fixes most?

For each history's 1,200-name stage: S's bits (16 − log2|R|) on the stage less every knot holding a name of F4, of F4', and
of four control names (for each name of F4, the name outside S and outside the exactly read top list with the closest knot
count, ties to the older). If S keeps at least half its final bits without F4's knots, an order that writes those knots last
reaches half the bits with i(F4) = 0, and the fixing at half the bits belongs to the order.
Run from the repository root:
  .venv/bin/python -B research/FIX-RATE-20261210-001/deletion_check.py
"""
from math import log2
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/EMERGENT-RATE-20261210-001'))
import fixrate as FR   # noqa: E402
import windows as WN   # noqa: E402


def bits(knots):
    return FR.M - log2(FR.Stage(knots).count())


def main():
    out = {}
    for f in sorted((HERE / 'out').glob('f_*.json')):
        r = json.loads(f.read_text())
        h = json.loads(gzip.open(ROOT / f"research/LATE-KINDS-20261209-001/histories/{r['arm']}_{r['seed']}.json.gz").read())
        full, _ = WN.prefix([tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']], 1200)
        deg = {}
        for k in full:
            for v in k:
                deg[v] = deg.get(v, 0) + 1
        top = {t['name'] for t in r['top']}
        used = set(FR.S) | top
        ctrl = []
        for v in r['F']['F4']:
            c = min((u for u in deg if u not in used and u not in ctrl), key=lambda u: (abs(deg[u] - deg[v]), u))
            ctrl.append(c)
        rec = {'final_bits': bits(full), 'F4_knots': sum(deg[v] for v in r['F']['F4']), 'control': ctrl}
        for key, B in (('F4', r['F']['F4']), ("F4'", r['F']["F4'"]), ('control', ctrl)):
            Bs = set(B)
            kept = [k for k in full if not Bs & set(k)]
            rec[key] = {'knots_deleted': len(full) - len(kept), 'bits_without': bits(kept)}
        key = f"{r['arm']}_{r['seed']}"
        out[key] = rec
        print(key, round(rec['final_bits'], 2), {k: (rec[k]['knots_deleted'], round(rec[k]['bits_without'], 2)) for k in ('F4', "F4'", 'control')}, flush=True)
    (HERE / 'deletion_check.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
