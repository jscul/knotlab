"""Referee R1: the post-run control (control2.json) with my own code, on all 16 stages and both entrances; and a side
check that K = (11, 12, 13) on law A seed 2 at 300 births is implied by the rest of its base.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LIFT-KNOT-20261209-001/referee-R1/ref_control.py OUT.json
"""
from itertools import combinations, product
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref_core as C   # noqa: E402

ST, ORD = C.stages()


def main():
    kn = C.history('A_s0')[:301]
    c2 = json.loads((C.STUDY / 'control2.json').read_text())
    T, r = c2['control_triple'], c2['r']
    out = {'triple': T, 'r': r, 'is_knot': tuple(sorted(T)) in set(kn),
           'pairs_held': [frozenset((v, r)) in C.held_pairs(kn) for v in T],
           'four_names_allowed': len(C.allowed(kn, T + [r])),
           'incidence_fail': [C.incidence_fails(kn, v, r) for v in T], 'runs': []}
    # is it the first such triple in the study's search order (r ascending, then triples of r's partners)?
    nb = {}
    for k in kn:
        for v in k:
            nb.setdefault(v, set()).update(u for u in k if u != v)
    have = set(kn)
    first = None
    for rr in sorted(nb):
        for TT in combinations(sorted(nb[rr]), 3):
            if TT in have or any(C.incidence_fails(kn, v, rr) for v in TT):
                continue
            if len(C.allowed(kn, list(TT) + [rr])) == 16:
                first = (list(TT), rr)
                break
        if first:
            break
    out['first_in_order'] = first
    nxt0 = max(v for k in kn for v in k) + 1
    for st in ST:
        held = [p for p in combinations(range(4), 2) if any(set(p) <= set(k) for k in ST[st])]
        for e in held:
            stage = list(kn); nxt = nxt0; F = []; ok = True
            for v in T:
                stage2, nxt, m, fail = C.lay(stage, ORD[(st, e)], e, (v, r), nxt)
                if fail:
                    ok = False; out['runs'].append({'stage': st, 'entrance': list(e), 'grown': False, 'fail': list(fail[:2])}); break
                stage = stage2
                far = [x for x in range(4) if x not in e]
                F += [m[far[0]], m[far[1]]]
            if not ok:
                continue
            al = C.allowed(stage, F)
            parts = [32 - len(C.allowed(stage, [x for x in F if x != u])) for u in F]
            out['runs'].append({'stage': st, 'entrance': list(e), 'grown': True, 'faithful': C.growth.faithful(stage),
                                'missing': 64 - len(al), 'parts_missing': parts})
    out['summary'] = {'runs': len(out['runs']), 'grown': sum(x['grown'] for x in out['runs']),
                      'missing_nothing': sum(x.get('missing') == 0 for x in out['runs']),
                      'faithful': sum(bool(x.get('faithful')) for x in out['runs'])}
    # side check: K on law A seed 2 at 300 births, base b300_2
    b = json.loads((C.STUDY / 'out/bases/base_A_s2_b300_2.json').read_text())
    base = [tuple(sorted(k)) for k in b['knots']]
    K = tuple(sorted(b['K']))
    wo = [k for k in base if k != K]
    out['A_s2_b300_2'] = {'K': list(K), 'allowed_on_K_without_K': sorted(map(list, C.allowed(wo, list(K)))),
                          'base_without_K_faithful': C.growth.faithful(wo)}
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'runs'}, indent=1))


if __name__ == '__main__':
    main()
