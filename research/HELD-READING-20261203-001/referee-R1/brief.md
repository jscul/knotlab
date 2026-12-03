# Referee brief HELD-READING-R1

For an independent referee. You are refereeing one closed study of this repository: `HELD-READING-20261203-001`, an
exploratory study of outside knots that hold the strict tower's block readings as distinctions (three knots (x, y, o),
(x, z, o), (y, z, o) on a block hold o = −maj(x, y, z)) and lay knots, or whole outer layers, on them. The tower is P6^h
(TWO-STACK's six-law pattern substituted into itself), also S6^h.

It claims (`decision.md`):
- **Proved:** under the registered gate a held block reading forces the three gadget knots; no C reading can be held
  beside the whole tower at any height or layer (TOWER-AMONG's Lemma T, as narrowed by its referee).
- **Computed:** every A and B reading of every layer can be held, alone and all together, at P6^h, h = 1 to 3, and the
  next layer still grows at h = 1, 2; S6 cannot hold all together; at P6^2 every one of the 20 knots on three held A/B
  readings (three held) passes in both orders, binds its triple, needs every one of its 10 outside knots, keeps the
  tower's laws and top, and lets the next layer grow; with all six held, exactly the 8 triples the height-1 census keeps
  beside P6 pass; outer P6 (and S6) layers on nine held readings at P6^3 and an outer P6^2 on 27 at P6^4 pass the gate at
  every prefix, bind the outer top read from the tower's readings, and need every outside knot; under the signed gate a
  whole crossing can be held but its knot is spare; exact chances of the least routes under W_one(b) and W_pair(b)
  (`rates.json`); none of TOWER-AMONG's 9,460 sampled stages holds a reading.

**Your main tasks.**
- **Rebuild** with your own code (do not import the study's scripts) the tower, the gadget, the registered gate (or an
  exact equivalent you justify), and recheck `which.json`, `above_h2.json`, `allheld_h2.json`, the outer stages and
  `swaps.json`.
- **Prove or break** the two proved claims, and "a fully held A/B layer behaves to the gate as the tower one height
  down" beyond the 20 triples (another height, mixed layers).
- **Press** the outer layers' "every outside knot needed" (is reading the outer top from the tower's readings the right
  test; anything implied or spare missed), the rates (recompute at least one exactly), and every sentence that says more
  than its rows.

## Your job

1. **Read the record.** `research/HELD-READING-20261203-001/decision.md`, `README.md`, the code, `out/`. It uses
   `research/TOWER-AMONG-20261203-001/` (refereed) and `research/TAKE-UP-20261202-001/`. Read the advisor's entries on
   this study in `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/HELD-READING-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/HELD-READING-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
