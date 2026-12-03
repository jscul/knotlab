# Referee brief WAYS-ACROSS-R1

For an independent referee. You are refereeing one closed study of this repository: `WAYS-ACROSS-20261203-001`. The
owner asked, after Hinton's puzzle of rods thrown in the air (about 114 times as many land within one degree of
horizontal as of vertical), whether the number of independent directions of a structure built from knots shows up as
a count of ways, with steps as the only distance. The study reads Hinton's count (a near count against a far count from
a source member) on the proved widening rosters of the growth, a second count (closed rows under two weightings) with
drawn controls, and steps apart on the recorded towers.

It claims (`decision.md`; design and predictions frozen in `README.md` before the runs):
- **Part A, the rosters (computed, with the counts from an extra member following by arithmetic from the proof in
  `proofs/WIDENING-ROSTERS-20261125-001A/`).** Under the ordinary count and two other laws every knot's holder steps from
  the start knots equal its round (so a round's roster is the history's knots that many holder steps out), with a law
  that waits as the control that fails; the near and far counts from every extra member match exact binomial forms on
  every start of the first two rows and the five-knot start; the far-over-near ratio's exponent is the roster's ball
  degree less one, its constant is that exponent plus one, and the rods' constant does not carry over (no radians): at
  one ninetieth of the source's greatest steps the three-chain roster tends to 179 where rods give 114.6 (in the limit
  only; 46.5, 90.75, 116.0 at s = 90, 180, 270); from the most balanced member far is fewer than near (towards 1/2 at
  m = 3); m is read back from the stage's own count (degree plus two) on every whole roster; holder steps are twice witnessed steps except
  at extra members; the cap of three with retiring splits the four-chain roster into parts read as chains (ratio 1).
- **Part B (computed).** Under the step-by-step weighting, returns from the balanced member read 1.98 and 2.89 on the
  three- and four-chain rosters at rounds 66 and 41 (degrees 2 and 3; the first run read the four-chain roster at round
  32 because of the engine's knot bound, see `deviations.md`); under every row once, from a corner they read about 5 and 7.5 (the
  corner's opening, not the directions); drawn controls: a chain, a comb and the literature's Sierpinski gasket at level 7,
  with the degree also read from the count at exactly k steps (added after the close consultation).
- **Part C (proved by a lemma and a finite enumeration).** Every tower built as a product of the first cover P6, the
  48-knot tied layer S2 and the seven-knot cover T7F (`research/TIE-EVERY-20261203-001/rules.py`, `product`) has every two distinctions at most 4
  steps apart at every height, and every power of P6 at most 3; the most-held distinction gains holders (2^h in P6^h,
  4^h in T7F^h).

**Your main tasks.**
- **Rebuild** with your own code: the rosters of at least census 19 and 177 (from `research/KNOTS-WITHIN-REACH-20261125-001A/census_starts.json`, grown with the
  reach study's engine `experiments/KNOTS-WITHIN-REACH-20261125-001A/.../kwr.py`, which you may use as the growth, or an
  engine you write), the witnessed steps, the holder steps, and the near and far counts from every source; the P1 check
  including the waiting control; Part B's two weightings and windows; Part C's products and the common-sequence lemma.
- **Check the lemma of Part C** for soundness: is a row of the product exactly a row of each factor along one sequence
  of groups, and does a sequence common to every pair of each factor give the bound for every product, including
  pairs equal in one factor?
- **Press** the interpretation: is any reading a scaffold that decides the result (the source, the step, the window,
  the weighting); does the study claim more than its rows (that m is a number of directions rather than the start's
  arrangement; that the towers have "no extent"); is the work already in the record or the literature (Kronecker
  products of graphs and their diameter; random walks in cones; Delmotte's return bounds).

## Your job

1. **Read the record.** `research/WAYS-ACROSS-20261203-001/decision.md`, `README.md`, `deviations.md`, the code
   (`ways.py`, `run_a.py`, `run_b.py`, `towers.py`, `summarise.py`) and outputs (`a.json.gz`, `b.json`, `towers.json`,
   `summary.json`); it uses `research/WIDENING-ROSTERS-20261125-001/`, `research/RULER-GROWN-20261128-001/` and
   `research/TIE-EVERY-20261203-001/`. Read the advisor's entries on this study in `docs/ADVISOR_HIVEMIND.md` (views to
   check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts (`ways.py`, `run_a.py`, `run_b.py`, `towers.py`); the growth engine and TIE-EVERY's stage
   builders are inputs you may use.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result. Run the prior-work gate:
   `python3 -B scripts/track.py objects-gate research/WAYS-ACROSS-20261203-001/README.md`, rerun its searches and one
   search of your own in other words, and report any earlier study of the same object that the study did not name.
4. **Report.** Write `research/WAYS-ACROSS-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/WAYS-ACROSS-20261203-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 8 worker processes and 16 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. Time a small part at the exact configuration before any run. A run finishes in about an hour,
  two at the outside. Cut a longer one to a stated prefix or to a sample with a stated seed, and report what was not
  run as "not run". Use the repository's `.venv/bin/python` (it has numpy, scipy, z3 and pysat).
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
