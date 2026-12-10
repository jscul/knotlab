import sys, time, json
sys.path.insert(0, 'research/ORDER-FREE-20261210-001/referee-R2')
import r2lib as R
sys.path.insert(0,'scripts')
from longrun import load_results
rec = load_results('research/ORDER-FREE-20261210-001/runs/reread')
for name in sys.argv[1:]:
    K = R.prefix_names(R.load(name), 150)
    t = time.time()
    ks, ng = R.kinds_exact(K, seed=1)
    theirs = sorted(tuple(sorted(k['set'])) for k in rec['ord:' + name]['result']['kinds'])
    print(name, len(K), 'mine', len(ks), 'graded', ng, 'theirs', len(theirs), 'same', ks == theirs, round(time.time() - t, 1), flush=True)
    if ks != theirs:
        print(' only mine', sorted(set(ks) - set(theirs)), ' only theirs', sorted(set(theirs) - set(ks)))
