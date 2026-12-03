# Referee brief LEAN-TOWER-R1

For an independent referee. You are refereeing one closed study of this repository: `LEAN-TOWER-20261203-001`. It
machine-checks in Lean 4 the program's proof that the built strict tower (TWO-STACK's six-law pattern P6 substituted
into itself) grows from one knot and is strict at every height. The Lean file is
`publication/knotlab/lean/TowerKernel.lean` (core Lean 4.32.2, no Mathlib); `publication/knotlab/lean/check.py` compiles
it and prints the axioms of its main theorems. The kernel checks the proofs; your job is whether **the statements
match what the records claim**, and whether the claims made about the Lean file are true. It claims:
- **machine-checked**: for every height, `StrictTower P6 h` (`built_tower`), `StrictTower Q6 h` (`second_class`) and
  `StrictTower (excl e0 e1 e2) h` for all 27 two-choice patterns (`two_choice_towers`), where `StrictTower` bundles:
  every set of laws of the shape NAE(A[p], B[p], C[q]) passes the registered gate (`GFaithful`, a transcription of
  KNOTS-ALONE's `read_law_sat`); from every law some order of one-distinction births lists the whole tower and growth
  never stalls; each crossing is bound by its own lower copy; every crossing at every layer is bound; the readings take
  exactly the allowed states below and the top exactly the six unequal words; every law is needed at the top; held-pair
  births stay among the laws sharing the founder's A and B. Also `subst_eq` (the tower is the pattern substituted into
  itself), `P6_slots` and `Q6_slots` (the patterns match the record's lists), the gate refusing the four laws meeting
  once, the controls, and counts at heights 1 to 3;
- **computed**: of 343 patterns of the shape, exactly the 27 two-choice ones are strict at height one
  (`research/LEAN-TOWER-20261203-001/count_check.py`);
- **interpretation**: the statements match ONE-HELD's Theorem 1 and TWO-STACK's strictness claim by claim
  (`research/LEAN-TOWER-20261203-001/README.md`, the table); no gap was found in the published proofs; the registered
  gate is silent on this shape.

**Your main tasks.**
- **Compile.** Run `python3 check.py` in `publication/knotlab/lean` (elan is installed; about 30 seconds) and confirm
  no `sorry`, no axiom beyond `propext`, `Quot.sound`, `Classical.choice`, and that every listed theorem exists.
- **Statement match, line by line.** Read each definition (`compat`, `InTower`, `Allowed`, `GFaithful`, `Faithful`,
  `lawStage`, `Grown`, `Shares`, `PairShares`, `up`, `layer`, `BindsTop`, `TwoChoices`, `Connected`, `StrictTower`)
  against the record it renders: `read_law_sat` in
  `experiments/KNOTS-ALONE-20261111-001A/KNOTS-ALONE-20261111-001A-E001_knots_alone_census/knots_alone.py` (around line
  373); the one-distinction proposal in `research/ONE-HELD-20261202-001/onedist.py`; the reading and strict flag there
  and in `research/TAKE-UP-20261202-001/controls.py`; `research/TWO-STACK-20261130-001/referee-R1/substitution.md`; A339
  and A342 in `docs/ASSUMPTIONS.md`. Look for a definition that is vacuous, too weak, or quietly different (a
  quantifier order, a "for some" that should be "for all", a reading on the wrong letter, a gate condition dropped).
- **The table.** Check every row of the README's table and the "Choices made in the formalization" table; check the
  claims in `decision.md`, the G18 row of `docs/RESEARCH_GOALS.md` (dated 2026-12-03), the A339 and A342 history lines,
  and the changed paragraph of lesson 12.3 in `publication/knotlab/INTUITIONS.md` ("checked by machine").
- **Recount** `count_check.py`'s table with your own code.
- **Known mathematics:** tensor powers of a three-part hypergraph; iterated (recursive) majority of three; whether
  "strict exactly for two choices per slot" is a known fact about such products. Prior work in the program:
  `python3 -B scripts/track.py objects`.

## Your job

1. **Read the record.** `research/LEAN-TOWER-20261203-001/decision.md`, `README.md`, `count_check.py`; the Lean file;
   `research/ONE-HELD-20261202-001/proof.md` (Theorem 1 and the second-class paragraph) and its referee notes;
   TWO-STACK's `substitution.md`; TAKE-UP's `proof.md` sections 4 and 5; the hivemind entry for this study in
   `docs/ADVISOR_HIVEMIND.md` (the advisor's points and the thread's checks).
2. **Recount and recompile** as above, with code you write yourself in this folder. Do not import the study's scripts.
3. **Press.** Take the points above, then look for what they do not list:
   - a "none", "every" or "any" claim that almost nothing could have contradicted (count the cases that could have);
   - a control that could not have failed;
   - a Lean statement weaker than the sentence that cites it;
   - a headline, summary or goals row that says more than the Lean file does;
   - earlier work in the program that already has the result.
4. **Report.** Write `research/LEAN-TOWER-20261203-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether
     there is a **Block**;
   - **What holds**, claim by claim, with what you checked;
   - **The fixes**, each with its verdict (**Block**: what the study stood on is false; **Narrowing**: true only in a
     smaller scope or for another reason; **Not a block**: wording or credit), the exact sentence and file to change,
     and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it.

## Rules

- **Where you write.** Only inside `research/LEAN-TOWER-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
