"""Condition D on the exact search's survivors: can the two operands be forced by separate upper knots?

The reader credits a closing only when the supports of its two operands use disjoint sets of upper knots
(closings_snapshot.py line 207: "two separate parts: no shared upper or lower knot"), so every close `search.py` grades
paid meets this, relaxed to the stretch's patterns:
  D. an allowed pattern meeting B (every state has p = q = s and f takes both values) at which some set U of the upper
     knots before the close forces p = s on its own and the remaining upper knots force q = s on their own [a support's
     derivation is sound and uses only its own upper knots and lower knots, which the complete original satisfies; forcing
     only grows with more knots, so the complement of U is the largest choice for q].
A survivor of A, B and C that fails D for each of its free names cannot be paid under `search.py`, for any reader order.
Run from the repository root (after the exact search; `--dir exact2 --out separate2.json` for its second version, whose
survivors also carry E', and a row then passes when one free name meets D and E'):
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/separate.py
"""
from itertools import combinations
from pathlib import Path
import json
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from search import Growth, sample, prefix_at, windows  # noqa: E402
from exact import Stage, allowed_patterns  # noqa: E402


def condition_d(stage, upper, t, f):
    p, q = [v for v in t if v != f]
    V = stage.table(upper)
    P, Q, F = stage.bit(p), stage.bit(q), stage.bit(f)
    same = ~(V & (P | Q)).any(axis=0)
    b_patterns = stage.allowed & same & (V & ~F).any(axis=0) & (V & F).any(axis=0)
    if not b_patterns.any():
        return False
    n = len(upper)
    for r in range(1, n):
        for U in combinations(range(n), r):
            inside = [upper[i] for i in U]
            if not any(p in k for k in inside):
                continue
            Vu = stage.table(inside)
            forced_p = ~(Vu & P).any(axis=0)
            ok = b_patterns & forced_p
            if not ok.any():
                continue
            rest = [upper[i] for i in range(n) if i not in U]
            if not any(q in k for k in rest):
                continue
            Vr = stage.table(rest)
            if (ok & ~(Vr & Q).any(axis=0)).any():
                return True
    return False


def control():
    """The archived paid joins and the planting study's two reader credits must meet D with their own free name."""
    sys.path.insert(0, str(HERE.parents[1] / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
    import same_payer_replay as old
    cases = []

    def one(name, base, n, seq, t, f):
        upper = list(seq)
        touched = sorted({v for k in upper + [t] for v in k if v < n})
        new = sorted({v for k in upper + [t] for v in k if v >= n})
        stage = Stage(touched, new, allowed_patterns(base, touched))
        cases.append({'case': name, 'free': f, 'd': condition_d(stage, upper, t, f)})
        print(cases[-1], flush=True)
    for n, src in old.sources().items():
        tape = [tuple(sorted((*p, z))) for p, z, _ in src.tape]
        one(f'archive {n} birth 10', [tuple(sorted(k)) for k in src.base], n, tape[:9], tape[9], max(tape[9]))
    for seed, names in ((15, 100), (10, 200)):
        d = json.loads((HERE.parents[1] / f'research/PLANT-WEAVE-JOIN-20261208-001/plant_s{seed}_n{names}.json').read_text())
        base = prefix_at(sample(seed), names)
        for r in d['results']:
            c = r.get('credits') and r['credits'][7]
            if c and c['credited'] and c['depth'] == 2:
                seq = [tuple(sorted(k)) for k in r['births']]
                one(f'planted credit {seed}/{names}', base, names, seq[:7], seq[7], c['free'])
    ok = all(c['d'] for c in cases)
    (HERE / 'separate_control.json').write_text(json.dumps({'passes': ok, 'cases': cases}, indent=1) + '\n')
    print('separate control', 'passed' if ok else 'FAILED')


def main():
    if '--control' in sys.argv:
        return control()
    args = sys.argv[1:]
    src = args[args.index('--dir') + 1] if '--dir' in args else 'exact'
    dst = args[args.index('--out') + 1] if '--out' in args else 'separate.json'
    out, cache = [], {}
    for path in sorted((HERE / src).glob('log_s*_b*_w*.txt')):
        seed, births, w = map(int, re.match(r'log_s(\d+)_b(\d+)_w(\d+)\.txt', path.name).groups())
        for line in path.read_text().splitlines():
            if not line.startswith('{"SURVIVOR"'):
                continue
            d = json.loads(line)
            if seed not in cache:
                base = prefix_at(sample(seed), 60)
                cache[seed] = (base, windows(Growth.replay(base), 6))
            base, ws = cache[seed]
            window = ws[w]
            seq, t = [tuple(k) for k in d['continuation']], tuple(d['close'])
            born = []
            for k in seq:
                if max(k) >= 60 and max(k) not in born:
                    born.append(max(k))
            key = (seed, w)
            if key not in cache:
                cache[key] = allowed_patterns(base, list(window))
            stage = Stage(window, born, cache[key])
            res = {f: condition_d(stage, seq, t, f) for f in d['free']}
            e = d.get('e')
            out.append({'seed': seed, 'births_bound': births, 'window': w, 'continuation': seq, 'close': t,
                        'free_d': res, 'passes_d': any(res.values())})
            if e is not None:
                out[-1]['free_e'] = e
                out[-1]['passes_de'] = any(res[f] and e[str(f)] for f in res)
            if out[-1]['passes_d']:
                print(json.dumps({'PASSES_D': True, **out[-1]}, default=str), flush=True)
    summary = {'survivors': len(out), 'pass_d': sum(r['passes_d'] for r in out)}
    if out and 'passes_de' in out[0]:
        summary['pass_e'] = sum(any(r['free_e'].values()) for r in out)
        summary['pass_d_and_e'] = sum(r['passes_de'] for r in out)
    (HERE / dst).write_text(json.dumps({'summary': summary, 'rows': out}, indent=1, default=str) + '\n')
    print(summary)


if __name__ == '__main__':
    main()
