# Referee brief OUTSIDE-TAKE-R1

For an independent referee. You are refereeing one closed study of this repository: `OUTSIDE-TAKE-20261201-001`. It
takes the record's meeting rule MET (`research/PARTS-MEET-AGAIN-20261124-001/definitions.md`, sections 2 and 3.3; its
engine `experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again/pm.py`), in which a
birth may take a shared distinction its parents do not hold, in five forms (oldest, newest or by-count choice; fresh
distinctions only as the arity needs, or one at every birth). It grows 1,000 seeded census starts six rounds and reads
every stage for strict block majorities bound by not-all-equal (with the previous referee's exact reader), and for two
layers (crossing reading, A334 in `docs/ASSUMPTIONS.md`). It finds the first layer on 3% to 28% of funded starts,
carried by the needed laws alone with a birth among them, most often as the five-knot stage G5, and no second layer,
since no two bound triples ever share exactly one block, which (it checks exhaustively) every binding one layer up
needs.

**Your main tasks.**
- **Recount** the one-layer shares and the carrier standard with your own reader, on the stored stages and on the 452
  stages not read in time; check that each carrier's needed laws alone bind it, and the shapes (G5 and the six-law kind).
- **Break the two-layer none.** Check the claim that every set of crossing triples binding the top contains two
  triples sharing exactly one block, and that the logged sign is computed correctly; then look for a two-layer hit the
  study's definition misses (a top bound through relations that are not crossing strict bound triples, a grouping the
  sign misses, a stage not read). Recount the sign on the stored stages with your own code.
- **Check the law.** Is MET as run the law the definitions state? Is anything in the five forms (the choice, the ration,
  the cancellation with offshoots, the 60-second limit, the 75-minute cut) doing the work the decision credits to taking
  outside the parents? Compare with rule Q's none (`HOLDER-LAW-20261201-001`) on matched settings where you can.
- **Prior work.** Has the record already grown the five-knot stage or bound strict majorities at these rates?

## Your job

1. **Read the record.** `research/OUTSIDE-TAKE-20261201-001/decision.md` states each claim; the design and frozen
   predictions are `README.md` (frozen in commit 8a3277ce21); the code is `outside_take.py`, `controls.py`,
   `chain_probe.py`, `chain_share.py`, `carrier_kinds.py`, `sign_needed.py`, `summarize.py`; the data `out/`; the
   advisor's answer `advisor/answer.md`. The reader is `research/HOLDER-LAW-20261201-001/referee-R1/strict_recount.py`
   (`inspect_stage`). Read the HOLDER-LAW and TWO-STACK referee reports. Read `AGENTS.md` ("Canonical foundation",
   "Research discipline", "Guardrails") and the glossary at the end of `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim against the raw outputs (`out/`) with code you write yourself in this folder.
   Do not import the study's scripts or the earlier reader `strict_recount.py`; you may reuse the recorded engine
   `pm.py` if you say so and check it against your own replay of the rule.
3. **Press.** Take the points above, then look for what they do not list:
   - a prediction judged kindly, or a threshold or reading changed after results were seen;
   - a count on a sample, a prefix or the author's own picked cases stated as general;
   - a "none", "every" or "is a function of" claim that almost nothing could have contradicted (count the cases that
     could have);
   - a control that could not have failed;
   - a difference that a simpler reading explains;
   - a headline, summary or goals row that says more than the tables do;
   - earlier work in the program that already has the result: search with `python3 -B scripts/track.py objects`.
4. **Report.** Write `research/OUTSIDE-TAKE-20261201-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/OUTSIDE-TAKE-20261201-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 8 worker processes and 16 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. Time a small part at the exact configuration before any run. A run finishes in about an hour,
  two at the outside. Cut a longer one to a stated prefix or to a sample with a stated seed, and report what was not
  run as "not run". Use the repository's `.venv/bin/python`.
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
