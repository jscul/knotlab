# Referee brief CHECK-R1

For an independent referee. You are refereeing one closed study of this repository: `CHECK-ABOVE-20261203-001`, an
exploratory study of a growth law that reads one layer up. At height 2 beneath P6 (126 allowed states on nine
distinctions), a birth is refused when some state P6 allows is no longer realised below (no state of the stage has
those block majorities), or, in the bounded reading, no longer realised by a state below in which at most k blocks are
not constant; a layer is finished when every crossing is bound. Births are held-pair, on one held distinction, or on
any knot, drawn evenly over the legal ones, under the registered gate. Finished layers are thinned (drop a knot while
the rest binds every crossing and passes the gate).

It claims (`decision.md`; computed unless marked):
- (proved) a stage whose knots each lie on one crossing's blocks realises every state of P6 (blocks constant); the
  claim "the check can refuse only knots that join two crossings" is wrong as worded: 117 of the 210 first losses in
  HELD-TIE's stored runs are births on a crossing's blocks;
- the unbounded check: 1 finished run of 112 under the main design, and 0 under every second choice listed; the
  dead-end certificate (`dead.py`) and its counts; the fewest lifts along two runs (`margin.py`);
- the bounded check: the finishing counts by k and birth rule (`out/summary.md`), k = 0 refusing exactly the knots off
  the crossings' blocks (`out/checkbounded.json`);
- every finished layer read thins to a strict layer except those listed; the strict layers are pairwise different up
  to relabelling (`iso.py`, `out/iso.json`) and none is P6²; strictness after thinning in six orders (`out/rethin.json`);
- the least strict, gate-passing finished layer on the crossings' blocks has 27 knots (`least.py`: 8 is the least
  binding pair set, none of the 51,678 with 8 knots passes the gate; a 9-knot one does; the bound for the whole layer by
  hand from the pairs' two-way apartness);
- the second height (`height3.py`): no run finished; the written substitution beneath each supplied layer is strict and
  passes the gate.

**Your main tasks.**
- **Rebuild** with your own code: the 126 states, "realised" (a state of the stage with given block majorities), the
  bounded reading, the registered gate (you may call `TAKE-UP-20261202-001/takeup.py`'s `registered` as the gate's
  definition, but read the stages with your own code), binding and strictness; replay the finished runs' grown and
  thinned lists from `out/grow_*.json`.
- **The certificate**: check `dead.py`'s argument and recount the dead stages (a sample of at least 30 runs).
- **The least layer**: recount the least binding pair set and the gate on the 8-knot sets (or a seeded sample with
  the count stated), and check the hand argument that each pair must bind its own crossings.
- **Distinctness**: check `iso.py`'s relabelling group and recount the classes.
- **Press** any sentence saying more than its rows, in particular "the check, which reads only the states of the
  layer above" and "growth finishes by itself".

## Your job

1. **Read the record.** `research/CHECK-ABOVE-20261203-001/decision.md`, `README.md`, the code, `out/`; it uses
   `research/HELD-TIE-20261203-001/` and `research/TIED-COPIES-20261203-001/` (refereed). Read the advisor's entries on
   this study in `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/CHECK-ABOVE-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/CHECK-ABOVE-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
