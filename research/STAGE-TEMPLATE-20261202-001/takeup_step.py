"""takeup_step.py: the first step of this study's direction 1 (taking up as the copying step), run as an addendum on the
coordinator's go-ahead of 3 December 2026; not the full study.  STAGE-TEMPLATE-20261202-001.

On the whole built stage R² (TAKE-UP's `controls.stage`), offer one at a time each triple with one member in each of
one cover's three blocks that the stage does not hold, and read it with the laying rule's gate (TAKE-UP's
`takeup.gate('take', ...)`: kept with every implied triple laid as a knot, or refused for no state, a frozen
distinction or tie, or a bond of another shape).  For each offer: kept or refused and why, the implied triples taken
up, and how many of them are copies: a triple lying on another cover's three blocks in the same slots as the offered
one.  R: N7 (its hub is cover 0), P6 and F5 (strict), P6-3 (P6 less one law, top free: a no-tower control).
Usage: takeup_step.py PATTERN"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/COPY-COVER-20261202-001'))
_argv = sys.argv[:]
import copycover as CC
import controls
import takeup as tk
sys.argv = _argv


def run(name):
    R = [tuple(t) for t in CC.PATTERNS[name]]
    laws, n = controls.stage(R, 2)
    S = set(laws)
    covers = [tuple(l[g] - 3 * g for g in range(3)) for l in R]          # each cover's first-letter slots

    def where(t):
        """(first-letter slots, last-letter slots) of a triple in group order"""
        return tuple((t[g] - 9 * g) // 3 for g in range(3)), tuple((t[g] - 9 * g) % 3 for g in range(3))
    rows = []
    for ci, d1 in enumerate(covers):
        for s in itertools.product(range(3), repeat=3):
            t = tuple(9 * g + 3 * d1[g] + s[g] for g in range(3))
            if t in S:
                continue
            kept, taken, reason = tk.gate('take', n, laws, t)
            copies = other = 0
            for f in taken:
                f1, f2 = where(tuple(sorted(f)))
                if f1 in covers and f1 != d1 and f2 == s:
                    copies += 1
                else:
                    other += 1
            rows.append({'cover': ci, 'slots': list(s), 'places changed from the cover\'s own law': None,
                         'kept': kept, 'reason': reason, 'taken up': len(taken), 'copies': copies, 'other': other})
    out = {'pattern': name, 'offers': len(rows), 'kept': sum(r['kept'] for r in rows),
           'refused by reason': {}, 'kept with something taken up': sum(r['kept'] and r['taken up'] > 0 for r in rows),
           'taken up in all': sum(r['taken up'] for r in rows), 'copies in all': sum(r['copies'] for r in rows),
           'kept offers whose every taken-up triple is a copy': sum(r['kept'] and r['taken up'] > 0 and r['other'] == 0 for r in rows),
           'kept offers with at least one copy': sum(r['kept'] and r['copies'] > 0 for r in rows)}
    for r in rows:
        if not r['kept']:
            out['refused by reason'][r['reason']] = out['refused by reason'].get(r['reason'], 0) + 1
    by = {}
    for r in rows:
        b = by.setdefault(r['cover'], {'offers': 0, 'kept': 0, 'copies': 0, 'taken up': 0})
        b['offers'] += 1; b['kept'] += r['kept']; b['copies'] += r['copies'] if r['kept'] else 0
        b['taken up'] += r['taken up'] if r['kept'] else 0
    out['by cover'] = by
    return out, rows


if __name__ == '__main__':
    t0 = time.time()
    out, rows = run(sys.argv[1])
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1))
    json.dump({**out, 'rows': rows}, open(HERE / f'out/takeup_step_{sys.argv[1]}.json', 'w'), indent=1)
