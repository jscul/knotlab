# Referee brief THIN-TIE-R1

For an independent referee. You are refereeing one closed study of this repository: `THIN-TIE-20261203-001`, an
exploratory study of a written thinning rule (the owner asked for written rules to be explored). (1) Rule A of
`TIE-EVERY-20261203-001` at height 3 (the first cover P6 beneath every knot of the 48-knot tied layer, a seven-knot
T7-form cover beneath one special knot) leaves spare knots; thinning drops knots spare at the top one at a time,
keeping every crossing bound and never dropping a knot the rest forces. (2) Rule B at height 4 (the tied layer beneath
every knot): the fewest knots a state with the top's readings equal must break.

It claims (computed, `decision.md`): no thinning run ends strict (16 rotation-class representatives in two orders, and
16 whole classes); in three classes no knot can be dropped at all; every knot left spare at every end (1,241) frees a
crossing of layer 1 or 2 when removed and none is forced; the ends differ between orders in 4 of 16 classes; every end
passes the gate, one shared-pair piece (two in two class runs); rule B: least break count 2 (one pair named), controls
(the tied layer, P6^4) 1. By hand from the advisor (unchecked): the two spare knots of the cheapest placement and an
eleven-knot four-reading relation.

**Your main tasks.**
- **Rebuild** with your own code rule A's stages, the readings (strict, crossings, the gate, pieces), the thinning, and
  replay the 48 runs' ends from `out/thin_*.json` (the drop lists); check `why.json`'s counts.
- **The "cannot"**: for the three classes with no drop, confirm; for the other 13, run an exact test of whether any
  order of drops ends strict (for example: let U be the knots needed at the top or for a crossing at the start; is
  there a top-equal state breaking exactly one knot of U, for each spare knot in U?).
- **The margin**: recompute rule B's least break count independently and check the named pair; say what it does and
  does not show. Check the advisor's two named spare knots and its eleven-knot relation for class (1,10,21).
- **Press** any sentence saying more than its rows.

## Your job

1. **Read the record.** `research/THIN-TIE-20261203-001/decision.md`, `README.md`, the code, `out/`; it uses
   `research/TIE-EVERY-20261203-001/` (refereed) and `research/HELD-TIE-20261203-001/`. Read the advisor's entries on
   this study in `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/THIN-TIE-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/THIN-TIE-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
