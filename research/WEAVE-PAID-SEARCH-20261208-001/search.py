"""Search every legal A454 continuation within one stretch of a small base for a paid depth-two close.

Base: a stored weight-one A454 sample cut where its roster first holds N names (N at most 60); its names are the
originals. Window: one stretch of K consecutive selvage names (pairs held once along the selvage). A continuation is a
sequence of A454 births (`accretion.Growth` menu: a fresh name on a pair held once, or a close) each of whose names lies in
the window or was born in the continuation; at most B births. States are deduplicated by their set of written knots up to
renaming the new names (`canonical`), so orders of the same births meet.

Every close reached is graded as the last birth of a depth-two join, with each of its three names as the free name:
  four-to-three (the archived standard's test, readout.py `four_to_three`): some complete original at which, with the free
  name fixed, the two operands take all four values together before the close, and after it exactly the equal pair is
  lost. It is necessary for a paid join. Closes passing it are kept for the remaining checks.
Run from the repository root (outside the shared runner; the archived readout loader imports a module named `job`):
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/search.py --seed 0 --names 60 --stretch 6 --births 10
"""
from argparse import ArgumentParser
from collections import deque
from pathlib import Path
from time import perf_counter
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/ROUGH-WEAVE-20261206-001A'))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/reader'))
sys.path.insert(0, str(ROOT / 'research/OWN-OUTPUT-JOINS-20261208-001'))
from accretion import Growth, triple  # noqa: E402
from growing import Growing  # noqa: E402
from regrade import independent  # noqa: E402
import same_payer_replay  # noqa: E402,F401  (loads the archived readout module)
R = sys.modules['readout']

SAMPLES = ROOT / 'research/ROUGH-WEAVE-20261206-001A/samples'


def sample(seed):
    data = json.loads(gzip.decompress((SAMPLES / f'seed_{seed:02d}.json.gz').read_bytes()))
    return [tuple(k) for k in data['knots']]


def prefix_at(knots, names):
    for i, k in enumerate(knots):
        if max(k) >= names:
            return knots[:i]
    raise ValueError('sample too short')


def windows(g, k):
    """Every set of k consecutive selvage names (a path along pairs held once), up to reversal."""
    seen, out = set(), []

    def walk(path):
        if len(path) == k:
            key = frozenset(path)
            if key not in seen:
                seen.add(key)
                out.append(tuple(path))
            return
        for nxt in sorted(g.singly[path[-1]]):
            if nxt not in path:
                walk(path + [nxt])
    for x in range(len(g.incident)):
        if g.singly[x]:
            walk([x])
    return out


def moves(g, window, base_n):
    allowed = set(window)
    new = len(g.incident)
    out = []
    for t in sorted(g.offered_knots()):
        if all(v in allowed or v >= base_n for v in t if v != new):
            out.append(t)
    return out


def four_to_three_any(base_n, before, after, t):
    """Four-to-three for each choice of free name in the close t (sign 0 suffices: reversing every name preserves it)."""
    passed = []
    for f in t:
        p, q = [v for v in t if v != f]
        if R.four_to_three(base_n, before, after, (p, q), f, 0, {})['passes']:
            passed.append(f)
    return passed


def grade_candidate(base, base_n, seq, t):
    """The reader along the continuation; if it credits the close at depth two, the archived paid checks."""
    reader = Growing(list(base), base_n)
    credits = []
    for k in list(seq) + [t]:
        out = reader.write(k, max(k) == reader.n)
        credits.append(out)
    c = credits[-1]
    rec = {'credited': bool(c and c['credited']), 'depth': c.get('depth') if c else None}
    if not (c and c['credited'] and c['depth'] >= 2):
        return rec
    before, after = list(base) + list(seq), list(base) + list(seq) + [t]
    word, comp = c['word'], c['word'].translate(str.maketrans('01', '10'))
    p, q = c['operands']
    rec.update(word=word, axes=c['axes'], operands=c['operands'], free=c['free'], causes=c['causes'])
    rec['independent'] = independent(before, t, c['axes'], word, c['causes'])['passes']
    rec['sibling'] = all(R.transfer_fixed_original(base_n, before, after, tuple(c['axes']), w, c['free'])['passes']
                         for w in (word, comp))
    rec['four_to_three'] = all(R.four_to_three(base_n, before, after, (p, q), c['free'], int(w[-1]), {})['passes']
                               for w in (word, comp))
    cuts, per_operand = {}, {}
    for op in (p, q):
        per_operand[op] = False
        for bi, cc in enumerate(credits[:-1], 1):
            if cc and cc['credited'] and cc['free'] == op:
                omitted = [k for i, k in enumerate(after) if i != len(base) + bi - 1]
                cuts[bi] = all(R.same_original(base_n, ((before, R.units(c['axes'], w)), (omitted, R.units(c['axes'], w))))
                               is not None for w in (word, comp))
                per_operand[op] |= cuts[bi]
    rec['part_cuts'] = cuts
    # each operand needs one closing whose omission returns the word at a shared complete original
    rec['paid'] = bool(rec['independent'] and rec['sibling'] and rec['four_to_three'] and all(per_operand.values()))
    return rec


def canonical(seq, base_n):
    """A relabelling of the new names that makes orders of the same births meet: each new name is keyed by its birth
    pair's keys (base names key themselves), new names are renumbered in key order (ties keep their order), and the
    knots are rewritten. A bijection fixing the base names, so two continuations with equal keys are the same stage up
    to renaming new names."""
    born = {}
    for k in seq:
        z = max(k)
        if z >= base_n and z not in born:
            born[z] = tuple(v for v in k if v != z)
    key = {}

    def kf(v):
        if v < base_n:
            return (0, v)
        if v not in key:
            a, b = born[v]
            key[v] = (1,) + tuple(sorted((kf(a), kf(b))))
        return key[v]
    order = sorted(born, key=lambda v: (kf(v), v))
    rename = {v: base_n + i for i, v in enumerate(order)}
    return frozenset(tuple(sorted(rename.get(v, v) for v in k)) for k in seq)


def search(base, window, births):
    base_n = max(max(k) for k in base) + 1
    start = perf_counter()
    seen = {frozenset()}   # canonical keys of visited continuations
    graded = {}
    frontier = deque([()])
    states_at = [1]
    closes_graded = 0
    passing = []
    for depth in range(1, births + 1):
        nxt = deque()
        while frontier:
            seq = frontier.popleft()
            first_birth = {}
            for k in seq:
                z = max(k)
                if z >= base_n and z not in first_birth:
                    first_birth[z] = k
            g = Growth.replay(list(base) + list(seq))
            for t in moves(g, window, base_n):
                if t[-1] < len(g.incident):          # an old write: a close
                    key = (frozenset(seq), t)
                    # a depth-two candidate: two of its names upper-born, at least two earlier closes in the continuation
                    closes_before = sum(1 for k in seq if not any(v >= base_n and v == max(k) and k == first_birth.get(v)
                                                                   for v in k))
                    if key not in graded and sum(v >= base_n for v in t) >= 2 and closes_before >= 2:
                        rec = grade_candidate(base, base_n, seq, t)
                        graded[key] = rec
                        closes_graded += 1
                        if rec['credited'] and rec['depth'] and rec['depth'] >= 2:
                            passing.append({'continuation': list(seq), 'close': t, **rec})
                            if rec.get('paid'):
                                print(json.dumps({'PAID': True, 'continuation': list(seq), 'close': t}, default=list), flush=True)
                                return {'base_names': base_n, 'window': list(window), 'births': births,
                                        'states_at_depth': states_at, 'closes_graded': closes_graded,
                                        'depth_two_credits': passing, 'paid_found': True,
                                        'seconds': round(perf_counter() - start, 1)}
                child = seq + (t,)
                ck = canonical(child, base_n)
                if ck not in seen:
                    seen.add(ck)
                    nxt.append(child)
        frontier = nxt
        states_at.append(len(frontier))
        print(json.dumps({'depth': depth, 'states': len(frontier), 'candidates_graded': closes_graded,
                          'depth_two_credits': len(passing), 'seconds': round(perf_counter() - start, 1)}), flush=True)
        if not frontier:
            break
    return {'base_names': base_n, 'window': list(window), 'births': births, 'states_at_depth': states_at,
            'candidates_graded': closes_graded, 'depth_two_credits': passing, 'paid_found': False,
            'seconds': round(perf_counter() - start, 1)}


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--names', type=int, default=60)
    p.add_argument('--stretch', type=int, default=6)
    p.add_argument('--births', type=int, default=10)
    p.add_argument('--window', type=int, default=None, help='index of one window; default all')
    p.add_argument('--list', action='store_true')
    a = p.parse_args()
    base = prefix_at(sample(a.seed), a.names)
    g = Growth.replay(base)
    ws = windows(g, a.stretch)
    if a.list:
        print(len(ws), ws)
        return
    chosen = [ws[a.window]] if a.window is not None else ws
    results = []
    for w in chosen:
        print('window', w, flush=True)
        results.append(search(base, w, a.births))
    tag = f'_w{a.window}' if a.window is not None else ''
    path = HERE / 'runs' / f's{a.seed}_n{a.names}_k{a.stretch}_b{a.births}{tag}.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'seed': a.seed, 'names': a.names, 'stretch': a.stretch, 'births': a.births,
                                'windows': results}, indent=1, default=list) + '\n')
    print('wrote', path.name)


if __name__ == '__main__':
    main()
