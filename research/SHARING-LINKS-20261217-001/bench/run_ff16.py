"""Direction B at 12 and 16 names: local tables and the glued matrix against words.py, every word."""
import sys, os, random, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fflib import check_state
rng = random.Random(20261217)
for pairs in [[(1, 2)], [(1, 2), (3, 4)], [(1, 2), (3, 9)], [(1, 2), (9, 10)]]:
    t = time.time()
    r = check_state(pairs, rng)
    r['seconds'] = round(time.time() - t, 1)
    print(json.dumps(r), flush=True)
