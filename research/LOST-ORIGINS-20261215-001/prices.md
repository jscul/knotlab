# What an anonymous reader can tell at eighteen names

Start at six with all odd words missing or with just the mixed even words missing. On each side first spend the six in three doubles, meaning that each payment uses two of the six original names. Each preparation has probability 2/1365, including every other possible pair. Condition on it and call all 18 living names old. The reader does not know their three groups of six. Each further origin is simply the position in growth order of the payment that introduced that six. [Test](principle.md) · [All-matching proof](pool.md)

## Same reading, different prices

| Observed record after the reset | Odd input | Mixed even input |
| --- | ---: | ---: |
| Two payments, each using two old names | 40/77 | 64/119 |
| First two old, then one old and one new | 32/77 | 496/1309 |
| First two old, then one old with the immediately preceding issue for six further payments | 107398213632/4774965367733561 | 44136861696/31722819857603875 |
| Same, for seven further payments | 61379191259136/51946848235573410119 | 0 |
| Nine payments, each using two old names | ≈ 2.101 × 10⁻⁹ | ≈ 1.044 × 10⁻⁹ |

Each row names an event on a single realized history. The reader never needs access to a price or a hidden mark. The [exact receipt](prices.json) includes both nine-payment fractions. The second price on the first row reduces from 704/1309 to 64/119. With three groups of six at the start, 45 of 153 possible first pairs lie inside one group and the rest span two. The first pair has price 1/153 independently of the groups. After a pair crossing groups, on the odd side all 22 still go together. The probability of another old pair is 120/231. On even the third group is separate and the rest are together. The chance of another old pair becomes 6/22 + (16/22)(45/120) = 6/11. After a same-group pair both histories have all 22 together, so both give 40/77. Mixing the two cases in proportions 5/17 and 12/17 gives the first row. Neither two-payment record certifies a history by itself.

**Reading less.** Counting just how many old payers appear gives a decisive record, 2 followed by seven 1s. Every payer born in these steps descends from the same accumulating set of old names. Thus nine old contributions are joined even without telling which new issue provided each second payer. The fourth row is a subset, giving a positive lower bound on this coarser certificate on odd. By contrast the final row extends to an identical *infinite* old-payer count record on both sides. Once all eighteen old names are spent, only zeros remain. Even an infinite record of these counts is not certain to settle the question. Forgetting the old marks while retaining later birth origins has the stronger almost-sure result.

## Exact forward calculation

[Source](price.py) starts at the six, projects out the two payers of each legal payment and obtains all offers from pairs of missing words at the same remaining setting. For each masked old group it multiplies each possible choice of group by the actual number of available slots. A pair from a single group uses an unordered choice of two, and a pair from two groups uses the product of their counts. No probability is assigned to possible assignments of letters. At population N a specific offered pair with degrees a and b has probability (1/a + 1/b)/N. Every name has partners here. Each layer accumulates the mass that did not continue this record as well as the mass that did.

When one old name uses the preceding issue, merge histories only when the projected tables are literally equal after taking the first available slots of their respective groups. In the repeated old doubles case every step uses a disjoint pair from the initial eighteen. A list of pair counts within and between the three hidden groups suffices, up to permuting those groups. Two lists with equal counts give a bijection of pairs and unused names, preserving the groups. Assign the untouched new sixes by that same bijection of pairs. Their order has no effect on the final projected relation, since each is a separate addition on disjoint old inputs and all hidden assignments are quantified together. This permutation applies only to pricing further old doubles, where the observation never asks which of those new issues acts. Earlier path probabilities are added, not assumed equal. None of these computational groupings gives hidden information to the reader.

The first three payments of both records on both inputs took 0.09 s and 21,640 KiB under a 512 MiB limit. The full calculation was expected to take seconds with the merged states. It took 1.50 s at 177,864 KiB.

**Check and repair before release.** The initial forward calculation mispriced the later old doubles. It grouped equivalent states correctly but reused the sorted group counts as if they were still in the retained representative's original order. The [independent replay](replay/README.md) exposed the error. The forward calculation now carries each representative's actual group counts, checks them against the old slots still alive and uses sorted counts only to identify equivalent cases. All 34 prefix, departure and stop probabilities match. The eight-payment certificate and the two-payment prices were unaffected.

~~~sh
r=research/LOST-ORIGINS-20261215-001
prlimit --as=536870912 -- python3 -B "$r/price.py" | cmp - "$r/prices.json"
python3 -B "$r/compare.py"
~~~

## Independent check of the class sizes

A [direct calculation](classes.py) checks the maximum size of one whole parity class by trying every allocation of the selected names among the hidden sixes up to permutation. Within each group it tries every count of fixed ones and every filling count on the selected names. For each fixed exterior it carries the set of possible combinations of selected parity, total parity, whether all groups are odd, and whether every group is mixed. Identical sets are merged. A class works if **all** fillings of its sign belong to the required table. This test neither uses the argument on variable pieces nor assigns prices to the hidden groups.

For r = 2, 3, 4 and 5 it checks 26, 82, 208 and 460 distinct allocations of two or more names. In every case the rival has some placement exactly up to 4(r−1), the drawing side up to 4r. [Counts by size](classes.json) show the total allocations and the numbers working on even and on odd, in that order. A two-group pilot took 0.01 s. The estimate was seconds for the 776 allocations. All four sizes took 0.08 s at 10,844 KiB under the same cap.

~~~sh
r=research/LOST-ORIGINS-20261215-001
prlimit --as=536870912 -- python3 -B "$r/classes.py" | cmp - "$r/classes.json"
~~~
