"""Controls for exact.conditions2 (C' and E'): the archived paid depth-two joins (47 and 139 originals, birth 10) must meet
A, B, C' and E' with their own free name; the planting study's two depth-two reader credits (prime, separate readings)
must meet E' with the credited free name (computed here directly, since they fail A).
Run from the repository root: .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/exact_control2.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import search  # noqa: E402
from exact import Stage, allowed_patterns, conditions2  # noqa: E402


def stage_for(base, n, upper):
    touched = sorted({v for k in upper for v in k if v < n})
    new = sorted({v for k in upper for v in k if v >= n})
    return Stage(touched, new, allowed_patterns(base, touched))


def e_prime(stage, upper, t, f):
    p, q = [v for v in t if v != f]
    V = stage.table(upper)
    P, Q, F = stage.bit(p), stage.bit(q), stage.bit(f)
    qfix, pfix = ~(V & Q).any(axis=0), ~(V & P).any(axis=0)
    return bool((stage.allowed & qfix & (V & P & ~F).any(axis=0)).any()) and \
        bool((stage.allowed & pfix & (V & Q & ~F).any(axis=0)).any())


def main():
    import same_payer_replay as old
    cases = []
    for n, src in old.sources().items():
        tape = [tuple(sorted((*p, z))) for p, z, _ in src.tape]
        base = [tuple(sorted(k)) for k in src.base]
        st = stage_for(base, n, tape[:10])
        res = conditions2(st, tape[:9], tape[9])
        f = max(tape[9])
        cases.append({'case': f'archive {n} birth 10', 'free': f, 'conditions': {str(k): v for k, v in res.items()},
                      'ok': res[f] == (True, True, True, True)})
    for seed, names in ((15, 100), (10, 200)):
        d = json.loads((ROOT / f'research/PLANT-WEAVE-JOIN-20261208-001/plant_s{seed}_n{names}.json').read_text())
        base = search.prefix_at(search.sample(seed), names)
        for r in d['results']:
            c = r.get('credits') and r['credits'][7]
            if c and c['credited'] and c['depth'] == 2:
                seq = [tuple(sorted(k)) for k in r['births']]
                st = stage_for(base, names, seq)
                e = e_prime(st, seq[:7], seq[7], c['free'])
                cases.append({'case': f'planted credit {seed}/{names}', 'free': c['free'], 'e_prime': e, 'ok': e})
    for x in cases:
        print(x, flush=True)
    ok = all(x['ok'] for x in cases)
    (HERE / 'exact_control2.json').write_text(json.dumps({'passes': ok, 'cases': cases}, indent=1) + '\n')
    print('exact control 2', 'passed' if ok else 'FAILED')


if __name__ == '__main__':
    main()
