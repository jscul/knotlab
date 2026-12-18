"""(GS) Other starts (samples, a scaffold test of the seed): each four-birth state of THIRD-KNOT's enumeration (listed by
gen_hist4.py, grown under W0 and L1) taken as a start under the odd rule and grown under the flip menu (syndrome rule S)
with the named draw (random.Random(SEED)) to 100 births in all.  Per start: Lemma F3's bound B = |X0| + floor((M0 +
6|X0|)/2), the births at d >= 1 and their short ones, the last birth at d >= 1, whether every knot's vector is nonzero
(F3's hypothesis) and whether the system stays consistent.
usage: KNOT_W=1,3,5,7 python -B grow_starts.py STATES.jsonl SEED [TOTAL_BIRTHS] [FIRST LAST]
"""
import sys, os, json, time, random
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flip as F
from grow_flip import Shape

path = sys.argv[1]; SEED = int(sys.argv[2]); TOTAL = int(sys.argv[3]) if len(sys.argv) > 3 else 100
starts = [json.loads(l) for l in open(path)]
starts = [r for r in starts if not r.get('summary') and r['births'] == 4]
if len(sys.argv) > 5:
    starts = starts[int(sys.argv[4]):int(sys.argv[5])]
t0 = time.time()
agg = Counter()
for st in starts:
    s = Shape(3)
    for x, y in st['pairs']:
        s.birth(x, y)
    code = F.Code(s.births + 1, s.holders, s.live)
    B, X0, M0, M0_draft = F.f3_bound(code, s.holders)
    hyp = all(code.e)
    rng = random.Random(SEED)
    far = short = 0
    last_far = None
    consistent = True
    stop = None
    while s.births < TOTAL:
        code = F.Code(s.births + 1, s.holders, s.live)
        consistent &= code.consistent
        adj = code.menu()
        elig = [v for v in sorted(s.live) if adj[v]]
        if not elig:
            stop = 'menu empty'; break
        x = rng.choice(elig)
        y = rng.choice(sorted(adj[x]))
        d = F.pair_d(F.knot_adj(s.holders, s.births + 1), s.holders[x], s.holders[y])
        if d >= 1:
            far += 1; short += d in (1, 2); last_far = s.births + 1
        s.birth(x, y)
    rec = dict(pairs=st['pairs'], B=B, X0=X0, M0=M0, M0_draft=M0_draft, hypothesis=hyp, births_d_ge1=far, short=short,
               last_birth_d_ge1=last_far, within_bound=far <= B, consistent=consistent, stop=stop, births=s.births)
    print(json.dumps(rec), flush=True)
    agg['starts'] += 1
    agg['hypothesis holds'] += hyp
    agg['within bound'] += far <= B
    agg['within bound where hypothesis holds'] += hyp and far <= B
    agg['draft bound (hypothesis holds) respected'] += hyp and far <= X0 + (M0_draft + 6 * X0) // 2
    agg['starts with a birth at d >= 1'] += far > 0
    agg['births at d >= 1'] += far
    agg['short births'] += short
    agg['consistent throughout'] += consistent
    agg['stopped'] += stop is not None
    agg['max births at d >= 1'] = max(agg['max births at d >= 1'], far)
    agg['max B'] = max(agg['max B'], B)
    agg['latest birth at d >= 1'] = max(agg['latest birth at d >= 1'], last_far or 0)
print(json.dumps(dict(summary=True, seed=SEED, total_births=TOTAL, seconds=round(time.time() - t0, 1), **agg)), flush=True)
