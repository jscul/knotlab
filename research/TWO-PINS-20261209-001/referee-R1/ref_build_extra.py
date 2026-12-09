"""Referee R1, Part 1 extras: (1) admission under other attachable orders of G (the order is a choice of the build);
(2) the whole built stage attachable on the pair the study names, by the referee's own order search.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/TWO-PINS-20261209-001/referee-R1/ref_build_extra.py OUT.json
"""
from itertools import combinations
from pathlib import Path
import json
import random
import signal
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ref_lib as R      # noqa: E402
import ref_build as B    # noqa: E402


def other_orders(gk, k, seed):
    """Up to k attachable orders of G through (0, 1), found by a randomised depth-first search (own code)."""
    rng = random.Random(seed)
    found = []
    memo = {}

    def fa(pref):
        key = frozenset(pref)
        if key not in memo:
            memo[key] = R.faithful_brute(list(pref))
        return memo[key]

    def go(prefix, present, held, rest):
        if not rest:
            return list(prefix)
        cand = sorted(rest); rng.shuffle(cand)
        for t in cand:
            new = [v for v in t if v not in present]
            if len(new) > 1:
                continue
            pays = [p for p in combinations(t, 2) if frozenset(p) in held and not set(p) & set(new)]
            if not pays:
                continue
            if not new and not any(R._routed(prefix, p, [v for v in t if v not in p][0], present) for p in pays):
                continue
            if not fa(prefix + (t,)):
                continue
            r = go(prefix + (t,), present | set(t), held | {frozenset(p) for p in combinations(t, 2)}, rest - {t})
            if r:
                return r
        return None

    for _ in range(k * 3):
        o = go((), frozenset((0, 1)), frozenset({frozenset((0, 1))}), frozenset(gk))
        if o and o not in found:
            found.append(o)
        if len(found) >= k:
            break
    return found


class Cut(Exception):
    pass


def main():
    t0 = time.time()
    F, G = B.stages()
    study = [r for r in json.loads((B.ROOT / 'research/TWO-PINS-20261209-001/out/build.json').read_text()) if r['result'] == 'built']
    rng = random.Random(7)
    out = {'alt_orders': [], 'whole_attachable': []}
    alts = {gn: other_orders(gk, 3, 11) for gn, (gc, gk) in G.items()}
    for gn, os_ in alts.items():
        print(gn, 'alternative orders', len(os_), [R.attachable(o, 0, 1, R.faithful_brute)[0] for o in os_], flush=True)
    sample = rng.sample(study, 24)
    for r in sample:
        fk = F[r['F']][1]
        for j, o in enumerate(alts[r['G']]):
            stage, why, m = B.lay(fk, o, tuple(r['onto']))
            rec = {'F': r['F'], 'G': r['G'], 'onto': r['onto'], 'alt': j, 'result': why or 'built'}
            if stage is not None:
                q = r['onto'][1] if r['laying'] == 'triple-triple' else [v for v in r['onto'] if v in (2, 3, 4)][0]
                S7 = ([0, 1] + [v for v in (2, 3, 4) if v != q]) if r['laying'] == 'pin-triple' else [v for v in range(5) if v != q]
                S7 = S7 + [m[2], m[3], m[4]]
                names, ix, sol = R.brute(stage)
                w = R.words_from(sol, ix, S7)
                rec['allowed'] = len(w)
                rec['parts_free'] = all(len(R.words_from(sol, ix, [u for u in S7 if u != x])) == 64 for x in S7)
            out['alt_orders'].append(rec)
        print('alt', r['F'], r['G'], r['onto'], [x['result'] + ':' + str(x.get('allowed')) for x in out['alt_orders'][-len(alts[r['G']]):]], flush=True)
    # whole stage attachable on the study's named pair, own search with a 60 s cap
    for r in sample[:12]:
        stage, why, m = B.lay(F[r['F']][1], [tuple(k) for k in r['G_order']], tuple(r['onto']))
        pr = r['whole_attachable_on']

        def h(_s, _f):
            raise Cut
        signal.signal(signal.SIGALRM, h); signal.alarm(60)
        try:
            o = R.find_order(stage, pr[0], pr[1], R.faithful_brute)
            res = 'found' if o else 'none'
            ok = R.attachable(o, pr[0], pr[1], R.faithful_brute)[0] if o else None
        except Cut:
            res, ok = 'cut', None
        finally:
            signal.alarm(0)
        out['whole_attachable'].append({'F': r['F'], 'G': r['G'], 'onto': r['onto'], 'pair': pr, 'result': res, 'checked': ok})
        print('whole', out['whole_attachable'][-1], flush=True)
    out['seconds'] = round(time.time() - t0, 1)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
    print('done', out['seconds'])


if __name__ == '__main__':
    main()
