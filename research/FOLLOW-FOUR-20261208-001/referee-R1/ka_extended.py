"""Referee R1: the known-answer check over all 729 16-to-12 sets (0 to 2 pairs at one write) of the eight law-A histories,
not only the 101 inside one cohort. At each read after the write, a set the census's wide coverage reaches (some pairing
whose lot it misses has a pair inside one cohort) must be in that read's rows (any window) with at least its pairs, or
have a knot written on three of its names. Sets the coverage does not reach are counted.

  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/referee-R1/ka_extended.py
"""
import glob
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mysat import lots_missed  # noqa: E402
from compare import reached  # noqa: E402  (the referee's own coverage rule)

ROOT = HERE.parents[2]
A_SEEDS = (0, 2, 6, 8, 9, 10, 15, 16)


def main():
    c = Counter(); missing = []
    for s in A_SEEDS:
        ex = json.loads((ROOT / f'research/SIXTEEN-TWELVE-20261208-001/exactness/A_c0.9_s{s}.json').read_text())
        h = json.loads(gzip.decompress((ROOT / f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz').read_bytes()))
        kn = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
        rows_by_read = {}
        for read in (200, 400, 600):
            d = {}
            for f in glob.glob(str(HERE.parent / 'out' / f'A_s{s}_r{read}_w*.json')):
                for r in json.loads(Path(f).read_text())['rows']:
                    d[tuple(r['set'])] = r
            rows_by_read[read] = d
        for r in ex['rows']:
            if not (r['pairs_before'] == 0 and r['pairs_after'] == 2):
                continue
            S = tuple(r['set'])
            c['sets'] += 1
            cover = reached(list(S), lots_missed(r['missing_after']), True)
            c['reached' if cover else 'not_reached'] += 1
            c['cohorts_' + str(len({v // 100 for v in S}))] += 1
            for read in (200, 400, 600):
                cut = next(i for i, k in enumerate(kn) if max(k) >= read)
                if cut < r['birth'] + 2:
                    continue
                if any(set(k) <= set(S) for k in kn[:cut]):
                    c['ended_by_written_knot'] += 1
                    continue
                got = rows_by_read[read].get(S)
                if cover:
                    c['checks_reached'] += 1
                    if got and got['pairs'] >= 2:
                        c['present'] += 1
                    else:
                        missing.append([s, read, list(S)])
                else:
                    c['checks_not_reached'] += 1
                    c['not_reached_but_present'] += bool(got)
    res = {'counts': dict(c), 'missing': missing}
    (HERE / 'ka_extended.json').write_text(json.dumps(res, indent=1) + '\n')
    print(res)


if __name__ == '__main__':
    main()
