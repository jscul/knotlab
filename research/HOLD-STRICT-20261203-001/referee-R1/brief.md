# Referee brief HOLD-STRICT-R1

For an independent referee. You are refereeing one closed study of this repository: `HOLD-STRICT-20261203-001`, the
question left by the referee of `HELD-READING-20261203-001`: the surroundings can hold a whole crossing of the strict
tower P6^h under the registered gate (184 births at P6^3, the referee's construction), but the tower then needs only 144
of its 216 laws; can every law stay needed, and how few must be lost?

It claims (`decision.md`):
- **Proved:** any holding of a layer-2 C reading that keeps holding when tower laws are removed loses every law beneath
  the two crossings meeting that C block (the gate forces the knots (A[p], B[p], o_C) for the 18 pairs whose allowed C
  words meet the block; two majority-of-majority sets of one block of words share a word); the referee's construction
  meets this bound (72 at P6^3); the knot on the held crossing is implied and needs no tower law.
- **Computed:** the split of the referee's stage into parts (`out/parts.json`: A and B parts cost nothing; the C part with
  its required knots costs the 72 and binds both crossings from outside); `out/lost.json`; holdings of the C reading
  through the tower's own pairs (`out/through.json`, `out/through_closure.json`) refused by the gate.

**Your main tasks.**
- **Rebuild** with your own code the tower, the gate (or an exact equivalent you justify) and the pieces of the
  construction; recheck every row of the two tables.
- **Prove or break** the lower bound and its class, and the claim that holding A and B readings by parts that read their
  own group costs no law; try to find a holding of the C reading (any construction) that the registered gate keeps and
  that loses fewer than 72 laws, or keeps all 216 needed.
- **The knot across three towers** (`upper.py`, `out/upper.json`): rebuild three P6^2 with each C top held through its
  own pairs (the 19 births of `HELD-READING-20261203-001/referee-R1/proof_check.py`, mode 'old rows'), the knot on the
  three outputs, and check every prefix through the gate, the 108 laws needed for the knot's binding, the 36 per tower at
  its own top, which outside knots are spare, and the fresh-pair control.
- **Press** every sentence that says more than its rows.

## Your job

1. **Read the record.** `research/HOLD-STRICT-20261203-001/decision.md`, `README.md`, the code, `out/`. It uses
   `research/HELD-READING-20261203-001/` (refereed; its referee built the construction read here) and `research/TOWER-AMONG-20261203-001/`. Read the advisor's entries on
   this study in `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/HOLD-STRICT-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/HOLD-STRICT-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
