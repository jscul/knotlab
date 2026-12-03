# Referee brief TOWER-AMONG-R1

For an independent referee. You are refereeing one closed study of this repository: `TOWER-AMONG-20261203-001`, an
exploratory study of the strict tower (TWO-STACK's six-law pattern P6 substituted into itself, P6^h) among outside knots
sampled around it, and of two towers that share a group. It tests the open clause of A347 (`docs/ASSUMPTIONS.md`):
does a supplied start survive surroundings that can bind into it?

It claims (`decision.md`, `proof.md`):
- **Proved, every height** (the advisor's arguments, checked by the study against its runs): the description of P6^h's
  states (any two cubes share a word); Lemma T (a knot (C[q], C[q'], z) beside both laws of a common cube is refused with
  them in every order); the three kinds of refused knots on three tower distinctions (25 at h = 1, 840 at h = 2); the
  6^h knots (A[p] or B[p], C[q], C[q'], q, q' opposite in cube(p)) that are kept beside P6^h and cannot be held with
  P6^(h+1); the 3^h · 2^(h−1) knots that make two tower laws individually spare; for two towers sharing one group,
  neither restricts the other (the constant 0/1 autarky); with two shared groups, one restricts the other exactly when
  its (A, B) groups lie on the other's (B, C) or (C, A); W_AB = F (only the shared group's readings cross) when both
  read the shared group by the same blocks, by constant lifts.
- **Computed, exhaustive:** the single-knot censuses (`out/census_h1.jsonl`, `census_h2.jsonl`, pair knots
  `census_pair_h*.jsonl`, S6 `census_s6_*.jsonl` including under each of its six copies), the two-knot censuses at h = 1
  (`census2_*.jsonl`: 408 joint law places, 6 joint losses healed by laying), the during-growth census of pair knots
  (`census_during_h1.jsonl`: 2^e laws left unborn); the predicted special knots at h = 3 (`h3_*.jsonl`: 216 of 216 and
  108 of 108, 300 others drawn with seed 20261203 none special); two towers (`b_grid.jsonl`, `b_patterns.jsonl`).
- **Computed, sampled** (`a_h1_*.jsonl`, `a_h2_*.jsonl`, `a_h3_*.jsonl`; seeds 20261203000 + s): the layer-grown counts,
  "the three cadences agree with the grown stage's gate in every sample", "no tower law implied by the rest of a passing
  grown stage", the readings never changed, the order and laying controls (`control_h1.json`, `control_h2.json`).

**Your main tasks.**
- **Rebuild** with your own code P6^h and P6^(h+1) (the copy under (0, 3, 6)), the registered gate (or an exact
  equivalent you justify), and the censuses at h = 1 and 2: confirm the counts in the first table of `decision.md` and
  the three kinds of refusal by formula.
- **Prove or break** Lemma T, the refused-knot formula, the 6^h rule and the law-place rule as written in `proof.md`, and
  check that "the stage less one of the two laws is strict with the outside knot and passes the gate" holds for the 18
  knots at h = 2 with your own reader. Try to find a knot on three tower distinctions of P6^3 that is special (refused
  beside P6^4, or a tower law spare) outside the predicted 324: a better-targeted sample than uniform.
- **Two towers:** rebuild, recheck restriction in all role pairs (one and two shared groups), W_AB and F at the top and
  one layer below for a sample of identifications, and the three counts 2,322 / 1,998 / 2,052.
- **Replay** a sample of the sampled runs from their seeds (or recount from the JSON) and check the summary tables, the
  cadence claim and the order control.
- **Press:** sentences that say more than their rows; whether "takes a law's place" (thinning tower laws first, the top
  only) is a fair reading; whether "first come, first kept" is shown or only illustrated; whether the S6 statement about
  copies is right; the words.

## Your job

1. **Read the record.** `research/TOWER-AMONG-20261203-001/decision.md`, `proof.md`, `README.md`, the code, `out/`. It
   uses `research/ONE-HELD-20261202-001/`, `research/TAKE-UP-20261202-001/` (the gate's exact reader `takeup.Reader`, the
   laying rule) and `research/TIED-COPIES-20261203-001/` (refereed). Read the advisor's entries on this study in
   `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/TOWER-AMONG-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/TOWER-AMONG-20261203-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 8 worker processes and 16 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. Time a small part at the exact configuration before any run. A run finishes in about an hour,
  two at the outside. Cut a longer one to a stated prefix or to a sample with a stated seed, and report what was not
  run as "not run". Use the repository's `.venv/bin/python` (it has z3 and pysat).
- **Independence.** Another agent drafted and closed the study. A refutation is as welcome as a confirmation. Do not
  soften a finding, and do not invent one.
- **Words.** Use the glossary's words: distinction, knot, shared distinction, loose distinction, sample, weighting.
  Say "knot". Do not name the program's own objects by words from a space of two or three dimensions. Never call
  anything typical, rare or likely without naming its weighting. Do not use a study label or a start number without
  saying what it is.
- **No names of AI models, agents or tool versions** in any file you write.
- **Publication hold.** If anything you find would amount to an efficient general method for SAT, factoring or
  breaking cryptography, write nothing about it in the repository and say so in your final message only.
- **No claims** about physics, minds, living things, time or space from this work.
