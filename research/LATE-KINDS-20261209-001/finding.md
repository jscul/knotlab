# The five-name kind keeps forming as a history grows, more and more of it on the oldest names; every instance on names 10 and up rests on older names' knots

**The five-name parity kind ("a = b, or a ≠ b, forces x ⊕ y ⊕ z", every part free) is not made once near the start. Under law A it keeps forming at every size read, from 150 to 1,200 names, and on names of every age. New pinned parities number 222, 596 and 1,061 per doubling on 32 histories, and new ones appear from the first ten names up to names past 150 at 1,200. But the new ones fall more and more on old names: the share wholly on names at least N/16 falls from 18% to 13% to 6% over the three doublings.**

**Its rate on a pin rises steeply with how many times the stage has grown since the pin's younger name was born (about 60-fold across the bands at 1,200). Only the oldest names have a large ratio, which is why the kind sits on them. At a fixed ratio the rate also rises with size, so the ratio is not the whole story. And no instance on names 10 and up stands on later names alone: every pinned parity read fails once the knots holding names 0 to 8 are deleted (most already without name 0's), and typically it also needs knots on names just below its own oldest name.**

The rates are under the weighting of these growers from the single knot at 9/10 (and the other starts and laws named), read with every held pair as the pin. Computed, refereed (confirmed with fixes; the referee's own reader matched every kind list it re-read, set for set). [Instrument](instrument.md) · [Deviations](deviation.md) · [Analysis](analysis.json) · [Reader](pin_reader.py) · [Reads](late_read.py) · [Known answers](out/known_answers.json) · [Referee](referee-R1/report.md)

A *pinned parity* is (history, pinned pair, class). It is *late at ratio r* when one of its sets has all five names at least N/r. ρ(N, r) is the number of late pinned parities per held pair (two names sharing a knot) with both names at least N/r.

## Does it keep forming?

| Read (names) | Histories | Late at r = 16 (names ≥ N/16): holding / pinned parities / ρ per 10⁴ held pairs | Late at r = 8: holding / pinned parities / ρ |
|---:|---|---|---|
| 150 | 210 (big arm alone: 32) | 79 / 149 / 13.1 (11.8) | 32 / 52 / 5.9 (3.9) |
| 300 | 210 (32) | 139 / 380 / 16.9 (16.3) | 24 / 47 / 2.9 (3.3) |
| 600 | 32 | 26 / 98 / 15.5 | 8 / 15 / 3.3 |
| 1,200 | 32 | 31 / 119 / 9.8 | 11 / 20 / 2.3 |

- **At 1,200 names, 31 of the 32 big law-A histories hold a kind wholly on names 75 and up, and 11 wholly on names 150 and up.** None holds one wholly on names 300 and up (N/4); at 600, two did.
- **The late count per history** at r = 16 keeps rising (55, 98, 119 at 300, 600, 1,200) but slows.

**The decision (frozen).** The slope of log ρ against log N over 300 to 1,200 is −0.37 at r = 16 (95% interval −0.69 to +0.02, resampling histories) and −0.27 at r = 8 (−0.97 to +1.06). The rule compares it with three readings:
- 0: self-similar;
- −0.68: held by the first names (knots on names 0 to 9 grow as N^0.32);
- −1: bound to the start.

What it shows:
- **Bound to the start is excluded at r = 16** by the three-point fit (lower end −0.70 to −0.66 over bootstrap seeds, the referee's). A flat late count per history would give −0.91 to −0.95 here, since held pairs above N/r grow about 1.9-fold per doubling.
- **At r = 8 the interval is too wide to decide.** Its cells hold 8 to 20 pinned parities, and whether it excludes −1 depends on the bootstrap draw.
- **Self-similar against held by the first names is not separated.** At r = 16 the point is nearer −0.68, by 0.06. But leaving out any one of five histories, or reading with the births clock, makes it nearer 0. Whether the interval excludes 0 depends on the draw (10 of 20 bootstrap seeds, the referee's).

**The two doublings differ, which the frozen fit cannot show.** With three equally spaced sizes the fit is log(ρ1200/ρ300)/log 4, so the 600 read does not enter it (the advisor's point). The local slopes are:

| | 300 to 600 | 600 to 1,200 |
|---|---:|---:|
| r = 16 | −0.08 | −0.66 |
| r = 8 | −0.01 | −0.54 |

Late pinned parities per late held pair lying in a knot with a name below 10 rise from 300 to 600 (14.9 to 23.6 per 10³ on the big arm), as self-similar growth predicts, and are flat from 600 to 1,200 (23.6 and 23.7), as "held by the first names" predicts. New late pinned parities per late held pair are 1.2, 1.2 and 0.56 per 10³. The cleanest doubling by the instrument's own reason (thresholds outside the first names) is the last, and there the slope sits near −0.68. On 98 and 119 pinned parities none of this is significant alone. It is a lean, not a verdict.

**Secondary.** Over all four sizes the slope at r = 16 is −0.09 (−0.36 to +0.24). ρ(1,200)/ρ(150) is 0.75 (0.56 to 1.01) at r = 16 and 0.39 (0.19 to 0.71) at r = 8, pooled.

**Most instances at each read are new.**
- By sets: of those readable at the read before, 78% of law A's sets at 1,200 were not the kind at 600 (96% of late ones).
- By pinned parity: 56% (1,061 of 1,895).
- By the band of the pinned parity's oldest name (that of its youngest set; ⌊log₂(N / oldest name)⌋):

| Oldest name of the pinned parity (law A, 32 histories) | New: 300 | 600 | 1,200 | Carried at 1,200 |
|---|---:|---:|---:|---:|
| below 10 | 126 | 260 | 332 | 316 |
| 10 to N/32 | – | 140 | 506 | 343 |
| N/32 to N/16 | 55 | 120 | 155 | 125 |
| N/16 to N/8 | 33 | 61 | 58 | 43 |
| N/8 to N/4 | 8 | 14 | 10 | 7 |
| N/4 to N/2 | 0 | 1 | 0 | 0 |

- **"New"** means that no set of the pinned parity listed at N was the kind at N/2. The referee found 2, 10 and 24 of these present at N/2 on another set.
- 31 of the 32 histories gain a new pinned parity on names below 10 at 1,200, and 7 gain one wholly on names past 150.

**Once formed, a kind lasts.** From 600 to 1,200, 97.3% of law A's sets (99.6% of late ones) are still the kind; the rest are wider facts.

## Why the first names: rate by age ratio (a reading)

**The rate on a pin rises steeply with the ratio N/(s + 1) for its younger name s, and also with size.** Pin reads holding a kind, per 1,000, by band k (that ratio between 2ᵏ and 2ᵏ⁺¹), law A:

| Read | k = 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 150 | 0.22 | 1.08 | 2.25 | 2.20 | 1.86 | 3.96 | 0 |
| 300 | 0.29 | 1.56 | 3.33 | 4.40 | 3.94 | 5.24 | 9.84 |
| 600 | 0.34 | 2.05 | 5.04 | 8.21 | 9.36 | 6.83 | 13.9 |
| 1,200 | 0.22 | 1.73 | 4.46 | 7.56 | 11.7 | 12.2 | 13.5 |

- At any read the oldest names have the largest ratio, so they hold the most.
- At a fixed ratio the rate rises 2- to 6-fold from 150 to 1,200 for k = 2 to 5. The cells at 150 for k = 4 to 6 rest on 1,360, 298 and 64 pin reads.
- So at a small size the first names are not richer per pin than later names at the same ratio and a larger size. The age ratio carries most of the gradient, but not all of it.
- The band uses the pin's younger name, not the set's oldest. The set's other three names may be older.

**What a name carries is nearly self-similar.**
- Knots per name, by band of N/(v + 1), on the 32 big histories (the referee's recount), from 150 to 1,200: 7.9 to 6.9 for [2, 4), 14.2 to 11.6 for [4, 8), 19.0 to 17.7 for [8, 16).
- Before the freeze, on the 8 stored histories, the share of a band's knots whose three pairs are each held again fell with size (0.21 to 0.12, and 0.41 to 0.24).

**The start.** With a 200-birth tree as the start, law A's first old thirds fall among 203 names, not 3. The kind still keeps forming and rests on the first names:
- every pinned parity fails once the knots on names 0 and 1 are deleted (reach back 0 for 98%);
- its first kinds are on the tree's first names;
- its rate per held pair at 1,200 is 2.5 times law A's (1.8 to 3.4).

This shows the dense small start is not needed, and name 0's role does not come from it. But the arm cannot test late kinds free of the start:
- N/16 and N/8 lie inside the 203 tree names at every read;
- every late tree-start pinned parity holds a tree name in every set, and 27 of 116 at 1,200 lie wholly on tree names;
- its 150-name read is the tree itself.

The start decides which names count as first, and the 2.5-fold excess lies on the start's names.

**Not crowding by the gate.**
- Pooled over sizes, the gate refuses old offers whose names all lie in the older half of the stage at 97% (law A), 96% (arm D), 95% (tree start) and 93% (walk law). It refuses 68% to 78% of those holding a name from the younger half.
- By the oldest name, it refuses 84% to 89% when that name is among the first 1/16 of names, and 64% to 73% when it lies in the younger half.
- Within single epochs the same gradient holds: the small law-A arm at 32 to 511 names, and the other arms at 1,024 to 2,047. The big law-A tally has no epoch.
- So the gate shuts new knots among old names, not among young ones.
- What keeps late names apart is that few held pairs lie wholly among them: old offers with every name in the younger half are only 3.6% of old offers under law A. That is a property of the draw, not of the gate (the advisor's reading).

**Not density killing the fact.**
- Kinds last across a doubling.
- The forced parities that are not kinds are wider facts: a forced parity misses at least the kind's 8 words.
- At 1,200 under law A, 54% of them have 22 words (one flip-pair more constrained than a kind) and 41% have 18 to 20. At 150, and in the older bands at 300, 18 words is the commonest.

**Reach.**
- The walk law (A477) forms the kind far less: 6 late pinned parities at r = 16 on 16 histories at 1,200 (ρ 0.15 of law A's), none at r = 8, and none before 600.
- Arm D draws the old third as a name of an independent held pair, keeping the walk law's weighting by knots without its locality. It also lowers the rate at 1,200, to 0.60 of law A's at r = 16 (0.31 to 0.97), and has none at r = 8, where law A's rate predicts about 5.
- So the walk's locality accounts for most of the walk law's suppression at r = 16, and the weighting by knots for the rest.
- Under every law the kind sits on the oldest names.

## What an instance rests on

For one set per pinned parity at each read, read directly:

| | Law A | Tree start | Walk law | Arm D |
|---|---|---|---|---|
| Pinned parities read | 4,865 | 1,083 | 286 | 665 |
| Sets on names 10 and up that are the kind on the knots of their own and later names | 0 of 44,301 | 0 of 16,123 | 0 of 398 | 0 of 4,011 |
| Pinned parities whose kind fails without name 0's knots (reach back 0) | 65% | 98% | 64% | 56% |
| Largest reach back | 4 | 1 | 8 | 4 |
| m\* over the set's oldest name (oldest name 10 and up): median, lowest tenth | 0.98, 0.86 | 0.98, 0.90 | 0.95, 0.80 | 0.97, 0.83 |

**Reach back** is the largest c such that the knots on names ≥ c still give the kind.
- A set of knots inside the stage allows at least the stage's words. So with reach back c, every cause of the kind, least causes included, holds a knot on a name at most c.
- Across all 6,941 pinned parities read, reach back is at most 8, and at most 2 on all but 20.
- So every cause of every instance read holds a knot on a name below 9, and most hold one on name 0.

**m\*** is the least m such that the set's own and later names' knots, plus every knot holding a name below m, still give the kind.
- When m\* ≥ 1, every cause holds a knot whose oldest name lies in [m\* − 1, oldest name).
- The median m\* is within 2% of the set's oldest name, but not always: the 5th percentile is 0.81 of it, and for late kinds the gap reaches 53 names.
- Sets with m\* = 0 stand on their own and later knots: 513 under law A, each with oldest name 8 or less.

So a typical late instance leans on both ends of the range older than itself: on the first names, and on names just below its own oldest name.

These two readings are deletions of every knot in a range of names. They do not show that those particular names matter beyond the size of the deletion. Before the freeze, a random deletion matched in size broke nearly as many kinds as deleting one name's knots. The deletion-minimal causes run to 5% to 13% of the stage's knots at 1,200, so m\* near the oldest name could follow from cause size alone (the advisor's caution).

**Causes grow with the stage, for new instances.**
- These are deletion-minimal causes, not least ones: failed-assumption cores, then deletion in two orders.
- For sets on the first names at 150 the median cause is 50 knots on 39 names. At 1,200 the medians are 167 to 418 knots on 121 to 247 names, larger the younger the set.
- For a kind carried from N/2, the cause found at N has the same median size as at N/2:

| Read N | Carried pinned parities | Median cause at N/2 (knots) | Median cause at N (knots) |
|---:|---:|---:|---:|
| 300 | 56 | 51.5 | 50.5 |
| 600 | 194 | 80.5 | 80.5 |
| 1,200 | 500 | 130.5 | 128 |

  So the growth is in the new instances.
- The referee rebuilt the stored causes exactly and checked that each is a cause and deletion-minimal (49 to 717 knots).

**Only sets holding a name below 10** stand on their own and later knots: 2,863 of 15,758 at 1,200, all with oldest name 0 to 3 but one at 8. For them those knots are nearly the whole stage.

**By pinned parity the count is 0 of 2,675 late reads.** Some late sets are late through a member of a tie class whose class also has an older member, so their failure on their own knots is forced. The own-knot test on each class's oldest member was not run.

## The scaffolds

- **The start** (the single knot at 9/10, against a sampled 200-birth tree): recurrence, and the reliance on the first names, hold under both. This arm does not separate the late rate's level and slope from the start, since its thresholds lie inside the tree.
- **The law** (law A against the walk law and arm D): recurrence and the reliance on the first names hold under all three. The rate's level is set by the law: mostly the walk's locality, partly the weighting by knots.
- **The read clock** (thresholds at the names present after births(N)/r births, instead of N/r):
  - On the big law-A histories, as in the primary, the slope is −0.25 (−0.57 to +0.13) at r = 16 and −0.36 (−1.11 to +1.08) at r = 8. That is nearest self-similar, with −0.68 excluded at r = 16 (the referee's).
  - So the N/r verdict "nearer −0.68" is about the read clock, not the model. What survives both clocks is that the late rate is not bound to the start at r = 16.
  - The study's own births-clock analysis pools the small arm at 150 and 300 and gives −0.24 and −0.61. The clock is not meaningful for the tree start, whose names are not born by births.
- **The pin weighting** (held pairs against pairs at two steps):
  - At 150, pins at two steps hold late kinds about 60 times less often per pin: 18 on 826,916, against 149 on held pins.
  - From 300 up, zero in 48,000 sampled pins at each size bounds their late pinned parities only loosely: below about 21, 49 and 111, against 55, 98 and 119 on held pins.
  - Two-step pairs grow faster than held pairs, so at the 150 rate they could hold about 39 late pinned parities at (1,200, 16). Adding them would move the slope toward 0.
  - At 150, 10% of the rate study's sets have a pin that is not held.
- **The other choices** are named: the growers' weighting, the read sizes, the bands and the ratio thresholds. The rates are samples under them.

## Known answers

- The 8 stored law-A histories regrown here equal the stored ones on their first 3,000 births.
- At 150 names, on all 202 growing law-A histories of the rate sample, every set the rate study listed with a held pin (1,121) is found, with its class, and nothing else.
- The referee reproduced this with its own code. Its own exact reader also matched every kind list it re-read:
  - seeds 0, 9, 7,000,004 and 7,000,017 at 300 and 600 (up to 1,897 sets);
  - two random 300-pin samples at 1,200;
  - every held pin with both names ≥ 75 at 1,200 on seeds 0 and 9 (1,460 and 247 sets).

## The frozen predictions

| Prediction | Credence | Outcome |
|---|---:|---|
| Advisor: C(8) lower ≥ 1/3 / upper < 1/5 / neither | 0.2 / 0.1 / 0.7 | neither (0.39, 0.19 to 0.71) |
| Advisor: C(8) point in [0.15, 0.8]; C(16) point in [0.25, 1.0] | 0.7 / 0.7 | holds (0.39) / holds (0.75) |
| Advisor: slope over four sizes at r = 16 in [−0.8, −0.1] | 0.6 | fails (−0.09) |
| Advisor: late kinds at (1,200, 8) on their own knots under 5% | 0.9 | holds (0) |
| Advisor: median reach back 0 | 0.85 | holds (65% of law-A pinned parities; 74% of late ones) |
| Advisor: new since 600 ≥ 70%; lasting 600 to 1,200 ≥ 80% | 0.75 / 0.7 | holds by sets (78%; 56% by pinned parity) / holds (97%) |
| Advisor: T/A at (1,200, 16) in [0.5, 2] | 0.7 | void: made for a 20-birth tree, which was not run (the 200-birth tree gives 2.5) |
| Advisor: W/A < 0.2; W none on all 16 | 0.8 / 0.4 | holds (0.15) / fails (3 hold) |
| Advisor: refusal touching old bands exceeds young by ≥ 5 points | 0.75 | holds |
| Advisor: every big history reaches 1,200; known answer at 150 | 0.85 / 0.95 | holds / holds |
| Advisor: a late kind at (1,200, 4) on a law-A history; γ in [0.4, 0.6] | 0.55 / 0.6 | fails / fails (0.32) |
| Advisor: late causes span more than 12 to 19 names | 0.8 | holds for the deletion-minimal causes (least causes not read) |
| Thread: primary slope nearest −0.68 / 0 / −1 | 0.45 / 0.3 / 0.25 | −0.68 by 0.06 (reverses with one history left out, and under the births clock) |
| Thread: the interval excludes 0 at r = 16 | 0.55 | undetermined (depends on the bootstrap draw) |
| Thread: new pinned parities on names below 10 at 1,200 on half the histories | 0.8 | holds (31 of 32) |
| Thread: median cause knots grow from 300 to 1,200 at a fixed band | 0.8 | holds |
| Thread: every cause holds a knot on a name below 10 | 0.75 | holds, least causes included (reach back at most 8) |
| Thread: the tree start's slope within 0.3 of law A's at r = 16 | 0.5 | fails (+0.76 against −0.37) |
| Thread: D/A at (1,200, 16) below 1 | 0.6 | holds (0.60) |

## Not shown

- **The late rate's slope.** Whether the late rate per held pair holds or thins with size is not decided: the primary interval reaches both readings, the nearer one changes with one history and with the read clock, and the last doubling leans toward thinning. A late-only read at 2,400 names would decide it.
- **What else raises the rate.** What, beyond the age ratio, raises the rate at a fixed ratio from 150 to 1,200.
- **Late kinds free of the start.** The tree-start arm's thresholds lie inside the tree.
- **Whether the first names matter as names.** Reach back and m\* show only that every cause holds knots on them. Whether those names matter beyond the size of the deletion needs matched deletions.
- **Least causes.** The causes are deletion-minimal, not least; the own-knot test on each tie class's oldest member was not run.
- **Pins not read.** Pins at three steps or more were not read, and two-step pins from 300 up are bounded only loosely. Under held pins no kind lies wholly on names past N/4 at 1,200.
- **The walk law.** Why the walk's locality suppresses the kind.

**Cost.** About 2.5 hours on 18 processes (deviation 1): growth took about 7 minutes and reads 13 to 45 minutes per big history.
