# Referee brief FIVE-LAYER-R1

For an independent referee. You are refereeing one closed study of this repository: `FIVE-LAYER-20261201-001`. The
`ANY-CARRIER-20261201-001` referee proved that, under the registered meeting rule with one take per birth, no crossing
two-layer carrier with a direct cover on each middle triple can be grown when the minimal middle layer has four
triples, or six or more; the five-triple layer was left open. This study enumerates every carrier on the five-triple
layer, with every minimal cover (all sizes) on each triple, up to relabelling. It prunes with three necessary
conditions (the take count, the chronology condition and the two-block seeding argument), and checks the 36,288
survivors against LAY-TWO's growth conditions. None passes; a sample of 200 carriers that fail only the seeding
argument also fail the growth conditions.

**Your main tasks.**
- **Completeness.** Does `dfs5.py` reach a representative of every carrier on the five-triple layer? Check the
  symmetry reduction (a cover least under permuting the members of blocks no earlier cover touches) and the cover list
  (`covers.py`). Does restricting to minimal covers lose anything?
- **The three conditions.** Are C1, C2 and C3 necessary for every set of laws of a stage grown under the registered
  rule, as applied here, including to partial carriers? Check the per-block form of C1 and its bound for unfinished
  blocks, the peeling in C2, and C3 over every choice of seeded blocks (`seeds_ok`).
- **The growth check.** Recount a sample of the 36,288 with your own checker, and a sample of the C3 failures.
- **The claim about the whole family.** Does this, with the ANY-CARRIER referee's proof, really close every crossing
  carrier with a cover per middle triple? What does it leave out?
- **Prior work:** search with `python3 -B scripts/track.py objects`.

## Your job

1. **Read the record.** `research/FIVE-LAYER-20261201-001/decision.md` states each claim. `README.md` describes the
   design (exploratory, not frozen). The code is `covers.py`, `dfs5.py` and `ctl_peel.py`, with LAY-TWO's
   `roles.py`; the data is in `out/`. Read `research/ANY-CARRIER-20261201-001/decision.md` and its referee report
   (the two-block argument and the chronology condition this study uses). Read
   `docs/ASSUMPTIONS.md` A334, A336 and A338. Read `AGENTS.md` ("Canonical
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
4. **Report.** Write `research/FIVE-LAYER-20261201-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/FIVE-LAYER-20261201-001/referee-R1/`. Edit no other file. Do not commit,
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
