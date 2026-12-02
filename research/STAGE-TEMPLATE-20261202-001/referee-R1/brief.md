# Referee brief STAGE-TEMPLATE-R1

For an independent referee. You are refereeing one closed study of this repository: `STAGE-TEMPLATE-20261202-001`, an
exploratory study bounded to one question. With no copying rule, a built strict stage R² (TAKE-UP's `controls.stage`)
has the cover under one knot removed (its own law kept); every triple with one member in each of that knot's three
blocks is offered in a uniform random order, each once it meets a held distinction, and the registered gate
(`read_law_sat`) alone decides what is kept (arm G, passes until nothing more is kept; arm B, W_offer's schedule until
the knot's block majorities are bound). The same code with the rest of the stage removed is the no-template baseline.
It claims (computed, `decision.md`):
- no strict cover (P6, S6, F5, the seven-law class) returns by name or class under arm G; arm B returns F5's class in
  2 of 500 seeds, as with no template;
- the template raises how often the kept set holds the removed cover (P6 256/500, S6 312/500 against 43 and 44), and the
  rise by cover follows how many neighbouring covers share two blocks with the hole;
- N7's hub cover returns exactly in 28 of 28 seeds, forced in every order (a 64-subset check), by a four-law forcing
  argument; N7's tower binds nothing;
- interpretation: not a copier made by growth (A244) and not repetition (A333); a part fixed by the rest; what is told.

**Your main tasks.**
- **Rebuild** the test with your own code (stage, hole, pool, both arms, gate) and replay at least P6 and N7 (arm G,
  seeds 1-100) and the N7 hub check; compare with `out/`.
- **The N7 argument**: check the four-law forcing lemma and its use; check the claim that no other N7 cover returns.
- **The containment claim** by cover and the two-block count; is "the template biases the gate" supported against the
  no-template baseline, by cover?
- **The interpretation** against A244, A333 and A346; does any summary say more than the rows?

## Your job

1. **Read the record.** `research/STAGE-TEMPLATE-20261202-001/decision.md`, `README.md`, `template.py`,
   `out/n7_hub.py`, the data in `out/`; it uses COPY-COVER-20261202-001's `copycover.py` (pattern list, cover classes)
   and TAKE-UP-20261202-001's `controls.py` and `takeup.py`. Read COPY-REPAIR-20261202-001's `decision.md`.
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts. You may reuse the registered gate (`read_law_sat`) if you say so.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result (TAKE-UP's laying rule lays implied knots).
4. **Report.** Write `research/STAGE-TEMPLATE-20261202-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/STAGE-TEMPLATE-20261202-001/referee-R1/`. Edit no other file. Do not commit,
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
