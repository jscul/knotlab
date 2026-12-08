# Referee report R1 · TWO-CONSTITUENTS-20261208-001

The referee was an independent Claude Opus subagent working at extra-high effort from [the brief](brief.md), with its own code. It ran the generator, the frozen census drivers and the frozen reader only as black boxes. While it worked it was also asked to check the depth-two reading at birth 96 found by the [pairing study](../../UNPAID-READINGS-20261208-001/finding.md). The harness did not let it write this file, so the thread saved its report here. Its scripts, results and logs are in this folder.

## Verdict: confirmed with fixes

The generator, the census driver, every count in the tables and the exact checks of the two depth-two credits reproduce with the referee's own code. The stated cause of the four-to-three failure is confirmed, and so is the calibration on the built join. One headline claim of the committed record (125a935da) is **refuted**: "at the archived paid standard, neither arm shows a depth-two join", and the title's "but is not paid". On closed seed 1 the write at birth 96 carries a depth-two reading joining the constituents. It passes the independent exact check, both parent omissions, the sibling test and four-to-three. The frozen reader itself credits that write at depth two when its book is widened from 12 to 48 readings per name.

Solvers: pysat's Glucose 3 for single stages, MapleChrono for joint copies, CaDiCaL 1.5.3 for the gate. The authors used MiniSat 2.2, Glucose 4 and CaDiCaL 1.9.5.

## 1. Generator: confirmed

- **Black-box rerun.** gen94.py, rerun unmodified, reproduces the first 300 births of the stored open and closed seed-1 tapes exactly, with the same base. The closed rerun refused 319 offers (`blackbox_compare.json`).
- **The referee's own re-simulation.** The draw is a uniform held pair, then a uniform present third with chance 9/10 or the next fresh name otherwise. A repeat spends the draw. In the closed arm an all-original offer is refused and spends the draw. Every offer got the exact gate test, read from gate_words.cpp, with no shortcuts. It reproduces the first 300 births of open s1, closed s1 and closed s2 (`r1_resim.py`, `resim_*_300.json`).
- **Stored tapes.** The closed tapes hold no accepted knot wholly on the originals; the open tapes hold 119 to 142 each.

## 2. Driver: confirmed

- **Code.** window_census.py's loop is the frozen loop: the same Census, the same strict tests and the same seeded sample. It differs only in saving at every window.
- **Open prefix.** On open s1 to 200 births, both drivers give identical closings (36), old writes (167) and windows.
- **Closed prefix.** The frozen driver on closed s2 to 110 births reproduces the stored 61 closings and 75 old writes, including the depth-two credit at birth 106.

## 3. Counts: confirmed (`r1_counts.py`, `counts.json`)

Every figure reproduces:
- old writes, credits by depth and by constituent, writes on two outputs, cross writes by both counts, outputs by constituent, knots on the originals, rows of nominal depth two and names;
- the strict-sample figures.

The separation of nominal-depth-two counts (6 to 16 against 0 to 4, eight tapes a side) has one-sided exact p = 1/12,870. Fisher's p = 0.233 for the depth-two events is right. Neither credit is a frozen cross write; both are cross writes by reading, which the record does not say. The held re-closings at closed s2 births 300 and 488 have upper-born earlier thirds.

## 4. The two depth-two credits: confirmed (`r1_deep.py`, `deep.json`, `r1_misc.py`, `misc.json`)

For both credits:
- the panel is full before the write;
- exactly the word and its complement are lost after it;
- each of the four causes returns the word;
- each parent omission returns the word and its complement;
- four-to-three fails, by the archived procedure and by a joint version;
- three-to-two passes;
- the sibling passes.

The stated cause is exact. With the tying original fixed, the earlier knot excludes one value of the pair, and removing that knot alone restores all four values before the write.

On the other readings: the replication gives the same 16 pairings, all failing. But all 16 lack a full panel before the write, and in 11 the word itself has no state before. The four the record called "table" failures were classed by the checker's first failing word.

Calibration: own four-to-three and sibling pass at all seven credits of the built join. No operand pair is held before its write (`r1_calib.py`, `calib.json`).

## 5. Overclaims

1. **Refuted:** "at the archived paid standard, neither arm shows a depth-two join". The sentence and its echoes appear in:
   - the title;
   - finding.md's lead;
   - decision.md's lead, Goals line and Scaffolds;
   - A468's history.
2. **Too strong for the sample:** "only when the upper leaves the originals alone" and "none without it". They rest on 2 tapes of 8 against 0 of 8, and the open arm's zero is the zero of a capped reader. The robust contrast is the nominal-depth-two separation.
3. **A wrong label:** analysis.json's verdict string says "first native depth two", which the prose rightly avoids.
4. **More than was done:** "every other reading was tried" and "no other reading pays". Only pairings of earlier credited readings were tried.
5. **Minor:** "about half a credit" is 20 × 2/95 ≈ 0.4.

On the authors' correction, uncommitted while the referee worked:
- **Fixed:** the main claim, in most places.
- **Overclaim:** calling birth 96 "paid", since the matched true/fresh comparisons were never run.
- **Inaccurate:** "readings the reader had kept but not combined". The cap-12 books for 101 and 108 at birth 95 were full and held neither part's reading (`reader96.json`).
- **Still uncorrected in decision.md:** the Goals line, the broader-exploration row and the Scaffolds reader line.
- **Not yet said:** the frozen reader credits birth 96 at depth two at a cap of 48. The open arm was not read at that cap.

## 6. The reading at birth 96: confirmed (`deep.json`, `reader96.json`, `deep96b.json`)

**The reading.** The panel is 3, 4, 5, 51, 72 and 110, the word is 111111, and the causes are 2, 4, 58 and 100.

**The checks, with the referee's own SAT code:**
- every panel word has a state before the write;
- after it, exactly the word and its complement are lost;
- each cause omitted alone returns the word;
- omitting the closing at birth 31 or at birth 49 returns the word and its complement;
- four-to-three passes for both values of 110, by the archived procedure and jointly;
- the sibling passes, and each operand alone is open.

The pair (101, 108) shares no knot before birth 96. The reading joins the constituents: 3 and 5 lie in A, 51 and 72 in B, and 4 is shared.

**The frozen reader, run as a black box to birth 95.** At cap 12 neither part's reading is in its book, and it credits depth one. At cap 48 it credits the same write at depth two, by another reading: panel 2, 4, 7, 50, 72 and 110, word 110100, causes 2, 6, 58 and 100, parents the closings at 17 and 49. That reading also passes every check above, four-to-three included.

## Fixes needed

1. Narrow every "no depth-two join passes the archived tests" to "neither of the reader's two credits passes four-to-three", and add birth 96. This applies to the title, finding.md's lead and Not shown, decision.md's lead, table, Goals and Scaffolds, and A468.
2. Do not call birth 96 paid. Say it passes every archived test run, and that the matched true/fresh comparisons were not run.
3. Give the cause of the miss as the cap-12 book dropping both parts' readings. Report that the frozen reader credits birth 96 at depth two at cap 48, so the depth-two counts depend on the cap, the open arm's zero included.
4. Narrow the arm contrast to what the sample shows. Depth-two events are 1 or 2 tapes of 8 against 0 of 8, which is not significant. Rest the contrast on the nominal-depth-two separation and its exact test.
5. Replace "every other reading was tried" with what was done.
6. Say that all 16 other pairings lack a full panel before the write.
7. Annotate analysis.json's verdict string.
8. Optional: both credits are cross writes by reading.

## Not checked

- Full-length re-simulation of the 16 tapes (only 300-birth prefixes of three).
- Census rows outside the two rerun prefixes.
- The strict-sample results themselves.
- The matched true/fresh comparisons and archived parent tests on any reading.
- The open arm and the other closed tapes at cap 48.
- The pairing study as a whole.
- The authors' exact three-to-two procedure.
- The control's loss of depth three at cap 48.
- The advisor's "reader's floor" remark.
