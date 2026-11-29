# What could make six typical: how are closing counts weighted when the only refusals are the law's own?

Epic `SIX-WEIGHT-20261129-001`, under G1 Space from a law, at the owner's go-ahead ("Yes, let's continue with 1") on the
even-count study's direction 1. A discovery root owned by the ruler study's scope (commits through
`commit_epic.py --id RULER-GROWN-20261128-001`). Design and predictions frozen before the run, after a review (section
"Review before the freeze").

## Seen before the freeze

- **A timing pilot at closing bias 0.6, seed 50, outside the population.** The growth with both checks read every pair
  four steps apart and took 461.8 s for 80 knots. A variant reading only pairs with a member within three steps of the
  new knot took 349.1 s. Both refused one knot at three steps (a closing at four) and none at four steps, and kept
  closings at six (two) and eight (two).
- **Smoke runs capped at 30 knots.**
  - At seeds 0–2, both closing biases: six population growths. None had a refusal at four steps, so each is a prefix
    of the three-step check's recorded growth of the same seed. Their closed distinctions pooled: 11 at four, 2 at five,
    5 at six and 1 at ten. Per proposal, the law kept 0.846 of the closings offered at four and 0.714 of those at six.
  - At seeds 50–52 and 150–152, outside both sets of seeds. No refusal at four steps.
- **The comparison regimes on the population's seeds are recorded.** Over the 25 growths past four knots:

  | Count of knots at the closing | 4 | 5 | 6 | 7 | 8 |
  | --- | --- | --- | --- | --- | --- |
  | Free growth: kept / offered, per proposal | 93 / 119 | 46 / 63 | 32 / 35 | 22 / 25 | 5 / 5 |
  | Three-step check: kept / offered, per proposal | 71 / 174 | 17 / 84 | 28 / 42 | 9 / 19 | 9 / 11 |
  | Even-only rule: closed at the end | 0 | 0 | 33 | 0 | 5 |

  - Every closing offered at three was refused by faithfulness: 169 offers in free growth and 247 under the three-step
    check.
  - Of the three-step check's 103 refusals at four, 68 come from one growth (closing bias 0.9, seed 9), which stopped
    at 9 knots after 66 refusals by faithfulness and 2 at three steps.
  - At the end, six held 20% of the three-step check's 140 closed distinctions and 15% of free growth's 208. Six held
    33 of the even-only rule's 39, and 61 of its 71 over all 40 seeds.
  - Six of the 25 three-step patterns had a four-step shortcut at the end: closing bias 0.6, seeds 5, 6 and 16, and
    0.9, seeds 0, 10 and 11 (31 shortcuts in all). Of their 31 cores, 12 used a cycle of fewer than six. The other 19
    used odd counts above six and none below.
- **The reviewer's computations, outside the population** (seeds 20–69; section "Review before the freeze").
  - Both checks to the end on 11 growths: 34 refusals at four steps, in 6 of them. 24 refused knots close nothing. The
    other 10 close a distinction: one at six, six at seven, two at ten and one at twelve, none at four or five.
  - On the same 11 growths, six held 0.130 of the closed distinctions with both checks against 0.141 with the
    three-step check, and four held 0.533 against 0.545.
  - The three-step check on 32 growths, per distinct trial: four 111 kept of 205 (0.541), six 24 of 60 (0.400). Per
    proposal, six was ahead: 24 of 87 (0.276) against 111 of 459 (0.242). In a bootstrap over growths (seed 1, 2,000
    draws) six was ahead in 5% of draws. Growth by growth, six kept the larger share in 5, four in 14, and they were
    equal in 3.
  - Both checks on the 11 growths, per distinct trial: four 49 of 85 (0.576), six 12 of 33 (0.364).
  - 667 random patterns under the disc rule, with more than four knots and a distinction at a cycle of three (seed 7):
    none is read faithfully.
- **Small patterns.** By truth table, the literature's wheels of four and five knots alone are read faithfully, and no
  two of their distinctions are three steps apart. By the free-growth study's faithfulness test, the patterns 012 023
  034 045 234 and 012 013 023 124 close a distinction at a cycle of three and are not read faithfully.

Results follow in sections of their own; nothing above them changes except by a dated notice. The canonical K1–K3 test
is unchanged.

## The question

- **Where it comes from.**
  - The even-count study (`EVEN-BOUND-20261129-001`, refereed) proved that the law has no shortcut on a patch whose
    distinctions off the selvage all hold an even count of six or more. So at every depth the shortcut veto, with
    faithfulness required, accepts every such patch. The law's full reading can still tell six from eight (its R1), but
    recovering a count gives no weighting to it.
  - A growth with closings allowed only at even counts of six or more (a rule supplied by hand, A324) put 61 of its 71
    closed distinctions at six. The three-step check, a test the law reads, kept 28 of 140 at six and 71 at four.
- **The question.** Grow by the same rules and code. Keep each knot only while the law reads the pattern faithfully,
  with no shortcut three or four steps apart. How does the growth then weight the counts at which distinctions close?
  Is six typical under that weighting? And which sets the weighting: the closings the growth offers, or the law's
  verdicts on them?

## Words

- **The disc rule** (the free-growth study's name for its rule): at most two knots on a pair, and the knots at every
  distinction in one cycle or one path.
- **The growth's weighting.** Each proposal takes a pair held by one knot, uniformly. It then takes an existing
  distinction, uniformly, with probability equal to the closing bias, and otherwise a new one. The disc rule and the
  law then decide. "Typical" here means most common under this weighting, one vote per closed
  distinction, pooled over the growths past four knots.
- A **closing offered at k** is a proposal the disc rule allows that would close a distinction holding k knots with the
  new one. Its **verdict** is one of: kept, refused by faithfulness, refused at three steps, refused at four steps. A
  knot that closes two distinctions is tallied at both counts with its one verdict.
- A **distinct trial** is one knot proposed on one pattern. A refused closing stays on offer until some knot is kept,
  and the growth may propose it again. Each repeat has the same verdict on the same pattern, so a distinct trial
  counts it once. The **share kept** at k is the share of distinct trials at k that are kept.
- A **closed distinction**, a **selvage distinction**, a **shortcut** and a **core** are as in the kept-ruler study
  (`KEPT-RULER-20261128-001`, "Words"). Its ruler test, here the **three-step check**, refuses a knot after which some
  pair three steps apart lies in a bond of four.
- The **four-step check** refuses a knot after which some pair four steps apart lies in a bond of four or five.
- The three **arms** of a growth are free growth (no check), the three-step check, and **both checks**.

## Argued by hand (each checked in the run)

1. **A closing at three is never kept past the four-knot closed pattern (proved).**
   - Let v's knots be exactly {v, a, b}, {v, b, c} and {v, a, c}. Then v = 0 allows at most one 0 among a, b, c, and
     v = 1 at most one 1, so in every allowed state v is the opposite of the majority of a, b, c.
   - Under the disc rule v's three pairs are each held by two knots. A larger pattern, connected through pairs, must
     then hold a knot {a, b, x} (or the same on b, c or on a, c) with x neither v nor c. If that knot were {a, b, c},
     all six pairs of v, a, b, c would be held twice and no knot could join them.
   - When v = c = 0, a = b = 1, so x = 0; when v = c = 1, x = 1. So {v, c, x} excludes 001 and 110. It is not a knot,
     since the pair of v and c is already held twice. So the law does not read the pattern faithfully.
   - So a closing at three is kept only in the three-knot pattern 012 013 023 and in the four-knot closed pattern.
     Four is the least count the law admits at a closing in any growth past four knots.
2. **No check refuses every closing below six.** A cycle of four or of five can close with no shortcut at any count of
   steps: the wheels of four and five alone have no pair three steps apart. The short-cause referee's seven knots keep
   a cycle of five with no shortcut. So the checks refuse a closing below six only when the rest of the pattern makes
   the law read short.
3. **Every candidate is a patch, and none refused is an even patch (gate (vii)).**
   - Under the disc rule, a kept knot either adds a distinction and two pairs, or adds one pair, and the Euler count
     stays 1. A knot adding no pair closes all three of its distinctions, which happens only when the selvage was its
     three pairs, and the pattern then has no selvage.
   - So every candidate is a patch, or has no selvage at all. By the even-count theorem, a refusal at three or four
     steps needs a count off the selvage under six or odd, or a candidate with no selvage. That includes candidates
     with no closed distinction, which are never refused.
   - So a closing at six or eight is refused by a check only through another count in the pattern.
4. **The arms agree until they part (gates (i)–(iii)).**
   - With no check, the loop is the kept-ruler study's `grow_kept` with its ruler off. With the three-step check only,
     it is `grow_kept` with its ruler on. Both are checked knot for knot against that study's recorded growths.
   - With both checks, the loop makes the same proposals and verdicts as the three-step arm until its first refusal at
     four steps. The two keep the same knots in the same order up to that point, and to the end in a growth with none.
5. **Why distinct trials.** Counting proposals weights a refused closing by how often the growth happens to propose it
   again before the pattern changes. The records show the size of this: one stalled growth holds 68 of the three-step
   check's 103 refusals at four. Both counts are reported, and P3 is scored on distinct trials.

## Population and readings

- **The population.** The disc rule at closing biases 0.6 and 0.9, seeds 0–19: 40 growths, the kept-ruler and
  even-count studies' population, each grown in all three arms. The growth's own random stream is the free-growth
  study's, and the readers' pools use separate seeds. In the records 15 of the 40 close into the four-knot closed
  pattern at once, which no check refuses.
- **The second set.** The same rule and closing biases at seeds 100–139, in the free and three-step arms only: 80
  growths, none seen before. It repeats P3 with the three-step check, which the reviewer's 11 growths show differs
  little from both checks; the four-step check costs about eight times the three-step one.
- **The four-step check.** It runs after a knot that the law reads faithfully with no three-step shortcut. Every pair
  four steps apart is read for a bond of four, then of five, every proper subset checked free and every exclusion
  proved by satisfiability. Pairs fewest steps from the new knot's distinctions come first. On a faithful pattern a
  pair two steps apart is never a shortcut, since a bond of three is a knot. Pairs five or more steps apart are not
  read (A325).
- **What each arm records.**
  - Closings offered, by count and verdict, per proposal and per distinct trial (A326).
  - For each closed distinction, the count of its first offered closing and the count at which it closed. For each
    distinction offered a closing and never closed, the count of its first offer.
  - The kept knots in order, the closed distinctions at the end by count, stops before 80 knots, and refusals with what
    they would close.
- **Readings of the both-checks arm (population).**
  - On every final pattern past four knots, every pair three and four steps apart, by a fresh reader. The short-cause
    study's reader checks every three-step pair and four four-step pairs drawn with a stated seed.
  - For each refusal at four steps, the core (A322) of the first shortcut found on the candidate pattern, and the
    counts of the closed distinctions other than six that the core uses.
- **Every refused candidate** of a checked arm, in both sets, is tested for being an even patch.
- **The second set's three-step patterns** are read at three steps by a fresh reader.
- **The fourth regime** is the even-only rule's recorded growths of the same seeds (`EVEN-BOUND-20261129-001`, A324).
  Only their final patterns are recorded, so for that rule P5 gives the closed distinctions at the end and nothing per
  trial or per first offer.
- **Counts.** One vote per closed distinction, pooled over the growths past four knots (P1, P5). One per distinct trial
  (P2, P3) or per proposal (P5). One per refusal at four steps (P4).
- **The bootstrap (P3).** Growths past four knots are resampled with replacement, 2,000 draws, seed 20261129. Each draw
  pools the resampled growths' trials at four and at six, and a draw with none at either count is skipped and counted.

## Prior work in the program

`python3 -B scripts/track.py objects "growth refusing knots with a shortcut four steps apart; closing counts weighted
by the law" --until 2026-11-29`, with three narrower searches:
- "weighting of closing counts in grown patterns; admitted share per offered closing";
- "what makes six typical in growth; first admission of the least admitted count";
- "growth whose only refusals are faithfulness and the ruler".

The relevant records:
- `GROW-COUNT-20261111-001`: the growth, its archive, and closings refused by faithfulness by count.
- `KEPT-RULER-20261128-001` (refereed): the three-step check, its refusals through short cycles, and the four-step
  cores using a cycle of fewer than six or an odd count.
- `SHORT-CAUSE-20261128-001` (refereed): the cores of three-step shortcuts.
- `EVEN-BOUND-20261129-001` (refereed): no shortcut on even patches; the even-only growth.

Also returned and not relevant: `ERASURE-AND-CLOSING-SIGNS-20261121-001` (admission rates of operators by a founder
weighting), `LIFE-JUMPS-20261112-001` (forecasting a growth's end), `IDLE-PHASE-AND-TREE-CLOSURE-20261121-001`,
`ON-DEMAND-20261126-001`, `TOUCH-CENSUS-20261118-001` and `OVERLAP-READ-20261111-001`. No record grows with a
four-step check or reads the share kept by count.

## Predictions (frozen)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gates:<br>(i) with no check, the loop reproduces the kept-ruler study's free growths knot for knot;<br>(ii) with the three-step check only, it reproduces that study's ruler growths knot for knot;<br>(iii) with both checks, every growth keeps the three-step arm's knots in the same order up to its first refusal at four steps, and to the end without one;<br>(iv) every final pattern with both checks is read faithfully and, by a fresh reader, has no shortcut three or four steps apart;<br>(v) the short-cause study's reader agrees on every final pattern read (three steps; four sampled four-step pairs);<br>(vi) every core of a refusal at four steps is of a bond the short-cause reader confirms, is minimal, and neither it nor the set of all knots on its distinctions is a patch of the endless six-regular weave;<br>(vii) no refused candidate of either checked arm, in either set, is an even patch;<br>(viii) on six hand-built patterns, the kept-ruler study's five and the even-count proof's section-6 patch, the reader's three- and four-step shortcuts equal a truth table's;<br>(ix) every final pattern of the second set's three-step arm is read faithfully, with no three-step shortcut by a fresh reader. | any gate fails |
| P1 | The four-step check barely moves the weighting. On the population's growths past four knots, six's share of the closed distinctions with both checks is below the three-step arm's share plus 0.08, and four is strictly the most common count with both checks. | six's share reaches the three-step share plus 0.08, or four is not strictly first |
| P2 | The four-step check acts through odd counts. Among the closings it refuses (distinct trials, pooled over the population), more are at odd counts of seven or more than at four and five together. | as many at four and five as at odd counts of seven or more |
| P3 | Per distinct trial, with both checks, the law keeps a larger share of the closings offered at four than of those offered at six. Scored three ways by the bootstrap in each set: **holds** when four's share is higher and the 95% interval of the difference lies above zero; **fails** when four's share is at most six's; **inconclusive** otherwise. Repeated the same way on the second set with the three-step check. P3 holds when it holds in both sets, fails when it fails in either, and is inconclusive otherwise. | four's share is at most six's in either set |
| P4 | Replication. Every refusal at four steps has a core using a cycle of fewer than six or of an odd count. | one refusal whose core does not |
| P5 | Measured: the regimes on the same growths. That is the closed distinctions by count, the shares at four and six, and whether four is strictly first and six under a third (the answer to "is six typical"); closings by count and verdict, per distinct trial and per proposal; and first offered count against closing count. For the even-only rule, final patterns only. The second set likewise, for its two arms. | — |
| P6 | Measured, by closing bias: stops before 80 knots, refusals at four steps that close nothing and repeats, short cycles with every co-knotted distinction closed, the Euler counts of refused candidates (a check: 1, or 2 for a candidate with no selvage), and seconds. | — |

**Why P1.** The records and the reviewer's 11 growths outside the population agree. Refusals at four steps almost never
touch a closing at four: outside, 24 of 34 refused knots closed nothing, and none of the 10 closings was at four or
five. So the check moves the count at four only through the growth's later proposals, and about two thirds of the
growths part from the three-step arm and are drawn afresh. The reviewer puts the noise of the pooled share at about
0.04 (one standard deviation), so 0.08 is about two.

**Why P2.** The even-count proof's section-6 patch and the kept-ruler study's smoke run both read short at four steps
through a cycle of seven, and 19 of the 31 four-step cores on the recorded three-step patterns used odd counts above
six and none below. Outside, the check refused six closings at seven and none at four or five.

**Why P3.** It reverses the draft, on the evidence outside the population: per distinct trial four was kept more
often than six, 0.541 against 0.400 with the three-step check (32 growths) and 0.576 against 0.364 with both checks
(11). Per proposal the order flips, because closings refused by faithfulness are proposed again and again in a stalled
growth. One way to read it: a distinction still open at five knots has often had a closing at four or five refused, so
it tends to lie where the rest of the pattern makes the law refuse closings.

**What each outcome would say.**
- P1 holding: the law's check at four steps does not move the weighting. With P5's answer (four first, six under a
  third), six is not typical under this growth's weighting when the only refusals are the law's own to four steps.
- P1 failing: the four-step check does move it, and a check at five steps is the next thing to test.
- P2 holding: past three steps, the law's refusals act through odd counts, the three-colouring's obstruction, not
  through the closings at four that would have to go for six to lead.
- P3 holding: per trial the law keeps closings at four more often than at six. Neither the offers nor the verdicts
  favour six; what favours six in the even-only rule is the rule's refusal of every closing below six.
- P3 failing: per trial the law keeps six at least as often as four, and four's lead under P1 comes from the offers
  alone.
- P3 inconclusive: the order of the shares at four and six is within the noise of this many growths.
- P4 holding: the four-step check refuses only through short or odd counts, as the kept-ruler study's cores did.

## Scaffolds

- **The four-step check (A325, a new scaffold entry):** depth four, read on the whole pattern after each knot. Its
  challenge is depth five, a local test, or a check that counts shortcuts without refusing.
- **The reading per distinct trial (A326, a new scaffold entry).** Its challenge is the count per proposal (reported
  beside it), or one trial per distinction per count.
- **The three-step check (A323)** and **the core reading (A322)**, as in the kept-ruler study.
- **The growth:** the free-growth study's rules, closing biases, seeds, 80-knot cap and 400-try stall. A refusal by a
  check leaves the distinction count as it was.
- **The sets of seeds:** the disc rule only, closing biases 0.6 and 0.9; seeds 0–19, and seeds 100–139 for the
  second set.
- **The even-only rule (A324)**, as a recorded comparison only.
- **The bootstrap:** resampling growths, 2,000 draws, seed 20261129, and P1's margin of 0.08.
- **The pools:** 300 sampled states per reader, with their flips, as witnesses of extension only.
- **Gate (v)'s sample:** four four-step pairs per final pattern.

## Compute

- **Timing.** The growth with both checks took 461.8 s at 80 knots in the pilot. The reviewer saw 413–591 s at closing
  bias 0.6 and 280–406 s at 0.9. The other two arms took 37 to 67 s each in the kept-ruler records, and the readings,
  the second reader and the cores about 80 s there.
- **The population run.** A task past four knots takes about 600 to 770 s on one thread, and the 15 that close at once
  take none. It runs in eight worker processes, closing bias 0.6 first since its growths are the longest. That makes
  about 40 to 50 minutes.
- **The second set.** It runs beside the population in six worker processes: about 50 growths past four knots at about
  110 s each, so about 15 minutes.
- **Limits.** Each run is a systemd unit under an 8 GiB cap, RuntimeMaxSec 7200, with one thread per worker for numpy
  and its linear algebra libraries. The workers peaked at 42 MiB in the smoke runs.
- **Saving and finishing.** Each task's result is appended to the set's `.jsonl` as it finishes. A restart skips the
  finished tasks, and a cut run is summarised from what finished, with the rest reported as not run. Both runs are
  registered in `docs/LONG_RUNNING.md`. When both are done, `sixweight.py --summarise-only` writes `gates.json` and
  `summary.json`. The other outputs are `results.json.gz` and `replication.json.gz`.

## Review before the freeze

The advisor was unavailable (claude-fable-5-2 not recognized, claude-fable-5-1 at its usage limit; logged). An
independent reviewer read the design and the code, reasoned by hand, and computed only outside the population (above).
Its findings and what changed:

1. **Blocking: the draft P1 (four first, six under a third) could hardly fail.**
   - Refusals at four steps almost never touch closings at four.
   - The both-checks arm is the three-step arm until it parts.
   - The three-step record had 71 at four against 28 at six.
   - Change: P1 is now the reviewer's sharper P1′. "Four first, six under a third" stays as the measured answer in P5,
     and P2 is the reviewer's mechanism prediction.
2. **Should fix: the draft P2 (six kept more often than four per distinct trial) ran against the evidence outside the
   population**, and the records cannot decide it. Change: P3 now predicts the reverse. It is scored three ways by a
   growth bootstrap with a stated seed and repeated on a second, unseen set of seeds. "The law prefers six" is
   reworded throughout.
3. **Should fix: shares were rounded before they were compared.** At exactly a third, `0.333 < 1/3` would pass. All
   comparisons are now in integers.
4. **Should fix: hand item 1 has a short proof.** It is now given in hand item 1 and checked on 667 random patterns.
5. **Should fix: every candidate in this growth is a patch,** or has no selvage. Hand item 3 says so, and the Euler
   counts in P6 are reported as a check.
6. **Should fix: gate (viii) had one positive four-step case.** The even-count proof's section-6 patch is added: a
   closing at seven, read short at four steps with a bond of five.
7. **Should fix: compute.**
   - The unit sets one thread for numpy's linear algebra.
   - RuntimeMaxSec is stated.
   - A restart no longer empties a set's `.jsonl`, and a cut run is reported as not run.
8. **Should fix: P5 promised per-trial readings for the even-only rule,** whose records hold final patterns only. Now
   said.
9. **Notes adopted.**
   - Gate (iii) now compares the kept knots in order up to the first refusal at four steps.
   - A knot closing two distinctions is tallied at both counts (Words).
   - Wording: the literature's wheels are marked once; "disc" is now "patch"; "surroundings" is now "the rest of the
     pattern".
   - The reviewer confirmed the distinct-trial key, `closing_at`, the first-offer tallies, gate (vii)'s match with the
     theorem's hypothesis, and hand items 2 and 4.
