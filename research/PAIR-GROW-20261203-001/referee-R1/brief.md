# Referee brief PAIRGROW-R1

For an independent referee. You are refereeing one closed study of this repository: `PAIR-GROW-20261203-001`, an
exploratory study of growth one unit of crossings at a time with retry. Units are the crossings of the layer above
joined by sharing two distinctions; births on any knot of the current unit's pool under the registered gate (on the
whole stage) and a check from above (k = 0: the crossing knots only; every realisation counted; none); a unit stuck
before its crossings are bound is regrown, up to 20 attempts; layers thinned after reaching the stop. Heights 2, 3, 4
beneath P6.

It claims (`decision.md`; computed unless marked):
- height 2: every layer reaches the stop with 20 attempts in every arm (about 1 in 3 with one); 170 strict thinned
  layers, 259 classes together with CHECK-ABOVE's 88 and P6² (`isoall.py`);
- height 3: 7 of 9 layers with the bound reach the stop, binding every crossing and keeping every state of the layer
  above; none strict (65 to 78% of knots needed at the top, `spare.py`); no check 0 of 6; full check 0 of 2;
- the written substitution beneath the four grown layers above is strict beneath one, not three (`subst.py`);
- height 4: stopped at the retry cap on a unit of 14 crossings; per-attempt rates by unit size;
- the advisor's hand argument for why height 3 is not strict (unverified; check it if you can).

**Your main tasks.**
- **Rebuild** with your own code the units, the readings (binding, strictness, the gate, states realised), and replay
  the finished height-3 layers' grown and thinned lists from `out/h3_*.json`.
- **Strictness**: recount the knots needed at the top in the seven thinned height-3 layers and in the four
  substitutions; test the advisor's argument on one layer (a spare knot whose parent's top-equal state cannot be
  given contents its neighbours accept).
- **Rates**: recount the per-attempt rates from the outputs; check the height-4 log.
- **Press** any sentence saying more than its rows, in particular "a second height reached" (units, retry, pool and stop
  are written; the layer above is thinned) and the role of the check against the controls.

## Your job

1. **Read the record.** `research/PAIR-GROW-20261203-001/decision.md`, `README.md`, the code, `out/`; it uses
   `research/HELD-TIE-20261203-001/` and `research/TIED-COPIES-20261203-001/` (refereed). Read the advisor's entries on
   this study in `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/PAIR-GROW-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/PAIR-GROW-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
