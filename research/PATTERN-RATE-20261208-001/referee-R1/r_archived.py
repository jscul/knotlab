"""Referee R1: the launch's exact per-draw chance m_T / m_end on large stored stages, with the ARCHIVED gate run as a
black box (growth.Held, Held.bad_fan, ModelBank.check of experiments/REUSE-GROWN-20261203-001/...-E001_free_births,
the law's own gate, used as in grow_walk.every_offer_refused); everything else is own code (r_ratio).

Part 1: the archived gate against the own enumeration gate (r_ratio.Gate) on every touching offer of the launch races
seen on stages with at most 16 names (4 histories per walk arm).
Part 2: for 3 histories per walk arm and launches at birth fractions near 0.05, 0.2, ..., 0.95 (two each), m_end at the
stage the first draw after the birth sees: old offers touching y are gated in decreasing order of mass until the rest
is below 1e-3 of m_T (the rest is reported as an interval), fresh offers by the fan rule.
Run: OPENBLAS_NUM_THREADS=2 prlimit --as=8589934592 -- .venv/bin/python -B \
        research/PATTERN-RATE-20261208-001/referee-R1/r_archived.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth  # noqa: E402  (archived gate, black box)
import r_census as rc  # noqa: E402
import r_ratio as rr  # noqa: E402


def archived_admits(knots, t):
    stage = growth.Held([tuple(k) for k in knots])
    n = stage.n
    stage.add(t)
    try:
        if stage.bad_fan([t]):
            return False
        if t[-1] >= n:
            return True
        return bool(growth.ModelBank(304).check(stage.knots, stage.n, Counter())[0])
    finally:
        stage.undo(n)


def touching_old(st, b, D):
    """Old offers touching D with their raw masses (float), fresh admitted mass, and m_T for the launch."""
    P = len(st.pairs)
    old = defaultdict(float)
    fresh = 0.0
    for p, q in st.pairs:
        touch = p in D or q in D
        if touch:
            if not st.fan(p, q):
                fresh += (1 - b) / P
            rp, rq = st.row(p), st.row(q)
            xs = range(st.n)
        else:
            xs = D
        for x in xs:
            if x in (p, q):
                continue
            t = tuple(sorted((p, q, x)))
            if t in st.written:
                continue
            if touch:
                w = (rp[x] + rq[x]) / 2
            else:
                cx = st.col(x)
                w = (cx[p] + cx[q]) / 2
            old[t] += b / P * w
    return old, fresh


def part1():
    agree = Counter()
    for arm in ('walk_c0.5', 'walk_c0.9'):
        for p in rc.ARMS[arm][:4]:
            ks = rc.load(p)
            born = rc.births(ks)
            for y in range(4, 14):
                races, rec = rr.races_of(ks, born, y)
                race, D, target, degs, js, je = races[0]
                for j in range(js, min(je, len(ks)) + 1):
                    st = rr.Stage(ks[:j])
                    if st.n > 16:
                        break
                    g = rr.Gate(st)
                    old, _ = touching_old(st, 0.5, D)
                    offers = list(old) + [(a, c, st.n) for a, c in st.pairs if a in D or c in D]
                    for t in offers:
                        agree[(g.admits(t), archived_admits(st.knots, t))] += 1
    out = {f'own={a} archived={b}': v for (a, b), v in agree.items()}
    print('part1', out, flush=True)
    return out


def part2(arms=(('walk_c0.5', 0.5), ('walk_c0.9', 0.9)), nhist=3, per_frac=2):
    out = {}
    for arm, b in arms:
        q = rr.q_bound(b, 'launch')
        rows = []
        for p in rc.ARMS[arm][:nhist]:
            ks = rc.load(p)
            born = rc.births(ks)
            nk = len(ks)
            ys = sorted(born, key=born.get)
            for frac in (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95):
                cands = [y for y in ys if y >= 4 and born[y] >= frac * nk]
                for y in cands[:per_frac]:
                    t0 = time.time()
                    races, rec = rr.races_of(ks, born, y)
                    race, D, target, degs, js, je = races[0]
                    st = rr.Stage(ks[:js])
                    old, fresh = touching_old(st, b, D)
                    mT = 2 * (1 - b) / len(st.pairs)
                    items = sorted(old.items(), key=lambda kv: -kv[1])
                    rest = sum(old.values())
                    m_adm, gated = 0.0, 0
                    for t, m in items:
                        if rest < 1e-3 * mT:
                            break
                        if archived_admits(st.knots, t):
                            m_adm += m
                        rest -= m
                        gated += 1
                    lo, hi = mT / (fresh + m_adm + rest), mT / (fresh + m_adm)
                    rows.append({'history': p.name, 'y': y, 'birth_fraction': round(born[y] / nk, 3), 'names': st.n,
                                 'gated_offers': gated, 'old_offers': len(old), 'exact_lo': lo, 'exact_hi': hi,
                                 'over_q': lo / q, 'outcome': rec['launch'],
                                 'gate_free_lo': mT / (2 * (1 - b) / len(st.pairs) + sum(old.values())),
                                 'seconds': round(time.time() - t0, 1)})
                    print(arm, rows[-1], flush=True)
        out[arm] = {'q': q, 'rows': rows, 'min_over_q': min(r['over_q'] for r in rows)}
    return out


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'c0.9':  # second run: 9/10 only, two histories, one launch per fraction
        res = {'part2_launch_exact_large': part2((('walk_c0.9', 0.9),), nhist=2, per_frac=1)}
        (Path(__file__).resolve().parent / 'r_archived_c0.9.json').write_text(json.dumps(res, indent=1) + '\n')
    else:
        res = {'part1_own_vs_archived_gate': part1(), 'part2_launch_exact_large': part2()}
        (Path(__file__).resolve().parent / 'r_archived.json').write_text(json.dumps(res, indent=1) + '\n')
