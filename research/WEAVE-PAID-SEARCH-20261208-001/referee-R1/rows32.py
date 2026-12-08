"""Referee R1, claim 2: recompute A, B, C', D and E' for every one of the 32 rows meeting D and E' (separate2.json),
in each row's own stretch, with the referee's tables. Run from the repository root:
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/rows32.py"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ref_lib import load_base, selvage_windows, allowed_patterns, Table, conds, births_and_closes, true_key
base = load_base(0); ws = selvage_windows(base)
rows = [r for r in json.loads((HERE.parent / 'separate2.json').read_text())['rows'] if r.get('passes_de')]
out = []
for r in rows:
    seq = [tuple(k) for k in r['continuation']]; t = tuple(r['close']); w = ws[r['window']]
    assert all(v in w or v >= 60 for k in seq + [t] for v in k)
    born, closes, _ = births_and_closes(seq, 60)
    res = conds(Table(w, born, allowed_patterns(base, list(w))), seq, t, want_d=True)
    all5 = [f for f, x in res.items() if all(x.values())]
    agree = all5 == [int(f) for f, v in r['free_d'].items() if v and r['free_e'][f]]
    out.append({'window': r['window'], 'close': t, 'by_free': {str(f): x for f, x in res.items()},
                'all_five_free': all5, 'agrees_with_separate2': agree,
                'stage_class': str(hash(true_key(seq + [(-1,) + t], 60)))})
print(sum(o['agrees_with_separate2'] for o in out), 'of', len(out), 'agree;',
      len({o['stage_class'] for o in out}), 'distinct (stage, close) up to renaming')
for o in out[:8]: print(o['window'], o['close'], o['by_free'])
(HERE / 'rows32.json').write_text(json.dumps(out, indent=1) + '\n')
