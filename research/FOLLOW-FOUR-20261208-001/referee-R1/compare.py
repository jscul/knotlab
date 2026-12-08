"""Referee R1: compare a brute4.py reading with the census rows (out/*.json) restricted to the same names.

For each set the brute force keeps with two or more pairs, decide whether the census's frozen coverage reaches it:
some pairing whose lot it misses has a pair inside one cohort of 100 names (law A, run wide), or has both pairs inside
one cohort (walk law, run narrow). Every reached set must be in the census with the same missed words; no unreached set
may be; and every census row on these names must be in the brute force.

  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/referee-R1/compare.py BRUTE.json [BRUTE.json ...]
"""
import glob
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
PAIRINGS = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]


def tag_of(history):
    if 'ONE-HISTORY-DEPTH' in history:
        return 'A_s' + history.split('A_s')[1].split('_')[0]
    return 'W_s' + history.split('_s')[1].split('_')[0]


def reached(S, lots, wide):
    for pi, _, _ in lots:
        p, q = PAIRINGS[pi]
        cp = {S[p[0]] // 100, S[p[1]] // 100}
        cq = {S[q[0]] // 100, S[q[1]] // 100}
        if wide and (len(cp) == 1 or len(cq) == 1):
            return True
        if not wide and len(cp | cq) == 1:
            return True
    return False


def main():
    summary = []
    for f in sys.argv[1:]:
        b = json.loads(Path(f).read_text())
        tag = tag_of(b['history'])
        names = set(b['names'])
        cens = {}
        files = sorted(glob.glob(str(OUT / f"{tag}_r{b['read']}_w*.json")))
        wide = None
        for cf in files:
            j = json.loads(Path(cf).read_text())
            wide = j['summary']['wide']
            for r in j['rows']:
                if set(r['set']) <= names:
                    t = tuple(r['set'])
                    if t in cens:
                        assert cens[t]['missing'] == r['missing']
                    cens[t] = r
        brute = {tuple(r['set']): r for r in b['rows'] if r['pairs'] >= 2}
        reach = {S: reached(list(S), r['lots'], wide) for S, r in brute.items()}
        ok_found = [S for S in brute if reach[S] and S in cens and cens[S]['missing'] == brute[S]['missing']]
        bad_missing = [S for S in brute if reach[S] and S not in cens]
        bad_words = [S for S in brute if S in cens and cens[S]['missing'] != brute[S]['missing']]
        unreached = [S for S in brute if not reach[S]]
        unreached_in_cens = [S for S in unreached if S in cens]
        cens_not_brute = [S for S in cens if S not in brute]
        row = {'brute': Path(f).name, 'census_files': len(files), 'wide': wide, 'names': b['n'],
               'brute_two_plus': len(brute), 'brute_by_pairs': {k: sum(1 for r in brute.values() if r['pairs'] == k) for k in (2, 3, 4)},
               'reached': sum(reach.values()), 'reached_and_matched': len(ok_found), 'reached_not_in_census': len(bad_missing),
               'words_differ': len(bad_words), 'unreached': len(unreached), 'unreached_by_pairs': {k: sum(1 for S in unreached if brute[S]['pairs'] == k) for k in (2, 3, 4)},
               'unreached_but_in_census': len(unreached_in_cens), 'census_rows_on_names': len(cens), 'census_not_in_brute': len(cens_not_brute),
               'examples_unreached': [[list(S), brute[S]['missing']] for S in unreached[:5]],
               'examples_bad': [list(S) for S in (bad_missing + bad_words + cens_not_brute)[:5]],
               'four_pair_sets': [list(S) for S in brute if brute[S]['pairs'] == 4]}
        summary.append(row)
        print(json.dumps(row))
    return summary


if __name__ == '__main__':
    main()
