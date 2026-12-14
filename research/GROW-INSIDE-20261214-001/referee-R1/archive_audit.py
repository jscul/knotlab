"""Recount the four frozen records, distinguishing attained births and failed attempts."""
import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
paths = {rule: next((STUDY / 'results').glob(f'{rule}_{seed}_*_30.json'))
         for rule, seed in [('plain', 13), ('uniform', 11), ('oldest', 13), ('newest', 12)]}
runs = {rule: json.loads(path.read_bytes()) for rule, path in paths.items()}
result = {'sha256': {str(path.relative_to(STUDY)): hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in [*paths.values(), STUDY / 'instrument.md']}}
for rule, histories in runs.items():
    ends = Counter((tr[-1].get('end', 'complete'), tr[-1]['t']) for tr in histories)
    result[rule] = {'ends_at_recorded_t': {f'{event} {t}': n for (event,t), n in sorted(ends.items())}}

histories = runs['uniform']
steps = []; deltas = Counter(); changes = []
for i, tr in enumerate(histories, 1):
    w = 10
    for row in tr:
        if 'end' not in row:
            d = row['width'] - w
            deltas[d] += 1
            if d not in (2, 4):
                changes.append([i, row['t'], w, row['width']])
            w = row['width']
km = Fraction(1); cumulative_events = 0; cumulative_unknown = 0
for t in range(1,31):
    events = sum(tr[-1] == {'t': t, 'width': 0, 'end': 'dissolved'} for tr in histories)
    # Censored at last completed t: had no outcome for t+1. Events at t precede censors at t.
    exposed = sum(tr[-1]['t'] >= t for tr in histories)
    censored = sum(tr[-1].get('end') == 'size limit' and tr[-1]['t'] == t for tr in histories)
    widths = [row['width'] for tr in histories for row in tr if row['t'] == t and 'end' not in row]
    if exposed:
        km *= 1 - Fraction(events, exposed)
    cumulative_events += events
    steps.append({'birth': t, 'risk': exposed, 'events': events, 'censors_after': censored,
                  'hazard': events/exposed if exposed else None, 'km_loss': float(1-km),
                  'loss_lower': cumulative_events/len(histories),
                  'loss_upper': (cumulative_events+cumulative_unknown)/len(histories),
                  'recorded_live': len(widths), 'mean_width': mean(widths) if widths else None})
    cumulative_unknown += censored
result['uniform'].update(steps=steps, deltas=dict(sorted(deltas.items())), other_changes=changes,
                         distinct_signatures=len({r['sig'] for tr in histories for r in tr if 'sig' in r}))
plain = runs['plain']; cut = [tr for tr in plain if tr[-1].get('end') == 'size limit']
peaks = [max([10]+[r['width'] for r in tr if 'width' in r]) for tr in plain]
result['plain'].update(completed_births=sum('inside' in r for tr in plain for r in tr),
                       inside=sum(r.get('inside',False) for tr in plain for r in tr),
                       censored=len(cut),
                       censor_at=[(i+1,tr[-1]['t'],peaks[i]) for i,tr in enumerate(plain) if tr in cut],
                       prefix={k:sum(len(tr)>=k and all(r.get('inside',False) for r in tr[:k]) for tr in plain) for k in (1,2,3,5,10)},
                       observed_max_hist=dict(sorted(Counter(peaks).items())),
                       known_below50=sum(tr[-1]['t']==30 and w < 50 for tr,w in zip(plain,peaks)),
                       observed_below50=sum(w<50 for w in peaks))
print(json.dumps(result,indent=2))
