# Which questions does one pair count answer?

Use [the registered law and observation](design.md). The state is the relation R of allowed words on the N living names, up to simultaneous renaming. Write H for its complement and C for the full matrix of disagreement counts in R. Entries are indexed by pairs. Pair membership is retained. Dividing by the number of allowed words gives a rate. A bond distance is the least size of a bond containing the pair minus one. On this living relation all those distances are \(N-1\) by the [single-parity argument](../RELATION-GROWTH-20261215-001/first.md). None of the tests uses that number as a pair count.

## A free consequence of the table

**The count matrix determines the number of allowed words at every reached rank.** At the seed that number is 130. Otherwise, the latest six U enter the missing relation only through mixing and parity. Indeed the two hidden letters must both be missing at the two fillings of parity \(1+p(U)\), with U mixed. This follows by trying the four hidden assignments in the [existential join](../EIGHT-MAKERS-20261211-001/proof/identities.md). Complementing the whole six preserves its parity and mixing, hence preserves H and R. It exchanges agreement and disagreement on every pair with one member in U and one outside. Every such C entry is \(b=|R|/2\).

There is no need to identify U. Find the numerical value occurring at least \(N-6\) times off the diagonal in **some one row**. Each of the six rows gives b. No other value occurs more than five times in one of these rows or more than \(N-7\) times in an outside row. Since \(N\ge12\), b is unique. Double it. This recovery uses the row incidences and exact counts alone. It neither selects a reference name nor consults actual ages. In particular giving the total or adding disagreement rates cannot repair a failure.

The count of missing disagreements is \(2^{N-1}-C_{ij}\). Hence we also know their exact fraction among missing words. Complementing every letter gives a bijection of R, so every two-place count of 01 and 10 is \(C_{ij}/2\), and the counts of 00 and 11 each equal \((|R|-C_{ij})/2\). The one raw table gives all ordinary two-place marginals, including absolute normalization. This does not identify which settings of the **other** letters were shared between two possible fillings.

**One sufficient additional measurement.** Exchange the two letters in a missing word and ask what fraction cease to be missing. Add this fraction on every pair. With the recovered missing disagreement fraction these are precisely the inputs of the [all-rank inverse](../OLD-MEETS-NEW-20261212-001/decision.md), extending the [earlier two-count calculation](../TWO-COUNTS-20261212-001/decision.md). They recover the whole current relation under the same names and therefore every finite future law with the given draw. They do not supply a unique past. Each gain and loss on exchange are paired by the same transposition, so counting lost allowed words works with the recovered normalization too. We have not proved that a whole second table of exact fractions is minimal.

## Three different meanings of prediction

* **A pair offered now.** Transport every named offer under every C-preserving map. This fails first after five meetings. The sizes B alone give the abstract list of complete parts, without their membership. Even the counts and B together can miss which pairs can meet.
* **A payment marked in the table.** A corresponding legal payment should give corresponding entries after the same change, retaining the map on survivors. This fails first after three meetings. Even allowing a new arbitrary matching of the successors fails there.
* **An anonymous record.** An unmarked opening has no distinguished map. When some relation isomorphism exists, shared random choices give identical laws. Specifically map the chosen name and its partner at every step and identify the fresh six arbitrarily. Join and forgetting commute with this operation, as do the prices. The event that all opening names are spent is preserved jointly with every record whose recognition starts within the window. Thus the probability of that event, and every conditional observation law when defined, are equal. Failure of one candidate correspondence does not preclude this argument with another. The first different forecasts appear after nine meetings.

## Independent complete check through five

[Literal calculation](literal.py) · [Counts](literal.json) · [Separate census](census/README.md) · [Review](audit/maps.md)

The direct calculation tries all assignments to every spent name in the written constraints. Group living positions only by the issue in which they appeared, since their permutations are actual symmetries. For each tuple of numbers of ones keep it if no assignment to the hidden letters works. To count missing disagreements on a fixed pair, fix its two values to 01 or 10 and count remaining assignments by binomial coefficients. Subtract from half the full cube count.

The algorithm groups names whose transposition fixes every entry of C. This is an equivalence relation since transpositions generate all permutations on a connected set of swappable positions. For each proposed block of indistinguishable names it checks that **all** distributions of each given number of ones among its physical groups have the same membership in H, also across simultaneous blocks. This is a check that a within-block transposition really preserves H here. It is not assumed beyond the bound. Over the blocks, minimize the list of sizes and complete array of labels under all permutations. For every minimizing permutation keep the corresponding H expressed as full weight tuples. The number of different resulting H lists detects non-lifting table symmetries. Only the least H list with that table is used to merge whole anonymous states. Because all minimizing maps were tried, this last pair of keys is equal exactly on isomorphic relations.

Try every next pair of supplying groups, allowing repetition, with multiplicity the product of their sizes or the binomial count within a group. Eligibility is simultaneous flipping of the two letters in some missing word. Across groups it changes the two counts by one each. Inside a group either there are opposite letters or two possible counts differ by two. These exact tests are the payment identity. Every isomorphism of H carries these choices bijectively to the next, so the retained representatives give the following induction over *all* labelled histories. The birth order fixes the labels of each new issue and the paying pair is unordered.

| Meetings so far | Labelled histories | C types | Anonymous relations | Types with at least one C symmetry that changes the relation |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1 | 0 |
| 1 | 28 | 1 | 1 | 0 |
| 2 | 1,848 | 2 | 2 | 0 |
| 3 | 221,760 | 6 | 6 | 1 |
| 4 | 42,134,400 | 21 | 21 | 3 |
| 5 | 11,629,094,400 | 78 | 78 | 11 |

Every unmarked C type therefore identifies one anonymous relation in this range. Adding B changes none of the counts. The outgoing test at rank five covers 4,283,377,459,200 labelled six-meeting histories. These multiplicities describe coverage, not the probabilities of representative histories. The [extended calculation](census/README.md) uses physical incidence equations and checks **every** possible table correspondence including within-block permutations which need not be true exchanges. It finds equality of anonymous classes through rank eight. This grants no new named inverse.

## Small decisive witnesses

Number the initial names 1 through 8 and each issue consecutively from 9. These numbers are solely for replay. The [literal joins](words.py) construct a binary decision diagram of the allowed table, take its conjunction with the next copy and existentially forget the two payers. No physical incidence equations or exchange reconstruction enter this replay. Each pair is tested by the existence of a common exterior at which both equal or both opposite completions are missing.

**Three.** Spend (1,2), (3,4), (9,10). The living groups are two fours A and B and the intact sixes U and V starting at 15 and 21. In H the total parity is odd. U,V must mix. A must mix or U must be even. B must mix or V must be even. Each assertion follows from trying both completions at its respective double. Complementation within any one even-sized group respects all conditions. The two fours have identical internal C entries 294,144, the sixes 302,592 and every cross 310,016. Exchange U and V alone. Every entry and all 190 offers agree. Yet the payment (5,15) and its transported (5,21) give largest successor counts 5,397,728 and 5,576,288. A change of matching cannot fix unequal maxima. The two resulting states even agree in their next D probability, \(5/126\). One cannot infer an unmarked forecast difference from this example.

For this particular marked ambiguity, one extra yes/no question suffices. Would exchanging the proposed letters lose more than one sixteenth of the 428,544 missing words? That threshold is 26,784. The actual losses are 21,312 and 32,832, so the two answers differ. This threshold is selected after the comparison, only to illustrate the information needed for two alternatives.

**Four and five.** At rank four the [explicit histories](census/README.md#first-marked-failures) give a marked successor permission failure. At rank five use (1,2), (3,4), (5,6), (7,9), (15,21). Exchanging the two sixes beginning at 27 and 33 fixes C, and both size lists are (12,16). Pair (8,27) can meet, while (8,33) cannot. This single opening has two readings of the same marked table. No choice of a different matching can preserve both the marked pair and that answer.

**Nine.** At this rank one count table can describe genuinely different anonymous relations. It can even describe different anonymous part sizes, such as (22,22) and (20,24) in [record 11](census/collisions-nine.jsonl#L11). More importantly, take the [two histories in record 26](census/collisions-nine.jsonl#L26). Each has a single part of 44. The bijection in [the independent calculation](words.json) matches all 946 indexed counts. The number of allowed words is 14,403,015,164,416 on both sides. Every pair may meet and every pair costs \(1/946\).

Let D denote use of two newly issued slots by the very next payment. If the first issue lands in a part of size a, the conditional probability is \(30/[48(a-1)]\). Averaging over every legal pair gives

| Opening | Counts of first pairs by a | Probability of D |
| --- | --- | ---: |
| Left | 28 at 20, 56 at 34, 392 at 46, 470 at 48 | \(2393/165528\) |
| Right | 36 at 24, 48 at 30, 432 at 46, 430 at 48 | \(1721791/118624616\) |

A single payment at the start of a window always looks the same. Two payments suffice here. The right probability exceeds the left by \(1613515/27891612837\). Even the membership list of current offers with every price cannot settle the forecast. The same map preserves all 83 zero-loss pairs as well as their complement. These are exactly the within-issue pairs in each opening. Actual interchangeability implies C interchangeability, and the ten C transposition classes here are precisely the ten individual surviving issues counting the seed. Thus it does not suffice to ask on every pair whether exchange loses *anything*. None of these statements assumes that the observer knows which earlier physical history was followed. Both choices have positive probability.

One extra bit for these two openings is whether **any** exchange loses more than \(11/40\) of the missing words. The maxima are \(19/70\) and \(5/18\), respectively. This illustrative threshold is retrospective. More generally, the [independent replay](reprice.py) checks all 30 pairs of physical representatives for different relations sharing C in the rank-nine census. It verifies every matched entry, size and immediate D price, and finds different histograms of exchange losses in all 30. Ten pairs share B and three of those separate on D. The histogram of losses is therefore sufficient **in addition to C for the anonymous question through nine**. There is no claim that it gives the general named inverse. [All recorded comparisons](reprice.json)

The earlier [prepared eight-name examples](../RELATION-GROWTH-20261215-001/first.md) reproduce 96 disagreements for every pair but 8 versus 12 offers. B distinguishes those preparations. Their failure alone would not answer the present question. The [larger construction](build/proof.md) and [conditional prices](prices/proof.md) separately test complete replacement. We do not assert the earliest possible opening for separation **after** replacement.

## Reproduction

The literal pilot on the seed and ranks two, four and five took at most 0.011 seconds per physical projection and sample histogram. Fewer than 2,000 supplying cases at the planned range, plus all permutations of at most six blocks, suggested seconds to minutes. It took about 12 seconds. The independent direct-join pilot on one nine-payment history with two outgoing tests took 0.093 seconds. At most 55 outgoing types per representative gave an estimate under 15 seconds for the small witness set, which took 1.2 seconds. At this price the additional replay of at most 60 histories was expected to take under a minute. It took 12.4 seconds on 41 distinct histories. The canonical command checks the primitive and rejects an adjacent-exclusion control. Larger projections have a nonempty missing set of one parity by induction using the exact eligibility test. [Further canonical sections](build/checks.json)

~~~sh
prlimit --as=536870912 python3 -B research/PAIR-FORECAST-20261215-001/literal.py
prlimit --as=536870912 python3 -B research/PAIR-FORECAST-20261215-001/words.py
prlimit --as=805306368 python3 -B research/PAIR-FORECAST-20261215-001/reprice.py
~~~
