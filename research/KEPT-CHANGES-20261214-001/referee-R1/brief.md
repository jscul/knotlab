# Referee brief: KEPT-CHANGES-20261214-001 (is a change kept or healed when its builders are withheld too?)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/KEPT-CHANGES-20261214-001/referee-R1/
(if the write of report.md is refused, return it in full in your reply). Do not edit other files, commit, or stop other
processes. Use .venv/bin/python under `prlimit --as=8589934592`; at most 20 minutes and one or two cores per run. Do not
import the authors' modules (research/KEPT-CHANGES-20261214-001/code/*.py, docs/prompts/2026-12-14_causal-survival-review/code/*.py,
or any study's check.py); write your own implementation of the law from research/EIGHT-MAKERS-20261211-001/proof/identities.md
(a missing word after paying (x, y) with fresh six u: u mixed and both completions of (x, y) with p(x, y) = 1 + p(u)
missing before).

**The study.** Read context.md, instrument.md (frozen before the runs), proof/heal.md, results.md and decision.md, and the
two KEPT-CHANGES entries and the review entry in docs/ADVISOR_HIVEMIND.md. Named histories to replay are in
results/tapes/tape_<weighting>_<seed>.json (rows are [x, y, six names]); the recorded 83-birth tape is the `actual_rows`
of research/CARRY-CAUSES-20261213-001/replay/recharge.json. Per-loss outputs are in results/task3_*.json,
results/control_*.json and results/task1.json.

Check with your own code and press:
1. **Instrument.** Replay the 35-birth and 83-birth tapes: losses (608, 608, 368, 20 at 16, 25, 32, 35; then 608, 608,
   368, 20 at 54, 63, 70, 80) and the single-omission table (withhold 16: 84 at 25, 36 at 32, 20 at 35; withhold 25:
   36, 20; withhold 32: 20). Confirm that inside a part every pair can meet on the actual tapes and on the replays.
2. **Definitions** (instrument.md). Withholding with users, common names, labels, the direct kept set, transfers. Is
   "once empty, stays empty" right? Is "healed" versus "used up" classified correctly (by the emptying birth)? Is the
   direct kept set a fair reading of "what the birth separated stays separated"?
3. **The proof** (proof/heal.md, with the two-pair case). Try hard to break it; check it on every pair release in two
   of the tapes.
4. **Task 1.** On the 83-birth tape, the direct kept set of the loss at 35: 20, then 60 at birth 43, 480 at birth 83; its
   transfers at 54, 63, 70 and 80; single withholding finds 54, 63, 70 only.
5. **Task 3 on at least three of the ten uniform-name tapes** (your choice, say which): the directly kept fractions at 60,
   120 and 240 family births among losses with 240 later family births; the split by whether every separated side has
   had a birth (the study: 806 of 810 kept with a side idle, 4 of 421 with every side acted, pooled over ten tapes);
   the four losses kept with every side acted (seed 103 birth 213, seed 105 birth 33, seed 106 birth 135, seed 110
   birth 89) and their kept counts.
6. **The control.** Births that divide nothing (every fourth), withheld with their users: transfers per withheld birth
   (study: 2.34 against 1.81 for losses within 240 family births; higher in all ten tapes; by acting size 5.16 against
   5.63 below 100 names, 6.35 against 5.20 from 100 to 399, 1.08 against 0.81 from 400 up) and single-withholding links
   to later losses over closed comparisons (0.170 over 2,197 against 0.098 over 2,234). Is the comparison fair? What
   would a matched control be, and does the reading "the spread is not the inheritance of a division" survive it?
7. **The predictions** P1 to P5 and the stop rule: score them yourself.
8. **Words.** The glossary's words (publication/knotlab/INTUITIONS.md); no words from a space of two or three dimensions
   for the program's objects; "kept", "healed", "transfer" are new words of this study.

Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check. Rules: never call anything
typical, rare or likely without naming the weighting; keep proof, computation and interpretation apart. The publication
hold applies: if anything amounts to an efficient general method for SAT, factoring or breaking cryptography, write
nothing about it and say so only in your reply.
