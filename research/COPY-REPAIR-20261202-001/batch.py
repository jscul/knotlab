"""batch.py: repair.py over many starts and seeds, in parallel.  COPY-REPAIR-20261202-001.

Starts: `least8` (the eight gate-picked first covers with every law needed that COPY-COVER found refused at round 2),
`spare30` (the 30 bound spare-law classes refused at round 2, COPY-COVER's `classcopy_control_r2.json`), `notower`
(T7, N7, P6-3, K27, Q4), `strict` (P6, F5: repair should never fire), `founder` (the founder alone), or a comma list.
For each run: the per-round census of covers laid (repair.py) and the readings of the last round.  Summed by start
group, with the runs that lay a new least binding cover listed.
Usage: batch.py GROUP ARM ROUNDS SEEDS [WORKERS]"""
import sys, json, time, io, contextlib
from pathlib import Path
from multiprocessing import Pool
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import repair as RP

CC_OUT = ROOT / 'research/COPY-COVER-20261202-001/out'
GROUPS = {
    'least8': [f'cls:{i}' for i in (11, 48, 64, 89, 106, 142, 1101, 1217)],
    'spare30': [f"cls:{r['class index']}" for r in json.load(open(CC_OUT / 'classcopy_control_r2.json'))['runs']
                if r['first refusal'] and r['first refusal'][0] == 2],
    'notower': ['T7', 'N7', 'P6-3', 'K27', 'Q4'],
    'strict': ['P6', 'F5'],
    'founder': ['founder'],
}


def one(job):
    start, arm, rounds, seed = job
    with contextlib.redirect_stdout(io.StringIO()):
        C, rows = RP.run(start, arm, rounds, seed)
        rd = RP.CC.readings(C, rounds) if rounds <= 3 else None
    return {'start': start, 'arm': arm, 'seed': seed, 'rounds': [{k: r[k] for k in ('round', 'knots', 'refused and skipped',
            'repairs', 'laws offered in repair', 'laws kept in repair', 'covers laid')} for r in rows],
            'top bound': None if rd is None else rd['top bound'], 'strict': None if rd is None else rd['strict'],
            'laws needed at the top': None if rd is None else rd['laws needed at the top'],
            'crossings': None if rd is None else rd['crossings'],
            'first cover laid (slots)': [list(t) for t in C.first]}


if __name__ == '__main__':
    group, arm, rounds, seeds = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    starts = GROUPS.get(group, group.split(','))
    jobs = [(s, arm, rounds, sd) for s in starts for sd in range(1, seeds + 1)]
    t0 = time.time()
    with Pool(workers) as p:
        runs = p.map(one, jobs, chunksize=1)
    tot = {}
    for r in runs:
        for rr in r['rounds']:
            for k, v in rr['covers laid'].items():
                if isinstance(v, dict):
                    continue
                key = f"round {rr['round']}: {k}"; tot[key] = tot.get(key, 0) + v
    out = {'group': group, 'arm': arm, 'rounds': rounds, 'seeds': seeds, 'runs': len(runs),
           'runs with a new least binding cover': sum(any(rr['covers laid']['new and least binding'] for rr in r['rounds']) for r in runs),
           'runs with a grown strict class laid after round 1': sum(any(rr['covers laid']['a grown strict class'] for rr in r['rounds'][1:]) for r in runs),
           'runs that repaired': sum(any(rr['repairs'] for rr in r['rounds']) for r in runs),
           'top bound at the last round': sum(bool(r['top bound']) for r in runs),
           'strict at the last round': sum(bool(r['strict']) for r in runs),
           'every crossing bound at the last round': sum(bool(r['crossings']) and all(c['bound'] == c['crossings'] for c in r['crossings']) for r in runs),
           'census totals': tot, 'seconds': round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1))
    json.dump({**out, 'runs': runs}, open(HERE / f'out/batch_{group}_{arm}_r{rounds}_s{seeds}.json', 'w'), indent=1)
