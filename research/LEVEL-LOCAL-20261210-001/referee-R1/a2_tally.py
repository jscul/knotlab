"""Referee: A2 tallies per half from per-write records (mine, or the authors' after the exact match), including the bits by
steps apart from the set at the time of the write, which the finding does not report."""
import sys, json, glob, statistics as st
from math import log2
from collections import Counter
src, arm, part = sys.argv[1], sys.argv[2], sys.argv[3]
recs = []
if src == 'mine':
    for f in glob.glob(f'research/LEVEL-LOCAL-20261210-001/referee-R1/{part}_{arm}_*.json'):
        x = json.load(open(f)); recs.append((x['words_start'], x['words_mid_enum'], x['words_end_enum'], x['old_writes']))
else:
    for f in glob.glob(f'research/LEVEL-LOCAL-20261210-001/out/{part}_{arm}_*.json'):
        x = json.load(open(f))['result']
        if x: recs.append((x['words_start'], x['words_mid'], x['words_end'], [w for w in x['old_writes'] if 'fresh_removed' not in w]))
print(src, arm, part, 'histories', len(recs))
for half in (1, 2):
    n_old = n_stop = 0; bits_tot = 0; dist_all = Counter(); dist_stop = Counter(); dist_bits = Counter(); top5 = []; addup = 0
    set_b = first_b = 0; set_c = first_c = both = 0; base_set = base_first = 0; gains = []
    for ws, wm, we, writes in recs:
        R = ws if half == 1 else wm
        bs = []
        for w in writes:
            if w['half'] != half: continue
            n_old += 1; dist_all[w['distance']] += 1; base_set += w['holds_set_name']; base_first += w['oldest_name'] < 10
            if w['words_removed']:
                b = log2(R / (R - w['words_removed'])); R -= w['words_removed']; bs.append(b)
                n_stop += 1; dist_stop[w['distance']] += 1; dist_bits[w['distance']] += b
                set_c += w['holds_set_name']; first_c += w['oldest_name'] < 10; both += w['holds_set_name'] and w['oldest_name'] < 10
                set_b += b * w['holds_set_name']; first_b += b * (w['oldest_name'] < 10)
        end = wm if half == 1 else we; beg = ws if half == 1 else wm
        addup += abs(sum(bs) - log2(beg / end)) < 1e-9
        bits_tot += sum(bs); gains.append(sum(bs))
        if bs: top5.append(sum(sorted(bs, reverse=True)[:5]) / sum(bs))
    sh = lambda c, n: {k: round(v / n, 3) for k, v in sorted(c.items())}
    print(f' half {half}: old writes/hist {n_old/len(recs):.1f}, stopping share {n_stop/n_old:.4f}, stopping/hist {n_stop/len(recs):.2f},'
          f' bits/stopping write {bits_tot/n_stop:.5f}, gain/hist {bits_tot/len(recs):.4f}, top5 median {st.median(top5):.3f}, bits add to gain on {addup}/{len(recs)}')
    print(f'   set name: base {base_set/n_old:.4f}, stopping {set_c/n_stop:.4f}, bits {set_b/bits_tot:.4f} | name<10: base {base_first/n_old:.4f}, stopping {first_c/n_stop:.4f}, bits {first_b/bits_tot:.4f} | both {both/n_stop:.4f}')
    print(f'   steps apart from the set: old writes {sh(dist_all, n_old)}; stopping writes {sh(dist_stop, n_stop)}; bits {sh(dist_bits, bits_tot)}')
