# Referee brief: UNPAID-READINGS-20261208-001 and MISSING-CELLS-20261208-001

Independent referee for two studies in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/MISSING-CELLS-20261208-001/referee-R1/ (your code, results, logs, report.md; return the full report in your reply
if the harness refuses report.md). Do not edit other files, commit, or stop other processes. .venv/bin/python from the
repository root; prlimit --as=8589934592; at most 20 minutes and one or two cores per run (shared machine). Your own
checks must not import the authors' modules, except to run the generator or the frozen reader as a black box, saying so.

A. UNPAID-READINGS (read instrument.md, frozen.sha256, pairings.py, ladder_v2.py, recheck.py, checks96.py, finding.md,
   decision.md, rows/ and rows_v2/). The birth-96 join was already confirmed by the two-constituents referee; do not redo it.
   1. With your own code, rebuild the population (credited rows of nominal depth two in the 40 stored censuses) and the
      pairing ladder for a sample of at least 30 rows across the three studies, and confirm their first failing rung in
      rows_v2 (full panel checked over every word before the table).
   2. Confirm that the 16 built joins at birth 10 pass, and recount the table in finding.md from rows_v2.
B. MISSING-CELLS (read instrument.md, frozen.sha256, gen_cells.py, read_cells.py, cells.json, recheck.json, finding.md,
   rows/, census/*.json, tapes/*.json).
   1. Generator: a black-box rerun of one tape prefix for the 47 closed, 139 closed and span arms; check that the span
      rule refuses exactly offers holding an original in 0-46 other than 4 and one in 48-93.
   2. With your own SAT code on literal stages rebuilt from the tapes, check at least eight of the 30 joins passing all six
      tests, spread over the 139-closed, span and 94-closed cells: full panel before, exactly word and complement lost
      after, each of four lower causes and each parent closing returning the word, four-to-three (a complete original at
      which the operand pair takes all four values before with the free name fixed, three after).
   3. Recount cells.json (tapes with a join, rows of nominal depth two) and the Fisher tests and intervals.
   4. Check the open arms' zeros are stated within what the ladder can see (stored readings of a capped reader), and
      whether the open-139 arm (added after first results) is confounded with the closed-139 arm by births read.
   5. Overclaims in both findings and decisions.
Verdict first per study: confirmed / confirmed with fixes / refuted. Report what you could not check.
