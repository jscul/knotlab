import json, collections
rows = [json.loads(l) for l in open('survey24.jsonl')]
seen = {}
for d in rows:
    for B in d['blocks']:
        if len(B['rules']) != 5:
            continue
        key = tuple(sorted(B['links'].items()))
        W = [g['witness'] for g in B['groupings']]
        Mi = [g['missing'] for g in B['groupings']]
        Al = [g['allowed'] for g in B['groupings']]
        iv = [g['interval_of_rings'] for g in B['groupings']]
        seen.setdefault(key, []).append((d['pairs'], B['rings'], W, Mi, Al, iv, [g['side'] for g in B['groupings']]))
for key, v in seen.items():
    pairs, rg, W, Mi, Al, iv, sides = v[0]
    print('links', dict(key), 'histories', len(v), 'rings', rg)
    print('   example', pairs, 'missing ranks', sorted(set(Mi)), 'allowed ranks', sorted(set(Al)))
    for s, w, i in zip(sides, W, iv):
        print('     ', s, 'W', w, 'interval in each ring', i)
