"""Join two of a tape's own credited depth-one outputs by hand and ask whether the frozen reader credits depth two.

Replay a stored A461 tape with the frozen closing reader up to a cut. Among the tape's own credited
depth-one outputs, list the pairs (y1, y2) whose kept depth-one supports agree on one bit with disjoint
upper and lower knots and at most 13 measured originals. For a seeded sample of such pairs, add a fresh
h on a held pair (p, y1) that the whole-stage gate admits, then offer the old write N(y1, h, y2), the
archived join pattern. Record whether the gate admits it, whether the reader credits it and at what depth,
and an independent exact check on the panel S + h of the chosen supports (own solver on the literal stage):
full before, exactly the word and its complement lost after, and each side's lower knots returning it.
Run from the repository root:
  prlimit --as=4294967296 -- .venv/bin/python -B research/OWN-OUTPUT-JOINS-20261208-001/own_joins.py TAPE.json --cut 1500 --pairs 20 --seed 1 OUT.json
"""
from argparse import ArgumentParser
from pathlib import Path
import json
import random
import sys
import time

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/RUNNING-CLOSINGS-20261207-001/reader'))
sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
from closings import Census, merge   # noqa: E402
import growth                         # noqa: E402


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def nae(knots):
    out = []
    for a, b, c in knots:
        out += [[a + 1, b + 1, c + 1], [-(a + 1), -(b + 1), -(c + 1)]]
    return out


def exact_check(knots_before, join, word, lows_by_side, base_n):
    """Independent check with a fresh solver on the literal stage."""
    after = knots_before + [join]
    names = [abs(x) - 1 for x in word]
    target = tuple(x > 0 for x in word)
    comp = tuple(not t for t in target)
    with Solver(name='m22', bootstrap_with=nae(knots_before)) as pre, Solver(name='m22', bootstrap_with=nae(after)) as post:
        for m in range(1 << len(names)):
            bits = tuple(bool(m >> i & 1) for i in range(len(names)))
            w = [lit(v, b) for v, b in zip(names, bits)]
            if not pre.solve(assumptions=w):
                return {'passes': False, 'failed': 'not_full_before'}
            lost = not post.solve(assumptions=w)
            if lost != (bits == target or bits == comp):
                return {'passes': False, 'failed': 'other_words_lost' if lost else 'word_not_lost'}
    returning = []
    for side in lows_by_side:
        r = []
        for k in sorted(side):
            dropped = [kn for i, kn in enumerate(after) if i != k]
            with Solver(name='m22', bootstrap_with=nae(dropped)) as s:
                if s.solve(assumptions=list(word)):
                    r.append(k)
        returning.append(r)
    ok = all(len(r) >= 2 for r in returning) and len(set(returning[0]) | set(returning[1])) >= 4
    return {'passes': ok, 'failed': None if ok else 'causes', 'returning': returning}


def main():
    p = ArgumentParser()
    p.add_argument('tape'); p.add_argument('out')
    p.add_argument('--cut', type=int, required=True)
    p.add_argument('--pairs', type=int, default=20)
    p.add_argument('--seed', type=int, default=1)
    a = p.parse_args()
    t0 = time.time()
    d = json.loads(Path(a.tape).read_text())
    from sim import lower
    V = d['lower']
    base = [tuple(sorted(k)) for k in (d.get('base') or lower(V))]
    acc = [(tuple(t), k == 'fresh') for t, k in d['accepted']][:a.cut]
    C = Census(base, V)
    outputs = {}
    for i, (knot, fresh) in enumerate(acc, 1):
        r = C.write(knot, fresh)
        if r and r['credited'] and r['depth'] == 1:
            outputs[r['free']] = i
    replay_s = round(time.time() - t0, 1)
    knots = base + list(C.upper)
    held = set()
    for x, y, z in knots:
        held |= {(x, y), (x, z), (y, z)}
    # candidate pairs of own outputs with compatible separate depth-one supports
    cands = []
    ys = sorted(outputs)
    for i, y1 in enumerate(ys):
        for y2 in ys[i + 1:]:
            for v in (0, 1):
                found = None
                for s1 in C.sup[(y1, v)].values():
                    if s1.depth < 1:
                        continue
                    for s2 in C.sup[(y2, v)].values():
                        if s2.depth < 1 or s1.up & s2.up or s1.low & s2.low:
                            continue
                        S = merge(s1, s2, C.kmax)
                        if S is not None:
                            found = (s1, s2, S)
                            break
                    if found:
                        break
                if found:
                    cands.append((y1, y2, v, found))
                    break
    rng = random.Random(a.seed)
    # half the sample among pairs of outputs both made in the last 150 births before the cut, half among all
    recent = [c for c in cands if min(outputs[c[0]], outputs[c[1]]) > a.cut - 150]
    k = min(a.pairs // 2, len(recent))
    first = rng.sample(recent, k)
    rest = [c for c in cands if c not in first]
    sample = first + rng.sample(rest, min(a.pairs - k, len(rest)))
    rows = []
    for y1, y2, v, (s1, s2, S) in sample:
        row = {'y1': y1, 'y2': y2, 'born': [outputs[y1], outputs[y2]], 'v': v, 'S': sorted(S),
               'recent': min(outputs[y1], outputs[y2]) > a.cut - 150}
        nbrs = sorted({q for pr in held if y1 in pr for q in pr if q != y1})
        rng.shuffle(nbrs)
        made = None
        for q in nbrs[:12]:
            h = C.n
            fresh = tuple(sorted((q, y1, h)))
            if not growth.faithful(knots + [fresh]):
                continue
            join = tuple(sorted((y1, h, y2)))
            legal = growth.faithful(knots + [fresh, join])
            made = (q, h, fresh, join, legal)
            break
        if made is None:
            row['status'] = 'no_admitted_fresh_preparation'
            rows.append(row); continue
        q, h, fresh, join, legal = made
        C.write(fresh, True)
        knots = knots + [fresh]
        held |= {(fresh[0], fresh[1]), (fresh[0], fresh[2]), (fresh[1], fresh[2])}
        row.update(p=q, h=h, join=list(join), gate_admits=bool(legal))
        r = C.probe(join)
        row.update(reader_credited=r['credited'], reader_depth=r.get('depth'), reader_fails=r.get('fails'),
                   reader_axes=r.get('axes'))
        word = tuple([lit(o, b) for o, b in sorted(S)] + [lit(h, v)])
        row['independent'] = exact_check(knots, join, word, [s1.low, s2.low], V)
        row['status'] = 'graded'
        rows.append(row)
        print(json.dumps({k: row[k] for k in ('y1', 'y2', 'gate_admits', 'reader_credited', 'reader_depth')}), row['independent']['passes'], flush=True)
    out = {'tape': a.tape, 'cut': a.cut, 'names': C.n, 'outputs': len(outputs), 'candidate_pairs': len(cands),
           'sampled': len(sample), 'seed': a.seed, 'replay_seconds': replay_s, 'seconds': round(time.time() - t0, 1), 'rows': rows}
    Path(a.out).write_text(json.dumps(out, indent=1, default=list) + '\n')
    print(out['names'], out['outputs'], out['candidate_pairs'], out['seconds'])


if __name__ == '__main__':
    main()
