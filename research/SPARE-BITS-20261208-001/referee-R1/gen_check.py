"""Referee R1, item 1: rerun the knob generator as a black box and compare with the stored tapes.

The generator (gen_knob.py, and through it growth.py) is only run as a subprocess; nothing of the authors' is imported.
For every stored knob tape (4 arms x 32 seeds, 400 births) the generator is rerun with the same lower, arm, chance and
seed, and the accepted knots, kinds and result counters are compared. The 9/10 rerun is compared with the stored open
seed-9 tape of the missing-cells study (300 births). Separately, from the stored tapes alone: every tape is the open
arm, no offer is refused for a rule, the base is the lower, kinds agree with the names present, names arrive in order,
and the tapes do hold knots that A468 (all three names originals) and A469 (an original of each constituent, other
than 4) would refuse, so neither rule acted.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SPARE-BITS-20261208-001/referee-R1/gen_check.py SCRATCH_DIR
"""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import glob
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
STUDY = ROOT / 'research/SPARE-BITS-20261208-001'
HERE = STUDY / 'referee-R1'
GEN = STUDY / 'gen_knob.py'
PY = str(ROOT / '.venv/bin/python')


def rerun(lower, chance, seed, births, out):
    cmd = ['prlimit', '--as=4294967296', '--', PY, '-B', str(GEN), '--lower', str(lower), '--arm', 'open',
           '--chance', str(chance), '--seed', str(seed), '--births', str(births), str(out)]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    return json.loads(Path(out).read_text())


def static_checks(t, name):
    """Checks on a stored tape that need no generator."""
    V = t['lower']
    base = [tuple(k) for k in t['base']]
    problems = []
    if {v for k in base for v in k} != set(range(V)):
        problems.append('base names are not 0..V-1')
    n = V
    held = set(tuple(sorted(k)) for k in base)
    all_orig = span = fresh = 0
    for i, (k, kind) in enumerate(t['accepted'], 1):
        k = tuple(sorted(k))
        if len(set(k)) != 3:
            problems.append(f'birth {i}: repeated name')
        if k in held:
            problems.append(f'birth {i}: knot already held')
        held.add(k)
        new = [v for v in k if v >= n]
        want = 'fresh' if new else 'old'
        if kind != want:
            problems.append(f'birth {i}: kind {kind} but names present say {want}')
        if new and new != [n]:
            problems.append(f'birth {i}: fresh name out of order {new} vs {n}')
        if new:
            fresh += 1
            n += 1
        if max(k) < V:
            all_orig += 1
        A = set(range(47)) - {4}
        B = set(range(48, 94))
        if V == 94 and any(v in A for v in k) and any(v in B for v in k):
            span += 1
    return {'problems': problems[:5], 'n_problems': len(problems), 'knots_on_originals': all_orig,
            'span_knots': span, 'fresh': fresh, 'final_names': n}


def main():
    scratch = Path(sys.argv[1])
    scratch.mkdir(parents=True, exist_ok=True)
    out = {'per_arm': {}, 'rep9': None, 'mismatches': []}
    jobs = []
    for f in sorted(glob.glob(str(STUDY / 'tapes/*.json'))):
        t = json.loads(Path(f).read_text())
        jobs.append((Path(f).stem, t))
    arms = defaultdict(lambda: {'tapes': 0, 'identical': 0, 'result_identical': 0, 'refused_offers': Counter(),
                                'arm': Counter(), 'static_problems': 0, 'knots_on_originals': [], 'span_knots': [],
                                'fresh_share_of_nonrepeat_offers': []})

    def one(job):
        name, t = job
        r = rerun(t['lower'], t['chance'], t['seed'], t['births'], scratch / f'{name}.json')
        return name, t, r
    with ThreadPoolExecutor(max_workers=2) as ex:
        results = list(ex.map(one, jobs))
    for name, t, r in results:
        key = name.rsplit('_s', 1)[0]
        a = arms[key]
        a['tapes'] += 1
        same = r['accepted'] == t['accepted'] and r['base'] == t['base']
        a['identical'] += same
        res_t = {k: v for k, v in t['result'].items() if k != 'seconds'}
        res_r = {k: v for k, v in r['result'].items() if k != 'seconds'}
        a['result_identical'] += res_t == res_r
        if not same or res_t != res_r:
            out['mismatches'].append(name)
        a['refused_offers'][t['refused_offers']] += 1
        a['arm'][t['arm']] += 1
        s = static_checks(t, name)
        a['static_problems'] += s['n_problems']
        a['knots_on_originals'].append(s['knots_on_originals'])
        a['span_knots'].append(s['span_knots'])
        res = t['result']
        a['fresh_share_of_nonrepeat_offers'].append(s['fresh'] / (res['raw_offers'] - res['repeat_offers']))
        assert s['final_names'] == res['final_names'], name
    for k, a in sorted(arms.items()):
        fs = a.pop('fresh_share_of_nonrepeat_offers')
        ko = a['knots_on_originals']
        sp = a['span_knots']
        out['per_arm'][k] = {**{kk: (dict(v) if isinstance(v, Counter) else v) for kk, v in a.items()
                                if kk not in ('knots_on_originals', 'span_knots')},
                             'knots_on_originals_min_max_mean': [min(ko), max(ko), round(sum(ko) / len(ko), 1)],
                             'span_knots_min_max': [min(sp), max(sp)],
                             'fresh_births_per_nonrepeat_offer_mean': round(sum(fs) / len(fs), 4)}
    # the 9/10 rerun of the stored open seed-9 tape of the missing-cells study
    stored = json.loads((ROOT / 'research/MISSING-CELLS-20261208-001/tapes/l94_open_s9.json').read_text())
    r = rerun(94, 0.9, 9, stored['births'], scratch / 'rep9_referee.json')
    out['rep9'] = {'stored_births': stored['births'], 'stored_arm': stored['arm'], 'stored_chance': stored.get('chance'),
                   'accepted_identical': r['accepted'] == stored['accepted'], 'base_identical': r['base'] == stored['base'],
                   'result_identical': {k: v for k, v in r['result'].items() if k != 'seconds'}
                   == {k: v for k, v in stored['result'].items() if k != 'seconds'}}
    (HERE / 'gen_check.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
