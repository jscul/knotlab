"""Referee R1, claim 2 (and the general form of the ties): with the referee's own A454 rule and NAE solver.

A. On every legal planting (referee's legality, 52 orders incl. the two the author did not try):
   G1  no complete original O at which the stage before the last close has a state with m = a = b = s and the stage
       after has a state with m = 1 - s (s = 0, 1). If so, no word lost at the close with free name m can pass the
       complete-original sibling (a lost word forces a = b = s before at m = s).
   G2  four-to-three with a partner free: operands (m, b) with free a, and (a, m) with free b, each sign: no complete
       original at which the operands take all four value pairs before (the archived test's first condition).
B. On the four orders with both intended parts credited (author's records, read as data): each part's reading checked
   (free both ways before its closing, forced after); the joined reading J (outputs set to s = 0); before the last
   close, which values of m J allows; what J forces on x0..x5, a, b and the third name y of the base knot on (x2, x3);
   the complete-original sibling of the intended word (J, m = s). Every verdict on B by Glucose4 and z3.
Writes results/centre.json."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
from rule import key  # noqa: E402
from legality import load, cut, births  # noqa: E402
from nae import sat, sat_z3, forced  # noqa: E402


def orient(c, s):
    """Credit's measured originals set so that its free name is forced to s (reading forces 1 - last letter)."""
    word, axes = c['word'], c['axes']
    forced_to = 1 - int(word[-1])
    flip = forced_to != s
    return {o: (1 - int(b)) if flip else int(b) for o, b in zip(axes[:-1], word[:-1])}


def check_reading(N, base, seq, i, c):
    """Part at birth i: free name takes both values before, one value (1 - last letter) after, at its reading."""
    R = {o: int(b) for o, b in zip(c['axes'][:-1], c['word'][:-1])}
    assert all(o < N for o in R), 'measured name not an original'
    f = c['free']
    pre, post = base + seq[:i - 1], base + seq[:i]
    both_before = [b for b in (0, 1) if sat(N, [(pre, {**R, f: b})])]
    after = [b for b in (0, 1) if sat(N, [(post, {**R, f: b})])]
    return {'birth': i, 'free': f, 'before': both_before, 'after': after,
            'ok': both_before == [0, 1] and after == [1 - int(c['word'][-1])]}


def main():
    leg = json.loads((HERE / 'results/legality.json').read_text())
    out = {'A': [], 'B': []}
    for row in leg['rows']:
        seed, N = row['seed'], row['N']
        base = [key(k) for k in cut(load(seed), N)]
        author = json.loads((STUDY / f'plant_s{seed}_n{N}.json').read_text())
        arec = {tuple(r['stretch']): r for r in author['results']}
        for r in row['records']:
            if r['illegal_birth'] is not None:
                continue
            xs = tuple(r['stretch'])
            x0, x1, x2, x3, x4, x5 = xs
            seq = births(xs, N)
            m, a, b = N, N + 1, N + 2
            before, after = base + seq[:7], base + seq[:8]
            g1 = {s: sat(N, [(before, {m: s, a: s, b: s}), (after, {m: 1 - s})]) for s in (0, 1)}
            g2 = {}
            for ops, free in (((m, b), a), ((a, m), b)):
                for s in (0, 1):
                    parts = [(before, {free: s, ops[0]: u, ops[1]: v}) for u in (0, 1) for v in (0, 1)]
                    g2[f'{ops}|free {free}|sign {s}'] = sat(N, parts)
            # the third name of the base knot on (x2, x3), and on (x1, x2), (x3, x4)
            third = {p: [k for k in base if p[0] in k and p[1] in k] for p in ((x2, x3), (x1, x2), (x3, x4), (x0, x1), (x4, x5))}
            out['A'].append({'seed': seed, 'N': N, 'stretch': xs, 'tried_by_author': xs in arec,
                             'G1_sibling_possible_for_free_m': g1, 'G2_four_pairs_possible': g2,
                             'base_knots_on_pairs': {str(p): v for p, v in third.items()}})
            ar = arec.get(xs)
            if not ar:
                continue
            cr = ar['credits']
            if not (cr[5] and cr[5]['credited'] and cr[6] and cr[6]['credited']):
                continue
            assert [key(t) for t in ar['births']] == seq
            checks = [check_reading(N, base, seq, 6, cr[5]), check_reading(N, base, seq, 7, cr[6])]
            assert cr[5]['free'] == a and cr[6]['free'] == b
            s = 0
            P, Q = orient(cr[5], s), orient(cr[6], s)
            clash = [o for o in P if o in Q and P[o] != Q[o]]
            J = {**P, **Q}
            m_vals = {v: (sat(N, [(before, {**J, m: v})]), sat_z3(N, [(before, {**J, m: v})])) for v in (0, 1)}
            fx = forced(N, before, J, [x0, x1, x2, x3, x4, x5, m, a, b])
            y = [k for k in base if x2 in k and x3 in k]
            ys = [t for k in y for t in k if t not in (x2, x3)]
            sib = {sv: (sat(N, [(before, {**J, m: sv}), (after, {**J, m: 1 - sv})]),
                        sat_z3(N, [(before, {**J, m: sv}), (after, {**J, m: 1 - sv})])) for sv in (0, 1)}
            # is the intended word even allowed before and lost after?
            word_before = sat(N, [(before, {**J, m: s})])
            word_after = sat(N, [(after, {**J, m: s})])
            J_after = sat(N, [(after, J)])
            out['B'].append({'seed': seed, 'N': N, 'stretch': xs, 'part_readings_ok': checks, 'clash': clash,
                             'J': {str(k): v for k, v in sorted(J.items())},
                             'J_allows_m': {f'm={v}': {'glucose': g, 'z3': z} for v, (g, z) in m_vals.items()},
                             'J_forces': {str(k): v for k, v in fx.items()},
                             'base_knot_on_x2x3': y, 'y_in_J': {str(t): J.get(t) for t in ys},
                             'intended_word_allowed_before': word_before, 'intended_word_after': word_after,
                             'J_has_state_after_close': J_after,
                             'sibling_intended_word': {f'm={sv} before, {1 - sv} after': {'glucose': g, 'z3': z}
                                                        for sv, (g, z) in sib.items()}})
            print(json.dumps(out['B'][-1], default=list), flush=True)
    A = out['A']
    out['summary'] = {
        'plantings': len(A),
        'G1_any_sat': sum(any(r['G1_sibling_possible_for_free_m'].values()) for r in A),
        'G2_any_sat': sum(any(r['G2_four_pairs_possible'].values()) for r in A),
        'B_orders': len(out['B']),
    }
    print(json.dumps(out['summary']))
    (HERE / 'results/centre.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
