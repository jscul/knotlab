"""Direction B, all states of three payments (one per issuer choice) and the bench's eight draws."""
import sys, random, time, json
sys.path.insert(0, '.')
from fflib import check_state
from histories import histories, DRAWS
rng = random.Random(20261217)
cases = [h for h in histories(3) if len(h) == 3] + DRAWS
if len(sys.argv) > 1: cases = cases[:int(sys.argv[1])]
for pairs in cases:
    t = time.time()
    r = check_state(pairs, rng)
    r['seconds'] = round(time.time() - t, 1)
    print(json.dumps(r), flush=True)
