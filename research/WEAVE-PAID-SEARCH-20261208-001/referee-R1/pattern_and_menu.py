"""Referee R1: (1) every stored continuation and close (exact2 survivors, separate2 rows) names only its stretch's
originals and new names (>= 60), as the pattern method needs; (2) the study's replayed menu (accretion.Growth, black box)
equals the referee's A454 menu on every kept stage up to six births of stretches 0, 11 and 22 of sample 0.
Run from the repository root: .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/pattern_and_menu.py"""
import glob, json, re, sys
from collections import deque
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ref_lib import load_base, selvage_windows, Menu, author_key
out = {}
bad = checked = 0
for f in glob.glob(str(HERE.parent / 'exact2' / 's*_n60_k6_b*_w*.json')):
    seed, w = map(int, re.search(r'/s(\d+)_n60_k6_b\d+_w(\d+)\.json', f).groups())
    r = json.loads(Path(f).read_text())['windows'][0]
    win = set(r['window'])
    for s in r['survivors']:
        for k in s['continuation'] + [s['close']]:
            checked += 1
            if any(v < 60 and v not in win for v in k):
                bad += 1
out['stored_knots_checked'] = checked
out['knots_outside_stretch'] = bad
# black-box comparison of menus
sys.path.insert(0, str(HERE.parents[1] / 'ROUGH-WEAVE-20261206-001A'))
from accretion import Growth
base = load_base(0)
ws = selvage_windows(base)
cmp = {}
for wi in (0, 11, 22):
    w = ws[wi]
    menu = Menu(base, 60, w)
    frontier, seen, n, diff = deque([()]), set(), 0, 0
    for depth in range(1, 7):
        nxt = deque()
        while frontier:
            seq = frontier.popleft()
            g = Growth.replay(list(base) + list(seq))
            new = len(g.incident)
            theirs = {t for t in g.offered_knots() if all(v in w or v >= 60 for v in t if v != new)}
            mine = menu.offers(seq)
            n += 1
            diff += theirs != mine
            for t in sorted(mine):
                c = seq + (t,)
                k = author_key(c, 60)[0]
                if k not in seen:
                    seen.add(k); nxt.append(c)
        frontier = nxt
    cmp[wi] = {'stages_compared': n, 'menus_differ': diff}
out['menu_comparison_to_six_births'] = cmp
print(out)
(HERE / 'pattern_and_menu.json').write_text(json.dumps(out, indent=1) + '\n')
