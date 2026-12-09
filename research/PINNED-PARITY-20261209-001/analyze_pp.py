"""Tallies of the pinned-parity census, written to analysis.json. Run from the repository root after run.sh:
  .venv/bin/python -B research/PINNED-PARITY-20261209-001/analyze_pp.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import glob
import json

HERE = Path(__file__).resolve().parent


def main():
    res = {}
    for kind in ('r200', 'r600_pins', 'r600_sample'):
        T = defaultdict(Counter); sets = defaultdict(dict)
        for f in sorted(glob.glob(str(HERE / f'out/*_{kind}.json'))):
            d = json.loads(Path(f).read_text()); h = Path(f).name.split('_r')[0]; law = 'law A' if h.startswith('A_') else 'walk law'
            T[law]['histories'] += 1; T[law]['pins read'] += d['pins_read']
            T[law]['histories with a positive pin'] += bool(d['rows'])
            T[law]['forced-name mismatches'] += d['forced_name_mismatches']
            for r in d['rows']:
                T[law]['positive pins'] += 1; T[law][f"positive pins {r['kind']}"] += 1
                T[law][f"least width {r['least_width']}"] += 1
                T[law]['negative control nonzero'] += r['negative_control_extra'] != 0
                T[law][f"extra {r['extra']}"] += 1
                for g in r['graded']:
                    key = (h, tuple(g['set']))
                    sets[law][key] = g
        for law in T:
            G = list(sets[law].values())
            T[law]['distinct least-width sets'] = len(G)
            T[law]['sets with every part free'] = sum(g['parts_free'] for g in G)
            T[law]['sets implied by their parts'] = sum(g['implied_by_parts'] for g in G)
            T[law].update({f'sets of size {k}': v for k, v in Counter(g['size'] for g in G).items()})
        res[kind] = {law: dict(v) for law, v in T.items()}
        res[kind + '_free_sets'] = {law: [[k[0], list(k[1])] for k, g in s.items() if g['parts_free']][:30] for law, s in sets.items()}
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1)[:5000])


if __name__ == '__main__':
    main()
