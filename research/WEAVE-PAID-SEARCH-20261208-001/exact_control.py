"""Controls for exact.py: the archived paid depth-two joins (47 originals birth 10, 139 originals birth 10) must meet A, B
and C with some free name; the planting study's two depth-two credits (sample 15 at 100 names, sample 10 at 200), which
fail four-to-three, must meet none with all three.
Run from the repository root: .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/exact_control.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import search  # noqa: E402
from exact import Stage, allowed_patterns, conditions  # noqa: E402


def check(base, n, seq, t):
    upper = list(seq) + [t]
    touched = sorted({v for k in upper for v in k if v < n})
    new = sorted({v for k in upper for v in k if v >= n})
    born, closes = set(), []
    for k in seq:
        if max(k) >= n and max(k) not in born:
            born.add(max(k))
        else:
            closes.append(k)
    st = Stage(touched, new, allowed_patterns(base, touched))
    return {str(f): v for f, v in conditions(st, list(seq), t, closes).items()}, len(touched), len(new), len(closes)


def main():
    import same_payer_replay as old
    cases = []
    for n, src in old.sources().items():
        tape = [tuple(sorted((*p, z))) for p, z, f in src.tape]
        base = [tuple(sorted(k)) for k in src.base]
        res, T, N, C = check(base, n, tape[:9], tape[9])
        cases.append({'case': f'archive {n} birth 10', 'expect': 'some free name meets A, B and C', 'conditions': res,
                      'touched': T, 'new': N, 'closes_before': C,
                      'ok': any(all(v) for v in res.values())})
    for seed, names in ((15, 100), (10, 200)):
        d = json.loads((ROOT / f'research/PLANT-WEAVE-JOIN-20261208-001/plant_s{seed}_n{names}.json').read_text())
        base = search.prefix_at(search.sample(seed), names)
        for r in d['results']:
            c = r.get('credits') and r['credits'][7]
            if c and c['credited'] and c['depth'] == 2:
                seq = [tuple(sorted(k)) for k in r['births']]
                res, T, N, C = check(base, names, seq[:7], seq[7])
                cases.append({'case': f'planted credit sample {seed} at {names}, stretch {r["stretch"]}',
                              'expect': 'no free name meets all three; the credit (free %d) meets B and C' % c['free'],
                              'conditions': res, 'touched': T, 'new': N, 'closes_before': C,
                              'ok': not any(all(v) for v in res.values()) and res[str(c['free'])][1:] == (True, True)})
    for x in cases:
        print(x, flush=True)
    ok = all(x['ok'] for x in cases)
    (HERE / 'exact_control.json').write_text(json.dumps({'passes': ok, 'cases': cases}, indent=1) + '\n')
    print('exact control', 'passed' if ok else 'FAILED')


if __name__ == '__main__':
    main()
