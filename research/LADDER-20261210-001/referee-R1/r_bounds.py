"""Referee R1: machine checks for the bounds (the proofs are by hand, in the report).
 (1) L1's count: the courses {s + m d} of a direction d meeting a W x W window number at most (|d_i| + |d_j|) W.
 (2) L1 and L3 on random media of the class (closure on a region; a declared generator with a stated seed):
     - every course holds at most one start;
     - if every start-making firing has an input on a seeded stream (a stream holding a seed block), then a
       non-seeded stream not on the index line of a seeded stream has at most (#seeded streams) x (#meetings)
       children, and the number of streams with more children than that stays bounded as the region grows;
     - in media where some start-making firing has two non-seeded inputs, how many streams have many children.
Usage: r_bounds.py N_MEDIA SEED"""
import json, sys, random, math
from collections import defaultdict
from rmed import Closure

def course_count(d, W):
    a, b = d
    g = math.gcd(abs(a), abs(b))
    seen = set()
    for i in range(W):
        for j in range(W):
            # walk back to a canonical representative far out: label = (b' i - a' j, position mod g along d)
            ap, bp = a // g, b // g
            lam = bp * i - ap * j
            # position along the primitive direction: solve (i, j) = base(lam) + t (ap, bp); t mod g labels the course
            t = (i * ap + j * bp)  # projection; t determined up to the line, residue of t / (ap^2 + bp^2) mod g
            nrm = ap * ap + bp * bp
            seen.add((lam, (t // nrm) % g if nrm else 0, t % nrm if g > 1 else 0))
    return len(seen)

def course_count_brute(d, W):
    di, dj = d
    lab = {}
    n = 0
    pts = [(i, j) for i in range(W) for j in range(W)]
    rep = {}
    for (i, j) in pts:
        # canonical: step back along d while still in a big box, then label by the first point
        ii, jj = i, j
        while -4 * W <= ii - di < 5 * W and -4 * W <= jj - dj < 5 * W:
            ii, jj = ii - di, jj - dj
        rep[(ii, jj)] = 1
    return len(rep)

def random_medium(rng, dense=False):
    nk = rng.randint(3, 6)
    kinds = 'ABCDEF'[:nk]
    span = 1 if dense else 2
    dirs = {}
    for T in kinds:
        while True:
            d = (rng.randint(-span, span), rng.randint(-span, span))
            if d != (0, 0): break
        dirs[T] = d
    meets = set()
    for _ in range(rng.randint(3, 6) if dense else rng.randint(2, 4)):
        a, b = rng.sample(kinds, 2); c = rng.choice(kinds)
        meets.add((a, b, c))
    box = 5 if dense else 8
    seeds = list({(rng.choice(kinds), rng.randint(0, box - 1), rng.randint(0, box - 1))
                  for _ in range(rng.randint(4, 8) if dense else rng.randint(2, 5))})
    return dict(dirs=dirs, meets=sorted(meets), middle=[], seeds=seeds)

def analyse(med, R):
    C = Closure(med, -R, R, -R, R)
    dirs = med['dirs']
    seedset = {tuple(s) for s in med['seeds']}
    # courses: label a block by its stream's walk-back representative inside the region
    def course(T, i, j):
        di, dj = dirs[T]
        while C.inside(i - di, j - dj): i, j = i - di, j - dj
        return (T, i, j)
    per_course = defaultdict(int)
    starts = []
    for T in C.kinds:
        for (i, j) in C.starts(T):
            per_course[course(T, i, j)] += 1; starts.append((T, i, j))
    max_pc = max(per_course.values()) if per_course else 0
    # seeded streams: streams holding a seed block
    def sid(T, i, j):
        return C.stream_start(T, i, j)[:3]
    seeded = {sid(T, i, j) for (T, i, j) in seedset if C.has(T, i, j)}
    children = defaultdict(set); two_made = 0; nfire = 0
    for (T, i, j) in starts:
        if (T, i, j) in seedset: continue
        f = C.firings_at(T, i, j)
        for a, b in f:
            nfire += 1
            sa, sb = sid(a, i, j), sid(b, i, j)
            if sa not in seeded and sb not in seeded: two_made += 1
            children[sa].add((T, i, j)); children[sb].add((T, i, j))
    # index lines of seeded streams (as sets of the region's indices)
    def line_key(T, i, j):
        di, dj = dirs[T]; g = math.gcd(abs(di), abs(dj)); a, b = di // g, dj // g
        if a < 0 or (a == 0 and b < 0): a, b = -a, -b
        return (a, b, b * i - a * j)
    seeded_lines = {line_key(*s) for s in seeded}
    cap = max(1, len(seeded)) * len(med['meets'])
    viol = []
    for s, ch in children.items():
        if s in seeded: continue
        if line_key(*s) in seeded_lines: continue
        if len(ch) > cap: viol.append((s, len(ch)))
    many = sum(1 for s, ch in children.items() if len(ch) > cap)
    return {'max_starts_per_course': max_pc, 'two_made_firings': two_made, 'firings': nfire,
            'n_seeded_streams': len(seeded), 'cap': cap, 'violations': viol[:3], 'streams_over_cap': many,
            'n_starts': len(starts)}

def main(N, seed):
    out = {'course_count': []}
    for d in [(1, 0), (0, 1), (1, 1), (1, -1), (-1, 1), (2, 0), (2, 1), (2, -2), (1, 2), (-2, 1)]:
        for W in (5, 9, 16):
            c = course_count_brute(d, W)
            out['course_count'].append((d, W, c, (abs(d[0]) + abs(d[1])) * W, c <= (abs(d[0]) + abs(d[1])) * W))
    rng = random.Random(seed)
    rows = []
    for n in range(N):
        med = random_medium(rng, dense=(n % 2 == 1))
        a = analyse(med, 24); b = analyse(med, 48)
        rows.append({'n': n, 'med': med, 'R24': a, 'R48': b})
    hyp = [r for r in rows if r['R48']['two_made_firings'] == 0 and r['R48']['firings'] > 0]
    out['n_media'] = N; out['seed'] = seed
    out['L1_max_starts_per_course'] = max(max(r['R24']['max_starts_per_course'], r['R48']['max_starts_per_course']) for r in rows)
    out['L3_hypothesis_media'] = len(hyp)
    out['L3_violations'] = [(r['n'], r['R48']['violations']) for r in hyp if r['R48']['violations']][:5]
    out['L3_streams_over_cap_grow'] = [(r['n'], r['R24']['streams_over_cap'], r['R48']['streams_over_cap']) for r in hyp
                                       if r['R48']['streams_over_cap'] > r['R24']['streams_over_cap']][:10]
    out['L3_max_streams_over_cap'] = max([r['R48']['streams_over_cap'] for r in hyp] or [0])
    other = [r for r in rows if r['R48']['two_made_firings'] > 0]
    out['two_made_media'] = len(other)
    out['two_made_streams_over_cap_grow'] = sum(1 for r in other if r['R48']['streams_over_cap'] > r['R24']['streams_over_cap'])
    out['no_firing_media'] = sum(1 for r in rows if r['R48']['firings'] == 0)
    return out

if __name__ == '__main__':
    r = main(int(sys.argv[1]), int(sys.argv[2]))
    json.dump(r, open(f'out/bounds_{sys.argv[1]}_{sys.argv[2]}.json', 'w'), indent=1)
    print(json.dumps(r)[:3000])
