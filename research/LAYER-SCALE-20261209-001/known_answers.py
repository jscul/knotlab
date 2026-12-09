"""Known answers for the census: the two-pin study referee's three native six-name sets at read 200 (law-A seeds 0 and 2),
found from the native kinds' pins (the middle search uses every kind set on the stage, read by the rate study's reader).
Law-A seed 9 at read 300 is in `controls.py` (explicit pins).
Run from the repository root:
  .venv/bin/python -B research/LAYER-SCALE-20261209-001/known_answers.py HISTORY READ OUT.json
"""
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/FIVE-LEAST-20261209-001'))
import layer_census as L   # noqa: E402
import native as N   # noqa: E402
sys.path.insert(0, str(ROOT / 'research/KIND-RATE-20261209-001'))
import rate_by_size as RB   # noqa: E402


def main():
    h, read, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    st, acc = N.history(h)
    kn = st + acc
    kn = kn[:next(i for i, k in enumerate(kn) if max(k) >= read)]
    nat = [r for r in json.loads((ROOT / 'research/FIVE-LEAST-20261209-001/out/native.json').read_text()) if r['history'] == h]
    kinds = [{'set': r['set'], 'class': r['classes'][0][0], 'pair': r['classes'][0][1:]} for r in nat]
    t0 = time.time()
    rd = L.Reader(kn)
    sets, events, tally = L.census(kn, kinds, random.Random(1), rd)
    allk = RB.read_kind(kn, random.Random(1))[0]          # every kind set on the stage, for the middle search
    for x in sets:
        x['middle'] = L.middle(x['set'], allk)
    res = {'history': h, 'read': read, 'kinds': len(kinds), 'tally': dict(tally), 'sets': sets, 'events': events,
           'seconds': round(time.time() - t0, 1)}
    Path(outp).write_text(json.dumps(res, indent=1) + '\n')
    print(h, read, len(kinds), dict(tally), [(x['set'], bool(x['middle']['found'])) for x in sets], res['seconds'], flush=True)


if __name__ == '__main__':
    main()
