"""Shared-runner job: the closing census on every registered (tape, prefix, lower reading, caps) case.

Tapes: law A, the first eight seeds that do not stall (histories/survivors.json); law B, the four stored 47-original
tapes and the 139-original tape. Prefixes W = 24, 47, 100, 200, 400 on law A; 47, 100, 200, 400 on B47; 139, 200, 400
on B139. Each case reads the births after the prefix until the width would exceed 3W (2W for W = 200 and 400; equal
width over prefix), except W = 47 on the frozen lower, read to the tape's end for the long tail.

  main      frozen lower, every tape and prefix, reader caps as given (kmax 13, cap 12, original supports 4)
  growing   growing lower, on A seeds 2 and 6, B47 seed 1 and B139 (A seed 2 and B47 seed 1 in job_scaffold.py)
  caps      frozen, A seed 2, W = 47 and 100: cap 36, and original supports up to 6 originals (job_scaffold.py)
Each case writes runs/<case>.json.gz and returns its summary.
"""
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
STOP = 3.0


def tapes():
    survivors = json.loads((HERE / 'histories/survivors.json').read_text())['first_eight']
    out = [('A', s, (24, 47, 100, 200, 400)) for s in survivors]
    out += [('B47', s, (47, 100, 200, 400)) for s in (1, 2, 3, 4)]
    out += [('B139', 1, (139, 200, 400))]
    return out


def case(law, seed, W, reading='frozen', cap=12, kmax_original=4):
    stop = None if W == 47 and reading == 'frozen' and cap == 12 and kmax_original == 4 else STOP if W < 200 else 2.0
    name = f'{law}_s{seed}_W{W}_{reading}' + (f'_cap{cap}' if cap != 12 else '') + \
        (f'_ko{kmax_original}' if kmax_original != 4 else '')
    return name, {'law': law, 'seed': seed, 'W': W, 'reading': reading, 'cap': cap, 'kmax_original': kmax_original,
                  'ratio_stop': stop}


def cases():
    """The main cases, then the growing lower on A seed 6 and B139 (run if time allows; the other scaffold cases are
    in job_scaffold.py, run beside this unit)."""
    for law, seed, ws in tapes():
        for W in ws:
            yield case(law, seed, W)
    for law, seed, ws in tapes():
        if (law, seed) in (('A', 6), ('B139', 1)):
            for W in ws:
                yield case(law, seed, W, 'growing')


def run(case_id, payload):
    from census import census
    out = census(payload['law'], payload['seed'], payload['W'], payload['reading'], ratio_stop=payload['ratio_stop'],
                 cap=payload['cap'], kmax_original=payload['kmax_original'])
    path = HERE / 'runs' / f'{case_id}.json.gz'
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    ev = out['closings']
    return {'file': path.name, 'births_read': out['births_read'], 'final_ratio': out['final_ratio'],
            'old_writes': len(out['old_writes']), 'credited': len(ev),
            'greatest_depth': max((e['depth'] for e in ev), default=0), 'seconds': out['seconds']}
