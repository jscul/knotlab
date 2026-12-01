# Referee brief ONE-BLOCK-R1

For an independent referee. You are refereeing one closed exploratory check of this repository:
`ONE-BLOCK-20261201-001`. It grows the record's meeting rule (newest eligible distinction, registered settings;
`research/PARTS-MEET-AGAIN-20261124-001/definitions.md`, engine `pm.py`) to round 12 on the 245 census starts that
carry a first layer by round 6, and reads rounds 7 to 12 for strict bound triples (stages of at most 63 distinctions).
It finds that two bound triples sharing exactly one block with the other four blocks apart (the sign, which every top
forced by crossing triples on free readings needs) first appear at round 8 on 14 starts, with the same counts on every
start (8, 36, 96, 200, 360), and that on all 62 stages with the sign no set of crossing bound triples binds the top:
at most three compatible crossing triples go through a sign pair.

**Your main tasks.**
- **Recount** the sign by round with your own reader, and read the 116 stages over 63 distinctions if you can.
- **Break the second-layer none.** Check the seeded search's completeness argument (every binding set contains a sign
  pair), its compatibility rule, and the largest-compatible-set counts; look for a binding set or a top bound another
  way on these stages, and for a fourth compatible triple.
- **The lockstep pattern.** Is it one repeating sub-pattern? Isolate it if you can, and say whether it can ever give a
  fourth compatible triple.
- **Prior work** on this sign or pattern in the record.

## Your job

1. **Read the record.** `research/ONE-BLOCK-20261201-001/decision.md` states each claim; the method is `README.md`
   (an exploratory check, not frozen); the code is `gen_stages.py`, `reader.py` with `first_layer_search.cpp` (the
   previous referee's reader, copied), `screen_seeded.py`, `screen_later.py`, `seeded_controls.py`, `chain_sign.py`,
   `hold_witness.py`, `pairs_anatomy.py`, `shared_holders.py`; the data `out/`. Read the OUTSIDE-TAKE decision and its
   referee report, and the TWO-STACK referee report. Read `AGENTS.md` ("Canonical foundation", "Research discipline",
   "Guardrails") and the glossary at the end of `publication/knotlab/INTUITIONS.md` first.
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

- **Where you write.** Only inside `research/ONE-BLOCK-20261201-001/referee-R1/`. Edit no other file. Do not commit,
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
