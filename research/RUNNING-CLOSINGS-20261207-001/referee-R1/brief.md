# Referee brief: RUNNING-CLOSINGS-20261207-001

You are the independent referee for this committed study in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/RUNNING-CLOSINGS-20261207-001/referee-R1/ (your code, results, logs). You cannot write report.md yourself if the
harness refuses; then return the full report in your reply. Do not edit other files, commit, or stop other processes.
Use .venv/bin/python from the repository root; cap every run with prlimit --as=8589934592, at most 20 minutes and one or two
cores each (the machine is shared). Your own checks must not import the author's modules, except that you may run the
author's frozen reader as a black box to reproduce its outputs, saying so.

Read first: research/RUNNING-CLOSINGS-20261207-001/{instrument.md, frozen.sha256, decision.md, census/finding.md,
reader/closings.py, reader/tape_census.py, reader/summary.py, reader/planted.py, reader/planted_strict.py}.

Claims to check, in priority order:
1. The band counts: pooled over the twelve 47-original tapes, credited closings 1,150 / 210 / 115 in names <=300, 300-600,
   600-1,200, ratio 0.55, below one on 11 of 12 tapes; class splits (depth-one re 137 -> 85, new 73 -> 30; by originals among
   the operands 813/129/76, 286/65/35, 51/16/4); the eight depth-two credits are all birth 10 of the after-ten tapes.
   Recount from census/*.json with your own code.
2. Reproduction: check the frozen hashes, then rerun the frozen reader on one stored tape (e.g. census of
   research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/run_47_s4_b3000.json) and compare every credited closing.
3. Spot-check credits independently: for at least 20 credited closings drawn with a stated seed across bands and classes,
   rebuild the literal stage from the tape and check with your own SAT code that the panel is full before the write, loses
   exactly the word and its complement after, and that the listed causes each return the word when omitted alone.
   Also check at least 20 uncredited late old writes on three upper-born names for a credited reading the reader missed,
   within the instrument's definition (bounded search is fine; say what you searched).
4. The decision rule and its reading against Lévy's criterion as stated in instrument.md: is "ratio <= 0.7 and below one on
   >= 10 of 12 tapes" met, and does the record overstate what it shows (finite tapes, widths to ~1,200, reader is a lower
   bound within caps, the 139 tape cut at 750 names, the two starts differ)?
5. The planted check: confirm planted.json and planted_strict.json and whether they support "the reader's zero agrees with the
   strict standard on these cases".
6. Overclaims anywhere in decision.md and census/finding.md; any "typical/rare/likely" without a weighting.
Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
