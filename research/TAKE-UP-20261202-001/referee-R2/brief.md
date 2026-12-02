# Referee brief TAKE-UP-R2

For an independent referee. (The study's long-running row TAKE-UP-R1 is its rates run, not a referee job; this is
the study's first referee job, filed as R2.) You are refereeing one closed study of this repository:
`TAKE-UP-20261202-001`. Under the co-knotted-pair rule (GROW-COUNT-20261111-001, rule "free": each birth reuses a pair
of distinctions an existing knot holds), a birth is refused once the stage implies a relation no knot holds (the
registered gate, KNOTS-ALONE's `read_law_sat`), and PAIR-TOWER-20261202-001 proved the 343-law height-3 substitution
tower cannot be grown. This study compares a rival law, the **laying rule**: where the gate would refuse a birth only
because the stage implies not-all-equal relations on triples no knot holds, it keeps the birth and lays a knot on each
(an **implied knot**). Its **bounded forms** lay at most k per birth (the "second form" is k = 1). It claims:
- **proved** (`proof.md`): Lemma 1 (shapes of a missing word set); Lemma 2 and Theorem 1 (laying never changes the
  allowed states, so on any reading of the states alone, such as A339's joint, layered and strict readings, the two
  rules grow the same stages with every law needed); Lemma 3 and Theorem 2 (every pair order of a faithful stage
  connected by shared pairs is legal under the laying rule); Theorems 3 and 4 (the substitution tower S_h is faithful
  and connected for every h, given T7 faithful); Theorem 5 (the layer-k readings of S_h take exactly the states of
  S_(h−k)); Lemma 4 (a bound of k fails on any stage holding a (k+1)-robust set), Lemmas 5 and 6 and Theorem 6 (S_h
  holds complete patterns K(2^a, 2^b, 2^c), so every bound fails at some height);
- **computed**: S_3 grown from one knot and from S_2's copy (294 and 246 births, 48 implied knots each), S_4 grown
  (1,632 births, 768 implied knots), S_2 to S_4 faithful by an exact reader; the second form grows S_3 (backward
  search, replayed forwards) and the largest 2-robust set of S_4 has 303 laws; the largest robust sets at heights 2 to
  5; the controls (T7 less one law, K27); the born-law reading (22 and 19 of 295 born laws needed at the top); the
  PAIR-TOWER referee's strict-subset search without its connectivity cuts ("all subsets excluded"); the rates under
  PAIR-TOWER's weighting and seeds (`out/rates_summary.json`), with histories that lay no implied knot taken from
  PAIR-TOWER's stored runs after checking the final stage.

**State at launch.** The study was committed with its rates still running (a prefix of the readings; every seed's
history under each rule in `out/growth_all.json` when it finishes). Check what is in `out/` when you start; the
decision's "How often" line is filled in when the rates end. The register entries are A340 and A341.

**Your main tasks.**
- **The proofs.** Check every step of `proof.md`, the hypotheses each uses, and the cases. In particular Lemma 5's
  bound (the least number of laws broken by a state making one law all equal), Lemma 4's counting and its start
  condition, Theorem 3's free-group construction, and Theorem 5's induction.
- **The computations.** With your own code: grow S_3 under the laying rule from one knot along some pair order with the
  registered gate (or your own exact reader) at sampled births, and check that it ends at S_3; replay the second
  form's order (`out/peel1_h3_knot_0.json`, `events`) and check at most one implied knot per birth; check the 303-law
  set of `out/robust_h4_k1.json` is 2-robust (sample pairs X, and look for any pair X that frees a law) and that S_4 has
  no 3-robust set, or find one; check S_4 faithful.
- **The controls and the readings.** K27's readings and laws needed at the top; T7 less law 0 at height 3 (top not
  bound); the born-law counts.
- **The rates.** Replay a sample of runs that lay an implied knot from their seeds with your own gate, and check the
  shortcut that reuses PAIR-TOWER's readings when nothing is laid.
- **Words and claims.** Does any headline, table or the guide's paragraph (lesson 12.3 of
  `publication/knotlab/INTUITIONS.md`) say more than the tables? Is "every height" stated with its scaffold (no bound
  per birth, a supplied order and pattern)?
- **Prior work:** search with `python3 -B scripts/track.py objects`; the known mathematics named in the decision
  (consequence operators, convex geometries, products of hypergraphs).

## Your job

1. **Read the record.** `research/TAKE-UP-20261202-001/decision.md` states each claim, `proof.md` the proofs and
   `README.md` the design (exploratory, not frozen). The code is `takeup.py` (the exact reader and gate), `reach.py`,
   `peel1.py`, `faith.py`, `robust.py`, `controls.py`, `checks.py`, `born_strict.py`, `rates.py`, `rates_job.py` and
   `summarize.py`; the data is in `out/` (`out/run_rates_*` hold the shared runner's records; `out/run_rates_take_v1`
   is a first full-reading job stopped after 65 cases, used as a check). Read PAIR-TOWER-20261202-001's `decision.md`,
   `order2.py`, `tower.py` and its referee's `report.md`; LEAN-THIRD-20261202-001's `decision.md`;
   GROW-COUNT-20261111-001's pre-registration (the rule and its gate); `docs/ASSUMPTIONS.md` A339 and the entries this
   study added; and the 2026-12-02 entries of `docs/CORRECTIONS.md`. Read `AGENTS.md` ("Canonical foundation",
   "Research discipline", "Guardrails") and the glossary at the end of `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim against the raw outputs (`out/`) with code you write yourself in this folder.
   Do not import the study's scripts. You may reuse PAIR-TOWER's `tower.py` (the stage builder) and the registered gate
   (`read_law_sat`) if you say so.
3. **Press.** Take the points above, then look for what they do not list:
   - a "none", "every" or "any start" claim that almost nothing could have contradicted (count the cases that could
     have);
   - a control that could not have failed;
   - a proof step that uses more than its hypotheses, or a case it skips;
   - a headline, summary or goals row that says more than the tables do;
   - earlier work in the program that already has the result.
4. **Report.** Write `research/TAKE-UP-20261202-001/referee-R2/report.md`:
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

- **Where you write.** Only inside `research/TAKE-UP-20261202-001/referee-R2/`. Edit no other file. Do not commit,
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
