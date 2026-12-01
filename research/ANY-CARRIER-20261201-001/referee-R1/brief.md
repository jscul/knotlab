# Referee brief ANY-CARRIER-R1

For an independent referee. You are refereeing one closed study of this repository: `ANY-CARRIER-20261201-001`. Its
predecessor `LAY-TWO-20261201-001` (refereed) proved that no stage grown under the meeting rule with one take per birth
contains the 16-law two-layer stage or the 24-, 27- or 36-knot carriers. This study asks which crossing two-layer
carriers such growth can contain. A carrier binds the top through crossing triples, each bound by its own raw laws (a
direct cover). It enumerates the minimal bindings of the top (37,800, the same table as the minimal direct covers). At
the stated size, one four-law cover per triple, a take count limits the middle layer to four, five or six triples. It
reads 12,816 carriers up to relabelling, checks each binds the top exactly, and finds that none meets LAY-TWO's
necessary growth conditions in their weakest setting. A combined solver run with covers of any size on the four-triple
layer is pending.

**Your main tasks.**
- **Completeness of the enumeration.** Is every four-law-cover carrier on a minimal binding of four to six triples
  equivalent, under permuting groups, blocks and members, to one that `enumerate4.py` reads? Is the class
  representative choice right (`minimal.py`)? Is the per-block canonical form of member pairs, with every parity kept,
  complete? Is the take-count prune (D ≥ 4m + 1) right, and does it rightly exclude sizes 7 and 8?
- **The reduction to minimal bindings.** Does a carrier with a non-minimal middle layer always contain a minimal one
  of the family, so that the none extends?
- **The binding.** Does every carrier read bind the top exactly (`bindcheck.py`)?
- **The check.** Is `roles.py`'s out mode with FLOOR0 and any start the weakest setting, so a none there is a none
  everywhere? Recount a sample of the 12,816 with your own checker.
- **Prior work:** search with `python3 -B scripts/track.py objects`.

## Your job

1. **Read the record.** `research/ANY-CARRIER-20261201-001/decision.md` states each claim. `README.md` describes the
   design (exploratory, not frozen). The code is `minimal.py`, `enumerate4.py`, `bindcheck.py`, `carriers.py`,
   `pasch_any.py` and `ctl_carriers.py`, with LAY-TWO's `roles.py`; the data is in `out/`. Read
   `research/LAY-TWO-20261201-001/decision.md` and its referee report. Read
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
4. **Report.** Write `research/ANY-CARRIER-20261201-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/ANY-CARRIER-20261201-001/referee-R1/`. Edit no other file. Do not commit,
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
