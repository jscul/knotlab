# Referee brief LAY-TWO-R1

For an independent referee. You are refereeing one closed study of this repository: `LAY-TWO-20261201-001`. It asks
whether any order of births under the record's meeting rule (taking rule MET of
`research/PARTS-MEET-AGAIN-20261124-001/definitions.md`, engine
`experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again/pm.py`, the settings of
`OUTSIDE-TAKE-20261201-001` and `EVERY-TAKE-20261201-001`) can lay a two-layer stage. The targets are the advisor's
16-law stage (four four-law covers on four crossing triples meeting pairwise in one block) in all 16 layouts, and the
24-, 27- and 36-knot carriers of `TWO-STACK-20261130-001`. It claims that no grown stage contains any of them:
- for any choice of take, FLOOR0 or FLOOR1;
- from any start whose distinctions have at most two holders;
- with any number of rounds and any outside laws.
The 27- and 36-knot carriers are excluded by a take count (Lemma 1). Two layouts are excluded by hand proofs, Theorem A
(grading by round) and Theorem B (descent). The other 14 layouts and the 24-knot carrier are excluded by an exhaustive
z3 search over necessary conditions read from the engine (E1 to E5 of `proof.md`). Probes then say which settings
carry the none. With two takes per birth under FLOOR0 the conditions admit every layout. With a later dealing round
they admit the advisor's layout.

**Your main tasks.**
- **Break the conditions.** Is each of E1 to E5 true of the engine for every recorded meeting-rule form, every choice
  and every start with at most two holders? Read `pm.py` yourself (`round_step`, the dealing loop near lines 836–866,
  `take_candidates` 672–715, step 5′ 894–937, `fresh_count` 110–124). Look for a case the study's controls would not
  meet: two births of one round taking one distinction, a join's parents, a start knot with two loose distinctions, a
  member short in a round, the closing exception, guards. One false condition voids the none for every target it
  touches.
- **Break the encoding.** Do `roles.py`'s constraints say what E1 to E5 say, no more? The study fixed one error
  (E2 applied to start knots). Write your own checker, from the engine or from a different encoding. Test it on stages
  grown by the engine, and on targets, under every form. The study's controls fixed true roles on 80 grown stages and
  found 129 sub-collections, 149 grown carrier kinds and the paired-birth pattern. Do they exercise outside first and
  second holders, joins of three, FLOOR1 and many takes?
- **Check the proofs.** Lemma 1, Lemma 2, Theorem A and Theorem B in `proof.md`, step by step. What does each use,
  and does it hold for any start with at most two holders and any number of rounds?
- **Check the targets.** Do all 16 layouts bind, with every law needed (`orient16.py`)? Is `stages.py`'s 24-knot
  carrier the TWO-STACK one, and its 27-knot carrier the referee's table?
- **The probes.** Are the admitted cases under two takes or later dealing real solutions of the conditions as stated?
  They are not claimed as growths.
- **Prior work** and what is new: search with `python3 -B scripts/track.py objects`.

## Your job

1. **Read the record.** `research/LAY-TWO-20261201-001/decision.md` states each claim. `README.md` describes the
   design (exploratory, not frozen) and `proof.md` holds the proofs. The code is `roles.py`, `stages.py`,
   `orient16.py`, `run.py`, `core.py`, `probes.py` and the controls `ctl*.py`; the data is in `out/`. Read
   `docs/ADVISOR_HIVEMIND.md` (the stock-take consultation of 2026-12-01 and the caller's checks), `docs/ASSUMPTIONS.md`
   A334, A336 and A338, and the TWO-STACK, OUTSIDE-TAKE and EVERY-TAKE decisions. Read `AGENTS.md` ("Canonical
   foundation", "Research discipline", "Guardrails") and the glossary at the end of `publication/knotlab/INTUITIONS.md`
   first.
2. **Recount.** Check every listed claim against the raw outputs (`out/`) with code you write yourself in this folder.
   Do not import the study's scripts. You may reuse the recorded engine `pm.py` if you say so.
3. **Press.** Take the points above, then look for what they do not list:
   - a "none", "every" or "any start" claim that almost nothing could have contradicted (count the cases that could
     have);
   - a control that could not have failed;
   - a proof step that uses more than its hypotheses, or a case it skips;
   - a headline, summary or goals row that says more than the tables do;
   - earlier work in the program that already has the result.
4. **Report.** Write `research/LAY-TWO-20261201-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether
     there is a **Block**;
   - **What holds**, claim by claim, each with the count you obtained;
   - **The fixes**, each with its verdict (**Block**: what the study stood on is false; **Narrowing**: true only in a
     smaller scope or for another reason; **Not a block**: wording or credit), the exact sentence and file to change,
     and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it. Put tables of counts in JSON files beside it.

## Rules

- **Where you write.** Only inside `research/LAY-TWO-20261201-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 8 worker processes and 16 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. Time a small part at the exact configuration before any run. A run finishes in about an hour,
  two at the outside. Cut a longer one to a stated prefix or to a sample with a stated seed, and report what was not
  run as "not run". Use the repository's `.venv/bin/python` (it has z3).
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
