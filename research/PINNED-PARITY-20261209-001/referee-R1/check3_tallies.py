"""Referee R1, check 3: the finding's tallies recomputed from out/*_r200.json with the referee's own code.
Run from the repository root:
  .venv/bin/python -B research/PINNED-PARITY-20261209-001/referee-R1/check3_tallies.py
"""
from collections import Counter, defaultdict
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTDIR = HERE.parent / 'out'


def main():
    T = defaultdict(Counter)
    sets = defaultdict(dict)
    hist_pos = defaultdict(set)
    free_hist = defaultdict(set)
    secs = []
    extra_max = Counter()
    lw_range = defaultdict(set)
    for f in sorted(OUTDIR.glob('*_r200.json')):
        h = f.name.split('_r')[0]
        law = 'A' if h.startswith('A_') else 'W'
        d = json.loads(f.read_text())
        secs.append((h, d['seconds']))
        T[law]['pins read'] += d['pins_read']
        T[law]['forced-name mismatches'] += d['forced_name_mismatches']
        T[law]['names==200'] += d['names'] == 200
        # consistency of the summary with the rows
        pos_summary = sum(v for k, v in d['summary'].items() if not k.endswith(' extra 0'))
        T[law]['summary positives'] += pos_summary
        T[law]['summary total'] += sum(d['summary'].values())
        for r in d['rows']:
            hist_pos[law].add(h)
            T[law]['positive'] += 1
            T[law][r['kind']] += 1
            e = r['extra']
            T[law]['extra 1' if e == 1 else 'extra 2' if e == 2 else 'extra 3+'] += 1
            extra_max[law] = max(extra_max[law], e)
            lw = r['least_width']
            lw_range[law].add(lw)
            T[law]['lw 3' if lw == 3 else 'lw 4' if lw == 4 else 'lw 5+'] += 1
            T[law]['negative control nonzero'] += r['negative_control_extra'] != 0
            wd = dict((w, c) for w, c in r['widths'])
            assert min(wd) == lw
            assert sum(wd.values()) == 2 ** e - 1, (h, r['pin'])
            nleast = wd[lw]
            T[law]['least-width parities'] += nleast
            T[law]['least-width parities graded'] += len(r['graded'])
            T[law]['pins with more than 4 least-width parities'] += nleast > 4
            assert r['dimV'] - r['dimW'] == e
            for g in r['graded']:
                sets[law][(h, tuple(g['set']))] = g
                if g['parts_free']:
                    free_hist[law].add(h)
    out = {}
    for law in ('A', 'W'):
        G = list(sets[law].values())
        t = dict(T[law])
        t['histories with a positive pin'] = len(hist_pos[law])
        t['largest extra'] = extra_max[law]
        t['least widths seen'] = sorted(lw_range[law])
        t['distinct sets'] = len(G)
        t['implied by parts'] = sum(g['implied_by_parts'] for g in G)
        t['NOT implied by parts'] = sum(not g['implied_by_parts'] for g in G)
        t['every part free'] = sum(g['parts_free'] for g in G)
        t['not implied, some part constrained'] = sum((not g['implied_by_parts']) and not g['parts_free'] for g in G)
        t['free but implied (impossible)'] = sum(g['parts_free'] and g['implied_by_parts'] for g in G)
        t['not implied by size'] = dict(sorted(Counter(g['size'] for g in G if not g['implied_by_parts']).items()))
        t['free by size'] = dict(sorted(Counter(g['size'] for g in G if g['parts_free']).items()))
        t['histories with a free set'] = len(free_hist[law])
        t['free sets missing 8'] = sum(g['missing'] == 8 for g in G if g['parts_free'])
        out[law] = t
    out['seconds range'] = [min(s for _, s in secs), max(s for _, s in secs)]
    out['core hours'] = round(sum(s for _, s in secs) / 3600, 2)
    (HERE / 'check3_tallies.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
