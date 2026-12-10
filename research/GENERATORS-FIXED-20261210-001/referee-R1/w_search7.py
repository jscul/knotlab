"""Random search on 7 names: faithful H, not three-part, with W(H) faithful (criterion, confirmed by brute force on 14
names). Seeded. Also the share among sampled faithful stages."""
import json, random, sys
from itertools import combinations
from wlib import W, faithful, three_part, can_free
rng = random.Random(int(sys.argv[1])); n = 7; T = list(combinations(range(n), 3))
tries = int(sys.argv[2]); stats = {'sampled_faithful_using_every_name': 0, 'three_part': 0, 'W_faithful': 0, 'counterexamples': 0}
ex = []
for _ in range(tries):
    K = sorted(rng.sample(T, rng.randint(4, 16)))
    if len({v for k in K for v in k}) < n or not faithful(K, n): continue
    stats['sampled_faithful_using_every_name'] += 1
    tp = three_part(K, n); wf = all(can_free(K, n, x) for x in range(n))
    stats['three_part'] += tp; stats['W_faithful'] += wf
    if wf and not tp:
        stats['counterexamples'] += 1
        if len(ex) < 5:
            WK, N = W(K, n); ex.append({'K': K, 'W_faithful_bruteforce': faithful(WK, N)})
stats['examples'] = ex
json.dump(stats, open('w_search7.json', 'w'), indent=1); print(json.dumps(stats))
