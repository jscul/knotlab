# What the four-meeting comparison found

**No pair qualified for the odds test.** Within each fixed rule and number of meetings from zero to four, every different unnamed relation gave different qualitative answers. Using one renaming, a difference already appears in how often the answer to the second question is yes. The implication for later records rests on the [coupling argument](certificate/method.md) as well as this finite calculation. [Frozen question](design.md) · [Scope](preregistration.md)

## Exactly what was compared

The rule excludes words by their number of ones. The first copy and every fresh copy use the same rule. Each payment takes two distinct living names, adds a copy on those inputs, then forgets both inputs. A payment must leave at least one word missing. Count only successful payments. An opening is the present relation on the living names, with no labels from its history.

For a missing word, reverse both letters of a pair, even when equal. **S** asks whether this can leave a word missing. **I** asks whether, on a single missing word, each of two different reversals separately leaves a word missing while their combination makes it allowed. If the pairs have one name in common, its letter changes twice. Each entry of I is indexed by an *unordered* pair of different reversals. Only one matching of the living names is permitted for every entry of both questions. It may ignore the groups that issued the names. No number of witnessing words, labels or payment histories is supplied.

| Meetings already made | Laws with openings | Of these, laws with alternatives | Unnamed relations | Comparisons | Matched | Named histories | Already stopped histories |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 43 | 0 | 43 | 0 | 0 | 43 | 21 |
| 1 | 22 | 0 | 22 | 0 | 0 | 720 | 0 |
| 2 | 22 | 14 | 36 | 14 | 0 | 71,820 | 3,360 |
| 3 | 22 | 12 | 78 | 166 | 0 | 12,606,732 | 95,760 |
| 4 | 20 | 12 | 200 | 1,598 | 0 | 3,761,840,232 | 0 |

All 215 combinations of law and rank were included, including empty levels. At four, the 20 contributing laws yield 2, 16, 55 and 127 openings at arities four, six, eight and ten respectively. Of 43 laws, 21 cannot make a first payment and two further laws cannot reach four. Eight of the 20 reaching four give a single unnamed opening there. Counts above are summed *after* making comparisons separately in each law and rank. With m classes the number compared is m(m−1)/2. Named histories count unordered payer choices with a fixed naming of successive issues. They were accounted for by exact multiplicities, with one replayable example per class. They are neither independent trials nor probabilities. [All cells](../../artifacts/SAME-LAW-ODDS-20261215-001B/SAME-LAW-ODDS-20261215-001B-E001_four_meetings/run/comparison.json) · [Full codes, transitions and histories](../../artifacts/SAME-LAW-ODDS-20261215-001B/SAME-LAW-ODDS-20261215-001B-E001_four_meetings/run/levels.jsonl)

## A shorter test inside this catalogue

**Frozen result.** The simultaneous reading separates all 1,778 comparisons. Even the three totals in the contract separate them. This is an exact finite exclusion. No different relations shared the reading, including stopped openings. The 180 comparisons below rank four replicate earlier coverage.

**Found after the run.** Just count how many entries of I give yes. Count each entry once regardless of how many missing words work. If two readings match under one renaming, this count must agree because that renaming permutes the entries. In this catalogue it is different for *every* pair compared. Hence a reader given the law and rank can look up the unique unnamed relation by that single number. The two kinds of I can be combined because both are counted in the same units. There are no fitted weights. The shortcut was observed after execution, without a held-out test or an explanation for its success at every rank.

| Reduced test | Pairs still tied in the 1,778 comparisons |
| --- | ---: |
| Total yes to S | 1,004 |
| Total yes to I on overlapping pairs | 25 |
| Total yes to I on disjoint pairs | 17 |
| Total yes to I including both kinds | **0** |

The cases tied in the two separate counts do not coincide. The sum could still tie by cancellation. Checking the sum directly was necessary. The [reconciliation](review/reconcile.py) reads the complete stored relation tables and answers, projects both sets of representative histories independently of the producer, reconciles all 891 legal transitions of represented types and verifies the count for each opening. The [output](review/reconciliation.json) numbers S, overlapping I and disjoint I as 0, 1 and 2. I_total is the sum of types 1 and 2.

**Example.** Under the six-name rule excluding two and four ones, pay names 1 and 2. Four new names are issued, numbered 7 through 10 for replay. For the next payment choose either 3 and 4, both older, or 3 and 7, one of each. Now all 45 possible pairs of the ten living names work in both cases. The first relation has 264 missing words, the second 252. They cannot be renamings. The first gives 336 + 464 = **800** yes answers to I, the second 252 + 414 = **666**. The identifying difference can be counted without observing which words were missing. Names here tell us how to reproduce the example. The reader need not know a single one of them.

**Why keep the stage.** As a post-run check outside the matched comparison, take the six-name rule allowing exactly even words. At both zero and one payment the joint-failure total is zero. Parity is unchanged by reversing a pair. All pairs can pay, and the next issue always has four names. After one more payment there would be eight or ten living names respectively. The reuse chance is therefore 6/28 = 3/14 or 6/45 = 2/15, also checked by the [price routine](pricing/price.py). The whole reading retains its number of names. For arity greater than four that number tells the rank. Giving only a total removes that information unless the stage or roster is supplied.

## Why this resolves the price question at these openings

Any two histories with matching answers in a cell have isomorphic present relations. Some full-relation isomorphism suffices, even if a particular matching of S and I fails to preserve a selected pair's response. Such an isomorphism preserves every legal competitor, number of partners and stop. With e eligible names and legal partner counts d and f, each unordered payment has probability (1/d + 1/f)/e. Match the new issues and repeat. This couples the *whole* anonymous future at every finite horizon. This conclusion still uses the fixed dynamics and weighting. The bound of four limits the **opening**, not how many later payments the observer may see from that opening. It gives no reconstruction guarantee if one first starts observing at rank five.

The first target probability is unconditional. Both payers of the second future meeting must come from the first future issue. Stopping too early contributes zero. On equality the next check is the entire three-payment record, keeping origin in earlier observed issues, charging all stops before the horizon and integrating out names and draw order. **Zero target pairs reached either pricing test.** No pair of distinct relations was priced and declared tied. There was no sampling, dropped comparison or continuation condition. [Pricing and controls](pricing/README.md) · [Independent observer check](review/observer.md)

The marked example in the prior study illustrates the distinction. The eight-name law excluding 0, 2, 6 and 8 ones has one unnamed opening after its first payment. All 66 pairs are available there. Choosing two names from one of the two groups stops growth after that payment. Choosing one from each leaves 15 offers. In a free draw each group has six members, so 30 pairs give the stop and 36 permit a second payment, always from the newest issue. The probabilities are 5/11 and 6/11 from that **one** opening. Marking two choices cannot produce two starting forecasts. In a different control *changing the seed* gives equal two-payment probabilities of 5/22 and different three-payment event probabilities of 5/44 and 5/176. This exercises the tie rule but is excluded from the census.

## Every law

F lists forbidden numbers of ones. The five class counts are in order from zero to four payments. Last three columns concern four only. An empty entry means no reachable fourth opening. Distinctness of the last column is tested within each row only.

| Arity | F | Classes 0 / 1 / 2 / 3 / 4 | Histories | Pairs | Sorted totals of yes to I |
| ---: | --- | --- | ---: | ---: | --- |
| 4 | 0,2,4 | 1 / 1 / 1 / 1 / 1 | 1,296 | 0 | 0 |
| 4 | 0,4 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 4 | 1,3 | 1 / 1 / 1 / 1 / 1 | 1,296 | 0 | 0 |
| 4 | 2 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 6 | 0,2,4,6 | 1 / 1 / 1 / 1 / 1 | 1,247,400 | 0 | 0 |
| 6 | 0,3,6 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 6 | 0,6 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 6 | 1,3,5 | 1 / 1 / 1 / 1 / 1 | 1,247,400 | 0 | 0 |
| 6 | 1,5 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 6 | 2,4 | 1 / 1 / 2 / 6 / 14 | 858,600 | 91 | 108, 288, 336, 348, 354, 666, 678, 716, 800, 1434, 2544, 2570, 2910, 2916 |
| 6 | 3 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 8 | 0,2,4,6,8 | 1 / 1 / 1 / 1 / 1 | 42,134,400 | 0 | 0 |
| 8 | 0,2,6,8 | 1 / 1 / 2 / 1 / 0 | 0 | 0 | — |
| 8 | 0,3,5,8 | 1 / 1 / 2 / 6 / 16 | 28,425,600 | 120 | 1665, 1707, 1956, 1992, 2859, 3347, 4649, 4685, 5820, 8187, 12109, 23316, 24105, 24141, 24688, 26232 |
| 8 | 0,4,8 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 8 | 0,8 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 8 | 1,3,5,7 | 1 / 1 / 1 / 1 / 1 | 42,134,400 | 0 | 0 |
| 8 | 1,4,7 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 8 | 1,7 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 8 | 2,4,6 | 1 / 1 / 2 / 6 / 21 | 42,134,400 | 210 | 19867, 20082, 20100, 20313, 20751, 23338, 23541, 24075, 24082, 24499, 24684, 24882, 26358, 27483, 27747, 27999, 28018, 28299, 29685, 29916, 30120 |
| 8 | 2,6 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 8 | 3,5 | 1 / 1 / 2 / 6 / 16 | 28,425,600 | 120 | 1665, 1707, 1956, 1992, 2859, 3347, 4649, 4685, 5820, 8187, 12109, 23316, 24105, 24141, 24688, 26232 |
| 8 | 4 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 10 | 0,2,4,6,8,10 | 1 / 1 / 1 / 1 / 1 | 471,517,200 | 0 | 0 |
| 10 | 0,2,5,8,10 | 1 / 1 / 2 / 2 / 2 | 1,436,400 | 1 | 0, 12 |
| 10 | 0,2,8,10 | 1 / 1 / 2 / 1 / 0 | 0 | 0 | — |
| 10 | 0,3,5,7,10 | 1 / 1 / 2 / 6 / 21 | 471,517,200 | 210 | 84620, 84992, 85083, 85166, 85457, 99454, 99847, 100118, 101848, 103040, 103409, 105945, 113776, 115176, 115864, 116914, 117740, 118206, 123221, 123687, 124904 |
| 10 | 0,3,7,10 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 10 | 0,4,6,10 | 1 / 1 / 2 / 6 / 16 | 317,414,160 | 120 | 6536, 6596, 8160, 8394, 11950, 13696, 16808, 16868, 21413, 36061, 47345, 94745, 96519, 98456, 99846, 100328 |
| 10 | 0,5,10 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 10 | 0,10 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 10 | 1,3,5,7,9 | 1 / 1 / 1 / 1 / 1 | 471,517,200 | 0 | 0 |
| 10 | 1,3,7,9 | 1 / 1 / 2 / 6 / 12 | 263,964,960 | 66 | 504, 714, 2310, 4095, 5901, 6356, 13566, 16688, 18368, 42560, 61940, 79916 |
| 10 | 1,4,6,9 | 1 / 1 / 2 / 6 / 16 | 317,414,160 | 120 | 6536, 6596, 8160, 8394, 11950, 13696, 16808, 16868, 21413, 36061, 47345, 94745, 96519, 98456, 99846, 100328 |
| 10 | 1,5,9 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 10 | 1,9 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 10 | 2,4,6,8 | 1 / 1 / 2 / 6 / 21 | 471,517,200 | 210 | 84992, 85457, 85505, 85968, 86936, 100510, 100903, 101848, 103040, 103409, 104531, 105945, 115176, 115864, 116848, 116914, 117740, 118206, 123221, 123687, 124904 |
| 10 | 2,5,8 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 10 | 2,8 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 10 | 3,5,7 | 1 / 1 / 2 / 6 / 21 | 471,517,200 | 210 | 84620, 84992, 85083, 85166, 85457, 99454, 99847, 100118, 101848, 103040, 103409, 105945, 113776, 115176, 115864, 116914, 117740, 118206, 123221, 123687, 124904 |
| 10 | 3,7 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |
| 10 | 4,6 | 1 / 1 / 2 / 6 / 16 | 317,414,160 | 120 | 6536, 6596, 8160, 8394, 11950, 13696, 16808, 16868, 21413, 36061, 47345, 94745, 96519, 98456, 99846, 100328 |
| 10 | 5 | 1 / 0 / 0 / 0 / 0 | 0 | 0 | — |

[Independent proof of coverage](independent/proof.md) · [Independent histories](independent/census.jsonl) · [Review](review/census.md) · [Experiment and reproduction](../../experiments/SAME-LAW-ODDS-20261215-001B/SAME-LAW-ODDS-20261215-001B-E001_four_meetings/result.md)
