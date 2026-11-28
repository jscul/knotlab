# Referee brief PAST-BOUNDS-R1

For an independent referee. You are refereeing one closed study of this repository: `PAST-BOUNDS-20261128-001`.

The objects:
- The **closing knot's pairs** (K, A320) are the eligible pairs at a grown closure that include a distinction completed
  in the closing round. Every other pair commutes.
- A **target closure** attains odd under birth choices and has no set of knots with an odd whole choice.

It claims:
- **Population.** Every five-knot start with 13 or 14 distinctions under the census's other rules: 6,854 and 10,127 up to
  relabelling. They are grown under the unchanged law, four rounds and forty knots.
- **By hand (item 3, the pre-freeze reviewer's argument).** At round 1, K closes odd at a target only when the newborn
  meets all five start knots and the number of distinctions is even.
- **Gates.** All hold, including the census's 3,772 five-knot starts with 12 distinctions reproduced start for start.
- **P1.** At no later closure does K commute at a target: 292 target closures.
- **P2.** None at 13 distinctions.
- **P3.** K closes odd at exactly one target, the clock referee's 14-distinction witness. Of 1,056 targets at 14,
  about 0.1%. The eligible-partner reading closes odd at no target past the bound.

**Your main task is to break the hand argument, the enumeration, the counts and their reading.**
- Check item 3 case by case.
- Rebuild the enumeration, the growth, the whole-choice reading, the odd-attainment test and K with exact code of your
  own.
- Say whether "the witness is unique" and "growth's record supplies an odd product where no set of knots does exactly
  once" say more than the evidence, given the five-knot limit, the growth caps and the weighting.

## Your job

1. **Read the hand-off.** `research/PAST-BOUNDS-20261128-001/decision.md` states each claim, and `README.md` holds the
   design, the frozen predictions, the review and the results. The code is `pastbounds.py`, which imports
   `evenorient.py` (growth), `nativecarry.py` (closure values) and `clockselect.py` (K). The outputs are
   `summary.json`, `gates.json` and `rows.jsonl.gz`.
   - Read the clock study and its referee report (`research/CLOCK-SELECT-20261128-001/`).
   - Read the whole-choice study's referee report (`research/NATIVE-CARRY-20261128-001/referee-R1/report.md`).
   - Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
     `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim with code you write yourself in this folder. Do not import `pastbounds.py`,
   `clockselect.py`, `nativecarry.py` or `evenorient.py`. You may call the archived engine through
   `research/FORBID-EDITS-20261126-001/forbid.py`, and you may reuse the earlier referees' independent code if you say
   so. In particular check:
   - the enumeration at 13 and 14;
   - the targets and K at every closure;
   - the uniqueness of the witness;
   - the 292 later targets;
   - item 3's cases, including the four-parent fixtures (α) and (β).
3. **Press.** Take the points above and in the hand-off, then look for what neither lists:
   - a prediction judged kindly, or a threshold changed after the results were seen (compare the freeze commit
     `3d8ccc5a6` with the closing one);
   - whether the weighting (one vote per start up to relabelling) is stated wherever a count is given;
   - a headline, summary, notebook entry, goals row or assumption entry (A320) that says more than the tables do;
   - earlier work. Rerun `python3 -B scripts/track.py objects-gate research/PAST-BOUNDS-20261128-001/README.md`, plus one
     objects search of your own and a full-text search.
4. **Report.** Write `research/PAST-BOUNDS-20261128-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether
     there is a **Block**;
   - **What holds**, claim by claim, each with the count you obtained;
   - **The fixes**, each with its verdict (**Block**, **Narrowing** or **Not a block**), the exact sentence and file to
     change, and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it. Put tables of counts in JSON files beside it.

## Rules

- **Where you write.** Only inside `research/PAST-BOUNDS-20261128-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 4 worker processes and 8 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. The study's own run took 352 seconds on one thread. Use the repository's `.venv/bin/python`.
- **Independence.** Another agent drafted and closed the study. A refutation is as welcome as a confirmation. Do not
  soften a finding, and do not invent one.
- **Words.** Use the glossary's words: distinction, knot, shared distinction, loose distinction, sample, weighting.
  Say "knot". Do not name the program's own objects by words from a space of two or three dimensions, except the
  literature's names, each marked once as the literature's. Never call anything typical, rare or likely without naming
  its weighting. Do not use a study label or a start number without saying what it is.
- **No names of AI models, agents or tool versions** in any file you write.
- **Publication hold.** If anything you find would amount to an efficient general method for SAT, factoring or
  breaking cryptography, write nothing about it in the repository and say so in your final message only.
- **No claims** about physics, minds, living things, time or space from this work.
