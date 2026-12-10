"""Referee R1, own code: Part 5 (locality by names) on one stored history at 1,200 names, plus extra controls.

W = names 100..115. Arms (each deletes every knot on ten names):
  first10      names 0..9 (LEVEL-LOCAL's arm)
  top10        the ten names with most knots (ties by name)
  top10_out    the ten names with most knots outside 0..9
  late_top10   the ten names with most knots among names >= 200 (born after W)
  block_10_19  names 10..19
  rblock_j     three uniform blocks of ten names outside W (seeded)
and the study's own random control, replayed draw for draw (random.Random(seed).sample(knots, len(kept)), three per
structured arm in the study's order), for the draws listed in RANDOM_DRAWS.
Usage: bits for one history:  loc_ref.py NAME OUT.json [draws]   (draws: how many of the study's three random draws
per arm to replay; default 3)
"""
from collections import Counter
from pathlib import Path
import gzip
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import bits_ref as B  # noqa: E402

STORED = ROOT / 'research/LATE-KINDS-20261209-001/histories'


def load(name):
    h = json.loads(gzip.decompress((STORED / f'{name}.json.gz').read_bytes()))
    return [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]


def prefix(knots, n):
    out, seen = [], set()
    for k in knots:
        if len(seen | set(k)) > n:
            break
        seen |= set(k)
        out.append(k)
    return out


def top(deg, count, allowed):
    return sorted((v for v in deg if allowed(v)), key=lambda v: (-deg[v], v))[:count]


def without(knots, names):
    names = set(names)
    return [k for k in knots if not set(k) & names]


def main():
    name, outp = sys.argv[1], sys.argv[2]
    draws = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    seed = int(name.split('_')[1])
    knots = prefix(load(name), 1200)
    assert len({v for k in knots for v in k}) == 1200
    W = list(range(100, 116))
    deg = Counter(v for k in knots for v in k)
    Wset = set(W)
    rec = {'name': name, 'knots': len(knots)}
    t0 = time.time()
    b, info = B.bits(knots, W)
    rec['full'] = {'bits': b, **info, 'seconds': round(time.time() - t0, 1)}
    arms = {
        'first10': list(range(10)),
        'top10': top(deg, 10, lambda v: True),
        'top10_out': top(deg, 10, lambda v: v >= 10),
        'late_top10': top(deg, 10, lambda v: v >= 200),
        'block_10_19': list(range(10, 20)),
    }
    rr = random.Random(seed * 7 + 1)
    outside = [v for v in range(1200) if v not in Wset]
    for j in range(3):
        arms[f'rblock_{j}'] = sorted(rr.sample(outside, 10))
    for a, names in arms.items():
        t1 = time.time()
        kept = without(knots, names)
        b, info = B.bits(kept, W)
        rec[a] = {'names': names, 'name_knots': [deg[v] for v in names], 'deleted_knots': len(knots) - len(kept),
                  'kept_knots': len(kept), 'bits': b, **info, 'seconds': round(time.time() - t1, 1)}
        print(a, rec[a]['deleted_knots'], round(b, 4), rec[a]['seconds'], flush=True)
    # the study's random control, replayed
    rng = random.Random(seed)
    for a in ('first10', 'top10', 'top10_out'):
        kept_n = rec[a]['kept_knots']
        rb = []
        for j in range(3):
            sample = rng.sample(knots, kept_n)
            if j < draws:
                t1 = time.time()
                b, info = B.bits(sample, W)
                rb.append(b)
                print(a, 'random', j, round(b, 4), round(time.time() - t1, 1), flush=True)
        rec[a]['study_random_bits'] = rb
    rec['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(rec) + '\n')
    print(json.dumps(rec))


if __name__ == '__main__':
    main()
