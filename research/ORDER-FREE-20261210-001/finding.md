# With no order of births, the line's facts belong to the structure; how often a kind forms belongs to the law; the write that first forces a fact belongs to the order

**The owner's question.** His picture is one fixed structure with no ticks, which births only read. The line grows it one birth at a time under law A and the walk law. Which of its results are about the structure, and which are about the law or the order?

**The structure with no order.** It is every faithful stage: a set of not-all-equal knots whose allowed states show each knot's six words and every other three names all eight, with no pair tied.
- A faithful stage is fixed by its allowed states alone. Its knots are exactly what those states forbid on three names.
- Inclusion orders the stages, and it is not time. A history is one chain through them; a growth law is a weighting on chains.
- The structure fixes which stages there are and what each holds. Saying how often needs a weighting, and the only one the structure supplies by itself is counting each stage once.

**Four classes** (the stand-in advisor's):
- **theorem:** true of every faithful stage, or of every stage that single writes reach, in any order;
- **the stage:** read off one stage, and the same however that stage is read;
- **the law's weighting:** holds on the law's stages, but not on other stages of the same size;
- **the order:** changes when the same stage is read in another order.

## What survives, and where

| Result of the line | Class | Evidence here |
|---|---|---|
| A fixed set's hidden bits only grow | **Theorem** | Lemma 1: along every chain of stages |
| The five-name kind exists. Its least faithful stage has 10 names. The four-name full parity class needs 12 | **Theorem** (exact searches over faithful stages, in no order) | The five-name and parity-stage records stand |
| The least stage single writes can grow has 13 knots; the least faithful one has 11 | **Theorem** about which stages single writes reach | The 11-knot stages are in pieces or hold a self-implying set (Lemma 2′) |
| The gate's refusals | **Theorem** for 98.2% (law A) and 98.8% (walk law) | Those offers fit in no faithful stage at all. 1.5% are avoidable by writing other knots first; 0.2% are blocked for ever |
| Law A's stall (about 45% of histories) | **Theorem** | The four knots on four names have no faithful extension that shares a pair (Proposition 5) |
| How often a stage of 150 names holds the kind | **The law's weighting** | The law's stages: 25 of 32. The same names and knots counted evenly (W1): 0 of 32. With each name's knot count kept (W2): 1. With the 50-name stage kept (W3): 4 |
| Kinds sit on the first names | **The stage** | Read in random orders, each stage puts 75% of its kind sets on its first ten names, against 74% in the law's own order (per stage, 47 stages) |
| Which write first forces a fact | **The order** | Other orders of the same stage pick the law's write 7.1% of the time (per stage) |
| A set hides more at every doubling, by less each time | **The order**: which names the law reads first. Not the final stage | The final 4.6 bits are the same in every order. Gains shrink in the law's order on 25 of 32 histories, and on none in the other orders read by prefix. On the referee's fairer clock (3 histories) the other orders gain at every doubling, but only the law's gains shrink |
| A set's hidden bits rest on the first names | **The stage**: its busiest names and the knots among them | The ten names sharing most knots with the set are the strongest part: deleting their knots keeps none of its bits. Busy names sharing no knot with it keep 0.18 to 0.35. As many knots on late names keep about 0.9. Under law A the busy core is the early names |
| The hidden bits of a set of 16 names with no knot among them, at 150 names | **Holds under every weighting here**; its form is the law's | Median 2.6 bits (W0), 3.0 (W1), 2.2 (W2), 2.0 (W3). The law's stages put more of it in four- and five-name facts (1.5 bits against 0.7); W1 puts more in facts of six names or wider (2.2 against 1.0) |
| The rounds law builds the same in every order (lesson 8.1) | **The stage**, within its class | Each knot it makes (a junction, in those records) is one connected cluster of the unrolled map. Laws making one join at a time built different things in 12 of 14 cases |

## Part 1: what the order adds at the gate (proved; [proof](proof.md))

- **Facts belong to the stage (Lemma 1).** Every fact a stage holds depends only on its knots. Along every chain, a fixed set's words only shrink.
- **The gate and the order (Lemma 2).** Read a faithful stage in an order that holds a pair at each step. Every prefix passes the gate exactly when no knot is implied by the knots before it. Two orders of one stage differ at the gate only through its redundant knots: the knots its other knots imply.
- **Which stages have an order (Lemma 2′).** A set of knots is **self-implying** when each of its knots is implied by the rest of the set. Ignoring held pairs, a faithful stage can be read one write at a time exactly when it holds no self-implying set. With held pairs this is open. The referee found no exception on 7 names or fewer, and none in 872 peelings of grown stages.
- **A whole that no single-write reading builds (Proposition 6).** Take six names in three pairs, and the eight triples that take one name from each pair (the literature's octahedron).
  - They form a faithful, joined stage with 18 states, and each knot is implied by the other seven. A gated history therefore never holds seven or eight of them.
  - It is the closure of four knots no two of which share a pair: design theory's Pasch configuration and its trade.
  - It is the only joined faithful stage with no order on six names or fewer. On seven names every joined stage with no order holds it (the referee's census).
- **Two kinds of refusal (Lemma 3).**
  - A **structural** refusal leaves no faithful stage that contains the offer, reached in any order.
  - A refusal that is **not structural** forces only knot facts on unwritten triples, and writing those too gives a faithful whole. Some of these are avoidable by writing those triples first. Others are blocked for ever, because the whole holds a self-implying set.

## Part 2: the census (exact; [census](census_small.py), confirmed by the referee)

| Names | Faithful stages using every name | Pair-joined | Pair-joined with no single-write order |
|---:|---:|---:|---:|
| 4 | 11 | 11 | 0 |
| 5 | 195 | 180 | 0 |
| 6 | 7,453 | 6,258 | 15 (one up to renaming) |
| 7 (the referee's) | 558,897 | 424,672 | 2,625 (three up to renaming, all holding the 6-name stage) |

## Part 3: the gate on grown histories

**Refusals to 150 names.** On 64 regrown law-A histories (rate seeds from 7,000,000) and 16 walk-law histories, every regrowth equals the stored births.

| | Refused offers | Structural: a mixed word lost / a tie | Not structural: avoidable / not through the stage / blocked for ever |
|---|---:|---:|---:|
| Law A | 89,852 | 75,630 / 12,609 (98.2%) | 1,380 (1.5%) / 32 / 201 |
| Walk law | 17,328 | 13,944 / 3,179 (98.8%) | 100 (0.6%) / 2 / 103 |

Of the 304 blocked-for-ever refusals, 252 would close the 6-name stage: their largest self-implying set has exactly its 8 knots. The rest close larger ones of 12 to 30 knots. So the 6-name whole is not a curiosity. The law offers writes whose whole would hold it, and the gate refuses them, about three times per history to 150 names (252 refusals on 80 histories).

**Redundant knots** (each implied by all the others), on all 250 stored histories:

| Law | 150 names | 1,200 names | The first knot redundant at 1,200 names |
|---|---:|---:|---:|
| Law A | 2.5% (210 stages) | 1.3% (32; 0.87% to 1.83%) | 10 of 32 |
| Walk law | 1.5% | 1.6% | 3 of 16 |
| Arm D | 2.3% | 1.1% | 3 of 12 |
| Tree start | 0% | 0.37% | 7 of 12 |

These knots are where an order shows in the final stage. Each was written before the knots that now imply it. In an order that writes it last, the gate refuses it. The allowed states are the same either way.

**The stall.** Every stalled law-A history regrown here stops on the four knots of four names, as does every one the five-name study's referee regrew. No faithful stage that shares a pair with them contains them (Proposition 5). So the stall is a closed whole, not an accident of the order. How often a history reaches it belongs to the law.

## Part 4: three even weightings of 150-name stages

The first 32 law-A stages at 150 names (W0) and the first 8 walk-law ones were each read under three even weightings ([swap.py](swap.py), [job_weigh.py](job_weigh.py)):
- **W1:** every faithful, pair-joined stage on the same names with the same number of knots, each counted once;
- **W2:** W1 with every name's knot count kept;
- **W3:** W1 with the knots of the 50-name stage held fixed.

Each was sampled by a swap chain with a symmetric proposal from the W0 stage. Each chain is even only on the stages it can reach, which never hold a self-implying set.

| Law A, 32 stages at 150 names | W0 (as grown) | W1 | W2 | W3 |
|---|---:|---:|---:|---:|
| Stages holding the kind (kind sets) | **25 (241)** | **0** | **1 (1)** | **4 (7)** |
| Other forced pinned parities (median) | 3,309 | 178 | 767 | 1,172 |
| Redundant knots (median) | 11 | 0 | 2 | 3 |
| Knots on the ten busiest names (median) | 321 | 163 | 321 | 240 |
| Most knots on one pair (median) | 11 | 5 | 8 | 10 |
| Bits of a 16-name set with no knot among it (median; two sets a stage) | 2.62 | 2.98 | 2.16 | 2.00 |
| … of which four- / five-name / wider facts (mean) | 0.42 / 1.07 / 1.04 | 0.15 / 0.57 / 2.20 | 0.29 / 0.78 / 1.09 | 0.17 / 0.39 / 1.30 |
| Share kept without the ten busiest names outside the set (median) | 0 | 0.014 | 0 | 0 |
| … without ten random names outside the set (median of three) | 0.56 | 0.25 | 0.60 | 0.40 |

- **The kind's frequency is the law's.**
  - Counting each stage of the same size once, no stage holds the kind.
  - Keeping every name's knot count does not bring it back (1 of 32).
  - Keeping the law's 50-name stage brings back a little: 4 of 32 stages, holding 1 to 4 kinds each. Of the 11 stages that held 5 or more kinds, 9 lose them all and 2 keep one.
  - So the kind comes from how the law places its later knots together, beyond the counts per name and beyond the early stage.
  - The walk law agrees: its stages hold the kind on 1 of 8 at 150 names, and on none under W1 or W2.
- **Hidden bits are not the law's.** A set of 16 names with no knot among it hides about as much under every weighting (2.0 to 3.0 bits), and slightly more under W1. What the law changes is the form: its facts are narrower, at four and five names, where W1's are six names or wider.
- **The busiest names carry the bits under every weighting,** even under W1, where no birth order exists. The arm is not matched on knots deleted: the ten busiest names hold about twice the knots of ten random names. Read it as an indication only.
- **Mixing.**
  - Under W1, the knots on names 0 to 9 settle at their even share: 82 against 3m/n × 10 = 80, from 248 under W0. They correlate 0.26 with their start across stages.
  - The kind verdicts agree at the two read lengths on 31 of 32 stages under W1 (one stage held 2 kinds at 5,000 swaps and none at 10,000), and on 29 of 32 under W2.
  - Other candidates were still falling under W1 (218 to 178) and correlate with the start (0.63; mostly through the knot count, per referee R2), so that column is not settled.
  - Referee R2 ran its own W1 and W2 chains from one stage with its own reader, and also found no kind.

**W1 without the pair-joined condition was not run** ([deviation](deviation.md)): it passed the case limit under load.

## Part 5 and after: where a set's hidden bits sit

**The first draft's reading is refuted.** The first draft said the first names matter because they hold the most knots. Referee R1 refuted this on three law-A histories:
- Deleting whole late-born names, matched on the number of knots deleted, keeps 3 to 4 of the 4.6 to 4.8 bits that names 100 to 115 hide at 1,200 names.
- Deleting names 0 to 9 keeps almost none.
- The ten busiest late names remove only 0.4 to 0.6 bits.
- The study's arm "the ten busiest outside 0 to 9" also deleted a name of the set on one history.

**What carries the bits, read without birth labels** (post hoc, after the referees' and the advisor's controls; [partners](partners.py), [split](partners2.py), [controls](partners3.py)). The study read 32 law-A and 16 walk-law histories at 1,200 names, with W the names 100 to 115. W's *partners* are the names outside W ranked by how many knots they share with it. They are chosen with no birth label: under law A, a median of one of the top ten is among names 0 to 9.

| Share of W's bits kept (median) | Law A | Walk law | Knots deleted (law A) |
|---|---:|---:|---:|
| Delete the knots of the ten names sharing most knots with W | **0.00** | **0.00** | 483 |
| … partners ranked 11 to 20 | 0.22 | 0.14 | 299 |
| … the ten busiest names sharing no knot with W | 0.35 | 0.52 | 383 |
| … names 0 to 9 | 0.10 | 0.00 | 401 |
| … as many knots on whole late names (200 to 1,199; about 100 names) | 0.88 to 0.91 | 0.87 to 0.92 | matched |
| Delete only the knots joining W to those ten | 0.18 | 0.01 | 70 |
| … as many of W's other knots | 0.69 | 0.59 | 70 |
| Delete only the partners' knots that avoid W | 0.05 | 0.02 | 422 |

Every arm above keeps fewer bits than both of its matched late-name draws, on every one of the 48 histories.

**Referee R2's controls (3 law-A histories, its own reader) widen the reading.** Some arms delete none of W's own knots, and they still remove most of its bits:
- the partners' knots that avoid W keep 0.02 to 0.17;
- the knots of names sharing no knot with W, chosen only by their knots among the 50 busiest names (no birth label), keep 0.18 to 0.33.

Busy names born after 200, matched on knots deleted, keep 0.79 to 0.92. The late-name control is the weakest comparison available.

**What is supported.** W's hidden bits rest on the stage's busiest names and the knots among them, and the names sharing most knots with W are the strongest part of that.
- It is not W losing its own knots.
- It can be named with no birth label.
- Under law A this busy core coincides with the early names: the arms that remove most have median birth ranks of 20 to 50.
- The first names matter because W was born onto them (a median of six of names 0 to 9 share a knot with W) and because they are the busy core.

Whether a busy name's age matters beyond its place in the core is not separated: busy late names, matched on knots deleted, remove little.

## Part 6: the same stage read in other orders

Each 150-name stage (64 law A, 16 walk law) is read in nine orders ([reorder.py](reorder.py)):
- the law's own order;
- four drawn by random peeling;
- four by the pair rule on the stage's own knots.

Every prefix of every order passes the gate. 3 of the 256 pair-rule orders on law A ended in a dead end, and are reported as such.

**Per stage** (the 47 law-A stages holding the kind, each counted once; 95% intervals from resampling stages):

| | The law's order | Random peeling | Pair rule |
|---|---:|---:|---:|
| Share of a stage's kind sets holding one of its ten first-read names | 0.74 (0.65 to 0.83) | 0.75 (0.69 to 0.80) | 0.63 (0.58 to 0.68) |
| Share whose first-forcing write holds a name of the set | 0.35 (0.25 to 0.45) | 0.52 (0.45 to 0.58) | 0.37 (0.31 to 0.43) |
| Other orders whose first-forcing write is the law's | – | 7.1% (5.0% to 9.5%), both laws together | |
| Where a kind is first forced, as a share of the stage's knots (median over kinds) | 0.79 | 0.98 | 0.95 |
| Birth rank against knots per name (Spearman, median over stages) | 0.88 | 0.79 | 0.55 |

**"The first names" is the stage's.** Random readings of the same stage put the same share of its kinds on the first names as the law's own order (per stage 0.745 against 0.743; referee R2 reads 0.72 and 0.72 on its own nine stages).
- **Why busy names come first.** In a uniformly random shuffle of the m knots, a name with d knots first appears after about m/(d + 1) of them, the expected least of d places. That is exact only for an ungated shuffle, whose rank–knots correlation is 0.61 (R2).
- **Why peeling gives more.** The gated peeling gives 0.79, because a busy name's knots hold the rest pair-joined and are peeled late.
- **So** busy names are read first in almost any reading, and kinds sit on busy names.
- **The pair rule** reads from a random first knot outward through held pairs and gives less (0.63). The first names of a re-order depend on the re-order law.

The pooled share over kind sets (81% against 73%) was weighted by one stage, which holds 88 of the 393 kind sets. Without it the pooled shares are 77% and 75%.

**The first-forcing write is the order's; its necessary knots are the stage's.** Other orders of the same stage pick the law's write only 7.1% of the time, and a kind has a median of 7 different first-forcing writes over its 9 orders.
- **The order-free part (R2, 109 kinds on 9 stages).** A kind's *necessary knots* are the knots whose removal from the whole stage gives back one of its missing words. A kind has 25 of them (median; 7 to 55), and they never force it alone.
- The first-forcing write is the last-written of them in 82% (the law's order), 87% (peeling) and 76% (pair rule) of reads.
- With about 25 necessary knots, a uniform reading makes the law's write last among them about once in 25, as observed.

In every order, kinds are first forced late: at 79% of the stage's knots in the law's order, and 95% to 98% in the others. A kind's necessary knots run, in the law's order, from 3.5% to 72% of the stage (medians), so the law writes none of them in its last quarter, where the last names are born.

A newborn is first-forcing for a kind only when it is one of the kind's names (Lemma 4). All five such writes in the law's order are of this sort.

**The shrinking gains belong to the law's order, not to the final stage.** Each of 32 law-A stages at 1,200 names is read in three orders. Each order is read for the bits of the law's names 100 to 115, at its own prefixes holding 150, 300, 600 and 1,200 names.

| Bits of names 100 to 115 (median) | At 150 names | 300 | 600 | 1,200 |
|---|---:|---:|---:|---:|
| The law's order | 0.49 | 2.78 | 3.93 | 4.60 |
| Random peeling | 0 | 0 | 0 | 4.60 |
| Pair rule | 0 | 0 | 0 | 4.60 |

- In the law's order the gains shrink at every doubling on 25 of 32 histories. In the other two orders they shrink on none.
- The final 4.6 bits are the stage's, the same in every order (Lemma 1).
- Each order's own names 100 to 115 behave the same way: at 600 names they hold 0.02 bits, and at 1,200 names 4.1 (peeling) and 2.3 (pair rule).
- Counted by knots instead of names (12 histories), the law's order gives 3.93 bits at half the knots, against 0.03 and 0.25 in the other two.

**The clock matters** (the stand-in advisor's and referee R2's checks).
- **The prefix clocks.** A prefix is a stage in its own right. A peeled prefix with N names holds 47% to 60% of the knots of the law's N-name stage, and the law's prefixes hold about 2.6 knots per name present against 1.3 to 1.9. A clock by knots does not repair this: the same knots fall on 1.5 to 2 times as many names.
- **The fairer clock (R2, 3 histories).** Take every knot of the final stage among the order's first N names.
  - On it, the other orders gain at every doubling. For the law's names 100 to 115 in a peeled order, the gains are 0.6 to 1.4 bits at the first doubling and 2.1 to 2.8 at the middle one.
  - The peeled order's own names gain without shrinking (for example 0.39, 0.78, 0.79).
  - The law's gains still shrink at every doubling (3 of 3; for example 1.11, 0.84, 0.48).
- **So:** "nothing until the last doubling" belongs to the prefix clocks. The shrinking belongs to the law's order, through which names it reads first. The final level belongs to the stage.
- **The advisor's caution.** The pooled medians of the law's curve would come out the same from independent histories at each size, so they also describe the law's stages at each size. Only the per-history count of 25 of 32 uses the chain.

## Nonclaims

- **A weighting is not the structure.** Every single-write law, and every swap chain here, gives no weight to a stage holding a self-implying set. "Holds under every weighting here" means: on the stages single writes reach, at these sizes, pair-joined.
- **Sizes.** The re-orders are at 150 and 1,200 names, the weightings at 150 names.
- **The partners check** was run after referee R1's report and the advisor's close, on one set (names 100 to 115), which is itself chosen by birth label. A set chosen with no birth label was not tested.
- **The re-orders** depend on the re-order law: the pair rule's first names are those around its random first knot. At 1,200 names each history has one peeled order and one pair-rule order.
- **Nothing here is about time or space.** "The order" means the order in which one fixed stage's knots are read.

**Scaffolds:** the even weightings and their swap moves; the size and density at which they are compared; the two re-order laws; partners ranked by shared knots; the 16-name set and its deletions. Each is registered in the assumptions register, with what changed under another choice.

Computed and proved; refereed by two independent referees, both confirmed with fixes. R1 covered the lemmas, the census, the gate and Part 5; R2 covered Parts 4 and 6, the fast reader and the partners checks. Their fixes are made here. [Instrument](instrument.md) · [Deviation](deviation.md) · [Proof](proof.md) · [Analysis, gate](analysis.json) · [Analysis, re-reads and weightings](analysis_reread.json) · [Referee R1](referee-R1/report.md) · [Referee R2](referee-R2/report.md)
