"""Origin prices for the choice.md table: named price (prices.json) times the number of
name pairs with the same pair of origins, through the seventh payment from each opening,
and the fifth payment alone.  Origins: seed 1-8 is origin 0, the k-th issue is origin k."""
import json
from fractions import Fraction as Fr
from math import comb

def origin(x):
    return 0 if x <= 8 else (x - 9) // 6 + 1

def table(rec, prior):
    living = set(range(1, 9)); nxt = 9
    for s in prior:
        a, b = s['pair']; living -= {a, b}; living |= set(range(nxt, nxt + 6)); nxt += 6
    out = []
    for s in rec['steps']:
        a, b = s['pair']
        oa, ob = origin(a), origin(b)
        av = lambda o: sum(1 for x in living if origin(x) == o)
        slots = comb(av(oa), 2) if oa == ob else av(oa) * av(ob)
        out.append((Fr(s['named']), slots))
        living -= {a, b}; living |= set(range(nxt, nxt + 6)); nxt += 6
    return out

d = json.load(open('prices.json'))
res = {}
for k in ('negative-clear', 'negative-copy', 'positive-clear', 'positive-copy'):
    t = table(d[k], d[k]['prior'])
    p7 = Fr(1); n7 = Fr(1)
    for named, slots in t[:7]:
        p7 *= named * slots; n7 *= named
    res[k] = dict(fifth_named=str(t[4][0]), fifth_origins=str(t[4][0] * t[4][1]),
                  through_seven_origins=str(p7), through_seven_named=str(n7),
                  final_named=str(t[-1][0]), final_slots=t[-1][1])
for o in ('negative', 'positive'):
    res[o + '_copy_over_clear_through_seven_origins'] = str(Fr(res[o + '-copy']['through_seven_origins']) / Fr(res[o + '-clear']['through_seven_origins']))
    res[o + '_copy_over_clear_through_seven_named'] = str(Fr(res[o + '-copy']['through_seven_named']) / Fr(res[o + '-clear']['through_seven_named']))
print(json.dumps(res, indent=1))
