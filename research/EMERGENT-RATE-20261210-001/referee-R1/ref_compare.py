"""Referee R1: compare my fixed-set reads with the study's out/win_*.json, field by field."""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
mine = json.loads(Path(sys.argv[1]).read_text())
n = bad = 0
lemma_bad = six_bad = 0
for key, rec in mine.items():
    theirs = json.loads((HERE.parent / f'out/win_{key}.json').read_text())
    for N in ('150', '300', '600', '1200'):
        a, b = rec.get(N), theirs['reads'].get(N)
        if a is None or b is None:
            if (a is None) != (b is None):
                print('size mismatch', key, N); bad += 1
            continue
        assert a['knots'] == b['knots'] and a['names'] == b['names'] and a['births'] == b['births'], (key, N)
        for wn, x in a['windows'].items():
            y = b['windows'][wn]
            if x is None or y is None:
                if (x is None) != (y is None):
                    print('window mismatch', key, N, wn); bad += 1
                continue
            n += 1
            ok = x['words'] == y['words'] and all(x['C'][str(k)] == y['closure_sizes'][str(k)] for k in (2, 3, 4, 5)) \
                and x['knots_inside'] == y['knots_inside'] and abs(x['total'] - y['total']) < 1e-9
            if not ok:
                bad += 1; print('MISMATCH', key, N, wn, x, y)
            if x['subset_of_previous_size'] is False:
                lemma_bad += 1; print('LEMMA FAILS', key, N, wn)
            if not x['inside_show_six']:
                six_bad += 1
print('window reads compared', n, 'mismatches', bad, 'lemma failures', lemma_bad, 'inside knots not six', six_bad)
