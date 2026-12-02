"""lean_export.py: write each grown stage of lean.py's runs to its own file (kept laws and birth order) for verify3.py
and minimize.py.  LEAN-THIRD-20261202-001.  Usage: lean_export.py NAME   (reads out/lean_NAME.json)"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
name = sys.argv[1]
for rec in json.load(open(HERE / ('out/lean_%s.json' % name))):
    for r in rec['removal runs']:
        if r.get('order'):
            f = 'out/leanstage_%s_%s_%s_%d.json' % (name, rec['pool'], r['mode'], r['seed'])
            json.dump({**r, 'lean stage': name, 'pool': rec['pool'], 'kept': sorted(r['order'])}, open(HERE / f, 'w'))
            print(f, r['kept'], r.get('laws needed at the top'))
