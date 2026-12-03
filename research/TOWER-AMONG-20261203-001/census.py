"""census.py: every single chord (a knot on three of the tower's own distinctions that is not a tower law) beside the
tower P6^h, and the next layer.  TOWER-AMONG-20261203-001.

A neighbour with an outside distinction cannot restrict the tower alone (the outside distinction can always be set to
differ from one of its tower members), so the chords are the single neighbours that can.  For every chord t of P6^h:
the gate on P6^h + t (is it a possible birth); the readings at height h (tower laws needed at the top, whether t
restricts the tower's states, a strict core using t); then, with the tower grown one layer (P6^(h+1), t on the copy under
(0, 3, 6)), the gate on the whole grown stage (if it fails, no order and no cadence completes the tower beside t), the
tower laws implied by the rest (none means every order passes), and the same readings.  Chords are also grouped into
classes under the relabellings of the distinctions that carry P6^h onto itself (`symmetries`).
A second census takes every single "pair neighbour" (x, y, o): two tower distinctions and one outside distinction o, held
by no other knot.  It never restricts the tower's states (o can always differ from x or y), so all it can do is pass or
fail the gate, beside the tower and at the next layer.  A neighbour with two outside distinctions passes the gate
beside any faithful stage and never matters (by hand: its outside distinctions take every pair of values whatever the
rest does).
Patterns: P6, or S6 = ONE-HELD's second six-law class (A_i, B_i, C_j), j in {6,7}, {6,7}, {6,8}, strict at every height.
The tower sits as the copy under law FIRST of the pattern (default 0, the law (0, 3, 6)).
Usage: census.py H OUT [chord|pair] [P6|S6] [FIRST]"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import among as am
import run_a


def symmetries(laws, n):
    """permutations of 0..n-1 that carry the set of laws onto itself and keep the three groups (as a set), found by
    backtracking over distinctions in order"""
    L = set(laws); side = n // 3
    by = {x: [l for l in laws if x in l] for x in range(n)}
    out = []
    perm = [None] * n; used = [False] * n
    def consistent(x):
        # every law all of whose members are mapped must map to a law
        for l in by[x]:
            if all(perm[y] is not None for y in l):
                if tuple(sorted(perm[y] for y in l)) not in L:
                    return False
        return True
    def rec(x):
        if x == n:
            out.append(list(perm)); return
        for y in range(n):
            if used[y]:
                continue
            perm[x] = y; used[y] = True
            if consistent(x):
                rec(x + 1)
            perm[x] = None; used[y] = False
    rec(0)
    return out


S6 = [(0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)]


def main(h, outname, kind='chord', pname='P6', first=0):
    t0 = time.time()
    T = am.P6 if pname == 'P6' else S6
    laws_h, n_h = am.stage(h, T)
    laws_up, n_up, cps = am.copies(h, T)
    emb = am.embed(h, T, int(first))
    ref = run_a.reference(h, T)
    lawset = set(laws_h)
    if kind == 'chord':
        chords = [t for t in itertools.combinations(range(n_h), 3) if t not in lawset]
    else:      # (x, y, o), o = n_up (outside both the tower and its next layer)
        chords = [(x, y, n_up) for x, y in itertools.combinations(range(n_h), 2)]
    rows = []
    for t in chords:
        d = {'chord': t, 'groups': [x // (n_h // 3) for x in t]}
        d['kept by the gate beside P6^h'] = am.faithful(laws_h + [t])
        if d['kept by the gate beside P6^h']:
            S0 = laws_h + [t]
            d['start'] = run_a.read_stage(h, n_h, S0, list(range(len(laws_h))), [len(laws_h)], ref[h], T)
            tu = tuple(sorted(emb.get(x, x) for x in t))
            S = list(laws_up) + [tu]
            ok = am.faithful(S)
            d['grown stage faithful'] = ok
            if not ok:
                d['grown stage refused because'] = am.why_refused(S)
            else:
                fg = am.FastGate(S)
                d['tower laws implied by the rest'] = len(fg.forced_by_others(list(range(len(laws_up)))))
                d['end'] = run_a.read_stage(h + 1, n_up, S, list(range(len(laws_up))), [len(laws_up)], ref[h + 1], T)
        rows.append(d)
    # classes under the symmetries of P6^h (only at h = 1: the backtracking is for small n)
    if h == 1 and kind == 'chord':
        syms = symmetries(laws_h, n_h)
        cls = {}
        for d in rows:
            key = min(tuple(sorted(p[x] for x in d['chord'])) for p in syms)
            cls.setdefault(key, []).append(d['chord'])
        for d in rows:
            d['class'] = min(tuple(sorted(p[x] for x in d['chord'])) for p in syms)
        meta = {'symmetries of P6': len(syms), 'classes': len(cls)}
    else:
        meta = {}
    with open(HERE / outname, 'w') as f:
        f.write(json.dumps({'meta': {**meta, 'h': h, 'kind': kind, 'pattern': pname, 'copy': int(first), 'chords': len(chords),
                                     'seconds': round(time.time() - t0, 1)}}) + '\n')
        for d in rows:
            f.write(json.dumps(d) + '\n')


if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2], *(sys.argv[3:6]))
