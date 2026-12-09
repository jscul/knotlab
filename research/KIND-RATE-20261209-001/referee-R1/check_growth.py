"""Referee R1: regrow seeds (growth only, no reads) and compare stall status, births and the read stage at 40, 70, 100 and
150 names with the study's stored rows; also record the names present at births 20, 40 and 60.
Usage (repository root): .venv/bin/python -B research/KIND-RATE-20261209-001/referee-R1/check_growth.py LAW START COUNT OUT.json
"""
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from ref_rate import prefix, SIZES   # noqa: E402


def main():
    law, start, count, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        grow = lambda s: grow_walk.grow(s, 650, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        grow = lambda s: grow_chance.grow(s, 650, 0.9)
    stored = {}
    for f in (HERE.parent / 'out').glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            stored[r['seed']] = r
    res = []
    bad = 0
    t0 = time.time()
    for sd in range(start, start + count):
        h = grow(sd)
        st = [tuple(sorted(k)) for k in h['start']]; acc = [tuple(sorted(k)) for k in h['accepted']]
        stalled = h['stalled_after_births'] is not None
        s = stored[sd]
        ok = (stalled == s['stalled'] and len(acc) == s['births'])
        reads = {}
        for N in SIZES:
            i, nm, cut = prefix(st, acc, N)
            short = not cut and (stalled or nm < N)
            sv = s['reads'][str(N)]
            reads[N] = None if short else [i, nm]
            if short != bool(sv.get('short')):
                ok = False
            elif not short and (i != sv['births'] or nm != sv['names']):
                ok = False
        names_at = {b: (max(max(k) for k in st + acc[:b]) + 1) if b <= len(acc) else None for b in (20, 40, 60)}
        bad += not ok
        res.append({'seed': sd, 'stalled': stalled, 'births': len(acc), 'reads': reads, 'names_at_birth': names_at, 'agrees': ok})
        if len(res) % 10 == 0:
            Path(outp).write_text(json.dumps({'law': law, 'disagree': bad, 'rows': res, 'partial': True}) + '\n')
    Path(outp).write_text(json.dumps({'law': law, 'disagree': bad, 'rows': res, 'seconds': round(time.time() - t0, 1)}) + '\n')
    print(law, start, count, 'disagree', bad, round(time.time() - t0, 1))


if __name__ == '__main__':
    main()
