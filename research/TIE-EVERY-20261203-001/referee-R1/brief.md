# Referee brief TIE-EVERY-R1

For an independent referee. You are refereeing one closed study of this repository: `TIE-EVERY-20261203-001`, an
exploratory study of written growth rules (the owner asked for written rules to be explored for the patterns they
grow). From the 48-knot tied layer S2 of `HELD-TIE-20261203-001` (`replay.advisor_stage`), it grows the tower by: rule A
(the first cover P6 beneath every knot, a seven-knot T7-form cover beneath one special knot), rule B (the whole tied
layer beneath every knot, S2 (x) S2), the plain substitution (control) and the paper's top-down form P6 (x) S2.

It claims (computed, `decision.md`):
- rule A at height 3: for all 48 choices of the special knot, the stage passes the gate and is one shared-pair piece
  but is not strict (252 to 287 of 289 knots needed); three placements read for parts;
- rule B at height 4 (2,304 knots): every crossing bound (6, 48, 288), gate passes, one shared-pair piece, no single
  knot needed at the top; the parts beneath the Q parts and beneath the first-level copies are restricted by the rest;
  every copy of S2 beneath a height-2 knot (48) and its Q parts (9 read) are never restricted; the same under the other
  labelling; a copy alone needs all its knots for its crossing, but in the whole, neighbours rebind it (27, 42, 48 of
  48); removing a whole copy frees the top; layer-2 readings bind exactly S2's 48 triples;
- controls: the substitution strict, three pieces, Q parts and single-knot covers apart; the paper's form not strict
  (198 of 288), three pieces, every copy apart.
- interpretation: closed-off parts move down a level per tie; ties on ties cost strictness.

**Your main tasks.**
- **Rebuild** with your own code the products (S2 (x) P6, P6 (x) S2, S2 (x) S2) and rule A's stages, strictness, the gate
  (you may reuse `read_law_sat`, and for 243 distinctions an exact reader you write or `takeup.Reader` if you say so),
  shared-pair pieces, and an exact one-way reach test written independently. Replay the counts above.
- **The reach test**: check `rules.reach`'s generalisation for soundness; compare it on the height-2 parts with
  HELD-TIE's referee counts (12 unrestricted parts of 253,952).
- **Press** the interpretation: "moved down one level", "no knot is needed", the analogy with the paper, and whether a
  different placement under rule A keeps strictness.

## Your job

1. **Read the record.** `research/TIE-EVERY-20261203-001/decision.md`, `README.md`, the code, `out/`; it uses
   `research/HELD-TIE-20261203-001/` and `research/TIED-COPIES-20261203-001/`. Read the advisor's entries on this study in
   `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/TIE-EVERY-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/TIE-EVERY-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
