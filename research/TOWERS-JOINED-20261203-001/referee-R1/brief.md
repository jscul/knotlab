# Referee brief TOWERS-JOINED-R1

For an independent referee. You are refereeing one closed study of this repository: `TOWERS-JOINED-20261203-001`:
separate strict towers P6^2, each C top held through its own pairs (the 19-birth recipe), joined by a pattern of knots on
the held tops (nine under P6 or S6, 27 under P6^2), the upper C top held the same way; the chance of the 19 births.

It claims (`decision.md`, computed): the gate passes (every prefix at nine; at 27 the towers with holdings then every
upper prefix); the upper top needs 324 of 324 and 972 of 972 tower laws and every upper law; the held upper C top needs
the 36 upper laws and only the 324 laws beneath the upper C slots, and costs the towers at upper slots 9 and 14 (900 of
972); S6 towers fail with the recipe (birth 14); the 19 births' chance in written order 10^-85 to 10^-62; none of 4,000
sampled 40-birth stages holds a reading.

**Your main tasks.** Rebuild with your own code; recheck every row; test the advisor's unrun predictions if cheap (the
interleaved lists removing the cost at 27; plain upper A and B slots carrying every law beneath O); press every sentence
that says more than its rows, especially "the same pattern repeating" and the chance table's reading.

## Your job

1. **Read the record.** `research/TOWERS-JOINED-20261203-001/decision.md`, `README.md`, the code, `out/`. It uses
   `research/HOLD-STRICT-20261203-001/` and `research/HELD-READING-20261203-001/` (refereed; the 19-birth holding is in its `referee-R1/proof_check.py`). Read the advisor's entries on
   this study in `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/TOWERS-JOINED-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/TOWERS-JOINED-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
