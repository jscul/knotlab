"""isoall.py: this study's strict height-2 layers against CHECK-ABOVE's 88 and P6², up to relabelling.
PAIR-GROW-20261203-001 (CHECK-ABOVE's `iso.py`).
Usage: isoall.py"""
import sys, json, glob
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
CA = ROOT / 'research/CHECK-ABOVE-20261203-001'
sys.path.insert(0, str(CA)); sys.path.insert(0, str(ROOT / 'research/HELD-TIE-20261203-001'))
_argv = sys.argv[:]
import iso
import heldtie as H
sys.argv = _argv

if __name__ == '__main__':
    st = {'P6^2': [tuple(k) for k in H.LAWS]}
    for f in sorted(glob.glob(str(HERE / 'out' / 'h2_*.json'))):
        for r in json.load(open(f))['rows']:
            if r['finished'] and r['thinned']['strict']:
                st['PG:' + Path(f).name + '#' + str(r['run'])] = [tuple(k) for k in r['thinned list']]
    for f in glob.glob(str(CA / 'out' / 'grow_*.json')):
        if f.endswith(('_dead.json', '_core.json', '_margin.json', '_cadence.json')):
            continue
        for r in json.load(open(f))['rows']:
            if r['stop'] in ('finished', 'bound') and r['thinned']['strict']:
                st['CA:' + Path(f).name + '#' + str(r['run'])] = [tuple(k) for k in r['thinned list']]
    cl = iso.classes(st)
    shared = [c for c in cl if len(c) > 1]
    print(len(st), 'layers;', len(cl), 'classes; classes holding more than one layer:', shared)
    (HERE / 'out' / 'iso_with_check_above.json').write_text(json.dumps({'layers': len(st), 'classes': cl}, indent=1))
