# Referee report R1: TWO-PINS-20261209-001

The harness refused the referee's write of this file, so the thread saved this report from its reply. The referee's scripts and outputs are in this folder. It was told of the mended census (Part 2b) while it worked, and reviewed it too.

## Verdict: confirmed with fixes

**Part 1 and Part 1b are confirmed in full**, with my own laying, readers and order checker:
- All 512 pair-held builds are admitted write by write. The archived gate and a brute-force faithfulness check agree at every write.
- Every build reads 112 words with every six-name part free. It reads 128 on its seven names with either stage deleted. Its eight names read exactly the join of the two kinds.
- The counts and sign patterns match `analysis.json`.
- The refusal control is refused at write 0, 6 of 6.
- The derivation is right: a pure join along two names, with the gate mattering only for admission.
- 12 of the 80 plants recompute.

**The native census's own numbers recompute:**
- the 8 kinds-in-a-row rows and 2 overlapping ones;
- the 762 seeded pin pairs;
- the new ranks, the labels and the unlabelled counts.

On the pin pairs it read (disjoint pins), its "no seven-name two-pin parity is an implied knot" survives an exhaustive recheck.

**The fixes concern scope, Part 2b and several factual sentences:**
- The frozen reader could not certify the "none".
- It never read pins sharing a name. Under such pins there are native six-name implied knots of the same three-condition form: two on law-A seed 0 and one on seed 2.
- The mended reader of Part 2b found only one of those three. It counted that one twice, and it counted a further set that is not of the form.
- Two claims about which least stages attach through their pinned pair are wrong.
- The B394 tallies are lower bounds.
- The A347 grading claims an arm that A347 leaves unresolved.

## Fixes

1. **Narrow the headline and "Native: none."**
   - **What survives.** No seven-name set "a = b and x = y force x′ ⊕ y′ ⊕ z′" is an implied knot on the frozen pin pairs (disjoint pins, seeded from native kinds, plus the uniform control). I checked this exhaustively on 418 pin pairs over five histories (Checks, item 3).
   - **What does not.** "No stored history shows that layer" is too broad. Under two pins sharing a name (the pins the built triple-triple laying uses), there are three native six-name implied knots at read 200. Each reads 56 of 64 words with every five-name part free. In each, the missed words are exactly the three conditions listed:
     - law-A seed 0, {2, 5, 9, 29, 38, 59}: 2 = 59, 2 ≠ 9, and 2 ⊕ 5 ⊕ 29 ⊕ 38 = 0 (the word is missed when this parity is 0);
     - law-A seed 0, {3, 12, 25, 31, 52, 58}: 12 = 58, 3 = 12, and 3 ⊕ 25 ⊕ 31 ⊕ 52 = 0;
     - law-A seed 2, {12, 17, 37, 39, 114, 134}: 37 ≠ 39, 12 = 39, and 12 ⊕ 17 ⊕ 114 ⊕ 134 = 1.
   - **What they are.** They have the built pin-triple form (one pinned name and three free names in the parity), but the two pins share a name, so the set has six names, not seven.
   - **Suggested wording.** "The seven-name layer is not seen at read 200 on the pins read; under pins sharing a name, at least three six-name sets of the same three-condition form occur (law A)."

2. **Part 2b's counts are wrong (the deviation).**
   - **Double counting.** Its "shared parity implied knots, 6 names, 3 pinned: 4" on law-A seed 0 is two distinct sets, each counted twice. Under P1 = (a, b), the second pins (a, q) and (b, q) are the same constraint.
   - **One is not of the form.** The set {6, 22, 29, 39, 44, 53} reads 54 of 64 words. Its 10 missed words are not an affine set; only 6 ≠ 22 and 29 ⊕ 39 ⊕ 44 ⊕ 53 = 1 hold on all of them. Its missed words do not all satisfy its second pin. It is an implied knot, but not "two pins force a parity".
   - **Two sets missed.** Part 2b missed {3, 12, 25, 31, 52, 58} on seed 0 and {12, 17, 37, 39, 114, 134} on seed 2.
   - **Why it misses them.** It still keeps one labelled parity per new dimension, and swaps tied names only one at a time. A parity that differs from the label by a single-pin fact is never read.
   - **Mend.** Read every forced four-name parity, filter by an exact condition count, and check that the missed words are exactly the three-condition set.
   - **A side effect to state.** The new rank changes with which of two equivalent second pins is written (for example 59 against 58 on law-A seed 2), as the advisor noted.

3. **Least stages and their pinned pair.** I checked these with my own search and confirmed them with `attach.orders` on 11 stages.
   - "Every eq_same least stage holds its pinned pair and attaches through it" is wrong. All 32 hold (0, 1), but only 10 attach through it: 4, 6, 9, 10, 13, 20, 24, 27, 28 and 29, exactly the stages that have a pair-rule order.
   - "6 of the 7,197 neq stages hold (0, 1), and two of them attach through it" is also wrong. Five attach (3642, 3643, 6408, 6409, 6411); 6410 does not. The six are distinct under every renaming that keeps the class on (0, 1; 2, 3, 4).
   - "No fewest-knot eq_opp or neq stage holds its pinned pair" is true only of the fewest-knot *ordered* stages (14 knots). Two 13-knot eq_opp stages (6981, 6999), which have no order, do hold it.

4. **"Of the 1,158 choices, 640 use a pair the first stage does not hold."** There are 1,152 choices (8 × 8 × 9 × 2): 512 held and 640 not held. The other 6 are the refusal-control layings.

5. **The B394 tallies are lower bounds.** The study counts only units it labelled. A unit labelled as a tie to another pinned name is missed. I counted exactly: every name u with u ⊕ a = 1 forced under two equal pins and outside the single-pin span.

   | History | B394 pairs (mine / study) | Carriers (mine / study) |
   |---|---|---|
   | law-A seed 0 | 34 / 32 | not compared |
   | law-A seed 8 | 25 / 21 | 16 / 6 |
   | law-A seed 6 (60 sampled pin pairs) | 5 / 4 | not compared |
   | walk seed 7 | equal | 5 / 4 |

   Every pair the study found is confirmed; it simply finds fewer. Write "at least 176 pin pairs, at least 83 with a carrier knot".

6. **"Two pins forcing a name ('… force u = 1 − a') … on 8,066 seeded facts."** The 8,066 are ties of a free name to any pinned name, of either value. Only the value-1 ties to a are B394's u = 1 − a. Reword.

7. **A347.**
   - "Counts as a level" is right on A347's first arm. The reading differs from the kind's after every renaming and sign choice: seven names under three conditions of widths 2, 2 and 4, against five names under two.
   - It also passes the owner's further test: every missed word is minimal (every six-name part is free), and it binds more names than the kind.
   - "Its binding joins two separately grown parts" does not meet A347's letter. F and G are supplied least stages, with no certified histories, and no history meets a least stage (FIVE-LEAST). Record that arm as unresolved.

8. **The frozen "none" was uncertified, not wrong in scope.**
   - The defect is real. On 40 random seeded pin pairs of law-A seed 0, 46 of 77 parity labels hold no pinned name. Every one of the 46 holds a name tied to a pinned name, so it was read on a set holding a tie.
   - Read again with the pinned name substituted (27 six-name and 19 seven-name sets), none is an implied knot.
   - So Part 2b extends the census to shared pins; it does not overturn the disjoint-pin result. The deviation's "not evidence of absence" should say both.

9. **The record's three six-name sets are relatives, not the layer.** All three read 56 of 64 with every five-name part free, and their missed set is exactly three conditions:

   | Stage | Set | Pins (disjoint) | Parity |
   |---|---|---|---|
   | l94_closed_s15 at birth 300 | {5, 9, 64, 91, 126, 164} | 5 ≠ 9, 64 = 126 | 5 ⊕ 64 ⊕ 91 ⊕ 164 = 0 |
   | l94_open_s10 at birth 300 | {4, 9, 15, 56, 78, 83} | 9 ≠ 83, 15 = 56 | 4 ⊕ 9 ⊕ 15 ⊕ 78 = 1 |
   | law-A seed 9 at read 300 | {21, 23, 44, 51, 64, 76} | 21 = 51, 23 = 44 | 21 ⊕ 23 ⊕ 64 ⊕ 76 = 1 |

   Their parity runs through one name of each pin and two free names (KINDS-UP's "check" shape). They share the condition widths 2, 2 and 4 with the layer, but the layer's parity holds one pinned name and three free ones.

10. **No native or record set is two kinds in a row.**
   - **Search.** For each of the three native sets and the three record sets, I tried every one- and two-name addition M taken from the set's knot neighbours: 1,385 to 5,221 choices per set, every search run to the end. For each M, I looked for two five-name sets that both read exactly a signed class of the kind, whose union is the set plus M, and which both hold M.
   - **Result.** None exists. No pair of listed native kinds covers any of the native sets.
   - **Where the parity comes from.** On {2, 5, 9, 29, 38, 59}, about 20 names are tied to 2 and about 20 to 8 under both pins, so the parity comes from a long chain, not from one second kind.
   - **What to say.** These are the three-condition form with no middle name, within this search's scope (at most two added names, from neighbours). That is the instrument's "genuinely new" case, read weakly. Report it with that scope.

11. **The triple-triple rule for kinds in a row.** I read it on all ten histories that hold a kind, and it is empty. The eight rows stand. Say that it was read.

12. **The recurrence sentence.** It fits the theorem's shape: the pattern is grown at a launch, and the exterior meets it on the entry pair only, so the seven names read 112 at completion. Put it beside the native "none": possible under the walk law, not seen at read 200.

## What I checked

1. **Built.**
   - **Stages.** The 13 least stages used are faithful and read their class.
   - **Orders.** The stored G orders pass conditions (i) to (iii) of `attach.py`'s docstring, and my own search finds the same orders.
   - **The 512 builds.** All were laid by my code. Each write had at most one fresh name and paid a held pair, and each was admitted by both readers. Each build reads 112 with free parts, 128 and 128 with a stage deleted, and its eight names equal the join; F and G share exactly two names. The patterns match exactly: None 144, (0,1,1) 90, (0,1,0) 90, (0,0,1) 62, (0,0,0) 62, and 16 for each pattern with s₁ = 1.
   - **Conditions.**
     - Pin-triple: a ⊕ b, x ⊕ y, a ⊕ x′ ⊕ y′ ⊕ z′.
     - Triple-triple: a ⊕ b, a ⊕ y (pins sharing a), x ⊕ x′ ⊕ y′ ⊕ z′. This is the shape the frozen census never read.
   - **Refusals.** Each refused pair (p, q) has two knots (1, i, p) and (1, i, q) in F.
   - **Order does not matter.** I laid three other orders of each G on 24 sampled builds (72 layings): all admitted at 112.
   - **Whole-stage attachability.** Confirmed on 12 builds.
2. **Plants.** I recomputed 12 of the 80 (3 per history, all four built stages), each in my own order of the whole built stage on the study's entry pair. All read 112 with free parts, and each pair is held and passes incidence.
3. **Native census.**
   - **Kinds and rows.** All 219 native kinds re-read as their class with free parts. The rows recompute exactly: law-A seed 0 (62, 76, 40, 44 words), seed 2 (66), seed 6 (52, 54) and seed 8 (60), plus the 2 overlapping. The seeded lists are equal on all ten histories.
   - **Pin pairs rechecked.** 288 seeded pairs (law-A seed 0 all 118, seed 8 all 80, seed 6: 60 sampled; walk seed 1: 10, walk seed 7: 20) and 130 control pairs. On all of them:
     - the new rank is equal;
     - every label is forced, with the right value, and independent modulo the single-pin span;
     - labels plus unlabelled equal the new rank;
     - no forced weight-2 or weight-4 vector was left unlabelled;
     - the re-read label sets agree.
   - **Exhaustive three-condition search.** It covers every forced four-name parity in neither single-pin space, filtered by an exact condition count from the signatures. On the seeded and control pairs it finds only five-name forms (two pins force a unit), none of six or more names.
   - **Shared-pin arm (six names or more):**

     | History | Pin pairs read | Sets of six names or more |
     |---|---|---|
     | law-A seed 0 | all 144 | the 2 sets of fix 1 |
     | law-A seed 2 | 124 of 204 | 1 set |
     | law-A seed 6 | 120 of 528 (20 kinds sampled, seed 11) | none |
     | law-A seed 8 | all 96 | none |
     | law-A seed 10 | all 48 | none |
     | law-A seed 16 | all 84 | none |
     | walk seeds 1, 7, 9 | all | none |

   - **What a parity outside the seeded pins looks like:** the shared-pin shapes (the built seven-name triple-triple form, none found natively, and the six-name sets above); the disjoint "check" shape of fix 9; and pins not anchored on a listed kind, names of 100 or more, or later reads.
4. **Reading and scoring.**
   - "Neither the same fact moved nor a new rule; one resolution step; three conditions like two knots in a row" is fair. The kind misses a quarter of its words and the layer an eighth. Either stage deleted empties the layer. It has the form of two knots in a row (four names: a = b, c = d, a ≠ c) with one width-4 condition in place of a width-2 one.
   - No words from a two- or three-dimensional world appear.
   - The prediction scoring recomputes: control new rank in band on 12 of 16 (fails); B394 pairs on 10 of 10 histories, 1 in the control; units 0.45.

## What I could not check

- **Native coverage.** The seeded arm was not rechecked on law-A seeds 2, 10, 15 and 16 or walk seed 9. Law-A seed 6 was read on 60 of 202 seeded pin pairs, and the control on 130 of 960. The shared arm was not run on law-A seed 15, and only partly on seeds 2 and 6, so the count of six-name sets there may be higher.
- **The two-kinds search** allows at most two added names drawn from knot neighbours.
- **Not re-derived:** the recurrence theorem and the two-name lemma.
- **Not checked:** FIVE-LEAST's enumeration of least stages, renaming classes beyond the symmetry clauses, and the control's random draw (I used the recorded pairs).

## Files

All in `research/TWO-PINS-20261209-001/referee-R1/`:
- **Readers:** `ref_lib.py`.
- **Part 1:** `ref_build.py`, `ref_build_all.json` and `.log`, `ref_build_sample.json`, `ref_build_extra.py`, `ref_build_extra.json` and `.log`.
- **Part 1b:** `ref_plant.py`, `ref_plant.json` and `.log`.
- **Part 2:** `ref_native.py`, `ref_native_{A_s6,A_s8,W_s1,W_s7}.json` with their `.log`, `ref_native_A_s0.log`, `ref_rows_*.json`, `ref_overlap_*.log` and `.json`.
- **Coordinator's questions and extras:** `ref_records.py`, `ref_records.json` and `.log`, `ref_second_find.log`, `ref_third_find.log`, `ref_holdings.log`.
- **Summaries:** `summarise.py`, `parse_log.py`.
