"""Referee R1, claim 4: run the frozen reader snapshot (closings_snapshot via growing.Growing) as a black box.

Drives the reader along the tape (base reading from my own loader, rlib) to a checkpoint and probes the named writes;
compares with verified/. Also records the reader's credits along the way, to compare with parts/ (the census) as a
check that the parts files are the reader's credits. This is the only place the author's code runs, as a black box.
Usage: python -B reader_spot.py --law A --seed 6 --W 100 --births 552 --write 174,201,267 [--write ...]
"""
from argparse import ArgumentParser
import gzip
import json
import sys
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/jscul/p-vs-np-contact-first')
sys.path.insert(0, str(HERE))
from rlib import load_tape, base_reading  # noqa: E402

sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/reader'))
from growing import Growing  # noqa: E402  (black box)


def main():
    p = ArgumentParser()
    p.add_argument('--law', default='A')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--W', type=int, required=True)
    p.add_argument('--births', type=int, required=True)
    p.add_argument('--write', action='append', required=True)
    a = p.parse_args()
    start, births, _ = load_tape(a.law, a.seed)
    lower, upper, _ = base_reading(start, births, a.W)
    t0 = perf_counter()
    reader = Growing(lower, a.W)
    credits = []
    for i, k in enumerate(upper[:a.births], 1):
        out = reader.write(k, max(k) == reader.n)
        if out is not None and out['credited']:
            credits.append({'after_prefix': i, 'free': out['free'], 'operands': list(out['operands']),
                            'causes': list(out['causes']), 'word': out['word'], 'axes': list(out['axes']),
                            'depth': out['depth']})
    t1 = perf_counter()
    parts = json.loads(gzip.decompress((HERE.parent / 'parts' / f'{a.law}_s{a.seed}_W{a.W}.json.gz').read_bytes()))
    census = [{k: (list(e[k]) if isinstance(e[k], list) else e[k]) for k in
               ('after_prefix', 'free', 'operands', 'causes', 'word', 'axes', 'depth')}
              for e in parts['closings'] if e['after_prefix'] <= a.births]
    same = credits == census
    probes = []
    for w in a.write:
        t = tuple(sorted(int(x) for x in w.split(',')))
        got = reader.probe(t)
        probes.append({'write': list(t), 'reader': {k: got.get(k) for k in ('credited', 'depth', 'nominal_depth', 'free',
                                                                               'operands')},
                       'reader_extra': {k: got.get(k) for k in ('word', 'axes', 'causes', 'fails')}})
        print(json.dumps(probes[-1]), flush=True)
    ver = json.loads((HERE.parent / 'verified' / f'{a.law}_s{a.seed}_W{a.W}.json').read_text())
    claimed = {tuple(x['write']): {k: x['reader'][k] for k in ('credited', 'depth', 'nominal_depth', 'free', 'operands')}
               for x in ver if x['checkpoint'] == a.births}
    for pr in probes:
        pr['claimed'] = claimed.get(tuple(pr['write']))
        pr['agrees'] = json.loads(json.dumps(pr['claimed'])) == json.loads(json.dumps(pr['reader']))
    out = {'law': a.law, 'seed': a.seed, 'W': a.W, 'births': a.births, 'credits_match_parts_file': same,
           'credits': len(credits), 'census_credits': len(census), 'probes': probes,
           'seconds_reader': round(t1 - t0, 1), 'seconds_total': round(perf_counter() - t0, 1)}
    print(json.dumps(out), flush=True)
    (HERE / f'reader_{a.law}_s{a.seed}_W{a.W}_{a.births}.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
