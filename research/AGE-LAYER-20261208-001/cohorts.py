"""Implied knots wholly within classes of names, read from the states, with each set's knots per name.

One-law histories (law A from the single knot): read at name N (the stage is every knot before name N is born); class k
is names 100k to 100k+99 (cohort k). Closed and open 94 tapes at birth 300: the classes are originals (names under 94)
and upper-born names. For each (stage, class) the restricted probe draws m names uniformly from the class (m uniform 4
to 7) and a uniform word; a word with no state is shrunk within the set (names deleted in random order while it stays
without a state) and kept when it is an implied knot (kinds.py). Each kept set is stored once, with the number of probes
that found it, its kind and missed words, and the least, mean and greatest knots per name of its names, and the number
of knots meeting it in two or more names. Probes: 5,000 for cohort 0 and for originals, 50,000 for later cohorts and
upper-born names. Run from the repository root, one process per job:
  prlimit --as=8589934592 -- .venv/bin/python -B research/AGE-LAYER-20261208-001/cohorts.py JOB OUT.json
JOB is a history file path or a tape path with a read point, as listed by jobs().
"""
from pathlib import Path
import gzip
import json
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/KINDS-UP-20261208-001'))
sys.path.insert(0, str(ROOT / 'research/READER-GUARD-20261208-001'))
import kinds as K   # noqa: E402
from guard import load   # noqa: E402

READS = (200, 300, 400, 500, 600)
FEW, MANY = 5000, 50000


def jobs():
    out = []
    for s in (0, 2, 6, 8, 9, 10, 15, 16):
        out.append(('one law 9/10', f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz'))
    for s in range(8):
        out.append(('one law 1/2', f'research/ONE-LAW-CHANCE-20261208-001/histories/A_c0.5_s{s}_b1200.json.gz'))
    for s in range(9, 17):
        out.append(('closed 94', f'research/MISSING-CELLS-20261208-001/tapes/l94_closed_s{s}.json'))
        out.append(('open 94', f'research/MISSING-CELLS-20261208-001/tapes/l94_open_s{s}.json'))
    return out


def restricted(stage, pool, probes, seed):
    rng = random.Random(seed)
    found, hits = {}, {}
    for _ in range(probes):
        m = rng.randint(4, min(7, len(pool)))
        S = rng.sample(pool, m)
        word = {x: rng.randint(0, 1) for x in S}
        if stage.sat(word):
            continue
        order = list(S); rng.shuffle(order)
        core = dict(word)
        for x in order:
            trial = {k: b for k, b in core.items() if k != x}
            if trial and not stage.sat(trial):
                core = trial
        key = frozenset(core)
        hits[key] = hits.get(key, 0) + 1
        if key not in found:
            found[key] = K.kind(stage, key)
    return found, hits


def describe(knots, S, k, deg):
    d = [deg[v] for v in S]
    meet = sum(1 for kn in knots if len(set(kn) & set(S)) >= 2)
    return {'set': S, 'size': k['size'], 'pairs': k['pairs'], 'kind': k['kind'], 'groups': k['groups'], 'check_weight': k['check_weight'],
            'missing': k['missing'], 'min_kpn': min(d), 'mean_kpn': sum(d) / len(d), 'max_kpn': max(d), 'knots_meeting_2plus': meet}


def run(arm, path, seed0):
    rows, summary = [], []
    if path.endswith('.json.gz'):
        h = json.loads(gzip.decompress((ROOT / path).read_bytes()))
        all_knots = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
        stages = []
        for N in READS:
            last = next((i for i, k in enumerate(all_knots) if max(k) >= N), None)
            if last is not None:
                stages.append((N, all_knots[:last], [(c, list(range(100 * c, 100 * c + 100))) for c in range(N // 100)]))
    else:
        V, base, up = load(ROOT / path)
        knots = base + up[:300]
        names = sorted({v for k in knots for v in k})
        stages = [(300, knots, [('originals', [v for v in names if v < V]), ('upper-born', [v for v in names if v >= V])])]
    for N, knots, classes in stages:
        st = K.Stage(knots)
        deg = {}
        for kn in knots:
            for v in kn:
                deg[v] = deg.get(v, 0) + 1
        for c, pool in classes:
            pool = [v for v in pool if v in deg]
            if len(pool) < 4:
                continue
            probes = FEW if c in (0, 'originals') else MANY
            seed0 += 1
            found, hits = restricted(st, pool, probes, seed0)
            kept = 0
            for S, k in found.items():
                if k and k['size'] >= 4:
                    kept += 1
                    rows.append({'arm': arm, 'stage': path.split('/')[-1], 'read': N, 'class': c, 'probes': probes, 'hits': hits[S],
                                 **describe(knots, sorted(S), k, deg)})
            summary.append({'read': N, 'class': c, 'pool': len(pool), 'probes': probes, 'implied_knots': kept,
                            'pool_kpn_quartiles': sorted(deg[v] for v in pool)[len(pool) // 4::max(1, len(pool) // 4)][:3]})
        st.close()
    return rows, summary


def main():
    job, out = sys.argv[1], sys.argv[2]
    arm, path = next((a, p) for a, p in jobs() if p == job)
    seed0 = 100000 * (1 + [p for _, p in jobs()].index(path))
    rows, summary = run(arm, path, seed0)
    Path(out).write_text(json.dumps({'arm': arm, 'path': path, 'rows': rows, 'summary': summary}) + '\n')
    print(arm, path.split('/')[-1], len(rows), json.dumps(summary)[:300])


if __name__ == '__main__':
    main()
