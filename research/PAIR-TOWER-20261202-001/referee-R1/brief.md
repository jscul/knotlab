# Referee brief PAIR-TOWER-R1

For an independent referee. You are refereeing one closed study of this repository: `PAIR-TOWER-20261202-001`. Under
the co-knotted-pair rule (GROW-COUNT-20261111-001, rule "free": each birth reuses a pair of distinctions an existing
knot holds, and is kept only while the not-all-equal law reads the stage faithfully under KNOTS-ALONE's `read_law_sat`),
it reruns a 49-birth order from one knot whose stage binds two layers, says which laws are needed, measures under the
rule's own proposal process how often one and two layers grow from one knot, and tests a third layer by substituting
the seven-law first layer into itself once more. It claims: height 2 grows (every prefix faithful), with 12 of 49 laws
needed at the top; a first layer appears by 49 knots in 298, 280 and 99 of 300 runs (biases 0.3, 0.6, 0.9), a two-layer
reading in none; and the third layer cannot be grown in any order, because 247 of its 343 laws are each forced by the
other 246 of them.

**Your main tasks.**
- **Height 2.** Rerun the order and the registered gate yourself; check the readings (crossing triples, top words, needed
  laws) with your own code.
- **The fast gate and the height-3 proof.** Is the argument in `order2.py` right (a sub-collection of a faithful stage
  fails the gate exactly when it forces a law of the stage it lacks, on distinctions it holds)? Is the closed set of
  247 laws real, and does it really exclude every birth order? Is the whole 343-law stage faithful?
- **The rates.** Is `rates.py` the registered proposal process (compare with GROW-COUNT's `census.py`, `grow`)? Are the
  readers used correctly on these stages? Is "two layers" read correctly, given the 27 distinctions a reading needs?
- **The spare-law search** and its claim that no smaller grown two-layer stage with every law needed was found.
- **The variant tests** ("open" rule, meeting rule) and what the result is about.
- **Prior work:** search with `python3 -B scripts/track.py objects`.

## Your job

1. **Read the record.** `research/PAIR-TOWER-20261202-001/decision.md` states each claim. `README.md` describes the
   design (exploratory, not frozen). The code is `tower.py`, `spare.py`, `rates.py`, `order_weight.py`,
   `order2.py` and `peelorder.py`; the data is in `out/`. Read the TWO-STACK referee's `growth_notes.md` and
   GROW-COUNT-20261111-001's pre-registration and census code (the rule and its gate). Read
   `docs/ASSUMPTIONS.md` A334 and A339, and the 2026-12-02 entries of `docs/CORRECTIONS.md`. Read `AGENTS.md` ("Canonical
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
4. **Report.** Write `research/PAIR-TOWER-20261202-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/PAIR-TOWER-20261202-001/referee-R1/`. Edit no other file. Do not commit,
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
