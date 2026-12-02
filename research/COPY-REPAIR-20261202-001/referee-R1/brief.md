# Referee brief COPY-REPAIR-R1

For an independent referee. You are refereeing one closed study of this repository: `COPY-REPAIR-20261202-001`, an
exploratory study bounded to one question. It adds a repair to the copying rule of `COPY-COVER-20261202-001` (each knot
reads the laws on its own three blocks and lays them on its own new blocks; one-distinction births under the registered
gate `read_law_sat`; refused births left out): after a round's copies, a parent knot offers the slot triples its cover
lacked on its own new blocks, in a uniform random order, each kept if the gate admits it. Arm A is triggered by a
refused copy and stops at the first law kept; arm B is triggered when the knot's crossing is unbound in the stage and
stops when it is bound. Children copy the result. It claims (computed, `decision.md`):
- at round 2 (920 runs: 46 starts, two arms, ten seeds), of 2,061 covers holding a law the first cover lacked (from the
  38 starts refused at round 2), 13 are least binding on their own; none is one of the four strict classes that grow;
  no stage is strict; arm B leaves every crossing bound in most runs, with spare laws;
- at round 3 (the 15 runs with a hit), 9 of those 13 covers are copied unchanged by all the knots that read them and 4
  change again; round-1 repair turned P6 less a law into S6's class once; repair laid one cover of the unheld-slot class
  (0,3,6),(0,3,7),(1,4,6),(1,4,7),(2,5,6),(2,5,7) at round 3, strict through round 3 when told;
- interpretation: a repaired cover that settles repeats; the recursion rung is not reached.

**Your main tasks.**
- **The rule, rebuilt.** With your own code, rebuild the repair rule (both arms) and replay at least the eight least
  starts at round 2 for seeds 1-10 in both arms, and the runs `cls:106 B 7`, `cls:106 A 6` and `P6-3 B 3` to round 3;
  compare the census (new, least binding alone, copied unchanged) with `out/`.
- **The definitions.** Are "new", "least binding (alone)", "copied unchanged" and the knot-versus-cover counts used
  consistently in the decision, the G18 row and lesson 12.3? Is the stop the coordinator set ("a repaired cover the
  first cover lacked that binds with every law needed, and whether it keeps changing or settles; or repair only returns
  parts of the first cover or unbound covers") answered as stated?
- **The controls.** Starts where no tower should arise; the founder alone; P6 and F5 (repair never fires).
- **The interpretation** against A244, A333 and A345.

## Your job

1. **Read the record.** `research/COPY-REPAIR-20261202-001/decision.md` and `README.md`; the code `repair.py`,
   `batch.py`, `out/u6.py`, which use COPY-COVER-20261202-001's `copycover.py`; the data in `out/`. Read
   COPY-COVER-20261202-001's `decision.md`, `proof.md` and its referee's `report.md`.
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts. You may reuse the registered gate (`read_law_sat`) if you say so.
3. **Press.** Look for a claim almost nothing could have contradicted, a control that could not have failed, a summary
   that says more than the tables, and earlier work that already has the result.
4. **Report.** Write `research/COPY-REPAIR-20261202-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/COPY-REPAIR-20261202-001/referee-R1/`. Edit no other file. Do not commit,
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
