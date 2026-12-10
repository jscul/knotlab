"""Referee R1: rung 3 on the endless medium, read through a region large enough that every rival and every
derivation of a block in the W x W window lies inside it.  Checks:
 (a) the made set on the region equals the hand description (H, D, V at 2^n, R, P, Q, E at 1+3k, L, Z from firings);
 (b) every course holds at most one start (L1 on this medium);
 (c) the Z claim: Z starts at (2^n, 1+3k) iff n >= 1 and k < 2^n, for every (n, k) in the window; no other Z starts;
 (d) children per stream inside the window; levels read by growth.
Usage: r_zclaim.py W [margin]"""
import json, sys, time
from collections import defaultdict
from rmed import MEDIA, Closure

def hand_sets(i0, i1, j0, j1):
    """the made set written by hand (proof.md), clipped to the region"""
    inside = lambda i, j: i0 <= i < i1 and j0 <= j < j1
    S = defaultdict(set)
    for i in range(0, i1): S['H'].add((i, 0))
    for t in range(0, i1): S['D'].add((t, t))
    pows = [2 ** n for n in range(0, 40) if 2 ** n < i1]
    for a in pows:
        for j in range(0, j1): S['V'].add((a, j))
        for t in range(0, i1 - a): S['R'].add((a + t, a - t))
    for j in range(1, j1): S['P'].add((2, j)); S['Q'].add((5, j))
    ks = range(0, (j1 - 1) // 3 + 1)
    for k in ks:
        for i in range(2, i1): S['E'].add((i, 1 + 3 * k))
        for t in range(0, 5 - i0 + 1): S['L'].add((5 - t, 1 + 3 * k + t))
    # Z: on the course c = i + j, made at every i up to the largest firing i on it
    top = {}
    for a in pows:
        if a < 2: continue
        for k in ks:
            c = a + 1 + 3 * k
            top[c] = max(top.get(c, -10**9), a)
    for c, a in top.items():
        for i in range(i0, a + 1): S['Z'].add((i, c - i))
    return {T: {b for b in v if inside(*b)} for T, v in S.items()}

def main(W, margin=8):
    t0 = time.time()
    med = MEDIA['rung3']
    i0, i1, j0, j1 = -margin, 2 * W + margin, -margin, W + margin
    C = Closure(med, i0, i1, j0, j1)
    out = {'W': W, 'region': [i0, i1, j0, j1], 't_closure': round(time.time() - t0, 1)}
    # (a) made set against the hand description, on the whole region
    hs = hand_sets(i0, i1, j0, j1)
    diff = {}
    for T in C.kinds:
        got = set(C.blocks(T)); want = hs.get(T, set())
        diff[T] = {'made': len(got), 'missing': len(want - got), 'extra': len(got - want),
                   'eg_missing': sorted(want - got)[:3], 'eg_extra': sorted(got - want)[:3]}
    out['hand_vs_closure'] = diff
    # (b) at most one start per course, all kinds
    dirs = med['dirs']
    def course(T, i, j):
        di, dj = dirs[T]
        # canonical course label: the first index of the course reached by stepping back to the region's edge
        while C.inside(i - di, j - dj): i, j = i - di, j - dj
        return (T, i, j)
    per_course = defaultdict(int)
    for T in C.kinds:
        for (i, j) in C.starts(T): per_course[course(T, i, j)] += 1
    out['max_starts_per_course'] = max(per_course.values())
    # (c) the Z claim on the window [0, W)^2
    Zst = set(C.starts('Z'))
    win = lambda i, j: 0 <= i < W and 0 <= j < W
    bad = []; checked = 0
    n = 0
    while 2 ** n < W:
        k = 0
        while 1 + 3 * k < W:
            want = (n >= 1 and k < 2 ** n)
            got = (2 ** n, 1 + 3 * k) in Zst
            checked += 1
            if want != got: bad.append((n, k, want, got))
            k += 1
        n += 1
    others = [s for s in Zst if win(*s) and not (s[0] >= 2 and (s[0] & (s[0] - 1)) == 0 and (s[1] - 1) % 3 == 0)]
    out['z_claim'] = {'checked_pairs': checked, 'failures': bad[:10], 'n_failures': len(bad),
                      'Z_starts_in_window': sum(1 for s in Zst if win(*s)), 'Z_starts_elsewhere_in_window': others[:10]}
    # (d) children per stream in the window (starts in the window resting on a stream)
    seeds = {(T, i, j) for T, i, j in med['seeds']}
    children = defaultdict(set); multi = 0; unexplained = []
    for T in C.kinds:
        for (i, j) in C.starts(T):
            if not win(i, j) or (T, i, j) in seeds: continue
            f = C.firings_at(T, i, j)
            if len(f) == 0: unexplained.append((T, i, j)); continue
            if len(f) > 1: multi += 1
            for a, b in f:
                children[C.stream_start(a, i, j)].add((T, i, j)); children[C.stream_start(b, i, j)].add((T, i, j))
    out['unexplained_nonseeded_starts'] = unexplained[:10]
    out['starts_with_several_firings'] = multi
    cnt = {str(s): len(c) for s, c in children.items()}
    E_children = {k: len(children.get(('E', 2, 1 + 3 * k), ())) for k in (0, 1, 2, 3, 5, 10, 20, 50, 100)}
    out['E_children'] = E_children
    out['E_children_hand'] = {k: sum(1 for n in range(1, 40) if 2 ** n > k and 2 ** n < W and 1 + 3 * k < W)
                              for k in E_children}
    out['P_children'] = len(children.get(('P', 2, 1), ()))
    by_kind = defaultdict(list)
    for s, c in children.items(): by_kind[s[0]].append(len(c))
    out['children_by_parent_kind'] = {T: {'streams': len(v), 'max': max(v), 'sum': sum(v)} for T, v in by_kind.items()}
    out['V_children'] = {n: len(children.get(('V', 2 ** n, 0), ())) for n in range(0, 12) if 2 ** n < W}
    out['all_starts_in_window'] = sum(1 for T in C.kinds for s in C.starts(T) if win(*s))
    out['L1_bound_window'] = sum(abs(d[0]) + abs(d[1]) for d in dirs.values()) * W
    out['t_total'] = round(time.time() - t0, 1)
    return out

if __name__ == '__main__':
    W = int(sys.argv[1]); m = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    r = main(W, m)
    json.dump(r, open(f'out/zclaim_{W}_m{m}.json', 'w'), indent=1)
    print(json.dumps(r))
