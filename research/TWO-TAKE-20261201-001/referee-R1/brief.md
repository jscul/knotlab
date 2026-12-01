# Referee brief TWO-TAKE-R1

For an independent referee. You are refereeing one closed study of this repository: `TWO-TAKE-20261201-001`. Its
predecessor `LAY-TWO-20261201-001` (refereed, confirmed with fixes) proved that no stage grown under the meeting rule
with one take per birth contains the 16-law two-layer stage in any layout or the 24-, 27- or 36-knot carriers. This
study tests the recorded SHORT-TAKES treatment (a short member gives an eligible shared distinction it holds to each
further birth) with the meeting rule's take, unchanged. It extends LAY-TWO's necessary-condition search with given
distinctions (`roles2.py`). It finds solutions for every target with outside laws under FLOOR0, whole-stage solutions
from nine-knot starts for four layouts, and none under FLOOR1. It replays the four whole-stage solutions in the engine
(`replay.py`), and all four depart at round 1: the roster forms three groups of three start knots, no member is short,
and no shared distinction is given.

**Your main tasks.**
- **The conditions under SHORT-TAKES.** Are the added conditions true of the engine for every start with at most two
  holders and every choice (`pm.py` 836–893 and 894–937)? Look for a given distinction the model mishandles: two short
  parents of one join, a giver also dealing loose to the same birth, the residual stall, a short member in a join of
  three, FLOOR1. The soundness control fixed true roles on 119 grown stages; does it exercise these cases?
- **The FLOOR1 none and the census none.** Prove or refute them under SHORT-TAKES.
- **The replay.** Does `replay.py` start from the plan's round-0 laws, let the engine form groups and births itself,
  and steer only the choosers? Is the departure real, and is its reason (no short member) the right one? Would another
  whole-stage solution of the same conditions have fared differently?
- **Is the law tuned?** The README says what was chosen after seeing the target. Is that accurate?
- **Prior work:** search with `python3 -B scripts/track.py objects`.

## Your job

1. **Read the record.** `research/TWO-TAKE-20261201-001/decision.md` states each claim. `README.md` describes the
   design (exploratory, not frozen). The code is `roles2.py`, `run2.py`, `replay.py` and `ctl_true2.py`, with LAY-TWO's
   `stages.py`; the data is in `out/`. Read `research/LAY-TWO-20261201-001/decision.md` and its referee report. Read
   `docs/ASSUMPTIONS.md` A230, A336 and A338, and the SHORT-TAKES definition (definitions of
   `PARTS-MEET-AGAIN-20261124-001`, section 2 item 3; `pm.py` 836–893). Read `AGENTS.md` ("Canonical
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
4. **Report.** Write `research/TWO-TAKE-20261201-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/TWO-TAKE-20261201-001/referee-R1/`. Edit no other file. Do not commit,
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
