# Physical replay of the rank-483 order collision

The two named tapes begin with the same eight-name law. They each make 483 legal payments and reach 1,940 living names. The entire named correspondence preserves \(C\), all pairwise comparisons and ties among exchange losses, and the complete current menu. It also preserves the part-size list. Nevertheless the two openings give unequal probabilities to the same anonymous two-payment event. [Named tapes and correspondence](../arms/histories.json)

| Check | Result on both openings |
| --- | --- |
| Length and current size | 483 payments, 1,940 names |
| Part sizes with multiplicities | \(2\) twice, \(6\) 37 times, \(26\) 61 times, \(128\) once |
| Offers and refusals | 28,510 offered pairs and 1,852,320 refused pairs |
| Exact raw disagreement table | All 1,880,830 unordered pairs match under the supplied map |
| Weak order of exchange losses | The same 24 increasing levels and the same pair equivalences at every level |

The named pair \((86,2562)\) maps to \((86,2628)\). Its numerical loss changes from \(588469/1237494\) to \(3759851/7837462\) at the same ordinal level. The two ordered sets of numerical values therefore differ, which rules out a relation isomorphism under any renaming. [Exact counts and level correspondence](physical.json)

## Physical calculation

The replay builds the physical incidence tree from the actual named payers at each stage. It counts both old completions along the path between the paying roles. Each prescribed payment has a positive joint count, verifying legality directly before the tree is updated. The calculation uses the exact local parity equations and the two constant exclusions at a physical knot. It does not call the normalized proposal.

At the final tree, directional counts on each incidence give both supports when multiplied. An incidence whose product vanishes at one value fixes that bit. Cut all those incidences and substitute their supported values. The remaining components are the factors of the missing relation, by the physical factorization theorem. The replay derives the split from the actual supports and checks that the product of the factor counts equals the original complete missing count. Components with no living names have count one. [Physical incidence calculation](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) · [Exact local counts](../../TWO-COUNTS-20261212-001/tree/check.md)

Each within-factor test chooses a pair type according to both supplying knots under the named map. The 2,819 representatives represent all 28,510 within-factor pairs. If the counts of completions in the two equal orientations are \(P\) each, the counts in the two opposite orientations are \(Q\) each, and \(O\) of the opposite completions work in both orientations, then the factor mass, unequal-word count and exchange-loss numerator are \(2(P+Q)\), \(2Q\) and \(2(Q-O)\). The global missing disagreement count follows by multiplying the factor count by the masses of all other factors. Subtract it from \(2^{1939}\) to get the allowed disagreement count \(C\). Both openings have the same full missing count. A crossing pair has missing disagreement fraction \(1/2\) and exchange loss \(1/2\) by independence, fair letter marginals and the fixed parity within each factor. All such pairs are refused. A single table of corresponding exact loss levels, including the cross-factor value, is strictly increasing. It therefore certifies the entire ordinal array, ties included.

## Anonymous payment odds

Let \(D\) say that both payers of the second observed payment came from the first observed issue. Every possible first pair was priced. If its opening part has size \(s\), the pair costs \(2/[1940(s-1)]\). If the actual successor part containing the six fresh names has size \(s'\), all 15 internal fresh pairs are offered and their combined probability is \(30/[1944(s'-1)]\). No opening names are recognized by this event. [Exact price and complete successor-size distributions](priced.json)

| Opening | \(P(D)\) |
| --- | --- |
| A | \(4678813587115142785553/6784053092648399230913250\) |
| B | \(135126206815083345341/196222801132642394360250\) |
| A minus B | \(726137004893152/697144404626803228095 \approx 1.041587654\times10^{-6}\) |

For each distinct active factor, the pricing calculation tries every pair of supplying knots and counts its named multiplicity. It updates the original physical tree and recomputes the part containing the new six. Repeated factor shapes reuse a price only when their entire typed reduced incidences match, including fixed bit values, live counts and knot types. Such a match carries the actual factor relation, and disjoint spectator factors have no effect on its conditional outcome. The weighting still includes the competition from every spectator. The two openings' three spectator factor types contribute identically.

This is a comparison at immediate observation. It does not price a later tape conditioned on complete replacement or determine the earliest rank where an order collision is possible.

## Reproduction

Run from the repository root.

~~~sh
timeout 30s prlimit --as=536870912 -- python3 -B research/ORDER-EXCHANGE-20261215-001/replay/physical.py --pilot 100
timeout 45s prlimit --as=536870912 -- python3 -B research/ORDER-EXCHANGE-20261215-001/replay/physical.py
timeout 40s prlimit --as=536870912 -- python3 -B research/ORDER-EXCHANGE-20261215-001/replay/physical.py --price-pilot 25
timeout 60s prlimit --as=536870912 -- python3 -B research/ORDER-EXCHANGE-20261215-001/replay/physical.py --price
~~~

The first 100 payments on each side took 0.08 seconds and the full table comparison took 1.12 seconds at 29 MiB. A pilot of 25 first-pair types in the core took 0.094 seconds for the pricing step. The full price computed 3,142 first-pair types in 12.65 seconds at 34 MiB.
