# Referee R1: ROW-SOURCES-20261209-001 (B394's example test with no plant; the depth of sources)

## Verdict: confirmed with fixes

**Part 1 is confirmed in full.** I recomputed the no-plant test with my own code on all 389 rows and all 4,353 candidate knots. Nothing differs from `out/mark`. The mark is on 51 rows at 31 writes: 16 rows whose tied pair is in no knot (exactly the copy study's 16) and 35 whose tied pair is in a knot. No row passes through two knots.

The no-plant test is equivalent to the copy study's second test, held rows included, as a statement about the stage:
- I derived the equivalence.
- I checked it on 16,820 plants with the gate set aside, 12,008 of them on held rows. The copy study's four conditions agreed with the no-plant verdict on every plant.

**Part 2 reproduces exactly, but its depth is not yet a measure of the stage.**
- I rebuilt the recursion with my own code on all 778 row-values (389 rows, two values each). Depth, status, propagation rounds, knot-graph steps and the fall of t all match `out/depth`, with no difference.
- The recursion is well defined except at one point. Parents may fall at the same knot as the fact they carry, so facts that fall together can carry one another in a circle. The walk cuts such circles with its stack but keeps one memo per fact. Its depth therefore depends on the order of the walk: reversing the order changes the depth on 156 of 778 row-values, 33 of the 102 on passing rows.
- The finding's "2 to 12", "commonest 4 and 5", "10 of 31 reach 6 or more" and "depth is mostly a floor" are properties of that walk. An order-free least count on the same graph gives 1 to 19 by write, with 17 of 31 writes at 6 or more. It is lower than the walk's count on 36 passing row-values and higher on 24.
- Two results hold under every reading I tried:
  - no passing row has a chain closed by joining knots for both values;
  - on 41 or 42 of the 51 passing rows, no chain closes for either value.

**Scoring.** One prediction is scored wrongly and one is left out:
- The falls equal the referee's values on 8 of the 10 writes, not all 10.
- The knot-count bounds row is missing from the finding's table.

## What I did

I imported nothing from `rowmark.py`, `depth.py` or `copyup.py`, and I did not run the study's scripts.
- **Own code.** I wrote my own stage loader and my own NAE encoding with Minisat22 (the study uses CaDiCaL 1.9.5). For Part 2 I wrote my own prefix solver: one solver per row, with a chain of selector literals, so each prefix costs two assumptions.
- **Limits.** Every run used `prlimit --as=8589934592` on one core.
- **Times.** Part 1 on all 32 stages took 2 min 11 s. Part 2 on all 389 rows took 1 min 53 s, or 2 min 25 s with the extra reading.

Files in the referee folder:
- `common.py`: the loader, encoding and word reading.
- `p1check.py`, with outputs `p1/*.json` and `p1.log`: Part 1 on every row, and the plant with the gate set aside.
- `p1compare.py` (output `p1compare.json`): the comparison with `out/mark` and the plant tallies.
- `depthcheck.py`, with outputs `d_all.json` and `d_all.log`. It computes four readings on all 389 rows:
  - the study's recursion as I read it;
  - the same walk in reversed order;
  - three order-free readings (defined in Section 2).
- `d_five.json`: the propagation check of open facts on six rows.
- `d_compare.py` (output `d_compare.json`): the comparison with `out/depth` and all Part 2 tallies.
- `lemma_check.py` (output `lemma_check.json`): the advisor's lemma (e) read directly on the 51 passing rows.

## 1. Part 1: the no-plant test

**Recomputation, all 389 rows.**
- **The rows.** On every row, the write is the stored birth `upper[i]` (counting from 0) and is not in P = lower + `upper[:i]`. The row has 16 words on P. After the write it misses exactly the four words with a = b and c = d, with every part free.
- **Held or unheld.** 111 rows are unheld and 278 held, as in the finding.
- **Candidates.** For all 4,353 candidate knots (x, y, t) with x and y outside {a, b}, I recomputed:
  - Q's missing words and whether Q is one-pair;
  - S1 and S2;
  - the six-name relation on P and on P without the carrier;
  - the verdict.

  Nothing differs from the study's `out/mark`.
- **Tallies.** 51 rows pass: 16 unheld (the copy study's 16 exactly) and 35 held. They sit at 31 writes: 10 with unheld rows and 27 with held rows; 21 have held rows only, 4 unheld only and 6 both. No row passes through two knots. By stage: one-law 9/10 seeds 0, 2, 6, 10, 15 and 16 have 11, 2, 11, 14, 3 and 7 rows; one-law 1/2 seed 1 has 1; open 94 seed 14 has 2.
- **Q's pair is always the carrier's pair.** On all 4,205 one-pair candidates, Q misses exactly the pair a = b = α with x = y = 1 − α. That is the pair the write and the carrier remove together.

**What the two statements are.** I checked the first and derived the second:
- **S2 is the six-name relation without the carrier.** On all 4,205 one-pair candidates, S2 equals "a = b and c = d force x = y = 1 − a" on P without the carrier, and all four premises have states there. This is the advisor's point (d). It follows because forbidding Q's pair only removes states with a = b = α and x = y = 1 − α.
- **S1 says the carrier is needed to force t.** S1 holds exactly when, without the carrier, the pins do not force t = a, for either sign or value. The write forces t = 1 − α when a = b = α.

So a row passes when three things hold:
- the pins force t only through this one carrier;
- without the carrier they still force the carrier's other two names;
- Q is one-pair.

On all 51 passing knots, the six-name relation holds on P and on P without the carrier. The study computed this but the finding does not report it.

**Equivalence with the copy study's second test.** This extends the copy referee's derivation. Let F be the stage after the write and the three writes (c, u, h), (c, h, k) and (d, h, k), with target T = (a, b, h, k).
- **Deleting the write always restores the four target words,** because the row has 16 words before it.
- **Deleting the closing always restores them,** because the row's three-name parts are free after the write. So a state with a = α, b = β and (c, u) ≠ (s, s) always exists.
- **Deleting the carrier restores them exactly when S1 holds.** When h = k = s, the plant forces c = d = 1 − s.
- **Reimposing Q leaves exactly the four exactly when S2 holds.** Every state of F is a state of the reimposed stage, so no other target word can be lost.

None of these steps uses whether (c, d) is held or what the gate decides.

I checked this on 16,820 plants. Each one-pair candidate got both roles and up to two names u per role, with the gate set aside: 4,812 plants on unheld rows and 12,008 on held rows. On every plant:
- the target misses exactly 0000, 0011, 1100 and 1111, with every part free;
- deleting the write restores the four words, and so does deleting the closing;
- "deleting the carrier restores" equals S1, and "reimposing Q leaves exactly the four" equals S2;
- the copy study's second test gives the same verdict as the no-plant test.

**So the answer to question 1 is yes, as a statement about the stage.** On the 278 held rows, the archived gate refuses the closing every time; the copy study found 12,974 refusals out of 12,974. On those rows B394's passing through two new names cannot be made under the gate. The 35 held rows carry the mark only as a reading of the stage. The finding says "could not be planted", but its first line says "B394's example test passes on 51". It should say that it is the test read with no plant.

**Forced results.**
- "Unheld rows: exactly the 16" is forced. By lemma (d), every passing knot is a both-values carrier, and the copy study already read the second test on every unheld row.
- "t joint on all 389" is forced by the first half of lemma (e).

Both are checks of the code, not tests. I confirmed t joint for both values on all 389 rows.

## 2. Part 2: the depth recursion

**Recomputation.** I rebuilt the recursion as I read `depth.py` and ran it on all 778 row-values:
- The study's depth and status are reproduced on 778 of 778.
- Propagation rounds to t, knot-graph steps to t, and the fall of t agree on every row-value.
- t is joint on all 778.

**Is the recursion well defined?** I took each part in turn:
- **Φ(z) and its fall.** Well defined. On every row the pins have a state on P, so they have one on every prefix. Forcing is monotone in the prefix, and the binary search checks both ends. The fall of a pin is set to its birth plus one. That convention is harmless: a carrier holding a pin is born after the pin.
- **Joint.** Well defined. Note that it tests only c and d. On a held row, the third z of the knot (c, d, z) is joint, and that knot is a "joining knot" whose two parents are c and d themselves.
- **Carriers present at the fall, parents no later.** Well defined, but "no later" admits parents that fall at the same knot as the fact. Facts that fall together then carry one another in a circle.
  - On the row with the largest depth (one-law 9/10 seed 16, set (2, 5, 23, 72), v = 0), the knot at prefix 174 makes 26, 20, 50 and 7 fall together. Fact 26 is carried only through 20 or 50, 20 only through 26, 50 only through 7, and 7 only through 20.
  - Over all row-values, I reached 14,084 facts that have admissible carriers but no non-circular derivation at their fall.
  - On 183 row-values, t itself is such a fact.
  - On 270 row-values, every derivation of t passes through such a set somewhere.
- **Cycles.** They are cut by the recursion stack, but the memo is keyed by the fact alone. A fact evaluated while one path is on the stack keeps that result on every other path. The depth therefore depends on the order of the walk.
  - **Reversed order.** When the walk takes carriers and parents in reversed order, the depth changes on 156 of 778 row-values (33 of 102 on passing rows), and the status on 9. On the largest-depth row above it goes from 12 to 16.
  - **Facts wrongly labelled open.** The walk labels a fact "open" 10,019 times because a stack cut removed all its carriers. In 4,990 of these the fact has a non-circular derivation through admissible carriers at its fall, so it is not forced only by case analysis. On 323 row-values at least one such fact is labelled open.
- **The best option.** The instrument says the depth is "least over carriers", but the code prefers a closed (joined) option over a shorter open one. On 9 of the 44 joined row-values, a shorter derivation ending at open facts exists. In the same way, an open option's depth uses its parents' joined-first values, so it is not the least count either.

**Does "open" mean what the finding says?**
- **At the fall, yes.** A fact with no admissible carrier is forced, on the prefix where it first falls, only by case analysis. Were one-knot propagation from the pins to reach it there, its last step would be an admissible carrier.
  - I checked this on six rows (12 row-values; `d_five.json`): one-knot propagation on the fall prefix reached none of 53 open facts and none of 64 circular facts.
  - It reached 62 of the 327 facts that have a non-circular derivation.
- **Not "no single knot carries it".** Of the 4,372 open facts reached, 3,487 are carried by a single knot later in P. The finding's parenthetical needs "when it first holds".
- **The output's "open" is mixed.** It also includes the stack-cut facts described above, and about half of those have a non-circular derivation.

**Order-free readings.** On the same graph of admissible carriers, I computed three least fixed points, so no circle is ever counted:
- **R-any:** open facts and lower falls are leaves, and circular facts get no value.
- **R-wf:** open facts, lower falls and circular facts are all leaves of value 1. Here "circular" means a fact with admissible carriers but none usable without a fact of the same fall that is itself circular. This is the least number of facts from t back to facts forced by case analysis at their fall.
- **R-joined:** only joining knots are leaves, giving the least derivation closed by joining knots on every branch.

The results:

| Passing rows | Walk (the study) | R-wf |
|---|---|---|
| Largest depth by write | 2 to 12 | 1 to 19 |
| Writes at 4 or more | 28 of 31 | 24 of 31 |
| Writes at 6 or more | 10 of 31 | 17 of 31 |
| Rows with depth 2 or more for some value | 51 of 51 | 49 of 51 (R-any: 41) |
| Row-values where R-wf is lower than the walk / equal / higher | | 36 / 42 / 24 of 102 |

Closed (joined) derivations, the walk against R-joined:

| Rows | Walk: both values | Walk: one value | R-joined: both values | R-joined: one value |
|---|---:|---:|---:|---:|
| Passing (51) | 0 | 9 | 0 | 10 |
| Not passing (338) | 4 | 27 | 6 | 40 |

- **A closed chain the walk misses.** On one-law 9/10 seed 10, set (30, 113, 378, 395), v = 0, R-joined finds a chain closed at depth 8. The walk reports it as open at 4.
- **Where the walk does close, it agrees.** On all 44 row-values where the walk reports joined, its depth equals the least closed depth.
- **Joined by writes.** The walk's 9 passing joined rows lie at 4 writes, 5 of them at (136, 192, 513).
- **Held rows often close only at the tied pair's own knot.** That is the knot holding c and d. There the "parent reading c" and the "parent reading d" are c and d themselves, and the "two four-name facts" are three-name sets.
  - Passing rows: 3 of the 5 held row-values with a closed derivation close only that way. In the walk's own count it is 2 of 4: sets (3, 22, 45, 123) and (2, 5, 23, 72) on seed 16.
  - Rows that do not pass: 16 of the 20 held joined row-values in the walk.
  - The finding does not report the four-name facts at the joining knots, though the instrument lists them as recorded.

**The advisor's lemma, read directly.** On all 51 passing rows, x or y of the passing knot is joint for some value, and for that same value the passing knot is admissible for t. So t has an admissible carrier with a joint parent. The knot is admissible for both values on 48 rows. On the other 3, for one value, t falls before the carrier exists, or with the carrier but before x or y.

"ρ ≥ 2 for some value" holds in the walk, and in this direct sense. In R-wf it fails on 2 rows: one-law 9/10 seed 0, set (51, 119, 157, 353), and seed 6, set (34, 54, 93, 201). For each value there, t either has no admissible carrier, or it falls at the same knot as its carrier's parents and they carry one another.

**Is "depth is mostly a floor" fair?** Only in part.
- **Fair.** The count stops at facts forced by case analysis at their fall, so whatever lies behind those facts is unread.
- **Not shown.** "The sources go at least that deep" does not follow. The reported number is not a lower bound on the least such count: R-wf is lower on 36 of the 102 passing row-values. It is not an upper bound either: R-wf is higher on 24.
- **Robust.** No passing row's chain closes for both values. On 41 of the 51 passing rows (the walk: 42), no chain closes for either value.

**Five rows (plus one) by my code.** "Walk" is the study's value, which I reproduced. "Reversed" is the same walk with the order reversed.

| Row | v | Walk | Reversed | R-any | R-wf | R-joined |
|---|---|---|---|---|---|---|
| open 94 s14 (11, 38, 66, 77), unheld, passing | 0 | 4 joined | 4 | 4 | 4 | 4 |
|  | 1 | 3 open | 3 | 3 | 3 | none |
| 9/10 s6 (44, 58, 178, 198), unheld, passing | 0 | 2 open | 2 | 2 | 2 | none |
|  | 1 | 2 open | 3 | only circular | 2 | none |
| 9/10 s16 (2, 5, 23, 72), held, passing | 0 | 12 open | 16 | only circular | 10 | none |
|  | 1 | 7 joined (only via the (c, d) knot) | 7 | 7 | 7 | 7 |
| 9/10 s10 (6, 129, 136, 192), unheld, passing | 0 | 4 joined | 4 | 4 | 4 | 4 |
|  | 1 | 4 open | 4 | only circular | 3 | none |
| 1/2 s1 (0, 1, 120, 477), held, passing | 0 | 4 open | 3 | only circular | 2 | none |
|  | 1 | 3 open | 3 | only circular | 2 | none |
| 9/10 s2 (33, 150, 207, 289), held, passing | 0 | 5 open | 5 | only circular | 2 | none |
|  | 1 | 5 open | 4 | 5 | 5 | none |

## 3. Tallies, overclaims and the predictions

**Tallies confirmed.**
- **Part 1:** the table (111, 16, 10; 278, 35, 27 with 6 shared; 389, 51, 31), the sharing (21, 4, 6), "Where", and "one knot per row".
- **Part 2, in the walk's reading:** the table (passing 0 / 9 / 42; not passing 4 / 27 / 307), the largest depth by write (2 to 12; 8 writes at 4, 10 at 5, 10 at 6 or more), the joined depths 4 to 8, and t joint everywhere.
- **No lower falls.** The status "lower" never occurs, even on the open 94 rows.

**Overclaims.**
- **The falls sentence contradicts itself.** "On the copy study's 10 writes, the knot at which the pins first force t equals the referee's first prefix" is followed by "on two writes … it is one knot later".
  - I recomputed the later of the two values' falls against the copy referee's `relation_first_prefix_without_carrier`. They are equal on 8 of the 10 writes.
  - On (136, 192, 513) and (79, 221, 276), the six-name relation already holds before the carrier is written. The referee's scan began at the carrier, so its value is the carrier's position, and t first falls with the carrier itself, one knot later.
  - On 4 writes the two values fall at different knots: (76, 187, 230), (162, 291, 379), (48, 75, 225) and (11, 18, 66). The comparison uses the later value, and the finding should say so.
- **"One-knot propagation from the pins does not reach the third."** This is true on 748 of 778 row-values. On 30 it does, 28 of them on held rows and 3 on passing rows. The instrument claimed it only for the pilot rows.
- **"The chain on passing rows runs 2 to 12 facts before it reaches a fact the pins force only by case analysis."**
  - The range is the largest over a write's rows and values. On 3 passing row-values the depth is 1, because t has no admissible carrier for that value.
  - The count includes t and the open fact. A depth-2 chain reaches case analysis after one step.
  - The numbers depend on the walk (Section 2).

**The predictions.**

| Prediction | Credence | Finding | My scoring |
|---|---:|---|---|
| Unheld rows: exactly the 16 at 10 writes | 0.97 | holds | Holds. Forced by lemma (d) and the copy study: a check of the code. |
| At least one held row passes | 0.93 | holds (35) | Holds. Seen in the pilot before the freeze. |
| 15 to 55 held rows pass | 0.65 | holds | Holds (35). |
| No row has two passing knots | 0.85 | holds | Holds. |
| t joint on all 389 rows | 0.97 | holds | Holds. Forced by lemma (e). |
| Every passing row has ρ ≥ 2 for some value | 0.90 | holds | Holds in the walk and in the lemma's direct sense (51 of 51). Order free: 49 of 51. |
| Largest ρ is exactly 2 on at least 5 of the 10 writes | 0.55 | fails (1 of 31 writes) | Fails. The denominator is the 10 writes: 1 of 10, (44, 105, 198), in both the walk and R-wf. |
| ρ ≥ 4 on some write | 0.15 | holds (28 of 31) | Holds: 8 of the 10 writes in the walk, 7 of 10 in R-wf. |
| The three knot-count bounds hold | 0.90 | missing from the table | Holds wherever it can be tested: 18 row-values, nearly vacuous (below). |
| Chain complete for both values on at least 6 of 10 writes | 0.60 | fails (none) | Fails, in every reading. |
| Falls equal the referee's values on all 10 writes | 0.80 | holds, with the carrier's own write on two | Fails: equal on 8 of 10, one knot later on 2. |

**The knot-count bounds.** These are the advisor's (f): step 4 or later on unheld rows for c = d ≠ a, step 2 or later for c = d = a, and step 3 or later on held rows for c = d ≠ a.
- One-knot propagation from the pins reaches t on only 30 of 778 row-values.
- Where a bound applies and t is reached, it holds on all 18 row-values:
  - on unheld rows with v = 1, at rounds 8 and 10;
  - on held rows with v = 1, at least 3 (one row-value exactly at 3).
- On unheld rows with v = 0, t is never reached.
- In the knot graph, t is 1 to 3 steps from the pins on every row-value.

The instrument's frozen check ("knots from the pins for t, by v and by held or unheld … reported") is not in `analysis.json` or the finding.

## Fixes

1. **The first line and title.** Say that this is B394's example test read with no plant, the two statements about the stage. Say that on the 35 held rows no copy is legal under the archived gate, so the mark is read on the stage only. Mark "exactly the 16" and "t joint on all 389" as forced, by lemmas (d) and (e), and "at least one held row passes" as seen in the pilot.
2. **Name the two statements.** Add to Part 1 that S2 is exactly the six-name relation on the stage without the carrier (checked on all 4,205 one-pair candidates). S1 is exactly "without the carrier, the pins do not force t = a". So a row passes when the pins force t only through this carrier, while still forcing the carrier's other names without it, and Q is one-pair. Report that the relation holds with and without the carrier on all 51 passing knots; the study computed this.
3. **Make the depth order free, or present it as one walk's count.**
   - The study's depth depends on the order of its walk: 156 of 778 row-values change when the order is reversed, 33 of 102 on passing rows. The memo is keyed by the fact alone while circular carriers are cut by the stack.
   - Either recompute with an order-free definition, for example the least fixed point used here, which gives 1 to 19 by write and 17 of 31 writes at 6 or more, or present the walk's numbers as one walk's count, not as how deep the sources go.
   - Until then, drop "2 to 12" from the title, and drop "the commonest values are 4 and 5" and "10 of the 31 writes reach 6 or more".
4. **Say what "open" means.**
   - Write "a fact the pins force, at the knot where it first holds, only by case analysis (no single knot present then carries it from facts already holding)". 3,487 of the 4,372 open facts reached are carried by a single knot later.
   - Add that the study's "open" also covers facts whose carriers the stack cut (10,019 labels). In 4,990 of those, the fact has a non-circular derivation at its fall.
5. **"Depth is mostly a floor."** Replace it with what is shown. The count stops at facts forced by case analysis, so what lies behind them is unread. The reported number is neither a lower nor an upper bound of the least count (lower on 36, higher on 24 of the 102 passing row-values). State the robust results:
   - no passing row closes for both values;
   - 41 or 42 of the 51 close for neither.
6. **Disclose the best-option rule.** The code takes a closed chain before a shorter open one, where the instrument says "least over carriers". On 9 of the 44 joined row-values a shorter open derivation exists.
7. **Joined chains on held rows.**
   - Say that a closed chain on a held row can end at the knot holding c and d itself. There the two parents are c and d, and the "four-name facts" have three names. This applies to 2 of the 4 held passing joined row-values in the walk and 3 of 5 order-free. It applies to 16 of the 20 held joined row-values among rows that do not pass.
   - Report the four-name facts at the joining knots, which the instrument lists, or say they are not reported.
   - Count joined chains by writes as well: 4 writes for the 9 rows.
   - Note the passing row the walk misses: one-law 9/10 seed 10, set (30, 113, 378, 395), v = 0, closed at depth 8, reported open at 4.
8. **"Runs 2 to 12 facts before it reaches…".** Say that the range is the largest over a write's rows and values, and that 3 passing row-values have depth 1. The depth counts t and the last fact, so a depth-2 chain reaches case analysis after one step.
9. **The falls prediction.** Score it "fails: equal on 8 of the 10 writes". On (136, 192, 513) and (79, 221, 276) the relation holds before the carrier, the referee's scan started at the carrier, and t first falls at the carrier itself. Remove the contradictory sentence in Part 2. Say that the later of the two values' falls is compared; they differ on 4 writes.
10. **The other prediction rows.**
    - "Largest ρ exactly 2" should be scored on the 10 writes: 1 of 10.
    - "ρ ≥ 4 on some write" should be scored on the 10 writes: 8 of 10.
    - Restore the missing knot-count bounds row. It holds on all 18 row-values where a bound applies and t is reached, and t is reached by propagation on only 30 of 778, so the result is nearly vacuous.
11. **Propagation.** Replace "One-knot propagation from the pins does not reach the third" with "does not reach the third on 748 of 778 row-values". Report the frozen check that is missing from `analysis.json`: rounds and knot-graph steps to t, by v and by held or unheld.

## What I could not check

- **The archived gate on the plants.** I did not rerun it on my plants. That no copy is legal on held rows rests on the copy study and its referee (12,974 closings, all refused).
- **Other order-free readings.** My readings are one choice. I did not try requiring parents to fall strictly earlier, or the advisor's original order by knots from the pins; that order cannot be run here, because propagation does not reach t on 748 of 778 row-values.
- **The study's own code in another order.** I compared the study's values with my reproduction of its recursion, which matches on all 778 row-values. The reversed-order result comes from my reproduction, not from a modified copy of `depth.py`.
- **The propagation check.** I ran it on 12 row-values (six rows), not on all 778.
- **The joining records.** I did not recheck the four-name facts and parent falls that `out/depth` records at top-level joining knots.
- **Completeness of the input rows.** I took the 16-to-12 study's census rows as input and verified each row's reading, but not that no row is missing.
- **B394's own stop rule.** I did not address it (signed original-input deletions, matched fresh controls, its named lower rosters), and neither does the finding.
- **`decision.md`.** It is not written, so I could not review it.
