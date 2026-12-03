# Referee brief LEAN-REFUSE-R1

For an independent referee. You are refereeing one closed study of this repository: `LEAN-REFUSE-20261203-001`. It
machine-checks in Lean 4 the program's proofs that the registered gate refuses. The Lean file is
`publication/knotlab/lean/RefusalKernel.lean` (core Lean 4.32.2, no Mathlib); `publication/knotlab/lean/check.py`
compiles it with the other kernels and prints its axioms. The kernel checks the proofs; your job is whether **the
statements match what the records claim**, whether the claims made about the file are true, and what the scope finding
below means for the refusal results. It claims:
- **machine-checked**: `self_forcing_refused` (one founder), `self_forcing_refused_from` (any start of three-group
  laws), `self_forcing_refused_any` (stages may hold knots of any shape): a set C of laws each implied by the others
  (`SelfForcing`) is never completed by a growth that adds one knot at a time, under any proposal, with every stage kept
  by the gate (`GFaithful`, a transcription of KNOTS-ALONE's `read_law_sat`, repeated from `TowerKernel.lean`); the
  eight laws across two distinctions of each group are self-forcing (`k222_self_forcing`); the tower of any pattern
  with a pair of laws differing only in each group holds them from height 3 (`tower_holds_k222`); a pattern joined by
  shared pairs and holding two slots of each group has such pairs (`pairs_in_each_group`); so T7's and N7's towers
  cannot grow from one knot from height 3 (`T7_refused`, `N7_refused`, and the `_any` forms with outside knots);
  held-pair births stay in their part when the pattern's laws are labelled so that laws sharing a pair share a label
  (`pair_growth_stays_in_part`, `pair_growth_not_whole`, `P6_pairs_not_whole`); a single knot is kept
  (`single_law_kept`);
- **computed**: the scope finding (`research/LEAN-REFUSE-20261203-001/scope_check.py`): the eight-law set less two laws
  with no common distinction is kept by the gate, and so is the whole set, while each seven-law subset is refused; so a
  rule adding two knots between readings of the gate completes the set;
- **interpretation**: the statements match ONE-HELD's Theorem 2 (both cases) and Lemma 1's first half, TAKE-UP's
  Lemma 4 and Theorem 6 at k = 0 (`research/LEAN-REFUSE-20261203-001/README.md`, the table); the refusal results hold
  for growth one knot at a time with the gate read after each, the records' "orders of births"; no published claim is
  false.

**Your main tasks.**
- **Compile.** Run `python3 check.py` in `publication/knotlab/lean` and confirm no `sorry`, only `propext`,
  `Quot.sound`, `Classical.choice`, and that every listed theorem exists.
- **Statement match, line by line**, against `research/ONE-HELD-20261202-001/proof.md` (Lemma 1, Theorem 2 and the
  paragraph after it), `research/TAKE-UP-20261202-001/proof.md` (section 6: Lemmas 4 to 6, Theorem 6),
  `research/PAIR-TOWER-20261202-001/tower.py` (T7, `legal_steps`), `research/TAKE-UP-20261202-001/controls.py` (N7,
  `grow_exact`), `research/ONE-HELD-20261202-001/onedist.py` and the ONE-HELD referee's `proof_notes.md` (the outside
  knots). Look for a definition that is vacuous, too weak, or quietly different (`SelfForcing`, `Grown`, `GrownFrom`,
  `GrownT` and its birth condition, `LPairShares`, `PLink`, `DifferOnly`, `InTower`, `substLaw`).
- **The scope finding, pressed hard.** The coordinator asks what "two at a time gets through" means for what the
  refusal results really say. Check the computation independently. Then: which records' growth rules add one knot per
  reading of the gate (GROW-COUNT's rule "free", the pair rule, the one-distinction rule, the laying rule, the copying
  and self-cover rules with their rounds, STRICT-FORM, LEAN-THIRD), and do any read the gate less often, so that a
  published refusal or a published growth result depends on the one-at-a-time reading without saying so? Is "one knot a
  birth" itself a choice (a scaffold in the sense of `docs/ASSUMPTIONS.md`) that a published claim rests on? Does T7's
  tower, or N7's, grow from one knot under a rule that births two (or a bounded number) per reading? Say whether this is
  a correction, a narrowing, or only a sharpening, judged against the theory under test.
- **Check** the README's table and choices, `decision.md`, the G18 row of `docs/RESEARCH_GOALS.md` dated 2026-12-03 for
  this study, the A342 history line, the changed sentence of lesson 12.3 in `publication/knotlab/INTUITIONS.md`, and the
  knotlab Lean index row in `publication/knotlab/lean/README.md`. The advisor's consultation is in
  `docs/ADVISOR_HIVEMIND.md` (the entry for this study and the thread's check).
- **Known mathematics:** robust or self-forcing sets of constraints, K(2,2,2) under not-all-equal; prior work in the
  program (`python3 -B scripts/track.py objects`).

## Your job

1. **Read the record** named above, and the Lean file whole.
2. **Recompile and recount** with code you write yourself in this folder. Do not import the study's scripts.
3. **Press.** Take the points above, then look for what they do not list:
   - a "none", "every" or "any" claim that almost nothing could have contradicted;
   - a control that could not have failed;
   - a Lean statement weaker than the sentence that cites it;
   - a headline, summary or goals row that says more than the Lean file does;
   - earlier work in the program that already has the result.
4. **Report.** Write `research/LEAN-REFUSE-20261203-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether
     there is a **Block**;
   - **What holds**, claim by claim, with what you checked;
   - **The scope finding**: your answer to the coordinator's question, with evidence;
   - **The fixes**, each with its verdict (**Block**, **Narrowing**, **Not a block**), the exact sentence and file to
     change, and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.

## Rules

- **Where you write.** Only inside `research/LEAN-REFUSE-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
