"""Blocks of five at 24 names: do witness ranks separate the ring's intervals (neighbour pairs) from the rest?"""
import json, collections
rows = [json.loads(l) for l in open('survey24.jsonl')]
classes = {}
for d in rows:
    for B in d['blocks']:
        if len(B['rules']) != 5:
            continue
        key = tuple(sorted(B['links'].items()))
        classes.setdefault(key, (d['pairs'], B, 0))
        classes[key] = (classes[key][0], classes[key][1], classes[key][2] + 1)
stat = collections.Counter()
for key, (pairs, B, nh) in classes.items():
    rg = B['rings']
    W = [g['witness'] for g in B['groupings']]
    if len(rg) == 1:
        iv = [g['interval_of_rings'][0] for g in B['groupings']]
        mx_in = max(w for w, i in zip(W, iv) if i); mn_out = min(w for w, i in zip(W, iv) if not i)
        sep = mn_out > mx_in
        # is the top witness rank attained only off the ring's intervals?
        top = max(W); top_off = all(not i for w, i in zip(W, iv) if w == top)
        stat[('one ring', 'separated' if sep else 'not separated', 'top off-ring' if top_off else 'top on ring')] += nh
        if not sep:
            print('one ring, NOT separated:', pairs, dict(key), rg, list(zip([g['side'] for g in B['groupings']], W, iv)))
    else:
        stat[('%d rings' % len(rg),)] += nh
        print('%d rings:' % len(rg), pairs, dict(key), rg, list(zip([g['side'] for g in B['groupings']], W)), 'histories', nh)
print(dict(stat))
print('distinct link classes of blocks of five:', len(classes))
