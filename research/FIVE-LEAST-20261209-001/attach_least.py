"""Attachability of the fewest-knot ordered stages of one cell (the walk-law recurrence theorem's definition).

Reads the order-check parts of a cell, takes the ordered stages with the fewest knots (at most LIMIT, in index order), and for
each lists the held pairs (y, z) through which some order is attachable (`PARITY-ATTACH-20261209-001/attach.py`: every prefix
faithful; no other pair knotted with both y and z; each write pays a held pair or (y, z), with a fresh third or a routed old
third). Run from the repository root:
  .venv/bin/python -B research/FIVE-LEAST-20261209-001/attach_least.py OUT.json PART.json [PART.json ...] [--limit 50]
"""
from itertools import combinations
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / 'research/PARITY-ATTACH-20261209-001'))
import attach   # noqa: E402
from check import with_cap   # noqa: E402


def main():
    args = sys.argv[1:]
    limit = 50
    if '--limit' in args:
        i = args.index('--limit'); limit = int(args[i + 1]); del args[i:i + 2]
    out, parts = args[0], args[1:]
    rows = [r for p in parts for r in json.loads(Path(p).read_text())]
    ordered = sorted((r for r in rows if r['pair_rule_order'] is not None), key=lambda r: (r['knots'], r['stage']))
    res = {'cell': [rows[0]['class'], rows[0]['n']] if rows else None, 'stages_read': len(rows),
           'ordered': len(ordered), 'fewest_ordered_knots': ordered[0]['knots'] if ordered else None, 'stages': []}
    if ordered:
        least = [r for r in ordered if r['knots'] == ordered[0]['knots']]
        res['fewest_knot_ordered_stages'] = len(least)
        for r in least[:limit]:
            kn = [tuple(k) for k in r['stage_knots']]
            held = sorted({tuple(sorted(p)) for k in kn for p in combinations(k, 2)})
            att, cut = [], False
            for y, z in held:
                o, c = with_cap(120, attach.orders, kn, y, z, limit=1)
                cut |= c
                if o:
                    att.append({'pair': [y, z], 'order': o[0]})
            res['stages'].append({'stage': r['stage'], 'knots': r['knots'], 'held_pairs': len(held),
                                  'attachable_pairs': att, 'attach_search_cut': cut})
            print(res['cell'], r['stage'], len(att), 'of', len(held), flush=True)
    Path(out).write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
