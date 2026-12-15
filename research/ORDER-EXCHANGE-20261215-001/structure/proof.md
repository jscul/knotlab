# When every part has at most twenty names

For the eight-name growth law, suppose the largest permitted part has at most 20 living names. Add the sorted list of part sizes to the raw disagreement counts and the single weak order of all exchange losses. **Every matching of these observations preserves the entire named relation**, at any finite age and any total population. The size list can be dropped when both competitors are restricted to this class. The bound is on each part separately. These assertions combine an exhaustive finite component comparison with a product argument.

## Inputs and finite coverage

Write $H$ for the missing words, $Z=|H|$, $u_{ij}$ for their disagreement fraction and $d_{ij}$ for the fraction they lose on exchanging $i,j$. For a reached roster, the raw counts give $Z$ and all $u$ by the [earlier normalization](../../PAIR-FORECAST-20261215-001/inverse.md). On any one part the two fractions are exactly the local ones because the missing words form a product. Internal pairs have $d<1/2$ and cross-part pairs have $d=u=1/2$. The [existing reduction](../../OLD-MEETS-NEW-20261212-001/bound/proof.md) covers each reached part by a normalized description. It can also list descriptions with no known legal history.

For **one part** forget its own mass. Match its exact $u$ and the weak order of $d$ restricted to pairs in it, retaining all ties under one bijection. [The comparison](compare.py) enumerates all the previous normalized descriptions and obtains integer counts by the established exact site recurrence. For each description it sorts its exchange counts, replacing them by consecutive ranks. Each entry is its rank and reduced $u$. The least rank is never assigned a numerical value for this comparison. The mass enters the count arithmetic but is never a matching condition.

| Names | Descriptions | Pairs of descriptions passing entry-multiplicity filter | Pairs admitting a single named matching | Matches with equal mass |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 0 | 0 | 0 |
| 4 | 2 | 0 | 0 | 0 |
| 6 | 6 | 0 | 0 | 0 |
| 8 | 21 | 0 | 0 | 0 |
| 10 | 69 | 0 | 0 | 0 |
| 12 | 283 | 0 | 0 | 0 |
| 14 | 1,208 | 0 | 0 | 0 |
| 16 | 5,657 | 2 | 1 | 0 |
| 18 | 27,683 | 12 | 1 | 0 |
| 20 | 141,739 | 101 | 3 | 0 |
| **All** | **176,669** | **115** | **5** | **0** |

These are pairs of *distinct* descriptions. Internal symmetries of the same description need no enumeration here. Any map preserving its weak order sends each rank to itself, hence preserves its actual numerical loss. Between distinct descriptions any order-preserving bijection must match the same two increasing lists level by level. Finding one matching therefore decides which numerical levels **every** matching transports.

The filter uses the histogram of the full pair entries, with all physical multiplicities. After a hash lookup it requires exact equality of histograms. It then groups names whose transposition fixes that complete **observed table**, by comparing their entries to every third name. This defines equivalence classes, since $(ij)(jk)(ij)=(ik)$. A matching must carry a whole class to a class of the same size and internal color. Backtracking tries every such class correspondence consistent with the already checked pairs. Each returned map undergoes a full named-entry check. An artificial control compares a cycle of six with two disjoint triples. Equal entry multiplicities and equal rows up to permutation pass the filters, while the full named comparison rejects. Another control changes a zero least loss to a positive least loss without disturbing the matching. [Registered sizes](through-18.jsonl) · [Stress size](size20.jsonl)

## All five alternatives

Each has four incident groups with binary parities at a central requirement. In the first description $Q$ requires exactly one zero. In the second $T$ requires even sum and excludes all four zeros. Both have the same groups. A plain group supplies its parity. The modified eight-name group in the last row has three free letters and a mixed five. Its reported bit is the complement of their joint parity, as required at its two-incidence parity site. The table gives the different descriptions' full increasing lists of exchange losses.

| Group sizes | Missing words $Q,T$ | Losses at $Q$ | Losses at $T$ |
| --- | ---: | --- | --- |
| 4, 4, 4, 4 | 16,384 and 28,672 | 0, 1/4 | 0, 1/14 |
| 4, 4, 4, 6 | 65,536 and 114,688 | 0, 1/4 | 0, 1/14 |
| 4, 4, 4, 8 | 262,144 and 458,752 | 0, 1/4 | 0, 1/14 |
| 4, 4, 6, 6 | 262,144 and 458,752 | 0, 1/4 | 0, 1/14 |
| 4, 4, 4, modified 8 | 245,760 and 430,080 | 0, 1/30, 1/4, 4/15 | 0, 1/30, 1/14, 1/10 |

For pure groups of at least four, fixing any two names leaves every group parity available with equally many fillings. Every $u$ is $1/2$. In separate groups the bits disagree half the time at each fixed pattern of parities. Swapping different bits toggles both group parities. At $Q$ the exchange then fails in two of four patterns, when neither of those groups holds the unique zero. At $T$ it fails in one of seven, when exactly those two groups are one. In the modified group the three free names still make its bit balanced. Every row has mass ratio $4:7$ and **every** matching carries $1/4$ to $1/14$.

A [separate bit-table calculation](literal.py) constructs the missing words themselves and takes every named transposition, including those inside and across the modified group. It verifies all five rows. A group of size two is a negative control. When its mates are the two probes, their $u$ is $3/4$ at $Q$ and $4/7$ at $T$. The weak orders still agree with four groups but this pair distinguishes them. [Literal receipts](literal.json)

The smallest pair also illustrates why the mass matters. Pay one letter from each of the first two fours, then test whether a letter in the third four can meet a fresh letter. Missing requires a mixed new six and *both* old fillings at the designated paying parity. At $Q$ the two patterns differing in the two paying group bits can both have one zero only when both untouched groups have parity one. Flipping a letter in the third group alone on the old side is impossible. At $T$ both patterns are legal whenever the fourth group has parity one and the total parity is appropriate. The literal update gives 126,976 and 380,928 missing words, respectively. Of these, 0 and 245,760 also stay missing when the third-group letter and a specified fresh letter are both flipped. **This local marked difference is excluded as a full-opening counterexample** by the earlier recoverable mass. This calculation gives no history from the seed for either local description.

## How the mass and order combine across parts

First suppose the named parts align under the proposed matching. In two matched parts of at most 20 names, the comparison above leaves two possibilities. If the normalized description stays the same, it has the same local mass and each loss is preserved. Otherwise one of the five rows applies. A $Q$-to-$T$ change sends some local pair with loss $1/4$ to $1/14$. A $T$-to-$Q$ change sends some pair with loss $1/14$ to $1/4$. If both changes occurred, comparing these two pairs across the **whole** roster would reverse a strict inequality. Thus every change has the same direction. Each multiplies the local mass by $7/4$, or each multiplies it by $4/7$. The product would change, contradicting the total $Z$ recovered from the ordinary counts. Consequently every internal numerical $d$ is preserved. Every cross-part $d$ is $1/2$. The [exact two-table inverse](../../OLD-MEETS-NEW-20261212-001/general/proof.md) now gives the entire named relation for the proposed matching. The argument also works with additional aligned parts of arbitrary size for which the matching is independently known to preserve the missing factor.

If the sorted size list is supplied, its length tells whether the roster is one part or several. In the latter case exactly the pairs at the greatest rank cross parts, recovering their membership. This is enough to apply the product argument even against a competitor originally allowed arbitrary part sizes. Without the list, restrict **both** candidate openings to largest part at most 20. At $N>20$ they necessarily have multiple parts. At $N\le20$ the only reached openings are the seed through three payments, covered including every symmetry by the [physical census](../census/README.md). Thus the named conclusion holds on that entire restricted class without further disclosure. For an arbitrary competitor and $N>20$, promising only that one candidate has small parts does not force the other one to have multiple parts from this argument.

Preserving the relation transports each legal join and hiding operation, hence all marked successor data. Shared draws transport all anonymous future records jointly with complete replacement as in the [earlier coupling](../../PAIR-FORECAST-20261215-001/inverse.md). The registered size bound establishes no numerical calibration for a competing part of 22 or more names. The case counts are coverage figures without a weighting of histories.

## Reproduction

Run from the repository root. The size-14 pilot examined 160 descriptions in 0.023 seconds. The first 700 at size 20 took 0.269 seconds, projecting roughly 55 seconds for 141,739. Completion through 18 took 7.44 seconds summed across rows, including 6.22 at size 18. Size 20 took 42.50 seconds and at most 114,664 KiB resident. The direct 14-name two-group-letter control took 0.002 seconds. The five direct tables and the marked update took 0.60 seconds. The program uses no random sampling.

~~~sh
prlimit --as=1073741824 -- python3 -B research/ORDER-EXCHANGE-20261215-001/structure/compare.py 2 18
prlimit --as=1073741824 -- python3 -B research/ORDER-EXCHANGE-20261215-001/structure/compare.py 20 20
prlimit --as=536870912 -- python3 -B research/ORDER-EXCHANGE-20261215-001/structure/literal.py
~~~
