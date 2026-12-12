# The first write in a released six

The old missing factor consists of the 30 mixed even six-letter words.
Its complement has 34 words, the odd words and the two constants.
For every word on the four retained names and six fresh names, try all
four assignments to the two spent names. The word is missing after the
write precisely when no assignment satisfies both the old allowed table
and the written eight-place table. This produces 432 missing words.
The retained four and fresh six must both be mixed and their combined
weight must be odd.

The check visits every old word, every available pair and every legal
fresh tuple. These are 14,610 trials from old missing-factor words and
16,590 from words outside the old missing factor.

| Old factor word | Spent pair | Minimum distance to the new missing factor | Old word and pair choices |
| --- | --- | ---: | ---: |
| Missing | Both minority names | 2 | 30 |
| Missing | Any other pair | 0 | 420 |
| Possible | All pairs, grouped by attained minimum | 1 | 480 |
| Possible | All pairs, grouped by attained minimum | 2 | 30 |

Spending the two minority names leaves four constant letters. All 32
legal odd fresh words then have distance two. The one legal constant
fresh word has distance three. For a matched failure, start at `110000`
and spend names `0,2` in zero-based order. Thirty completions have
distance zero and two have distance two. Thus the guarantee is specific
to the minority pair when the acting factor begins at distance zero.

The released six is one complete menu. On its first touch, conditional
on the past and the strategy's choices, the first name is uniform among
the six and its partner is uniform among the other five. The two minority
names can be selected in either order, giving $2/(6\cdot5)=1/15$.
This is the exact worst-case conditional probability of a write that
leaves positive distance for every legal fresh choice. The probability
is one when the old factor already has positive distance.

From the repository root, run

```bash
set -o pipefail
prlimit --as=134217728 -- python3 -B research/LIVE-SOLUTION-20261211-001/controls/check.py --pilot
prlimit --as=134217728 -- python3 -B research/LIVE-SOLUTION-20261211-001/controls/check.py \
  | cmp - research/LIVE-SOLUTION-20261211-001/controls/results.json
```

The pilot took 0.19 seconds. The full check took 0.20 seconds and about
13 MiB peak resident memory under a 128 MiB address-space cap.
[Exact counts](results.json)
