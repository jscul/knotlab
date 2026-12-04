# Referee brief STRICTUP-R1

For an independent referee. You are refereeing one closed study of this repository: `STRICT-UP-20261203-001`, an
exploratory study of what carries "every knot needed at the top" up a height. PAIR-GROW's law
(`research/PAIR-GROW-20261203-001/pairgrow.py`: units of crossings sharing two distinctions, births on any knot of the
unit's pool under the registered gate, the check at k = 0 or none, a stuck unit regrown up to 20 attempts, thinned)
is run at height 3 beneath layers above of different kinds (`strictup.py`).

It claims (`decision.md`; computed unless marked):
- strict beneath P6² (6 of 8; the other 2 strict up to two forced knots each) and S6² (4 of 4) with the bound; binding
  with spare knots beneath F5², the 27-knot layer, P6² plus one knot and PAIR-GROW's grown layers; C7² none finished;
- the no-check control beneath P6² and S6² strict as often but losing states of the layer above in 5 of 6;
- the completion census (`completion.py`): every crossing has one in P6² and S6², few elsewhere; every spare knot
  beneath F5², the 27-knot layer and P6² plus one knot lies in need sets of crossings without one; 17 counterexamples
  beneath PAIR-GROW's grown layers; the thread's earlier "units owning their group-0 and group-1 distinctions" fails
  the group renaming;
- the written substitution strict beneath all six supplied layers (`subst.py`);
- the strict height-3 layers: 14 classes, completions at 11 to 23 of their crossings (`nextup.py`, `completion4.py`).

**Your main tasks.**
- **Rebuild** with your own code the readings (binding at both layers, every knot needed at the top, the gate, states
  of the layer above realised) and replay the thinned lists of `out/h3_*.json`.
- **The completion**: recompute it per crossing for P6², S6², F5² and one grown layer, and check the counterexamples.
- **The renaming**: confirm that growth beneath P6² with groups exchanged is growth beneath P6² renamed, and the
  privacy count.
- **Press** any sentence saying more than its rows, in particular "the layer above decides", "the contrast is
  growth's", and "the next height would lose strictness again".

## Your job

1. **Read the record.** `research/STRICT-UP-20261203-001/decision.md`, `README.md`, the code, `out/`; it uses
   `research/HELD-TIE-20261203-001/` and `research/TIED-COPIES-20261203-001/` (refereed). Read the advisor's entries on
   this study in `docs/ADVISOR_HIVEMIND.md` (views to check).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/STRICT-UP-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/STRICT-UP-20261203-001/referee-R1/`. Edit no other file. Do not commit,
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
