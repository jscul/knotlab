"""Shared-runner job for the confirmation at 21 and 27 names (fresh sizes and seeds): draws from three sparse starts, a
one-name start and a three-part start on another split type (seeds 4 to 8), read for three-part splits, their number and
switches; the confined three-part ladder for each size type within two of equal parts (seed 4); and the (9,10,11) type at
30 names, the type the pilot draws sat on."""
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CFG = {}


def setup(params):
    CFG.update(params)


def same_split(a, b):
    """Equal up to renaming the parts."""
    m = {}
    for x, y in zip(a, b):
        if m.setdefault(x, y) != y:
            return False
    return len(set(m.values())) == len(m)


def types(n):
    k = n // 3
    return [(k, k, k), (k - 1, k, k + 1), (k - 1, k - 1, k + 2), (k - 2, k + 1, k + 1), (k - 2, k, k + 2)]


STARTS = {4: 'sparse', 5: 'sparse', 6: 'sparse', 7: 'star', 8: 'other'}


def cases():
    for n in (21, 27):
        for seed, start in STARTS.items():
            k = n // 3
            st = start if start != 'other' else f'tri:{k - 2},{k},{k + 2}'
            yield f'draw:{n}:{seed}', {'n': n, 'seed': seed, 'start': st}
        for t in types(n):
            yield f'tri:{n}:{"-".join(map(str, t))}', {'n': n, 'sizes': list(t)}
    yield 'tri:30:9-10-11', {'n': 30, 'sizes': [9, 10, 11]}


def run(case_id, payload):
    files = HERE / 'runs' / 'files'
    files.mkdir(parents=True, exist_ok=True)
    n = payload['n']
    py = [sys.executable, '-B']
    if case_id.startswith('draw'):
        s = payload['seed']
        draw = files / f'draw_{n}_{s}.json'
        subprocess.run(py + [str(HERE / 'draw.py'), str(n), '400000', '8000', str(s), str(draw), payload['start']],
                       check=True, cwd=ROOT, capture_output=True)
        split = files / f'split_{n}_{s}.json'
        subprocess.run(py + [str(HERE / 'three_parts.py'), str(draw), str(split)], check=True, cwd=ROOT, capture_output=True)
        mult = files / f'mult_{n}_{s}.json'
        subprocess.run(py + [str(HERE / 'splits_count.py'), str(draw), str(mult)], check=True, cwd=ROOT, capture_output=True)
        sp = json.loads(split.read_text())['splits']; mu = json.loads(mult.read_text())['members']
        switches = sum(1 for a, b in zip(sp, sp[1:]) if a['missing_knots'] == 0 and b['missing_knots'] == 0
                       and a['split'] != b['split'] and not same_split(a['split'], b['split']))
        return {'start': payload['start'], 'members': len(sp), 'split_switches': switches, 'exactly_three_part': sum(1 for x in sp if x['missing_knots'] == 0),
                'missing': sorted(x['missing_knots'] for x in sp), 'splits_per_member': [x['splits'] for x in mu if x['splits']],
                'part_sizes': [x['part_sizes'] for x in sp]}
    t = payload['sizes']
    out = files / f'tri_{n}_{"-".join(map(str, t))}.json'
    subprocess.run(py + [str(HERE / 'ladder_tri.py'), str(n), '1000', '60', '50', '40', '4', str(out), ','.join(map(str, t))],
                   check=True, cwd=ROOT, capture_output=True)
    d = json.loads(out.read_text())
    return {k: d[k] for k in ('n', 'part_sizes', 'log2_one_split', 'log2_balanced_splits', 'log2_three_part_upper', 'peak_m')}
