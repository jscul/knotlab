# Referee brief HELD-TIE-R1

For an independent referee. You are refereeing one closed study of this repository: `HELD-TIE-20261203-001`, an
exploratory study with one design. Question: can births on held pairs (a new knot shares a pair of distinctions with a
knot already held; the recorded "free" rule, A342's rival) make, on P6's height-2 crossings, the tie between copies
that `TIED-COPIES-20261203-001` had to write in, and reach a strict layer (every knot needed at the top, every crossing
bound) that passes the registered gate?

It claims (`decision.md`):
- **Computed, exact.** A 48-knot stage built by hand by the advisor (`replay.py`, `advisor_stage`) is strict, passes the
  gate, binds exactly six of the 27 reading triples, is one shared-pair component, holds 12 joining knots, lacks the
  founder (0,9,18); every one of its 62 unions of copies is restricted by the rest and restricts it, with the joining
  knots on either side; 18 held-pair orders from three starts reach all 48 knots with every prefix read by the gate after
  every birth (9) and after every two (9) passing. Controls: the joining knots alone (39 knots) strict with seven
  components; T7's recorded labels not strict (42 of 48 needed).
- **Argument (from recorded lemmas).** Every part of a strict, gate-passing stage passes the gate, so any held-pair order
  of such a stage is legal at any cadence (TAKE-UP Lemma 3, ONE-HELD Lemma 1; strict means no knot is forced by the
  others).
- **Computed, samples.** Forward held-pair growth (`heldtie.py grow`) from the founder: 0 strict of 210 runs (stops at
  every crossing bound or at the first top binding; q = 0.1, 0.5, uniform; both cadences); the control without joining
  knots stalls in all 30 runs with at most two crossings bound; W_conn and W_conn_near give 0 strict, 0 gate in 400.
- **One height up.** The written substitution of the 48-knot stage is strict, passes the gate, three shared-pair
  components; the copying law gives a connected stage, not strict (117 of 270 needed).
- **Interpretation.** The tie is possible under the law at height 2 (A347's test: a legal held-pair growth exists);
  no copy and no union of copies stands apart under A348's reading; growth does not find it unguided; one height up a
  new tie is needed.

**Your main tasks.**
- **Rebuild** with your own code: the 48-knot stage from its description in `replay.py`'s docstring (not the function),
  strictness, the gate (you may reuse `read_law_sat` if you say so), shared-pair components, the reading triples, the
  one-way test on all 62 unions (both arrangements of the joining knots), and held-pair orders with the gate at both
  cadences. Rebuild the two controls and the height-3 substitution.
- **The argument** that cadence cannot matter for a strict gate-passing target, and whether "possible under the law"
  (A347) is met when the stage lacks the founder and the held-pair order is supplied.
- **The readings**: is reading only unions of copies (joining knots on one side) enough for "no part stands apart"
  under A348; are parts mixing copies and some joining knots, or sub-collections of copies, also restricted?
- **The forward runs**: replay a sample of `out/grow_*.json` rows (strict, needed counts, stops) from their knot lists;
  press the stop rule and the weighting W_hp(q).

## Your job

1. **Read the record.** `research/HELD-TIE-20261203-001/decision.md`, `README.md`, `heldtie.py`, `replay.py`,
   `nextheight.py`, `out/`; it uses `research/TIED-COPIES-20261203-001/` (`tied.py`, `apart.py`, `height3.py`,
   `decision.md`, `proof.md`). Read the advisor's entries on this study in `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/HELD-TIE-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/HELD-TIE-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
