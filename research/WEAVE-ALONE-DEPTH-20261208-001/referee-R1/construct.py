"""Referee R1, claim 4: plant the advisor's eight births (docs/ADVISOR_HIVEMIND.md, WEAVE-ALONE-DEPTH standing fact (e))
on a stored A454 sample at the frozen lower of a reading (names 0..W-1 present), check each birth's legality with the
referee's A454 (a454.is_offer), and test the last close with a reader-free readiness test.

Births, on six consecutive selvage originals x0..x5 (counts: x1, x4 odd >= 3; x2, x3 even >= 2):
  m on (x2, x3); close at x2 (x1, x2, m); close at x3 (m, x3, x4); a on (x1, m); b on (m, x4);
  close at x1 (x0, x1, a); close at x4 (b, x4, x5); close at m (a, m, b).
Parts (reader-free): for the closes at x1 and x4, search readings S on originals with S forcing both operands to one bit s
(each operand through supports of at most two lower knots), such that the word (S, free = s) is allowed before the
write, lost after, prime after, its panel exact, and at least one lower knot of each side's support (two in all) whose
omission alone returns the word. Then the readiness steps of zero_check.deep on the last close, g = m.
"""
from pathlib import Path
from itertools import combinations, product
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from a454 import Stage, is_offer, srt  # noqa: E402
from census_check import load_sample, frozen, lit  # noqa: E402
from zero_check import Oracle, deep  # noqa: E402


def selvage_cycle(st):
    """The once-held pairs form one cycle on an A454 stage; return it as a list of names."""
    adj = {}
    for (u, v) in st.fresh_pairs():
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
    assert all(len(x) == 2 for x in adj.values())
    start = min(adj)
    cyc, prev, cur = [start], None, start
    while True:
        nxt = adj[cur][0] if adj[cur][0] != prev else adj[cur][1]
        if nxt == start:
            break
        cyc.append(nxt)
        prev, cur = cur, nxt
    assert len(cyc) == len(adj)
    return cyc


def plan(xs, N):
    x0, x1, x2, x3, x4, x5 = xs
    m, a, b = N, N + 1, N + 2
    return [srt((x2, x3, m)), srt((x1, x2, m)), srt((m, x3, x4)), srt((x1, m, a)), srt((m, x4, b)),
            srt((x0, x1, a)), srt((b, x4, x5)), srt((a, m, b))], (m, a, b)


def supports(lower, o, s, W, depth=2):
    """Sets of original literals forcing o = s through at most `depth` lower knots (one-step forcing), with the knots."""
    out = []
    for i, k in enumerate(lower):
        if o not in k:
            continue
        y, z = [v for v in k if v != o]
        base = {(y, 1 - s): frozenset(), (z, 1 - s): frozenset()}
        out.append((frozenset({(y, 1 - s), (z, 1 - s)}), frozenset({i})))
        if depth >= 2:
            for which in (y, z):
                other = z if which == y else y
                for S2, K2 in supports(lower, which, 1 - s, W, depth - 1):
                    if i in K2:
                        continue
                    S = frozenset(S2 | {(other, 1 - s)})
                    if (o, s) in S or (o, 1 - s) in S or len({v for v, _ in S}) != len(S):
                        continue
                    out.append((S, K2 | {i}))
    return out


def find_part(lower, upper_before, write, p, q, f, W, limit=400):
    """A reader-free part for the close `write` with operands p, q and free name f."""
    best = None
    for s in (0, 1):
        sp, sq = supports(lower, p, s, W), supports(lower, q, s, W)
        cands = []
        for (Sp, Kp), (Sq, Kq) in product(sp, sq):
            if Kp & Kq or Sp <= Sq or Sq <= Sp:
                continue
            S = dict(Sp)
            if any(S.get(v, b) != b for v, b in Sq) or any(v in (p, q, f) for v, _ in Sp | Sq):
                continue
            S.update(Sq)
            cands.append((len(S), sorted(S.items()), Kp, Kq))
        cands.sort(key=lambda c: c[0])
        O = Oracle(lower)
        for k in upper_before:
            O.add(k)
        w = O.write(write)
        for _, S, Kp, Kq in cands[:limit]:
            word = [lit(v, b) for v, b in S] + [lit(f, s)]
            if not O.sat(word) or O.sat(word, w, True):
                continue
            if not all(O.sat(word[:i] + word[i + 1:], w, True) for i in range(len(word))):
                continue
            ax = [abs(x) - 1 for x in word]
            tgt = tuple(x > 0 for x in word)
            comp = tuple(not x for x in tgt)
            exact = True
            for mm in range(1 << len(ax)):
                bits = tuple(bool((mm >> i) & 1) for i in range(len(ax)))
                ls = [lit(v, bb) for v, bb in zip(ax, bits)]
                if not O.sat(ls) or O.sat(ls, w, True) == (bits in (tgt, comp)):
                    exact = False
                    break
            if not exact:
                continue
            cp = {k for k in Kp if O.sat(word, w, True, drop=k)}
            cq = {k for k in Kq if O.sat(word, w, True, drop=k)}
            if cp and cq and len(cp | cq) >= 2:
                return {'out': f, 'S': tuple(S), 'bit': 1 - s, 'causes': frozenset(cp | cq), 'depth': 1,
                        'operands': (p, q), 'word_sign': s, 'cp': sorted(cp), 'cq': sorted(cq)}
            best = best or 'no candidate passed the causes'
    return None


def main(seed=0, W=100, max_stretches=10):
    knots = load_sample(seed)
    first, lower, _ = frozen(knots, W, 11.5)
    st = Stage(lower)
    cyc = selvage_cycle(st)
    L = len(cyc)
    results = []
    tried = 0
    for d in (1, -1):
        for i in range(L):
            xs = [cyc[(i + d * j) % L] for j in range(6)]
            if len(set(xs)) < 6:
                continue
            c = [st.inc[x] for x in xs]
            if not (c[1] % 2 == 1 and c[1] >= 3 and c[4] % 2 == 1 and c[4] >= 3 and c[2] % 2 == 0 and c[2] >= 2
                    and c[3] % 2 == 0 and c[3] >= 2):
                continue
            tried += 1
            births, (m, a, b) = plan(xs, st.names)
            trial = Stage(lower)
            legal = []
            for k in births:
                ok = is_offer(trial, k)
                legal.append(ok)
                if not ok:
                    break
                trial.add(k)
            rec = {'stretch': xs, 'counts': c, 'births': births, 'legal': legal}
            if all(legal) and len(legal) == 8:
                Pa = find_part(lower, births[:5], births[5], xs[0], xs[1], a, W)
                Pb = find_part(lower, births[:6], births[6], xs[4], xs[5], b, W)
                rec['part_a'] = Pa and {k: (sorted(v) if isinstance(v, frozenset) else v) for k, v in Pa.items()}
                rec['part_b'] = Pb and {k: (sorted(v) if isinstance(v, frozenset) else v) for k, v in Pb.items()}
                if Pa and Pb:
                    O = Oracle(lower)
                    for k in births[:7]:
                        O.add(k)
                    status, info = deep(O, Pa, Pb, m)
                    rec['last_close'] = status
                    rec['info'] = {k: v for k, v in info.items()}
            results.append(rec)
            print(json.dumps(rec, default=list)[:900], flush=True)
            if tried >= max_stretches:
                break
        if tried >= max_stretches:
            break
    return results


if __name__ == '__main__':
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    res = main(seed, W)
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / f'results/construct_s{seed}_W{W}.json').write_text(json.dumps(res, indent=1, default=list) + '\n')
