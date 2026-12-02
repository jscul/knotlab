"""firstcover.py: the first cover picked by the gate instead of told, over seeds.  COPY-COVER-20261202-001.

Weighting W_offer: the 26 laws on the founder's three blocks other than the founder (one distinction in each block,
slots 0-2) in a uniformly random order (seed); offered one at a time, the first in that order that meets a held
distinction, each kept if the registered gate admits the stage with it.  Stopping: `bound` stops as soon as the founder's
three block majorities are bound (never all equal); `all` offers every law; `bound-nogate` is the control with no gate
(every offered law kept until the founder is bound).  For each seed: the first cover's size, its
class up to the 1,296 relabellings of slots and groups (ONE-HELD's `canon`), whether it is strict at height 1 (every
law needed at the top), and whether its class is one of the strict classes ONE-HELD found grown by one-distinction
births through height 3 (`strict_h3.json`).  Per class the copying rule is then run on one representative (the cover
is copied, so the tower depends only on the class, Theorem 1 of proof.md).
Usage: firstcover.py STOP SEEDS"""
import sys, json, time, io, contextlib
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/ONE-HELD-20261202-001'))
_argv = sys.argv[:]
import copycover as CC
import strict_open as SO
sys.argv = _argv

GROWN = CC.GROWN


if __name__ == '__main__':
    stop, seeds = sys.argv[1], int(sys.argv[2])
    t0 = time.time()
    CC.UNTIL_BOUND = stop in ('bound', 'bound-nogate'); CC.NOGATE = stop == 'bound-nogate'
    rows = []; classes = {}
    for sd in range(seeds):
        with contextlib.redirect_stdout(io.StringIO()):
            C, rr = CC.run(None, 1, 1, sd)
        T = [tuple(t) for t in C.first]
        c = SO.canon(T)
        s1 = SO.strict1(T) if CC.founder_bound(C) else False
        rows.append({'seed': sd, 'laws': len(T), 'bound': CC.founder_bound(C), 'strict at height 1': s1,
                     'refused': rr[0]['refused and skipped'], 'class': [list(t) for t in c]})
        classes.setdefault(c, []).append(sd)
    out = {'stop': stop, 'seeds': seeds, 'weighting': 'W_offer: the 26 laws in a uniform random order, first that meets a held distinction',
           'bound': sum(r['bound'] for r in rows), 'strict at height 1': sum(r['strict at height 1'] for r in rows),
           'in a strict class grown through height 3': sum(tuple(tuple(t) for t in r['class']) in GROWN for r in rows),
           'size counts': {n: sum(r['laws'] == n for r in rows) for n in sorted({r['laws'] for r in rows})},
           'classes': len(classes)}
    top = sorted(classes.items(), key=lambda kv: -len(kv[1]))
    out['class table'] = [{'class': [list(t) for t in c], 'laws': len(c), 'seeds': len(s), 'first seed': s[0],
                           'strict at height 1': SO.strict1(list(c)), 'a grown strict class': c in GROWN} for c, s in top]
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps({k: v for k, v in out.items() if k != 'class table'}, indent=1))
    for row in out['class table'][:15]:
        print(json.dumps({k: row[k] for k in ('laws', 'seeds', 'strict at height 1', 'a grown strict class')}))
    json.dump({**out, 'runs': rows}, open(HERE / f'out/firstcover_{stop}_{seeds}.json', 'w'), indent=1)
