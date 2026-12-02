"""controls_exact.py: the controls grown with the exact gate of takeup.py rather than the fast gate.  TAKE-UP-20261202-001.
Writes out/controls_exact.json (controls.grow_exact under the laying and the refusing rule).
Usage: controls_exact.py"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = sys.argv[:1]
import controls

if __name__ == '__main__':
    out = []
    for name, h in [('K27', 1), ('T7-0', 2), ('T7', 2), ('N7', 2), ('T7-1', 2), ('T7-2', 2), ('T7-4', 2), ('T7-5', 2),
                    ('T7-1', 3), ('T7-2', 3), ('T7-4', 3), ('T7-5', 3)]:
        laws, n = controls.stage(controls.PATTERNS[name], h)
        for rule in ('take', 'refuse'):
            r = controls.grow_exact(laws, rule)
            r.update(pattern=name, height=h); out.append(r); print(json.dumps(r), flush=True)
    json.dump(out, open(HERE / 'out/controls_exact.json', 'w'), indent=1)
