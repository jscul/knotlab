"""Compare the study's bench/order24.jsonl (read only) with the referee's survey24.jsonl and the interval rule."""
import json, sys
mine = {}
for l in open('survey24.jsonl'):
    d = json.loads(l)
    mine[json.dumps(d['pairs'])] = d
n = agree_w = tot_w = agree_r = tot_r = agree_b = tot_b = agree_m = 0
for l in open('../bench/order24.jsonl'):
    l = l.strip()
    if not l:
        continue
    try:
        d = json.loads(l)
    except Exception:
        print('partial line skipped'); continue
    n += 1
    key = json.dumps([list(p) for p in d['pairs']])
    M = mine[key]
    for B in d['blocks']:
        MB = [b for b in M['blocks'] if b['rules'] == B['rules']][0]
        tot_r += 1
        agree_r += sorted(map(tuple, B['rings'])) == sorted(map(tuple, MB['rings']))
        mw = {tuple(g['side']): g['witness'] for g in MB['groupings']}
        mm = {tuple(g['side']): g['missing'] for g in MB['groupings']}
        for g in B['groupings']:
            s = tuple(g['side'])
            # the study lists sides as a subset; mine may list the complement
            if s not in mw:
                comp = tuple(sorted(set(B['rules']) - set(s)))
                s = comp
            tot_w += 1
            agree_w += (mw[s] == g['witness'])
            agree_m += (mm[s] == g['missing'])
        for o in B['listing_orders']:
            for g in o['groupings']:
                tot_b += 1
                want = 1 if g['interval_in_listing'] else 2
                agree_b += (g['block_rank'] == want)
print(json.dumps(dict(records=n, rings_agree=[agree_r, tot_r], witness_agree=[agree_w, tot_w],
                      missing_agree=[agree_m, tot_w], block_rank_is_interval_rule=[agree_b, tot_b])))

# what the study's file says, by block size (its 24 representatives)
import collections
st = collections.Counter()
for l in open('../bench/order24.jsonl'):
    l = l.strip()
    if not l:
        continue
    try:
        d = json.loads(l)
    except Exception:
        continue
    for B in d['blocks']:
        m = len(B['rules'])
        nr = len(B['rings'])
        if m == 4:
            W = [g['witness'] for g in B['groupings']]
            nn = [not g['interval_in_rings'][0] for g in B['groupings']]
            wr = W[nn.index(True)]
            oth = [w for w, t in zip(W, nn) if not t]
            st[('four', 'ring pairing ' + ('highest' if wr > max(oth) else 'lowest' if wr < min(oth) else 'neither'))] += 1
        else:
            if nr == 1:
                W = [g['witness'] for g in B['groupings']]
                iv = [g['interval_in_rings'][0] for g in B['groupings']]
                sep = min(w for w, i in zip(W, iv) if not i) > max(w for w, i in zip(W, iv) if i)
                st[('five', 'one ring', 'intervals all below' if sep else 'not separated')] += 1
            else:
                st[('five', '%d rings' % nr)] += 1
print(json.dumps({' '.join(k): v for k, v in sorted(st.items())}))
