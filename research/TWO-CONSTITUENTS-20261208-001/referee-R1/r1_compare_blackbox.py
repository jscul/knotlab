"""Referee R1, items 1 and 2: compare black-box reruns (gen94.py, the frozen tape_census.py and window_census.py,
run unmodified as programs) with the stored tapes and censuses.  Own code; imports nothing of the authors'.
Run from the repository root:  .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/referee-R1/r1_compare_blackbox.py
"""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
V = 94


def load(p):
    return json.loads(Path(p).read_text())


def gen_compare(arm):
    mine = load(HERE / f'gen_{arm}_s1_300.json')
    tape = load(STUDY / f'tapes/{arm}_s1.json')
    n = len(mine['accepted'])
    same = mine['accepted'] == tape['accepted'][:n]
    return {'arm': arm, 'births': n, 'identical_prefix': same, 'base_identical': mine['base'] == tape['base'],
            'rerun_wholly_on_originals': sum(max(k) < V for k, _ in mine['accepted']),
            'stored_wholly_on_originals_all_1000': sum(max(k) < V for k, _ in tape['accepted']),
            'rerun_refused_offers': mine['refused_all_original_offers']}


def rows_upto(c, b):
    return [r for r in c['closings'] if r['birth'] <= b], [w for w in c['old_writes'] if w[0] <= b]


def census_compare(a, b, upto):
    ra, wa = rows_upto(a, upto)
    rb, wb = rows_upto(b, upto)
    return {'closings_equal': ra == rb, 'old_writes_equal': wa == wb, 'n_closings': (len(ra), len(rb)),
            'n_old_writes': (len(wa), len(wb))}


def main():
    out = {'generator': [gen_compare('open'), gen_compare('closed')]}
    # every stored closed tape: no accepted knot wholly on originals; open tapes: count them
    out['stored_tapes_wholly_on_originals'] = {
        f'{arm}_s{s}': sum(max(k) < V for k, _ in load(STUDY / f'tapes/{arm}_s{s}.json')['accepted'])
        for arm in ('open', 'closed') for s in range(1, 9)}
    fo = load(HERE / 'frozen_open_s1_200.json')
    wo = load(HERE / 'window_open_s1_200.json')
    so = load(STUDY / 'census/open_s1.json')
    out['driver_open_s1_200'] = {
        'frozen_vs_window': census_compare(fo, wo, 200),
        'frozen_vs_window_windows_equal_except_seconds': [{k: v for k, v in x.items() if k != 'seconds'} for x in fo['windows']]
        == [{k: v for k, v in x.items() if k != 'seconds'} for x in wo['windows']],
        'frozen_vs_stored_full_census': census_compare(fo, so, 200)}
    fc = load(HERE / 'frozen_closed_s2_110.json')
    sc = load(STUDY / 'census/closed_s2.json')
    out['frozen_closed_s2_110_vs_stored'] = census_compare(fc, sc, 110)
    out['frozen_closed_s2_110_depth2_rows'] = [r for r in fc['closings'] if r['depth'] >= 2]
    (HERE / 'blackbox_compare.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
