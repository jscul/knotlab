# A growth that keeps its ruler: does the law's own three-step reading select cycles of six?

Epic `KEPT-RULER-20261128-001`, under G1 Space from a law, at the owner's go-ahead ("Let's do 1") on the short-cause
study's direction 1. A discovery root owned by the ruler study's scope (commits through
`commit_epic.py --id RULER-GROWN-20261128-001`). Design and predictions frozen before the run, after a review (section
"Review before the freeze").

## Seen before the freeze

- **On the population.** This reader was checked against the short-cause study's on two of the free-growth study's
  disc bases, which are this study's free growths at closing bias 0.9, seed 9 and 0.6, seed 2. 34 of 34 and 20 of 20
  three-step shortcuts agree. At four steps, 4 and 1 of the first 20 pairs read short. P2 is reported with and without
  these two bases.
- **A pilot at seeds 50–52, outside the population.**
  - At closing bias 0.9 all three growths closed into the four-knot closed pattern at once, with and without the
    ruler.
  - At 0.6 all reached 80 knots. The ruler refused 1, 3 and 13 knots: a closing at four; closings at four and five; and
    one closing at five with twelve knots that closed nothing.
  - The kept bases' closed distinctions held 6, 6, 8, 8 knots; 4; and 4, 5, 6, 7. The free growths' held 4, 5, 8;
    4, 4, 4, 4, 4, 7, 7; and 4, 5, 6, 7.
  - Four-step shortcuts: 0, 0 and 4 on the kept bases, 15, 26 and 31 on the free growths.
- **A smoke run of the whole program at seeds 50–52 (closing bias 0.6), outside the population.**
  - The free growths' 72 four-step cores all used a cycle of fewer than six.
  - The kept base at seed 52 had 4 four-step shortcuts, each core taking four knots at a distinction at a cycle of
    seven.
  - **A four-step shortcut at a cycle of seven.** The ten knots on one such core's distinctions form a patch: Euler
    count 1, one selvage, no selvage distinction with more than three knots, and one distinction off the selvage, at a
    cycle of seven. Its knots are 345, 458, 4812, 5810, 81013, 81218, 81314, 81418, 121825 and 131415.
    - Distinctions 3 and 15 are four steps apart, and their least bond is {3, 15, 8, 10, 25}, of five members.
    - That set allows 30 of 32 patterns. This was checked over all 212 states and by the canonical checker.
    - So their bond distance is four, below steps plus one: a cycle of more than six can make the law read short at
      four steps.
- **The pre-freeze reviewer's computations, outside the population.**
  - Whole tasks at seeds 20 and 21, and free growths at seeds 22–29.
  - The archive's disc bases at closing bias 0.3, read at three and four steps. At seed 3 the same ten-knot patch
    appears, with two four-step shortcuts whose cores use no cycle of fewer than six.
  - Growths under other rules. With closings refused below six (30 growths), 14 had four-step shortcuts, and every core
    used a cycle of seven. With closings allowed only at 6, 8 or 10 (25 growths, selvage distinctions up to 13 knots),
    none had one.
  - Hand-built patterns by truth table: a cycle of eight with up to five knots at its edge reads exactly; a cycle of
    seven with such knots did not, in three of the patterns tried.
  - **A drafted prediction failed there.** At closing bias 0.9, seed 20, a kept base holds a distinction at a cycle of
    four whose four co-knotted distinctions are all closed: two cycles of four sharing a pair. The base has no
    three-step shortcut and is faithful. The free growth at seed 28 holds a cycle of five with none of its co-knotted
    distinctions on the selvage. That draft, "kept short cycles have a co-knotted distinction on the selvage", is now
    a measured comparison (P3).
- **The short-cause referee's seven knots** 012, 023, 034, 045, 015, 126, 167. They grow faithfully under the disc rule
  with no shortcut and keep a cycle of five.

Results follow in sections of their own; nothing above them changes except by a dated notice. The canonical K1–K3 test
is unchanged.

**Notice, 29 November 2026 (referee R1, [report](referee-R1/report.md); logged in `docs/CORRECTIONS.md`).** The frozen
text below stands as run, with these corrections to its prose:
- **Block.** Hand item 5's "The ruler could select six only by refusing closings at seven or more" is withdrawn:
  refusing earlier proposals changes which closings become available. "So the ruler cannot be expected to refuse them"
  held only in the reviewer's growths, where closings below six were barred.
- Hand item 3: if the old four-set still passes K2 when the pair moves to three steps, the old bond witnesses the new
  shortcut, and its exclusion has a core without the new knot. In all five such cases here the four-set was free before.
- Hand item 4: with the ruler off, the loop makes the same proposals and transitions as census.grow, using its rule and
  faithfulness functions; it is a separate loop.
- Prior work: `CUMULANT-DIST-20261118-001` concerns cumulant distance on knot trees. The searches also return the
  review-leads, long-loop and knot-map studies, none on this acceptance rule.

## The question

- **Where it comes from.**
  - The free-growth study (`GROW-COUNT-20261111-001`) grew patterns of three-place knots one knot at a time. It kept
    each knot only while the not-all-equal law read the pattern faithfully. Under the disc rule (at most two knots on a
    pair, and the knots at every distinction in one cycle or one path; the record's name for the rule), closed
    distinctions took many counts of knots. Faithfulness refused only some closings: all at three, 14 of 76 at four, 5
    of 37 at five and 3 of 25 at six. Its answer was that faithful growth does not supply the count of six.
  - The short-cause study (`SHORT-CAUSE-20261128-001`, refereed) found that on 24 of those bases every three-step
    shortcut required a bond core using two knots on a cycle of fewer than six. The implication runs one way: a short
    cycle can coexist with exact bond distance.
- **The question.** Grow by the same rules and code, but keep each knot only while the law also reads the pattern with
  no three-step shortcut. What does the growth then keep: does it select cycles of six? Why does it refuse what it
  refuses? And what does its ruler miss at four steps?

## Words

- A **closed distinction** is one whose knots form one cycle, each sharing a pair with the next. It is **at a cycle of
  k**. Fewer than six, six and more than six are the literature's positive, zero and negative curvature, named here
  once.
- A **selvage distinction** (the glossary's selvage) is one whose knots form one path. Under the disc rule every
  distinction is closed or on the selvage.
- A **shortcut** (the glossary's word) is a pair of distinctions whose bond distance is less than their steps apart
  plus one. At three steps it is a pair in a bond of four; at four steps, in a bond of four or five.
- The **ruler test**: after a knot that the law reads faithfully, the whole pattern has no pair three steps apart in a
  bond of four. A knot that fails it is **refused**.
- A **core** (the short-cause study's word, A322) of a bond and one excluded pattern is a minimal set of the base's
  knots that already excludes it, found by deletion in the knots' order. A core **uses** a cycle of k when two or more
  of its knots lie at one closed distinction at a cycle of k.

## Argued by hand (each checked in the run)

1. **What the ruler test reads.** On a faithful pattern every pair is free and every constrained triple is a knot. A
   bond holding two distinctions three steps apart therefore has at least four members. A set of four holding them is
   a bond exactly when it excludes some pattern and none of its four triples is a knot. Sets of four are read exactly:
   a pool of sampled states only witnesses that a pattern extends, and every exclusion is proved by satisfiability.
2. **Where the ruler cannot act.** A pattern with no pair three steps apart has no three-step shortcut. So the
   four-knot closed pattern, where every pair is co-knotted, is never refused, and growths that close into it at once
   are the same with and without the ruler.
3. **Steps change when a knot is added.** A new knot can bring two distinctions from four steps apart to three. A bond
   of four that was a four-step shortcut then becomes a three-step one, and its core need not hold the new knot. So a
   refusal is read on the candidate pattern, the kept pattern with the refused knot.
4. **The free growth is the archive's (gate (i)).** With the ruler test off, the program is the free-growth study's
   `census.grow`, called through its own functions. With it on, one more thing changes: a knot refused by the ruler
   leaves the distinction count as it was before the proposal. Every other refusal keeps census.grow's raised count.
   Gate (i) checks that seeds 0–9 reproduce the archived bases knot for knot.
5. **Why the share at six is measured, not predicted.** The ruler could select six only by refusing closings at seven
   or more. On the archive, every three-step shortcut needed a short cycle. In the reviewer's 30 growths whose
   closings below six were refused, no closing at seven or more made a three-step shortcut. So the ruler cannot be
   expected to refuse them.

## Population and readings

- **Growths.** The disc rule at closing biases 0.6 and 0.9, seeds 0–19, with the ruler test: 40 growths. Beside each,
  the same seed with the ruler test off: the free growth. Seeds 0–9 are the free-growth study's archive (gate (i));
  seeds 10–19 are new for both. The growth's own random stream is the free-growth study's. The readers' pools use
  separate seeds.
- **What each base keeps.**
  - Closed distinctions by count of knots, selvage distinctions by count, and the Euler count.
  - Whether the growth stopped before 80 knots, which includes closing into the four-knot pattern.
  - The knots refused, with the closings they would have made, and unused distinction labels at the end.
  - For each distinction at a cycle of fewer than six, how many of its co-knotted distinctions are on the selvage.
- **Refusals.** For each refused knot, the first three-step shortcut found on the candidate pattern is read. Pairs with
  a member within two steps of the new knot's distinctions come first. Then come its first excluded pattern, the core,
  and the counts of the closed distinctions other than six that the core uses.
- **Readings at three and four steps.** On every base of more than four knots, kept and free, every pair three and
  four steps apart is read for its first short bond: a bond of four, then of five, with every proper subset checked
  free. Every four-step shortcut's first bond gets a core read the same way.
- **Counts.** One vote per unordered pair per base for shortcuts. One per refusal (P1) and per four-step shortcut (P2)
  for cores. One per closed distinction, pooled over bases, for the counts kept (P3).

## Prior work in the program

`python3 -B scripts/track.py objects "growth that rejects knots creating shortcuts; growth keeping bond distance equal
to steps plus one" --until 2026-11-29`, with four narrower searches:
- "faithful growth with a further acceptance test on the grown pattern";
- "grown weave degrees closed distinctions selected by the law";
- "flat weave grown from a law cycles of six selected";
- "growth rejecting moves that break a reading three steps".

The relevant records:
- `GROW-COUNT-20261111-001`: the growth, its archive, and closings refused by faithfulness at three to six knots.
- `NAE-SURFACE-20261111-001` and `KNOTS-ALONE-20261111-001`: the count of six is an input; no regular non-weave pattern
  is read faithfully.
- `SHORT-CAUSE-20261128-001` (refereed): the necessity of a short cycle at three steps on the archive, one way only.
- `WEAVE-HEIGHTS-20261118-001` and `RIM-EXCESS-20261118-001`: no shortcut on patches of the endless six-regular weave,
  with excess at facing selvage pairs.
- `CUMULANT-DIST-20261118-001`: separated not-all-equal four-sets never shortcut.

Also returned and not relevant: `CREATED-PAIR-20261119-001`, `FOLD-20261112-001`, `BREAK-EDDIES-20261119-001`,
`HOW-MUCH-ARRIVES-20261126-001`, `OLD-CORE-20261112-001` and `LATE-HOP-20261112-001`. They are about collisions,
periodic overlap, eddies, arrival, old cores and late rules. No record grows under a ruler test.

## Predictions (frozen)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gates:<br>(i) with the ruler off, seeds 0–9 reproduce the archived bases knot for knot;<br>(ii) on every base read, this reader's three-step shortcuts equal the short-cause study's reader's;<br>(iii) on up to two four-step shortcut pairs and two other four-step pairs per base, drawn with a stated seed, its verdicts equal the short-cause reader's;<br>(iv) every kept base is faithful at its end and has no three-step shortcut;<br>(v) every core read is of a bond the short-cause reader confirms, is minimal, and neither it nor the set of all knots on its distinctions is a patch of the endless six-regular weave;<br>(vi) on five hand-built patterns, this reader's three- and four-step shortcuts equal a truth table's. | any gate fails |
| P1 | Replication. Every refusal goes through a cycle of fewer than six: the core of the first shortcut found on the candidate pattern uses one. | one refusal whose core does not |
| P2 | Every four-step shortcut's core, on kept and free bases alike, uses a cycle of fewer than six or of an odd count. Reported with and without the two free bases read before the freeze. | one four-step core using only even counts above six, or no closed distinction other than six |
| P3 | Measured: what the ruler keeps, kept against free. That is the closed distinctions by count and the share at six, the short cycles kept, and how many have every co-knotted distinction closed. | — |
| P4 | Measured, by closing bias: stops, refusals by what they would close, three- and four-step shortcuts, and four-step cores by the counts they use. | — |

**Why P1.** It is the short-cause study's P1 on new disc-rule patterns, faithful and legal like the archive's. That
study's referee extended it to every excluded pattern and every minimal core on the archive. It is a replication: in
the reviewer's two kept runs it held at all 46 refusals.

**Why P2.** Its source is the literature's three-colouring. The weave-heights proof reads states as height functions
through the classes of the endless six-regular weave, and a cycle of an odd count admits no such classes around it
(for the literature's triangulated discs, Heawood's theorem). Cycles of fewer than six made every three-step shortfall
on the archive. A cycle of seven made the smoke run's four-step ones, and cycles of eight made none in the reviewer's
25 growths or its hand-built patterns. The failure to look for first is a four-step core whose only departures are
cycles of eight or ten and selvage distinctions with many knots.

**What each outcome would say.**
- P1 holding: the ruler refuses only through short cycles, as the archive's necessity says.
- P1 failing: the growth's refusals reach a departure the archive did not show.
- P2 holding: at four steps the law reads short only through a cycle of fewer than six or of an odd count. As far
  as four steps tell, a growth that kept its ruler deeper would still allow even counts above six. Read so, the
  three-colouring rather than the count of six would be what the law can keep.
- P2 failing: an even count above six, or the selvage alone, can make the law read short at four steps.
- P3 and P4 say what the three-step ruler keeps and what it misses.

## Scaffolds

- **The ruler test (A323, a new scaffold entry):** depth three, read on the whole pattern after each knot. Challenge: depth
  four, a local test, or a test that counts shortcuts without refusing.
- **The growth:** the free-growth study's rules, closing biases, seeds, 80-knot cap and 400-try stall. A ruler refusal
  leaves the distinction count as it was.
- **The population:** the disc rule only, closing biases 0.6 and 0.9, seeds 0–19.
- **The core reading** (A322): the first excluded pattern, deletion in the knots' order. For a refusal, the first
  shortcut found, with pairs that have a member within two steps of the new knot's distinctions first.
- **The pools:** 300 sampled states per reader, with their flips, as witnesses of extension only.
- **Gate (iii)'s sample:** up to four four-step pairs per base checked by the second reader.

## Compute

From the smoke run at seeds 50–52 (closing bias 0.6), each task took 185 to 194 s on one thread, at a peak of 41 MiB in
the parent. A task is two growths of 80 knots, two readings at three and four steps, the gates and the cores; the
reviewer saw 150 to 231 s under load. At closing bias 0.9, 3 of 3 pilot seeds and 7 of the reviewer's 10 fresh seeds
closed into the four-knot pattern at once and take no time. The 40 tasks run in four worker processes under an 8 GiB
cap, so the run is estimated at 20 to 35 minutes. It is registered in `docs/LONG_RUNNING.md`. Outputs:
`results.json.gz`, `gates.json` and `summary.json`.

## Review before the freeze

The advisor was unavailable (claude-fable-5-2 not recognized, claude-fable-5-1 at its usage limit; logged). An
independent reviewer read the design and the code, reasoned by hand, and computed only outside the population (above).
Its findings and what changed:

1. **Blocking: the draft P2 (kept short cycles have a co-knotted distinction on the selvage) already failed** outside
   the population, at closing bias 0.9, seed 20, and free growth does the same. It is now a measured comparison (P3).
2. **Blocking: the draft P1 (the ruler does not select six) could hardly fail.** Reaching 90% at six needs refusals of
   closings at seven or more, which made no three-step shortcut without a short cycle. It is now measured (P3), with
   hand item 5. Empty sets now score "not scored", not as a failure.
3. **Blocking: hand item 4 was false.** The distinction count was captured after `legal()` and `closings()` had raised
   it, so the restore did nothing. It is now captured before them and restored only after a ruler refusal, so the
   ruler-off growth stays census.grow.
4. **Should fix, adopted.**
   - The four-step prediction is sharpened to a cycle of fewer than six or of an odd count. The draft's "at the selvage
     alone" never appeared.
   - The draft's sentence "Seen before the freeze, all outside the population" was wrong: two population bases were
     read at four steps. They are now disclosed, and P2 is reported without them.
   - Step counts are keyed as text, so saved results can be summarised again.
   - Gate (iii) now draws its pairs with a seed, and gate (vi) checks the reader against truth tables.
   - P1 is labelled a replication.
   - The counts of four-knot closings are given, and "stalled" is read as stopping before 80 knots.
   - Words: no phrases from space for the program's objects; units for every count.
5. **Notes.** Hand items 1–3 hold. The short-cause study's direction 2 and its open question on the literature's
   systolic class are answered by the ten-knot patch: the no-shortcut lower bound fails there at four steps.

## Results (run of 28 November 2026, 1,140 s with four workers, peak 48 MiB in the parent)

Run as frozen at `a152001e2` (unit `kept-ruler-run`). 40 growths with the ruler test and 40 without. 25
closing-bias-and-seed runs per arm grew past four knots (17 at closing bias 0.6, 8 at 0.9), from 18 distinct seed
numbers. The other 15 closed into the four-knot pattern at once, the same with and without the ruler (hand item 2).
Besides those, one kept growth stopped at nine knots, at closing bias 0.9, seed 9, with cycles of four, five and five,
after 46 ruler refusals over nine distinct candidate patterns (R1).

**Gates: all six hold.**
- (i) With the ruler off, seeds 0–9 reproduce the free-growth study's archived bases knot for knot (20 of 20).
- (ii) Three-step shortcuts equal the short-cause study's reader's on all 50 bases read.
- (iii) Four-step verdicts equal the short-cause reader's on the sampled pairs.
- (iv) Every kept base is faithful at its end and has no three-step shortcut.
- (v) Every refusal core and four-step core is of a confirmed bond, minimal, and neither it nor the set of all knots
  on its distinctions is a patch of the endless six-regular weave.
- (vi) On the five hand-built patterns the reader equals the truth table.

**P1 holds (replication).** All 337 refusals go through a cycle of fewer than six: the core of the first shortcut found
on each candidate pattern uses one. 79 of the refusals would have closed a distinction (at 4 to 10 knots), and 258
would have closed nothing. Median core: 5 knots.

**P2 holds.** All 1,133 four-step shortcut cores (31 on kept bases, 1,102 on free growths) use a cycle of fewer than
six or of an odd count. Without the two free bases read before the freeze, 987 of 987.
- The kept bases' 31 cores all use an odd count above six (7 or 9); 12 also use a short cycle. Of the free growths'
  1,102, 517 use a short cycle without an odd count above six (71 of them also an even count above six), 580 use both,
  and 5 an odd count above six without a short cycle (corrected, R1).
- Even counts above six (8, 10, 12, 14) appear in 262 cores, always beside a short or odd one.

**P3, measured: what the ruler keeps.** One vote per closed distinction, pooled over the 25 runs per arm that grew past
four knots. Over all 40 runs per arm (R1): 28 of 200 at six kept against 32 of 268 free (14% against 12%), and 148
against 199 short cycles.

| | Kept ruler | Free growth |
| --- | --- | --- |
| Closed distinctions | 140 | 208 |
| at 4, 5, 6, 7, 8 knots | 71, 17, 28, 9, 9 | 93, 46, 32, 22, 5 |
| at 9 or more | 6 (9, 9, 9, 10, 10, 12) | 10 (9, 9, 10, 10, 11, 11, 11, 12, 13, 14) |
| Share at six | 20% | 15% |
| At a cycle of fewer than six | 88 | 139 |
| of them with every co-knotted distinction closed | 5 | 23 |
| their co-knotted distinctions on the selvage | 252 of 369 | 328 of 602 |

**P4, measured, by closing bias.**

| | 0.6, kept / free | 0.9, kept / free |
| --- | --- | --- |
| Bases grown past four knots | 17 / 17 | 8 / 8 |
| Ruler refusals; of them closing a distinction | 139; 22 (6 at 4, 10 at 5, 2 at 6, 2 at 7, 1 at 9, 1 at 10) | 198; 57 (10 at 4, 30 at 5, 5 at 6, 8 at 7, 2 at 8, 2 at 10) |
| Three-step shortcuts | 0 / 116 | 0 / 195 |
| Four-step shortcuts / four-step pairs | 21 of 12,555 / 455 of 12,347 | 10 of 4,061 / 647 of 4,230 |
| Kept bases with four-step shortcuts; of them with a cycle of fewer than six | 3; 3 | 3; 3 |
| Kept bases with no cycle of fewer than six; of them with four-step shortcuts | 3; 0 | 0; 0 |

What the results say:
- The ruler test refuses only through cycles of fewer than six, and it does not select six. It keeps fewer short
  cycles than free growth, and fewer of those with every co-knotted distinction closed, but still 88 of them.
- The kept bases have no three-step shortcut (the free growths from the same seeds: 311) and 31 four-step ones (the
  free growths: 1,102). Every four-step shortcut on a kept base uses a cycle of seven or nine.
- At four steps, on kept and free bases alike, the law read short only through a cycle of fewer than six or of an odd
  count. On these bases every minimal core of a four-step witnessing bond uses a short or odd count (R1). An even count
  above six also occurred in 262 of the first cores.
