# Referee brief SELF-COVER-R1

For an independent referee. You are refereeing one closed study of this repository: `SELF-COVER-20261202-001`.
Under the registered gate (KNOTS-ALONE's `read_law_sat`: a birth is kept only while the not-all-equal law reads the
stage faithfully) with one-distinction births (a birth reuses one distinction an existing knot holds; A342), it writes
a rule each knot applies to itself: each round every distinction gets two new members of its block (shared, matched
alike by every knot holding it), and every knot lays the cover pattern's other laws on them. It claims:
- **proved** (`proof.md`, Theorem 1): for a faithful cover pattern connected by shared distinctions whose towers imply
  none of their laws from the others, the rule holds exactly R^r after r rounds, every birth legal, every prefix
  faithful; for P6 (TWO-STACK's stock-take pattern) the stage is strict at every round;
- **computed**: P6^r at rounds 1-4 (every prefix read through round 3); which pieces can be removed (order, synchronous
  rounds, group labels: yes; the cover pattern, block members matched alike for P6, new members each round: no), each
  with its seeds and counts in the decision's table; the cover patterns F5, P6-3, P6 with a spare law, T7, N7 and four
  laws meeting once; B338's first step from the logs (births off a held pair number 2·3^(r−1));
- **interpretation**: the rule's output read one layer up is its input, as for any tower of one pattern; the rule
  copies a written pattern, so the recursion rung (growth feeding its own output back in) is not reached.

**Your main tasks.**
- **The proof** and its hypotheses (is "faithful" enough; is step 2 really only bookkeeping; does Theorem 1 cover the
  async form keyed by a count of covers laid).
- **The rule, rebuilt.** With your own code, run the rule from one knot with the registered gate on every prefix at
  rounds 1-3 and compare with P6^r; check strictness along the written blocks.
- **The removals.** Recount at least: per-knot member matching on P6 at round 2 (the 1 in 8 survival and the refusals at
  the second cover on each pair of blocks), the odd place read from the shared pair (no group labels) at round 3,
  random role orders at rounds 2 and 3, the same members every round, and T7 and N7 refused at round 3. Check the
  claims that a finished stage keeps no trace of a knot's round (a renaming carrying any law to any law).
- **The interpretation.** Does any headline, the rungs table, the G18 row or the guide's paragraph (lesson 12.3 of
  `publication/knotlab/INTUITIONS.md`) say more than the tables or claim recursion? Is the written record stated
  plainly everywhere?
- **Known mathematics:** substitution systems (Lindenmayer); prior work in the program (`python3 -B scripts/track.py
  objects`).

## Your job

1. **Read the record.** `research/SELF-COVER-20261202-001/decision.md` states each claim, `proof.md` the proof and
   `README.md` the design (exploratory, not frozen). The code is `selfcover.py` (the rule and its variants),
   `async_cover.py`, `variants.py` and `ingredients.py`; they use TAKE-UP-20261202-001's `takeup.py` and `controls.py` and
   ONE-HELD-20261202-001's `onedist.py`. The data is in `out/`. Read ONE-HELD-20261202-001's `decision.md`, `proof.md` and
   its referee's `report.md`; TAKE-UP-20261202-001's `proof.md` (Lemma 3, Theorems 3 and 5); TWO-STACK-20261130-001's
   referee `substitution.md`; `docs/ASSUMPTIONS.md` A244, A247, A333, A339, A342 and A343; B338 in
   `docs/RESEARCH_GOALS.md`; PARENTS-FROM-HOLDERS-20261124-001 and LEAST-RECORD-20261124-001.
2. **Recount.** Check every listed claim against the raw outputs (`out/`) with code you write yourself in this folder.
   Do not import the study's scripts. You may reuse the registered gate (`read_law_sat`) if you say so; build the stages and the rule yourself.
3. **Press.** Take the points above, then look for what they do not list:
   - a "none", "every" or "any start" claim that almost nothing could have contradicted (count the cases that could
     have);
   - a control that could not have failed;
   - a proof step that uses more than its hypotheses, or a case it skips;
   - a headline, summary or goals row that says more than the tables do;
   - earlier work in the program that already has the result.
4. **Report.** Write `research/SELF-COVER-20261202-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/SELF-COVER-20261202-001/referee-R1/`. Edit no other file. Do not commit,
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
