# Referee brief R1: SELF-LAYER-LAW-20261208-001

You are the independent referee of the study in `research/SELF-LAYER-LAW-20261208-001/` (read `finding.md`, `proof.md`,
`contract.md`, `steps.md` first). Work from the repository root `/home/jscul/p-vs-np-contact-first`. Write only inside
`research/SELF-LAYER-LAW-20261208-001/referee-R1/`; edit nothing else and commit nothing. Cap every run with
`prlimit --as=8589934592`, use at most four cores, keep each run under 30 minutes, use `.venv/bin/python`. Write your own
code for every computed check; run the author's code only as a black box to produce data you then check, and say where.

## Claims to check

1. **The proof** (`proof.md`). Check each step and find a counterexample if one exists: Lemma 1 (the walk's end law);
   Lemma 2 (the race bound with refused draws, frozen degrees and the admission hypothesis); section 3 (stalling only at
   the four triples on 0–3 below five names, never after, citing RANDOM-UPPER-JOIN's fresh-payer connectivity; the launch
   chance and the exterior incidence at (y, z)); section 4 (the gate by the two-name lemma of ALMOST-SURE-JOIN-SUPPLY
   ambient/extension.md, the race constants); section 5 (repetition); section 6 (the every-depth construction is
   attachable; the paid obligations transfer to an exterior that grows between pattern writes, as in RANDOM-UPPER-JOIN
   marked/protected_price.md). Say which steps rest on earlier refereed results and whether those results apply as cited.
2. **The gate claim**: the archived gate (`growth.py` 246–377 with the draw replaced by `grow_walk.walk_draw`) admits an
   offer exactly when the stage with it is faithful. Test it against your own brute-force faithfulness check on the
   walk law's own offers up to about ten names.
3. **The stall chance**: 486/1175 at b = 9/10, s = 1/2 and 2/69 at b = s = 1/2 (`stall_exact.py`); recompute with your own
   enumeration, and recount stalls on seeds of your choice.
4. **The planted control** (`planted_control.json`): rebuild the depth-three pattern and its rooted order from
   `artifacts/FIFTH-JOIN-TAIL-20261206-001C/…/depth3.json` and `module.json` with your own code, plant it on a walk-law
   stage after a launch, and check every write's admission (your faithfulness check), held pair and route.
5. **The step count** (`steps.md`, `steps.json`): the 53 distinct joins, the three-write and ancestry counts.
6. **The run** (`cells.json`, `census/`, `rows/`): the counts per arm and the first failing rungs; the grower reproduces a
   history from its seed; the four predictions in `contract.md`.
7. **Overclaims** in `finding.md`, `proof.md`, `steps.md`, the register entry A477 and the goals doc's entry for this
   study; any word from a space of two or three dimensions used for the program's own objects.

## Report

Write `referee-R1/report.md`: a verdict (confirmed, confirmed with fixes, or refuted), one section per claim with what you
ran and found, the fixes, and what you did not check. If the harness refuses the file write, return the report as text.
