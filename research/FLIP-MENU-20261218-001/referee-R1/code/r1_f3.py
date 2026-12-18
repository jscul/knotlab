"""Referee R1: claim 5 (F3 on the 2,023 four-birth starts) with engine.py (own code).
Each four-birth W0/L1 canonical state (from the study's list, regenerated identically by r1_states.py) is grown under
rule S (spans) with the named draw (random.Random(1) per start) to 100 births at cap 3.  Births at d >= 1 against
B = |X0| + floor((M0 + 6|X0|)/2), computed here from spans; compared start for start with the study's gs_starts.jsonl.
usage: python -B r1_f3.py OUT.json
"""
import sys, os, json, time, random
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from engine import _chi

ROOT = '/home/jscul/p-vs-np-contact-first/research/FLIP-MENU-20261218-001'
starts = [json.loads(l) for l in open(f'{ROOT}/bench/out/hist4_w0_list.jsonl')]
starts = [r['pairs'] for r in starts if not r.get('summary') and r['births'] == 4]
theirs = {norm(r['pairs']): r for r in (json.loads(l) for l in open(f'{ROOT}/bench/out/gs_starts.jsonl'))
          if not r.get('summary')}
t0 = time.time()


def classes_by_key(s):
    sp = Span(s)
    cls = defaultdict(list)
    key = {}
    for n in sorted(s.live):
        k = sp.canon(_chi(s.holders[n]))
        key[n] = k
        if k:
            cls[k].append(n)
    return cls, key


def bound(s):
    cls, key = classes_by_key(s)
    X0 = [n for n in s.live if len(s.holders[n]) >= 2 and key[n]]
    M0 = sum(1 for n in s.live if len(s.holders[n]) == 1 and key[n]
             and any(s.holders[m] != s.holders[n] for m in cls[key[n]]))
    return len(X0) + (M0 + 6 * len(X0)) // 2, len(X0), M0


agg = Counter()
worst = []
for pairs in starts:
    s = replay(pairs, 3)
    B, X0, M0 = bound(s)
    rng = random.Random(1)
    far = 0
    while s.K - 1 < 100:
        cls, key = classes_by_key(s)
        adj = {n: [m for m in cls[key[n]] if m != n] if key[n] else [] for n in s.live}
        elig = [n for n in sorted(s.live) if adj[n]]
        x = rng.choice(elig)
        y = rng.choice(sorted(adj[x]))
        far += dist(knot_graph(s), s.holders[x], s.holders[y]) >= 1
        s.birth(x, y)
    t = theirs[norm(pairs)]
    agg['starts'] += 1
    agg['within B'] += far <= B
    agg['B equals study'] += B == t['B']
    agg['births d>=1 equal study'] += far == t['births_d_ge1']
    agg['births d>=1'] += far
    agg['starts with a birth d>=1'] += far > 0
    agg['max births d>=1'] = max(agg['max births d>=1'], far)
    worst.append((B - far, far, B, pairs))
worst.sort()
res = dict(agg, tightest=worst[:5], seconds=round(time.time() - t0, 1))
json.dump(res, open(sys.argv[1], 'w'), indent=1)
print(json.dumps(res, indent=1))
