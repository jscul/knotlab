# Referee brief ONE-HELD-R1

For an independent referee. You are refereeing one closed study of this repository: `ONE-HELD-20261202-001`. Under
the co-knotted-pair rule (GROW-COUNT-20261111-001, rule "free"), a birth is a knot on a pair of distinctions an
existing knot holds, kept only while the not-all-equal law reads the stage faithfully (the registered gate,
KNOTS-ALONE's `read_law_sat`). The study keeps the gate and changes the proposal: a birth may reuse one held
distinction, its other two old or new. It asks whether that grows the built strict tower (TWO-STACK-20261130-001's
six-law stock-take pattern P6 substituted into itself, strict at every height per A339) from one knot, with T7's tower
as a control. It claims:
- **proved** (`proof.md`): Lemma 1 (under the gate a faithful stage has a legal order of births exactly when it holds no
  self-forcing set, a set of laws each implied by the rest of the set); Theorem 1 (P6^h grows from one knot along every
  order in which each law shares a distinction with an earlier one, every prefix faithful, every height; held-pair
  births stay in parts of 2^h laws); Theorem 2 (for a pattern holding two slots of each group: if connected by shared
  pairs, its tower holds a self-forcing set from height 3; if not, held-pair births from one knot never grow its tower
  whole); the six-law class of 324 strict at every height by the TWO-STACK referee's witness (the advisor's hand
  argument);
- **computed**: P6^h grown at heights 1-4 (every prefix through height 3 under the registered gate; height 4 by the
  fast gate on every prefix and the exact reader on 26); 20 random orders at heights 2 and 3; held pairs reaching
  2, 4, 8, 16 laws, and all laws only with 16 and 52 outside knots needed for nothing; T7's tower refused at height 3;
  P6 less one law grows and binds nothing; TWO-STACK's 24- and 27-knot carriers unfaithful; the census of five- to
  eight-law patterns (four strict classes through height 3 among five to seven laws, none among eight); the two
  pair-connected seven-law classes not strict at height 2; first-layer chances under W_one(b) and W_pair(b).
- **relayed, not this study's:** STRICT-FORM-20261202-001's 44-law strict stage under held pairs, which the decision
  says lies outside Theorem 2 because it chooses covers crossing by crossing.

**Your main tasks.**
- **The proofs.** Every step of Lemma 1, Theorem 1 (especially step 2, the deletion state, and step 5) and Theorem 2
  (both cases and the hypothesis "two slots of each group"); whether "no law implied by the others" really follows for
  P6^h at every height.
- **The computations.** With your own stage builder, regrow P6^2 and P6^3 from one knot under one-distinction births
  with the registered gate on every prefix; check strictness at heights 2 and 3; check the four strict classes and the
  census counts (at least the five-, six- and seven-law counts and the strict classes); check the bridges' stages; the
  first-layer chances (a replay of a sample of the Monte Carlo with your own code).
- **Words and claims.** Does any headline, table or the guide's new paragraph (lesson 12.3 of
  `publication/knotlab/INTUITIONS.md`) say more than the tables? Is "the first grown stages meeting strict" fair beside
  STRICT-FORM? Is the scope of Theorem 2 (whole towers, from one knot, no outside knots) stated everywhere it is used?
- **Prior work:** search with `python3 -B scripts/track.py objects`; TWO-STACK's referee already grew the 36-knot carrier
  from nine supplied knots.

## Your job

1. **Read the record.** `research/ONE-HELD-20261202-001/decision.md` states each claim, `proof.md` the proofs and
   `README.md` the design (exploratory, not frozen). The code is `onedist.py`, `orders.py`, `bridges.py`, `patterns.py`,
   `patterns8.py`, `strict_open.py`, `strict_h3.py`, `paired_strict.py` and `onelayer.py`; it uses TAKE-UP-20261202-001's
   `takeup.py`, `controls.py` and `robust.py`. The data is in `out/`. Read TWO-STACK-20261130-001's `two_stack.py` and
   its referee's `report.md` and `substitution.md`; TAKE-UP-20261202-001's `proof.md` (Lemmas 3 and 4, Theorem 3) and
   `decision.md`; PAIR-TOWER-20261202-001's `order2.py`; GROW-COUNT-20261111-001's pre-registration (the rule and its
   gate); `docs/ASSUMPTIONS.md` A339 and A342; and the 2026-12-02 entries of `docs/CORRECTIONS.md`. Read `AGENTS.md` ("Canonical foundation",
   "Research discipline", "Guardrails") and the glossary at the end of `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim against the raw outputs (`out/`) with code you write yourself in this folder.
   Do not import the study's scripts. You may reuse the registered gate (`read_law_sat`) if you say so; build the stages yourself.
3. **Press.** Take the points above, then look for what they do not list:
   - a "none", "every" or "any start" claim that almost nothing could have contradicted (count the cases that could
     have);
   - a control that could not have failed;
   - a proof step that uses more than its hypotheses, or a case it skips;
   - a headline, summary or goals row that says more than the tables do;
   - earlier work in the program that already has the result.
4. **Report.** Write `research/ONE-HELD-20261202-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/ONE-HELD-20261202-001/referee-R1/`. Edit no other file. Do not commit,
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
