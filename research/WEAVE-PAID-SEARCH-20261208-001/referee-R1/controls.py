"""Referee R1, claim 5: the archived paid joins and the planting study's depth-two reader credits, graded with the
referee's own tables (ref_lib.conds, with D). The archive's base and tape were extracted once with the study's loader
(same_payer_replay.sources, used as a black box) into a JSON file given as the first argument.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/controls.py ARCHIVE.json
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ref_lib import ROOT, load_base, allowed_patterns, Table, conds  # noqa: E402


def grade(base, n, upper, t):
    upper = [tuple(sorted(k)) for k in upper]
    t = tuple(sorted(t))
    touched = sorted({v for k in upper + [t] for v in k if v < n})
    new = sorted({v for k in upper for v in k if v >= n})
    assert all(v in new for v in t if v >= n)
    tab = Table(touched, new, allowed_patterns(base, touched))
    res = conds(tab, upper, t, want_d=True)
    return {'touched': touched, 'new': new, 'allowed_patterns': int(tab.allowed.sum()),
            'by_free': {str(f): r for f, r in res.items()}}


def main():
    arch = json.loads(Path(sys.argv[1]).read_text())
    out = []
    for n, src in arch.items():
        n = int(n)
        base = [tuple(k) for k in src['base']]
        assert max(max(k) for k in base) < n
        tape = [tuple(k) for k in src['tape']]
        g = grade(base, n, tape[:9], tape[9])
        out.append({'case': f'archive {n} originals, birth 10', 'close': tape[9], 'expected_free': max(tape[9]), **g})
    for seed, names in ((15, 100), (10, 200)):
        d = json.loads((ROOT / f'research/PLANT-WEAVE-JOIN-20261208-001/plant_s{seed}_n{names}.json').read_text())
        base = load_base(seed, names)
        for r in d['results']:
            c = r.get('credits') and r['credits'][7]
            if c and c['credited'] and c['depth'] == 2:
                seq = [tuple(sorted(k)) for k in r['births']]
                g = grade(base, names, seq[:7], seq[7])
                out.append({'case': f'planted credit sample {seed} at {names}', 'close': seq[7],
                            'expected_free': c['free'], **g})
    for o in out:
        print(o['case'], o['close'], 'free', o['expected_free'], o['by_free'])
    (HERE / 'controls.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
