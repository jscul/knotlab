"""summarize.py: counts per arm from out/run/ into out/summary.json.  EVERY-TAKE-20261201-001.
W1 and ROUTES: shares of histories as drawn under their weighting, and of funded starts (some history makes a birth in
round 1) with at least one history showing the event; for W1 also the share reweighted so that each history counts
once (weight = product of candidate counts at the takes), with its effective sample size.
DEV: each one-take deviation once."""
import sys, gzip, json, glob, math, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/FORBID-EDITS-20261126-001'))
import forbid as F
census = F.census()
EVENTS = {'(a) a triple with a birth needed': lambda x: (x.get('with a birth needed') or 0) > 0,
          '(b) a sign pair': lambda x: (x.get('sign pairs') or 0) > 0,
          '(c) four compatible through a sign': lambda x: (x.get('most compatible') or 0) >= 4,
          "(c') two disjoint sign-bearing blocks": lambda x: bool(x.get('two disjoint sign-bearing blocks')),
          '(d) a binding set': lambda x: (x.get('binding sets') or 0) > 0}
out = {}
for arm in ('W1', 'ROUTES', 'DEV'):
    R = []
    for fn in sorted(glob.glob(str(HERE / f'out/run/{arm}_*.jsonl.gz'))):
        try:
            with gzip.open(fn, 'rt') as f:
                for l in f:
                    try: R.append(json.loads(l))
                    except Exception: break
        except EOFError:
            pass
    c = collections.Counter(); starts_ev = collections.defaultdict(set); funded = set(); w_ev = collections.Counter()
    wsum = 0.0; w2sum = 0.0; most = collections.Counter(); signs12 = collections.Counter(); unread = 0
    for r in R:
        c['histories'] += 1; c['outcome: ' + r.get('outcome', '?')] += 1
        rows = r.get('rounds', [])
        if rows and rows[0]['round'] == 1 and rows[0]['knots'] > census[r['start']][0]:
            funded.add(r['start'])
        unread += sum(1 for x in rows if x.get('not read'))
        lw = sum(math.log(t[0]) for t in r.get('takes', []))          # each history once: weight ∝ product of counts
        w = math.exp(lw - 200); wsum += w; w2sum += w * w
        for name, test in EVENTS.items():
            if any(test(x) for x in rows):
                c[name] += 1; starts_ev[name].add(r['start']); w_ev[name] += w
        for x in rows:
            if x.get('most compatible') is not None: most[x['most compatible']] += 1
            if arm == 'DEV' and x['round'] == 12 and 'sign pairs' in x: signs12[x['sign pairs']] += 1
    n = c['histories'] or 1
    out[arm] = {'counts': dict(c), 'stages not read': unread, 'funded starts': len(funded),
                'share of histories': {k: round(c[k] / n, 4) for k in EVENTS},
                'starts with the event': {k: len(starts_ev[k]) for k in EVENTS},
                'share of funded starts': {k: round(len(starts_ev[k] & funded) / len(funded), 4) if funded else None for k in EVENTS},
                'most compatible through a sign (stages)': dict(sorted(most.items()))}
    if arm == 'W1' and wsum:
        out[arm]['each history once (reweighted)'] = {k: round(w_ev[k] / wsum, 4) for k in EVENTS}
        out[arm]['effective sample size of the reweighting'] = round(wsum * wsum / w2sum, 1)
    if arm == 'DEV':
        out[arm]['sign pairs at round 12 (stages)'] = dict(sorted(signs12.items()))
        out[arm]['starts'] = sorted({r['start'] for r in R})
    print(arm, json.dumps({k: out[arm][k] for k in out[arm] if k not in ('starts',)}))
(HERE / 'out/summary.json').write_text(json.dumps(out, indent=1))
