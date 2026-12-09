# Why does the five-name kind sit on the first names, and do later names form it?

## Final report as sent

**The kind is not made once near the start: under law A it keeps forming at every size read (150 to 1,200 names), on names of every age, with 222, 596 and 1,061 new pinned parities per doubling on 32 histories. But the new ones fall more and more on old names: the share wholly on names past N/16 falls from 18% to 13% to 6%. It sits on the first names because its rate on a pin rises steeply with how many times the stage has grown since the pin's younger name was born, and only the oldest names have a large ratio; at a fixed ratio the rate also rises with size. No instance on names 10 and up stands on later names alone: every pinned parity read fails once the knots on names 0 to 8 are deleted, most already without name 0's.**

Computed, refereed (confirmed with fixes; the referee's own reader matched every kind list it re-read, set for set). The rates are under these growers' weighting. [Finding](finding.md) · [Frozen instrument](instrument.md) · [Deviations](deviation.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · why the kind sits on the first names, and whether it keeps forming | **Status:** Successful · computed, refereed (confirmed with fixes) | It keeps forming, more and more on old names; rate by age ratio; every instance rests on the first names' knots |
| Local direction · where facts form along a history | Continue | Whether the late rate holds or thins is not decided; the last doubling leans to thinning |
| Broader exploration · what keeps producing lasting facts, law against law | Known alternatives | Recurrence and reliance on the first names hold under law A, the walk law, arm D and a tree start; the rate's level is set by the law |
| G18 · Comparing growth laws (what keeps producing lasting things); G17 · Typical and rare meeting patterns | Capability gained (G18, G17) | A measured answer to "what keeps producing it": the growing stage, through its oldest names, not new names alone |

**What the program should now believe.**
- **The structure is a generator in one sense.** New instances keep coming at every size, and kinds once formed last (97% across a doubling).
- **It is not a generator on new names alone.** Every instance on names 10 and up leans on the oldest names' knots: reach back is at most 8 on all 6,941 pinned parities read, so every cause, least causes included, holds a knot on a name at most 8.
- **The first names are where the kind sits because they are oldest**, measured as the ratio of the read to their birth, not because of the single-knot start: a 200-birth tree start forms it too, again on its own first names.
- **None of the four candidate readings is the whole answer:**
  - **(a) Exposure by age ratio** carries most of the gradient but not all of it.
  - **(b) The start** sets which names count as first and the rate's level, not the recurrence.
  - **(c) Crowding:** the gate refuses offers among old names, not young ones, and kinds last.
  - **(d) Reach:** the walk's locality suppresses the kind about sevenfold, and the weighting by knots a little.

**The frozen decision.**
- **The slope:** log ρ against log N over 300 to 1,200 is −0.37 at r = 16 (−0.69 to +0.02), nearest "held by the first names" (−0.68) by 0.06.
- **Bound to the start (−1) is excluded at r = 16.** At r = 8 the interval is too wide to decide.
- **Self-similar against held by the first names is not separated.** The nearer reading flips with one history left out and under the births clock.
- **The two doublings differ:** −0.08 and then −0.66 at r = 16, which the three-point fit cannot show (the advisor's point).

**Next step:** Research directions — selected: #1 (the advisor's pick), awaiting the coordinator.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A recent-pair law: can later names form the kind unaided? | 3/3 | 3/3 | No SAT first: from the stored payers, the share of accepted old writes whose pair and third have their common ancestor in the birth tree among names 0 to 2, by epoch, under law A, arm D and the walk law; then a draw with the paying pair uniform among pairs made in the last 128 births and the old third among names born then, 16 histories to 1,200 names, late pins only, own-knot test and reach back → stop if no kind by 600 names on 8 histories, or reach back ≤ 2 on ≥ 90% | Selected · awaiting go-ahead |
| 2 | The last doubling's slope, to 2,400 names, by root sets | 2/3 | 3/3 | A late-only reader checked against the 1,200 late counts on 4 histories; the 32 big histories grown to 2,400 names; ρ by youngest set and by root set; rider: whether each new pinned parity's root set had its parity forced at N/2 → stop when the 1,200-to-2,400 interval excludes 0 or −0.68, or at once if the reader misses a known late kind | Alternative · deferred |
| 3 | Is a history's stock set early? (G17) | 2/3 | 3/3 | Stored reads only: per-history pinned parities, all and late, at each size; rank correlation of 300 against 1,200 across the 32, then against knots on names 0 to 2 → stop if the rank correlation is below 0.3 | Alternative · deferred |
| 4 | What the founding names do: matched deletions | 2/3 | 3/3 | On 200 pinned parities at 1,200, delete as many knots as hold names 0 to 2, drawn from knots with oldest name in [10, oldest name) holding no set name; for m\*, as many as have oldest name one below, drawn from names near half the oldest → stop if the matched deletions break within 10 points of the measured rates | Alternative · deferred |
| 5 | Leftovers, as one | 1/3 | 3/3 | The per-pin table by the set's oldest name; the tree arm by start and law-born names; two-step pins in full at 1,200 on 4 histories; ρ by root set; the own-knot test on root sets; 20,000 bootstrap draws → after the table | Alternative · deferred |

These directions and ratings are the advisor's (Opus 5.5 at maximum effort, standing in for Fable 5.2, which was at its usage limit; read from the study's files). My checks:
- **#1:** the first step is cheap and exact: the payers are stored in every history. The recent-pair law is a new scaffold, though. A positive result would show that a law confining writes to recent structure can make late kinds stand on recent names, not that law A or the walk law does. For the owner's question about these laws I would rate its payoff 2/3, and run its first step only until the common-ancestor share is in.
- **#2 decides the open part of this study for law A itself.** Its cost is the catch. Growing to 2,400 names runs about four times the 1,200-name growth, and a late-only read at 2,400 has not been timed. On 32 histories this probably exceeds the two-hour limit, so it needs a timed part first and a cut to 16 histories, or the owner's exception.
- **#3 is free** (stored reads) and speaks to G17: is a history's fertility fixed early?
- **#4's premise holds.** Before the freeze a size-matched random deletion broke nearly as many kinds as a single-name knockout, so reach back and m\* may reflect cause size, not the names.
- **Where the advisor is wrong or stretched.** Its "every cause holds a knot on a name below 10, least causes included" is right: I checked that reach back is at most 8 on all 6,941 pinned parities read, which is stronger than the 6,899 it cited. Its local slopes, shares and counts check against analysis.json.
- **Where I differ.** I would run #2 (cut to what fits) with #1's first step alongside, since #2 answers the owner's generator question for the laws as they are.

**An intuition, not evidence** (the advisor's, from memory). In a random recursive tree, the common ancestor of uniformly drawn nodes stays at the root at every size: with chance about 1/2 for two nodes and 4/5 for five (the literature's stick-breaking of the root's subtrees).
- **How it fits.** Under law A a newborn's paying pair is near-uniform over earlier names. That is close to such a tree rooted at (0, 1, 2). A forced parity needs cycles, and an old write closes its cycle through the common ancestor of its names, which would put names 0 to 2 in every cause at every size.
- **Where it fails:**
  - the stage is not a tree;
  - a parity needs particular cycles;
  - the walk law needs name 0 about as often (64% against 65%);
  - it says nothing about the rate.
- **The cheapest test** is #1's first step.

**GO** on this line. What it taught: the kind is a fact the growing stage keeps making through its oldest names. What remains open is whether its rate on later names holds or thins with size. The next bounded test is #2 at the size that fits, with #1's first step alongside; it stops when the 1,200-to-2,400 slope's interval excludes 0 or −0.68.

**Corrections:** two, both Not a block, logged.
- **The layer census's first-names count is a floor.** By read 600 its 100-name windows found sets wholly past name 50 on 4 of 16 stored histories. Every held pin read over all names finds them on 6 of the 8 stored law-A histories (seeds 0, 2, 8, 9, 10 and 16).
- **My interim messages in this thread said more than the referee upheld:**
  - "the rate depends mainly on the age ratio": at a fixed ratio it also rises 2- to 6-fold with size;
  - "a 200-birth tree start forms it even more often": confounded, since the thresholds lie inside the tree;
  - "the walk law's suppression is from its locality, not its weighting": the weighting by knots also lowers it (0.60 of law A's).

**Goals:** G18 and G17 checkpoint.

**Assumptions:** three new scaffold entries, numbered by the register:
- held pins and ratio thresholds of the read;
- the 200-birth tree start;
- arm D's old third drawn from an independent held pair.

**Scaffolds:**
- **The start (the single knot, against the 200-birth tree).** Recurrence and reliance on the first names survive the swap, so they are about the model. The late rate's level and slope are not separated from the start, since the tree arm's thresholds lie inside the tree.
- **The law (law A, against the walk law and arm D).** Recurrence and reliance survive; the rate's level is about the law.
- **The read clock (N/r, against births).** "Nearer −0.68" is about the clock; "not bound to the start at r = 16" survives both.
- **The pin weighting (held, against two-step).** Held pins carry most of the rate at 150; from 300 up, two-step pins are bounded only loosely, and adding them would move the slope toward 0.
- **The model is not expected to replace these readings;** a clock read from the states would replace the ratio thresholds.

**Advisor:** Opus 5.5 at maximum effort, standing in for Fable 5.2 and 5.1, which were at their usage limit.
- **Before the freeze** it found that the planned bands did not separate the readings, that the reads missed new kinds on old names, and that the knockout was unmatched. It also proposed causes, m\*, the 200-birth tree and arm D, all adopted.
- **At the close** it found the hidden change between doublings, the falling late share and the tie-class caveat, and wrote the directions.
- **Its consultations** are logged with the thread's checks. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
