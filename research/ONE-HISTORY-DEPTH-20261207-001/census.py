"""Read every closing on one history against one earlier prefix.

For a tape (law, seed), a prefix size W and a lower reading (frozen or growing), build the reader on the prefix's
lower with the first W names as originals and feed it every later birth to the end of the tape. Under the growing
reading a later knot wholly on the first W names joins the lower (`Growing.add_lower`); under the frozen reading it
is an upper old write, which the reader never credits since its output must be upper-born.

Run from the repository root under a memory cap, for example:
  prlimit --as=8589934592 -- .venv/bin/python -B research/ONE-HISTORY-DEPTH-20261207-001/census.py --law A --seed 0 --W 200 --reading frozen
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'reader'))
sys.path.insert(0, str(HERE / 'histories'))
from growing import Growing  # noqa: E402
from prefix import reading, tape  # noqa: E402

READER = sha256((HERE / 'reader/closings_snapshot.py').read_bytes()).hexdigest()
KEEP = ('depth', 'nominal_depth', 'free', 'operands', 'held_before', 'width', 'causes', 'word', 'axes')


def census(law, seed, W, mode, limit=None, kmax=13, ratio_stop=None, cap=12, kmax_original=4):
    """Read the births after the prefix in order; stop before the width exceeds ratio_stop·W, or at the tape's end."""
    start, births = tape(law, seed)
    r = reading(start, births, W)
    if r is None:
        return None
    C = Growing(r['lower'], W, kmax=kmax, kmax_original=kmax_original, cap=cap)
    first, base_len = r['first'], r['start_knots']
    events, writes, late, t0 = [], [], 0, perf_counter()
    upper = r['upper'][:limit] if limit else r['upper']
    read = 0
    for i, knot in upper:
        if ratio_stop is not None and max(knot) >= C.n and C.n + 1 > ratio_stop * W:
            break
        read += 1
        if max(knot) < W:
            late += 1
            if mode == 'growing':
                C.add_lower(knot)
                continue
        fresh = max(knot) == C.n
        out = C.write(knot, fresh)
        if out is None:
            continue
        # every old write: births after the prefix, width, names on the prefix, candidates, tried, credited, depth,
        # and the reader's count of candidates failing each condition (not lost, not prime, table, causes)
        f = out.get('fails', {})
        writes.append([i - first + 1, C.n, sum(v < W for v in knot), out.get('candidates', 0), out.get('tried', 0),
                       int(out['credited']), out.get('depth', 0),
                       [f.get('not_lost', 0), f.get('not_prime', 0), f.get('table', 0), f.get('causes', 0)]])
        if out['credited']:
            row = {'tape_birth': i - base_len + 1, 'after_prefix': i - first + 1, 'names': C.n}
            row.update({k: (sorted(out[k]) if isinstance(out[k], (set, frozenset)) else out[k]) for k in KEEP if k in out})
            row['operands'] = list(out['operands'])
            row['late_causes'] = out.get('late_causes', [])
            row['cause_bound'] = len(out['causes']).bit_length() - 1
            events.append(row)
    return {'law': law, 'seed': seed, 'W': W, 'reading': mode, 'reader_sha256': READER, 'kmax': kmax, 'cap': cap,
            'kmax_original': kmax_original, 'ratio_stop': ratio_stop,
            'prefix_tape_birth': first - base_len + 1, 'lower_knots': len(r['lower']), 'births_read': read,
            'late_writes': late, 'tape_births': len(births), 'final_names': C.n, 'final_ratio': round(C.n / W, 3),
            'seconds': round(perf_counter() - t0, 1), 'old_writes': writes, 'closings': events}


def main():
    p = ArgumentParser()
    p.add_argument('--law', required=True)
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--W', type=int, required=True)
    p.add_argument('--reading', choices=('frozen', 'growing'), required=True)
    p.add_argument('--limit', type=int)
    p.add_argument('--kmax', type=int, default=13)
    p.add_argument('--ratio-stop', type=float)
    a = p.parse_args()
    out = census(a.law, a.seed, a.W, a.reading, a.limit, a.kmax, a.ratio_stop)
    path = HERE / 'runs' / f'{a.law}_s{a.seed}_W{a.W}_{a.reading}{"_k" + str(a.kmax) if a.kmax != 13 else ""}{"_l" + str(a.limit) if a.limit else ""}.json.gz'
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    depths = [e['depth'] for e in out['closings']]
    print(a.law, a.seed, a.W, a.reading, out['births_read'], len(depths), max(depths, default=0), out['seconds'], flush=True)


if __name__ == '__main__':
    main()
