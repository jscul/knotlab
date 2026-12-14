# Confirmed with fixes

The mean width passes the frozen test, and the final density is 0.06394 joint conditions per part. I reproduced all twelve histories and the outcomes of every named payment. Three checkpoint blocks that were counted as single conditions split into two. All five seed-106 payment trials were withheld from the replay. In a separate check, **every one of the 94 partners that could pay the binding name on both tapes healed the loss**. The 83-birth tape supplies the sole two-label block whose missing-word predicate still binds the labels after the replay-only names are forgotten.

## What the frozen predictions say

The drawing for the ten histories chooses a live name uniformly and then a different name uniformly in its part. At each checkpoint I give equal weight to every joint condition across those histories when calculating the mean width. For conditions per part I divide the pooled count by the pooled number of parts. The two uniform-pair histories are a separate comparison. The table gives the **independent counts after every product is split**, with the archive comparison below. [Frozen instrument](../instrument.md) · [independent histories](growth_name.json) · [uniform-pair histories](growth_pair.json) · [score from archived counts](score.json)

| Births | Conditions / parts | Conditions per part | Mean width | Median | Largest | Wider than 10 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2,000 | 285 / 4,354 | 0.06546 | 10.039 | 10 | 30 | 41/285 |
| 5,000 | 668 / 10,752 | 0.06213 | 10.512 | 10 | 32 | 130/668 |
| 10,000 | 1,379 / 21,567 | 0.06394 | 10.603 | 10 | 42 | 268/1,379 |

The archived 5,000-birth row is 667 conditions and mean width 10.528. The starting value 0.066 in the study is consistent with first computing each history's rate and then averaging the ten. That gives 0.06567 at 2,000. The advisor's close check gives 0.064 at both ends. Only the last checkpoint rounds to 0.064 under either calculation. At 10,000, 1,265 of 21,567 parts (5.87%) held any joint condition. The distinction matters because a part can hold several.

| Prediction | Score | Decisive comparison |
| --- | --- | --- |
| P1 · pooled mean and largest width | Pass | Mean increased 5.63%, below 15%. Largest increased from 30 to 42, below 60. |
| P2 · number of conditions | Pass | 1,379 / 285 = 4.84, above three. |
| P3 · kinds of separated parts in every history | Fail as frozen | All ten have 5–12 coarse kinds, with at least 99.67% in the five most frequent. In the history drawn with seed 308, seven kinds first appeared after birth 5,000 and five by then. The other nine pass all three tests. |
| P4 · largest part free of joint conditions | Fail | 58/80 checkpoints, or 72.5%. The threshold required 64. |
| P5 · fewer conditions per birth under uniform legal pairs | Pass on the stated histories | At 10,000, five conditions / 20,000 births under uniform pairs, against 1,379 / 100,000 under uniform name then partner. These are conditions present at the cut divided by births elapsed. |

For P3 I also checked the coarse kind of every one of the 21,557 separated parts at its birth under exact product factorization. All signatures agreed with the original reading. That repeat of the ten name-drawn histories matched all 80 referee checkpoint draw digests from the first pass.

One correction to the results table matters for P5. The uniform-pair histories drawn with seeds 401 and 402 had **one and two** joint conditions at birth 500. Seed 401 also had one at birth 1,000. Both had zero at births 2,000 and 5,000. The table's “none through 5,000” fails at the earlier checkpoints.

## Independent draws

I regrew seeds 301–310 and 401–402 from the eight-name seed. My implementation of the two-completion law uses a Boolean decision diagram. A fresh six must be mixed. Its parity specifies the two paid-letter completions that must both belong to the old missing set. For a fixed seed, the random indices also depend on the order of the names. I reconstructed that presentation separately, including redrawing an identical partner, removing the two paid names in order by swapping each with the last live name, and appending the six fresh names. At the first birth the successor has two plain mixed sixes with odd total parity. Before the long runs, four 500-birth preflights matched the archived observations. At 10,000, all **94 comparisons per seed** matched on all twelve histories using the study's counting rule, including the checkpoint histograms, largest-part counts, coarse-kind frequencies and births at which kinds first appeared. The archive supplies no original paid-pair digest for a birth-by-birth digest comparison. The referee files include the new digests. [Law identities](../../EIGHT-MAKERS-20261211-001/proof/identities.md) · [referee law](law.py) · [drawing and census](draw.py)

Each cell gives **joint conditions / parts, mean width, largest width** after exact factorization. Full width and variable-count histograms are in the independent histories.

| Seed | 2,000 births | 5,000 births | 10,000 births |
| ---: | --- | --- | --- |
| 301 | 23/443, 10.83, 18 | 63/1,075, 10.84, 30 | 136/2,150, 10.43, 30 |
| 302 | 25/449, 10.24, 22 | 64/1,072, 10.38, 22 | 132/2,156, 10.87, 30 |
| 303 | 26/455, 10.58, 18 | 62/1,068, 10.71, 22 | 146/2,143, 10.69, 38 |
| 304 | 34/429, 10.21, 22 | 56/1,082, 10.43, 32 | 116/2,164, 10.61, 26 |
| 305 | 21/434, 9.62, 14 | 82/1,075, 10.27, 26 | 138/2,151, 10.64, 28 |
| 306 | 32/418, 10.56, 30 | 61/1,075, 10.21, 18 | 142/2,155, 10.99, 36 |
| 307 | 27/444, 9.56, 14 | 72/1,078, 10.49, 24 | 129/2,154, 10.28, 22 |
| 308 | 35/428, 9.63, 18 | 78/1,086, 10.49, 32 | 161/2,160, 10.43, 32 |
| 309 | 31/424, 9.77, 14 | 65/1,067, 10.38, 18 | 149/2,173, 10.60, 38 |
| 310 | 31/430, 9.55, 14 | 65/1,074, 10.98, 28 | 130/2,161, 10.48, 42 |

## What counts as a joint condition

I work with the part's **missing** words and write its declared total parity separately. For a block predicate on the remaining variables, I split every disjoint product. A resulting factor counts as joint if it involves at least two physical names and its words differ from the complete set of mixed words of its names at the parities it admits. This treats a mixed even six and an opposite pair as plain. An explicit name contributes its letter, while a mixed group contributes one parity bit. Width counts all the physical names involved. The choice of how to expose the part's total parity is part of the instrument.

For a proposed split of a finite nonempty relation, the product of its two projection counts equals its word count exactly when the split is a product. One implementation factors Boolean decision diagrams. A second works on word tables. Fix one variable and factor the smaller of its two nonempty restrictions. Any factor independent of that variable must occur in both restrictions with the same projection and an independent remainder. Testing these candidates recovers the finest product without a limit of eight variables. All 65,809 nonempty relations on up to four variables agreed with a check that tried every cut. A control with 12 variables yielded two interleaved six-variable factors. Removing a single word made all twelve joint. [Factor check](factor_audit.py) · [control results](factor_controls.json)

The test also covers splits through a mixed group of at least three names. Fix an admissible assignment outside that group. If both group parities work, a proposed split can splice two mixed words with a single 1 on opposite sides into the excluded all-zero word. If only one parity works, choose a mixed word of that parity with a 1 and a 0 on opposite sides and exchange them. Splicing the two words changes parity. Thus a genuine product keeps the whole group together. Expanding group bits with their exact counts of mixed words checks the plain/joint classification on physical names. Literal expansion and all cuts agreed in 825 small relations.

There is a limitation to the study's representation test. Take a mixed even six, a relation obtainable by paying a separated opposite pair. Describe five of its names as a mixed group and require the sixth letter to equal their parity. This gives exactly the same physical words because an even word whose first five names are constant must be constant on all six. The grouped description passes the study's syntactic “joint” test, while the direct physical-word test gives plain. This is a control for a possible false positive under recoding. A single name, a single mixed group and the fully enumerated mixed words at their admitted parities are all genuinely plain.

**The original twelve wide blocks tested on seeds 301 and 302 at birth 10,000 are prime.** So are all 80 blocks above eight variables in the ten name-drawn histories at that birth. Across all eight checkpoints, 3 of 221 observations above eight variables were products. Each stored block had 11 variables. The cardinality of each product equals the number of words in the block.

| Seed and birth | Stored width | Exact widths | Variable counts | Product of word counts |
| --- | ---: | --- | --- | ---: |
| 306 at 7,000 | 21 | 9 and 12 | 4 and 7 | 14 × 88 = 1,232 |
| 309 at 5,000 | 21 | 12 and 9 | 7 and 4 | 88 × 14 = 1,232 |
| 309 at 7,000 | 29 | 16 and 13 | 7 and 4 | 80 × 12 = 960 |

Both factors in each row are joint. No sampled plain block hid a joint condition, and no sampled joint block became wholly plain. At birth 7,000 exact splitting raises 946 to 948. The 68-name condition at birth 250 in seed 304, despite its size, is prime. As a separate certificate on the physical names, give each 1 twice the weight of a 0 in that block. Any product split would make names in different factors independent under this weighting. A collection of 67 dependent pairs ties together all 68 names, ruling out every split. The auxiliary weighting certifies irreducibility for this finite predicate. [Named-letter certificate](factor_304.json)

An exact split also leaves every P4 presence flag unchanged. The full audit covered 319,383 block observations across both weightings and eight checkpoints. These totals count a surviving block again if it appears at a later checkpoint. [Pooled exact audit](growth_summary.json)

## Width, depth and the tail

A group's names must form a mixed word. Once this holds, the condition outside the group can read its parity in one bit. A directly checked history illustrates how the two counts can move in opposite directions. From the eight-name seed, pay (1,2), then (3,4), (5,6), (7,8), numbering fresh names from 9. At the last three births the joint condition binds **10, 14, 18 names** and reads **5, 4, 3 variables**, respectively. The compressed relations have 30, 14 and 7 words and pass every product cut. In the last one, three fresh mixed sixes can have any parity combination except three odd parities. The untouched six can supply either parity required by the rest of the part. [Direct two-completion check](score.py)

This also supplies a check on the proposed dilution mechanism. The successive conditions occupy 10/16, 14/20 and 18/24 of their part's names. Their share increases on this legal sequence. A probabilistic argument about how often such runs end has to allow for that increase. Width measures how many names a condition involves. Measuring depth would also require an account of which earlier conditions a birth used, what survives a division, and whether the resulting relations differ after renaming.

In the independent census the average numbers of compressed variables were **4.565, 4.732 and 4.727** at 2,000, 5,000 and 10,000 births. At 10,000 all 1,111 conditions of width 8, 9 or 10 had the one-birth form “if the new six is odd, the remaining names must be mixed.” For 881 of the 1,379 conditions I also found the birth that paid two names in a plain group and left that same six and those same remaining names. This supports the study's “most” claim under its condition weighting.

The frozen STOP is justified for its comparison of the two endpoints. The data establish neither stationarity of the width distribution nor a bound on it. The pooled maxima at the **eight** checkpoints are 68, 22, 26, 30, 26, 32, 52 and 42. The 68 came from the history drawn with seed 304 at birth 250. A maximum over conditions present at a checkpoint can decrease. The share of conditions above width 10 rose from 14.4% to 19.4% between 2,000 and 10,000. Weighting live names instead, the shares belonging to these conditions were 606/80,080 (0.76%) and 4,412/400,080 (1.10%). Neither statistic establishes a vanishing share. A few observed widths also say little about how long any one condition lasts.

A tail study would have to specify what it samples, for example the fraction of conditions present above each width at a named birth, or the greatest width a newly formed condition reaches before it ends. Those have different weightings. For the first, measure exceedance counts, their denominators and history-to-history variation at predeclared later checkpoints. For the second, follow each condition's births and divisions, keep unfinished lifetimes visible, and record the part size, number of group parities and number of names. Compare candidate rates of decay on held-out histories with enough observations at the tested widths. Conditional on the next birth being in a part with w names in the marked condition and r outside it, the chance both payments are inside is w(w−1)/[(w+r)(w+r−1)]. Multiplying successive chances at fixed r describes only a run that preserves this count and the marked condition. A tail argument must account for births that change r, split the condition or end it. An exponent, an asymptotic bound or an almost-sure ending claim requires additional evidence or a proof about the birth law. The sampled maxima alone decide none of them.

## What the two labels share on replay

I withheld the named birth and each subsequent birth using a name a withheld birth introduced. I followed the actual descendants for 240 family births, or to the end of the 83-birth tape. Each row has exactly one replay part containing common names of both labels. A direct kept pair comprises two such common names with different labels in the same replay part. [Independent replay](replay.py)

| Omitted birth | Global / family birth at reading | Replay part size | Two-label blocks | Names / compressed variables in that block | Common names of the two labels in it | Direct kept pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seed 103, birth 213 | 516 / 240 | 1,364 | 1 | 24 / 12 | 1 + 22 | 29,150 |
| Seed 105, birth 33 | 284 / 240 | 814 | 0 | — | — | 30,800 |
| Seed 106, birth 135 | 1,425 / 240 | 306 | 1 | 38 / 13 | 1 + 36 | 7,164 |
| Seed 110, birth 89 | 945 / 240 | 172 | 1 | 32 / 11 | 2 + 26 | 2,496 |
| Recorded 83-birth tape, birth 35 | 83 / 41 | 60 | 1 | 54 / 21 | 5 + 48 | 480 |

**Four blocks contain both labels. Only one still binds the two labels when its replay-only names are forgotten.** For this extra test I projected the block's missing-word predicate onto its common names, then asked whether every permitted word of one label can be combined with every permitted word of the other. On seeds 103, 106 and 110 every combination works after forgetting, respectively, name 582, name 477 and names 214–217. On the 83-birth tape, forgetting name 207 leaves 878,742,842,572,800 permitted common words, fewer than the 927,728,507,289,600 obtained by multiplying the two label projection counts. This is a strict cross-label condition on those common names. Two methods gave identical counts, one using Boolean decision diagrams and one enumerating the smaller label and the replay-only names directly. [Projection test](label_projection.py) · [exact counts](label_projection.json)

This extra test concerns a **local missing-word predicate**. Including the whole part's total parity and other blocks gave the same product verdict by common label in each case. On seed 105 the full replay part has a shared even total parity and no two-label block. Its four replay-only names (120, 184, 186, 187) can absorb either parity for every permitted common word of their block. A difference of exactly one bit between the factual and replay readings does not follow. The physical allowed states are a separate reading. Because the missing words on a part have fixed parity, every proper projection of that part's allowed states is free. [Whole-part counts and parity test](replay.json)

## What paying the binding name tested

Names 581 (seed 103), 480 (seed 106), and 213 and 218 (seed 110) were all unpaid in their original 1,500-birth tapes. Starting from each tape end, I regenerated the five partner draws and appended the corresponding factual birth. The withholding rule determines whether this birth is also applied on the replay. That distinction changes the interpretation of the trial. [Recorded trials and all 94 additional partner checks](replay.json)

| Omitted birth | What the factual continuation pays | What reaches the replay | Direct kept pairs after the added birth |
| --- | --- | --- | ---: |
| Seed 103, birth 213 | 581 with each of 7,602, 920, 3,641, 7,793 | All four payments | 146,120 → 0 in each |
| Same loss | 581 with 6,402 | Withheld. Partner came from withheld birth 1,066. Name 581 stays live on replay. | 146,120 → 146,068 |
| Seed 106, birth 135 | 480 with the five recorded partners | All five withheld. Name 480 stays live on replay. | 6,948 → 6,912 in each |
| Same loss, extra control | 480 with every partner legal in fact and on replay | All 94 payments, tested separately | 6,948 → 0 in every case |
| Seed 110, birth 89 | 213 with 218 | One possible payment. It consumes both names on replay. | 5,808 → 6,000 |

Thus the recorded outcomes “four of five”, “five stay kept” and “stays kept” are numerically correct. Seed 106 gives positive evidence that paying 480 **on the replay** heals the loss at this tape end. Seed 110 supplies a genuine counterexample to the claim that paying the binding names always heals. Direct pairs are counted among names still common after the added birth, so their count can fall even when the replay applies no birth.

For the seed-105 loss at birth 33 I also continued past the study's variable limit. The loss was still kept with 120,224 direct pairs after global birth 733, 127,296 after birth 734, and **430,560 after birth 1,500** (1,370 subsequent family births). Persistence after the recorded tape ends remains open.

## Referee position

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · finite width and replay claims | Successful with fixes | Twelve draws and five replays reproduced |
| Local direction · width at the frozen endpoints | Retire this comparison | P1 passes after exact factoring |
| Broader exploration · what a lineage retains | Known alternatives | A common-name condition survives on the 83-birth tape |
| G5 Dynamics and G17 meeting patterns | Obstruction learned | Width alone cannot decide depth |

**Next step:** Research directions — selected: #1. STOP on the frozen finite comparison.

| # | Direction | Payoff | Concreteness | First step and stop condition | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Tail of width and condition ancestry under uniform name then partner | 2/3 | 3/3 | Predeclare the sampling unit and later checkpoints. Stop when held-out histories distinguish proposed decay rates or give too few exceedances to distinguish them. | Proposed |
| 2 | Relation retained by the common labels on the 83-birth tape | 2/3 | 3/3 | Identify which common-word combinations fail. Stop with an exact predicate or a demonstrated limit of this reading. | Alternative |

**Corrections:** Narrowing. Three stored blocks split. The early uniform-pair counts, seed-106 payment interpretation, cross-label reading and claims of stationarity need the qualifications above. The narrow 2,000-to-10,000 width comparison stands.

**Goals:** G5 Dynamics and G17 meeting patterns assessed on the stated finite samples.

**Assumptions:** The eight-name law, the seed and the two registered draw weightings were taken as given. The extra projection explicitly forgets replay-only names in the missing words.

**Scaffolds:** The presentation order required for a seed match, the coarse kind, the residual predicate after exposing parity, the checkpoints, the hand-built continuations, and the auxiliary weighting used to certify the 68-name factor. The additional seed-106 trials enumerate feasible partners at one tape end. Longer histories, an asymptotic tail, independent original draw digests and equality of the full factual and replay laws remain unverified.
