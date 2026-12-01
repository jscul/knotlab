# Referee brief EVERY-TAKE-R1

For an independent referee. You are refereeing one closed study of this repository: `EVERY-TAKE-20261201-001`. Under
the record's meeting rule (`research/PARTS-MEET-AGAIN-20261124-001/definitions.md`, engine `pm.py`), it removes the
convention that picks which eligible shared distinction a birth takes: every eligible take branches. It samples
histories under two weightings (W1 uniform per take; ROUTES by the parent's met knots holding the candidate, A337 in
`docs/ASSUMPTIONS.md`) on 1,000 census starts, and reads one-take departures from the newest choice on the 15 starts
where that choice grows the sign (cut at 75 minutes, 1,722 of 4,198). It finds no history with four compatible crossing
triples through a sign and no binding one layer up, while the sign and two disjoint sign-bearing blocks do appear.

**Your main tasks.**
- **Break the none.** Recount with your own reader on the stored histories (each history can be regrown from its take
  log); read the 154 stored stages with two disjoint sign-bearing blocks for a fourth compatible triple, a binding set,
  and a binding on actual states (the earlier referee's actual-state test); read some of the eight starts not run.
- **The weightings and the hook.** Is the chooser hook used as the study says (pm.py lines 905-935; `choice_of` to know
  the birth)? Are the logged chances right? Is the reweighting to "each history once" really uninformative?
- **The sign under the weightings.** Are the 24 sign histories real, and is any a copy of the paired-birth pattern?
- **Prior work** and what is new.

## Your job

1. **Read the record.** `research/EVERY-TAKE-20261201-001/decision.md` states each claim; `README.md` is the frozen
   design (commit 0cd5af0be0); the code is `branch_take.py`, `wide_reader.py` with `wide_search.cpp`, `summarize.py`,
   `run_w.sh`; the data `out/`; the advisor's answer `advisor/answer.md`. Read the ONE-BLOCK and OUTSIDE-TAKE decisions
   and referee reports. Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and the glossary
   at the end of `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim against the raw outputs (`out/`) with code you write yourself in this folder.
   Do not import the study's scripts or the earlier readers; you may reuse the recorded engine `pm.py` if you say so.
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

- **Where you write.** Only inside `research/EVERY-TAKE-20261201-001/referee-R1/`. Edit no other file. Do not commit,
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
