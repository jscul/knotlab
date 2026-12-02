# Referee brief COPY-COVER-R1

For an independent referee. You are refereeing one closed study of this repository: `COPY-COVER-20261202-001`.
Under the registered gate (KNOTS-ALONE's `read_law_sat`: a birth is kept only while the not-all-equal law reads the
stage faithfully) with one-distinction births (a birth reuses one distinction an existing knot holds; A342), it tests a
rule with no cover pattern written in: each knot reads the laws on its own three blocks (the cover it lies in, by
slots) and lays them on its own distinctions' new blocks, each distinction keeping its slot. A written record keeps
each distinction's block (made from whom, which round) and slot. It claims:
- **proved** (`proof.md`, Theorem 1): for a first cover R containing (0,3,6) and connected by shared distinctions, if
  no birth is refused through round r the rule holds exactly R^r under the record's naming, every knot reading R; the
  births differ from the written rule's (SELF-COVER) though both end at R^r; with refused births left out every cover
  read is a part of the first cover;
- **computed**: ten told first covers through round 3 or their refusal (P6, S6, F5, C7 strict; P6-3 free top; P6 with a
  spare law not strict; T7 and N7 refused at births 53 and 92 of round 3; K27 and Q4 refused in round 1); first covers
  picked by the gate under W_offer (2,000 seeds; with the gate off; with every law offered) and grown under W_one (five,
  six and seven knots, 200,000 samples per cell), with how often a strict class that grows results; the strict and
  control classes copied to round 2; eight gate-picked covers with refused births left out, copying against the
  written rule, three of them with the written rule's extra laws offered last; a census of covers laid at round 2 for
  30 spare-law classes refused there;
- **interpretation**: a positive is repetition of the first cover with the template moved into the stage ("mechanism
  yes, effect no" on the recursion rung); the first cover and the block record must be told; deletion by the gate never
  helped.

**Your main tasks.**
- **The proof.** Theorem 1's induction and naming; the connectedness hypothesis; the claim that every cover read under
  skip is a part of the first; the "not the self-cover rule's births" paragraph; the "which first covers grow" argument.
- **The rule, rebuilt.** With your own code, run the copying rule from P6, F5 and P6-3 with the registered gate on every
  prefix through round 3 and compare with R^r by name; recount T7's and N7's refusal points; check that the copying and
  written rules lay different prefixes.
- **The rates.** Recount W_offer's bound stop (strict at height 1, grown classes) on at least the first 500 seeds, its
  gate-off control, and W_one at five knots; check the class key (`strict_open.canon`) and the list of the four grown
  classes; check the claim that every five-law strict cover is F5.
- **The skip runs.** Recount at least class 106 in all three arms (copying, written, written with extra laws last), the
  "part of" relation and the regained laws; check the census on the round-2 spare-law classes.
- **The interpretation.** Does any headline, the rungs table, the G18 row or the guide's paragraph (lesson 12.3 of
  `publication/knotlab/INTUITIONS.md`) say more than the tables or claim recursion? Is the told first cover and the
  block record stated plainly everywhere? Is A244 (copying is a pattern the growth makes, not a law) respected in the
  words?
- **Known mathematics:** substitution systems and direct (tensor) powers of a three-part hypergraph; prior work in the
  program (`python3 -B scripts/track.py objects`).

## Your job

1. **Read the record.** `research/COPY-COVER-20261202-001/decision.md` states each claim, `proof.md` the proof and
   `README.md` the design (exploratory, not frozen). The code is `copycover.py` (the rule, the census and the controls),
   `firstcover.py`, `classcopy.py` and `grownfirst.py`; they use TAKE-UP-20261202-001's `takeup.py` and `controls.py`,
   ONE-HELD-20261202-001's `onedist.py`, `onelayer.py` and `strict_open.py`, and SELF-COVER-20261202-001's `selfcover.py`
   (pattern list only). The data is in `out/`. Read SELF-COVER-20261202-001's `decision.md`, `proof.md` and its
   referee's `report.md`; ONE-HELD-20261202-001's `proof.md` (Lemma 1, Theorem 2) and `out/strict_h3*.json`;
   TAKE-UP-20261202-001's `proof.md` (Lemma 3, Theorems 3 and 5); `docs/ASSUMPTIONS.md` A244, A333, A339, A342, A343
   and the new scaffold entry for the first cover; B338 in `docs/RESEARCH_GOALS.md`.
2. **Recount.** Check every listed claim against the raw outputs (`out/`) with code you write yourself in this folder.
   Do not import the study's scripts. You may reuse the registered gate (`read_law_sat`) if you say so; build the stages
   and the rule yourself.
3. **Press.** Take the points above, then look for what they do not list:
   - a "none", "every" or "any start" claim that almost nothing could have contradicted (count the cases that could
     have);
   - a control that could not have failed;
   - a proof step that uses more than its hypotheses, or a case it skips;
   - a headline, summary or goals row that says more than the tables do;
   - earlier work in the program that already has the result.
4. **Report.** Write `research/COPY-COVER-20261202-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/COPY-COVER-20261202-001/referee-R1/`. Edit no other file. Do not commit,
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
