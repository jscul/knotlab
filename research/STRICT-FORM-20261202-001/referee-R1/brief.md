# Referee brief STRICT-FORM-R1

For an independent referee. You are refereeing one study of this repository: `STRICT-FORM-20261202-001`. Under the
co-knotted-pair rule (GROW-COUNT-20261111-001, rule "free": each birth reuses a pair of distinctions an existing knot
holds, and is kept only while the not-all-equal law reads the stage faithfully under KNOTS-ALONE's `read_law_sat`), it
searches the 189 possible laws under T7's seven crossings of blocks, on 27 distinctions, for a stage meeting A339's
strict reading: the middle crossing triples alone bind the top, and every law is needed at the top. It claims:
- **the headline**: a 44-law stage (`out/strict7_on_on.json`) that grows from one knot (every birth shares a pair with
  an earlier knot; every prefix passes the registered gate), holds all 27 distinctions, binds each of the seven
  crossings by the laws under it, whose crossings alone bind the top (six words), and in which every law is needed at
  the top. It reads this as the first grown stage meeting A339's strict reading;
- that the solver encoding in `strict5.py` (`witness_clauses`, options `direct` and `conn`) is exact: every model is a
  strict stage of the class "each crossing bound by its own laws", so the class question is decided without learning;
- sampling (`sample2.py`): 7 of 12,000 least crossing-binding stages have every law needed at the top, all refused by
  the gate, all made acceptable by adding their forced relations, none connected; no sampled least stage is connected;
- that the searches learning the bindings (`strict2.py` to `strict6.py`) did not decide anything;
- a 42-law grown stage from the connected sample (30 needed at the top);
- three layers (`strict3l.py`): if a result is in `out/strict3l.json` by the time you start, check it the same way.

**Your main tasks.**
- **The headline stage.** Recheck it with your own code: every prefix under the registered gate (call `read_law_sat`
  itself), pair legality of every birth, the top words, the seven crossings bound, the crossings alone binding the top,
  and every law needed at the top. Then press on what "strict" means in A339: is anything in A339's wording (layer by
  layer, every law needed) not met?
- **The encoding.** Is each of the 64 clauses per crossing right (the states with all three majorities 0, and the laws
  broken there)? Are the witness clauses exactly "needed at the top"? Is the reachability encoding exact at 188 steps?
  Is the member-exchange symmetry breaking sound?
- **Prior work and the built tower.** Compare with TWO-STACK-20261130-001's built tower and with PAIR-TOWER's 49-law
  exclusion: is the result new, and does it contradict any refereed exclusion (check their scopes)?
- **The sampling claims and the stopped searches**: no claim should say more than they show.
- **Prior work:** search with `python3 -B scripts/track.py objects`.

## Your job

1. **Read the record.** `research/STRICT-FORM-20261202-001/decision.md` states each claim. `README.md` describes the
   design (exploratory, not frozen). The code is `strict2.py` to `strict7.py`, `strict3l.py`, `sample2.py`,
   `sample3.py`, `closure.py`, `joinsearch.py` and `check44.py`; the data is in `out/` (`out/stopped/` holds the runs
   that were stopped or timed out). Read `docs/ADVISOR_HIVEMIND.md` (the consultations after LEAN-THIRD and after this
   study's first draft), PAIR-TOWER-20261202-001's `decision.md`, `tower.py`, `order2.py` and its referee's `report.md`
   and `spare_witness.json`; LEAN-THIRD-20261202-001's referee report; GROW-COUNT-20261111-001's pre-registration and
   census code (the rule and its gate); `docs/ASSUMPTIONS.md` A334 and A339 (with its fourth reading). Read `AGENTS.md`
   ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
   `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim against the raw outputs (`out/`) with code you write yourself in this folder.
   Do not import the study's scripts. You may reuse the recorded engine `pm.py` and the registered gate
   (`read_law_sat`) if you say so.
3. **Press.** Take the points above, then look for what they do not list:
   - a "none", "every" or "any start" claim that almost nothing could have contradicted (count the cases that could
     have);
   - a control that could not have failed;
   - a proof step that uses more than its hypotheses, or a case it skips;
   - a headline, summary or goals row that says more than the tables do;
   - earlier work in the program that already has the result.
4. **Report.** Write `research/STRICT-FORM-20261202-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/STRICT-FORM-20261202-001/referee-R1/`. Edit no other file. Do not commit,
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
