# Referee R1: COPY-UP-20261208-001 (B394 end to end on native rows)

The harness would not let me write `report.md`, so the full report is below, as the brief allows. My code and outputs are in this folder. I committed nothing and edited no other file.

## Verdict: confirmed with fixes

Every number in finding.md that I recomputed came out the same. I rebuilt all 32 stages with my own loader. I then recomputed all 771 rows with my own code: all 389 of class (0, 2) and all 382 of class (1, 1). That covers every plant, every gate verdict, every target, and both tests on every legal copy. Compared against the study's `out/*.json`, no row, plant, verdict, target, carrier or test differs.

The six-name relation of B394's example holds on all 16 passing rows. It still holds when the carrier is removed. So other grown knots supply it, just as the example's relation is a separate premise.

The fixes are about what the result is called and how it is counted:
- **The headline is too strong.** "B394 end to end" overstates what was tested. The test is the worked example's four conditions on the final stage. It is not B394's own stop rule, which asks for true signed lower deletions and matched fresh controls on B394's named lower rosters.
- **The native history differs from the example's.** The 16-to-12 study already flagged this point. Here the old reading always changes at the write (a, b, t), which holds two of its names. In the example's lower step it changes at a knot holding none of them.
- **The copies are not independent evidence.** The copy through h and k is forced by the row's reading. The 3,996 and 637 copies should not be counted as evidence. The units are 111 rows and, for the positive result, 16 rows at 10 writes.

The brief named 13 rows. The one-law 9/10 seed 0 stage finished in 73 minutes and adds 3 rows at 2 writes, so the finding's count of 16 is right.

## What I did

I imported no module of the study. From the archived gate I used only `growth.faithful` and `growth.Held`, as the brief allows. I used `Held.bad_fan` only as a cross-check of my own bad-fan test. My SAT encoding uses Glucose4; the study uses CaDiCaL 1.9.5.

- **`rcheck.py stage NAME`.** I ran it on all 32 stages, two at a time, under `prlimit --as=8589934592`. No stage took more than 139 seconds. For each row it:
  - rebuilds the stage and checks that the row's write is the stored birth at that index and is an old write;
  - reads the row's words before and after the write, and runs the archived whole-stage reader on the stage just after it;
  - computes Part A's carriers for both signs of a = b and both values of c = d;
  - judges each write of every plant one at a time with my own bad-fan test, compared with `Held.bad_fan`;
  - reads the target after the second write and after the closing, with every part free;
  - runs the first test, half reimposition, and the second test for every carrier. The second test is run in the study's form (reimposing Q with both knots deleted) and in B394's own wording (reimposing Q in each cut separately).

  Results are in `stages/*.json`; `aggregate.py` writes the tallies to `aggregate.json`.
- **`controls_check.py`** (output `controls_check.json`): my own encoding of B394's example, the advisor's one-value stage, and the counts 389 and 111.
- **`extra_check.py`** (output `extra_check.json`), on the 16 passing rows: when the six-name relation first holds, the matched fresh substitution, the deletion table on one copy per row, and a census of other closings.

## 1. Recomputation (all 16 passing rows, and every other row)

- **Stage rebuild.** On all 771 rows, the write is the stored birth at the row's index and all three of its names are present before it. The archived reader accepts the stage just after the write on every row.
- **The rows.** All 389 rows of class (0, 2) have 16 words before the write. After it, each misses exactly the four words with a = b and c = d, with every part free. On all 389, the stage before the write forces t = a under a = b and c = d, for both signs and both values.
- **Gate verdicts.** My bad-fan test agreed with `Held.bad_fan` on every write of every plant.
  - **Unheld rows:** 4,287 plants. 291 were refused at the first write, none later, so 3,996 are legal. The archived reader accepted the closing stage on the one copy per row I gave it (111 of 111).
  - **Held rows:** 12,974 closings were reached and all were refused by the three-knot rule. I gave 18 of these closings to the archived reader and it refused all 18. So each refusal is a real lost word, not only the rule's form.
  - **One-one rows:** 331 have a legal copy, and every legal copy keeps 16 words.
- **The target.** On all 3,996 legal unheld copies, the target has 16 words after the second write. At the closing it loses exactly 0000, 0011, 1100 and 1111, with every part free. The first test passes on all 3,996. Half reimposition removes exactly 0011 and 1100 on all 3,996.
- **The second test.** 16 rows pass, at 10 writes, with 637 copies:

  | Stage | Rows | Writes |
  |---|---:|---:|
  | One-law 9/10 seed 0 | 3 | 2 |
  | One-law 9/10 seed 6 | 4 | 4 |
  | One-law 9/10 seed 10 | 7 | 2 (6 of the rows at the write (136, 192, 513)) |
  | One-law 9/10 seed 16 | 1 | 1 |
  | Open 94 seed 14 | 1 | 1 |

  The passing Q is the same as the study's on every row. On every copy of the 16 rows, reimposing Q in each cut separately also removes all four words.
- **The six-name relation.** For each passing Q = (a, b, x, y), the stage before the write implies "a = b and c = d force x = y = 1 − a". This holds for both signs and both values, and every premise is satisfiable. It also holds on that stage with the carrier (x, y, t) removed, on all 16 rows. Q has 16 words before the write and misses one complementary pair after it, with every part free.
- **Part A.** As reported: 132 rows carried for both values, 236 for one value only, and 21 by no single knot. My own first version had a bug when a carrier name equalled c or d. I fixed it before the final run.
- **Deletion table.** On one copy of each of the 16 rows, the table matches the study's exactly. For example, on the open 94 row, 262 knots restore no pair, 62 restore one and 18 restore both.

## 2. Faithfulness to B394

**Shown, on 16 rows at 10 writes:**
- **The six-name relation grows.** The stage before the write implies it, and still does without the carrier.
- **The example's Q.** A four-name one-pair reading is made by two knots that meet in t: the write (a, b, t) and the carrier (x, y, t).
- **The example's upper half.** h is introduced on the held pair (c, u), k on (c, h), and the closing is written on (h, k). The archived gate accepts each of the three writes.
- **The example's four conditions on the final stage.** They hold in the study's form and in B394's "in either cut" form.

**A derivation the finding should state.** I checked it on every row.
- **The planted writes restrict no old name.** Assume the stage after the write is faithful and (c, d) is in no knot. Then any old state extends with h = 1 − c and k = c.
- **The target copies the row.** When h = k = s, the second write forces c = 1 − s and the closing forces d = 1 − s. So the target misses (α, α, s, s) exactly when the old stage has no state with a = b = α and c = d = 1 − s, and it misses no other word.

It follows that:
- Every legal copy of a row copies the row's a = b, c = d words, with the sign of c = d reversed.
- The first test and every condition of the second test depend only on the old stage. They never depend on u, or on which of c and d is copied through. On all 111 unheld rows, the second test gave the same answer on every legal copy.
- Held rows are refused at the closing by the rule's definition; B394's own proof says so. One-one rows keep 16 words because there a = b forces c = d instead of forbidding it.

So the two new names add no information: the result is a property of the lower stage. That is what B394 asks about. But it means the study's real evidence is the 16 rows, and three of its frozen predictions were forced rather than tested.

**Not shown:**
1. **The example's history.**
   - In the example, the six-name relation is in place before both knots that make Q. The old reading (r, s, c, y) changes at the mark M = (z, w, m), a knot holding none of its names. That is the lower step's form.
   - Here, the old reading (a, b, c, d) always changes at the write (a, b, t), which holds two of its names. That is the closing step's form. The 16-to-12 study already found that form native, and it is the only form its census reads (A479).
   - The carrier is always the older of the two knots that make Q. So the finding's mapping (carrier as M, write as (r, s, m)) matches the names but reverses the time order.
   - The relation is in place before the carrier on 2 of the 10 writes (7 of the 16 rows). On the other 8 writes it is completed between the carrier and the write.
   - The end state is the example's; the history is not.
2. **True signed lower deletions.**
   - On the one-law histories the lower is the single start knot (0, 1, 2), so both deleted knots are grown births.
   - Only the open 94 row's carrier is a lower knot (base index 34).
   - The roster study's signed original-input cohorts were not computed. The deletions restore both signs of each pair, but that is a reading of words, not of original inputs.
3. **Matched fresh controls.** The study did not run them. I ran two forms myself:
   - **Substitution.** On all 16 rows, replacing the write by (a, b, t′), or the carrier by (x, y, t″), with a fresh third restores all four words. All three upper writes stay legal, under my bad-fan test and the archived reader. This is automatic, because a knot with a fresh name restricts no other name, so it adds nothing beyond the deletion.
   - **Other closings.** I tried the closing (y, h, k) for every other old name y. Per row, only 1 to 5 names reproduce the target's loss, d among them, and only 1 to 3 of those closings are legal. So the loss is specific to the tied pair.
4. **B394's sources and payers.** B394's first step names two earlier lower rosters (the decision's "two recorded lowers"). It also asks to fix "two independent payers" for the six-name relation. Neither is addressed. The 16 rows are on one-law 9/10 histories and one open 94 tape, and the 16-to-12 study dropped the two-payer test.
5. **Draws.** The planted writes are a scaffold (A481): a branch made by hand from the stage just after the write, not the stored continuation. Under law A, each write has a positive chance (a held pair, then a fresh or present third), but no rate was estimated.

**A stricter reading would need:**
- a (0, 2) change of the old reading at a knot holding none of its names, with the knot on Q's second pair written last. This needs the census of such changes that A479 leaves unread;
- the relation in place before both knots that make Q;
- signed original-input cohorts for deletions of lower knots, on a roster with a real lower (open or closed 94, or the PAIR sources);
- the three upper writes arising by draw, with a rate under a named weighting.

## 3. Controls

- **Held rows never get a legal closing.** Confirmed: 278 rows and 12,974 closings reached, all refused. The archived reader agrees on the 18 I checked. The rule forces this outcome.
- **One-one rows keep 16 words.** Confirmed: 331 of the 382 rows have a legal copy, and every legal copy keeps 16 words. The other 51 have no legal copy. The derivation above forces this outcome.
- **The supplied example passes.** Confirmed with my own encoding:
  - Q goes from 16 words to 14 at M, missing 0011 and 1100.
  - (r, s, c, y) goes from 16 words to 12 at M.
  - The target has 16 words before the closing and 12 after, class (0, 2), with every part free.
  - Removing M, or separately (r, s, m), restores all four words. Reimposing Q removes them again in either cut and with both removed. Removing the closing restores them.
  - Without the supplied relation, the target keeps 16 words.
- **The one-value stage.** Confirmed. It is faithful before its write and not after. The carrier (p′, q′) = (5, 6) carries one value only.
- **Counts.** From the exact rerun, with whether the tied pair is held decided on my own rebuild:
  - 389 rows of class (0, 2): 111 unheld and 278 held;
  - 382 rows of class (1, 1).

  The seed 0 stage ran and is included, so nothing was reported "not run". It took 73 minutes, against the instrument's estimate that the stages "should take minutes". The whole study took about 3.8 core-hours.

## 4. Overclaims and the predictions

The predictions are scored correctly: all seven hold on the study's numbers and on mine. "One value on at least 30%" holds on either reading: 236 rows (61%) for one value only, or 368 (95%) if rows carried for both values count too.

Three of the seven were forced, not tested:
- every legal copy goes from 16 words to 12 and passes the first test;
- held closings are refused;
- one-one rows keep 16 words.

They should be marked as forced.

## Fixes

1. **Title and headline.** Replace "B394 end to end" with something like "B394's example test passes on 16 native rows at 10 writes". In the first lines, state that B394's own stop rule is not met: true signed lower deletions and matched fresh controls, on its named lower rosters. The same wording appears in A481's "Rests on it".
2. **Say that the copy is forced.**
   - Add the derivation from Section 2: the target copies the row's a = b, c = d words with the sign of c = d reversed, and every test is a property of the old stage.
   - Report the evidence by rows (111 and 16) and by writes (10). Drop "3,996 copies" and "637 copies" as evidence counts, or label them as plants.
   - Mark the three forced predictions, and the held and one-one controls, as checks of the code rather than of the law.
3. **"The copy itself is always legal and always works."** Not every plant is legal: 291 of the 4,287 unheld plants were refused at the first write. Say instead: "every unheld row has a legal copy; every legal copy works, as it must".
4. **"In the example's shape."**
   - Say that the end state matches the example but the history differs.
   - The old reading changes at the write (a, b, t), which holds two of its names (the closing step's form). It does not change at a knot holding none of them, as in the example's lower step.
   - The carrier is the older of the two knots that make Q, whereas M is the newer.
   - The relation is in place before the carrier on 2 of the 10 writes.
   - Keep the 16-to-12 decision's statement that the lower step's form is unread.
5. **Name the evidence for the six-name relation.** Add that it holds on the stage without the carrier, on all 16 rows (this referee's check), so other knots grow it. That supports "native growth supplies B394's six-name condition" on these 10 writes.
6. **"An older one-pair reading Q."** Q is made at the row's own write; it has 16 words before it. Say that it is older than the target, not older than the row.
7. **"The usual reason."** Give the weighting and the counts. There are 82 failing rows with a one-pair Q; judging each by its best Q, with rows weighted equally:

   | Fails | Rows |
   |---|---:|
   | Both "deleting the carrier restores" and "reimposing Q alone removes" | 53 |
   | Only "deleting the carrier restores" | 18 |
   | Only "reimposing Q alone removes" | 11 |

   Thirteen unheld rows have no one-pair Q to test. The second test only reads a Q made by the write and a single knot on t, so the 95 other rows are not shown to be negative.
8. **Part A's weighting.** The 132, 236 and 21 are counts of rows, and rows come in bunches by write. By distinct writes the three classes hold 78, 129 and 16 writes; one write can fall in more than one class.
9. **Matched fresh controls.** If the finding keeps them under "not shown", add that the substitution form is automatic here, because a knot with a fresh name restricts nothing. What remains open is the signed original-input reading and B394's roster sources.
10. **Compute.** Record that the run took about 3.8 core-hours, and seed 0 alone 73 minutes, against the instrument's estimate of minutes.

## What I could not check

- **The archived reader on every closing.** I ran it on one legal closing per row (111 unheld rows and 331 one-one rows) and on 18 held closings, not on all 3,996 legal closings. For unheld rows I rely on the derivation that the closing stage is faithful whenever the stage after the write is faithful and no write forms a bad fan. I checked both conditions on every plant.
- **The full deletion tables.** I recomputed the deletion table on 16 copies, one per passing row, not on all 3,996. The finding's averages (7 knots restoring both pairs, 31 restoring one) rest on the study's own tables.
- **B394's stricter terms.** I did not compute signed original-input cohorts, run B394 on its PAIR lower rosters, or estimate how often law A would draw the three planted writes.
- **Completeness of the input rows.** I did not check that the 16-to-12 study's exact rerun (`exactness/`) is complete. I took its rows as input and verified each row's reading, but not that no row is missing; that study's own referee rechecked its census.
- **decision.md.** The study's `decision.md` is not written yet, so I could not review it.
