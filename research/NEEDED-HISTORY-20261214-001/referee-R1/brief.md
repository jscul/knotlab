# Referee brief: NEEDED-HISTORY-20261214-001 (does the history a narrowing needs grow along a free history?)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/NEEDED-HISTORY-20261214-001/referee-R1/
(if the write of report.md is refused, return it in full in your reply). Do not edit other files, commit, or stop other
processes. Use .venv/bin/python under `prlimit --as=8589934592`; at most 20 minutes and one or two cores per run. Do not
import the authors' modules; reuse your own referee code (research/SINGLE-KEEPER-20261214-001/referee-R1/ and
research/UNAIDED-CONTROL-20261214-001/referee-R1/, which has a corrected narrowing census).

**The study.** Read context.md, instrument.md, results.md, decision.md (if present), results/needed_summary.json,
results/needed_control.json, results/needed_top_check.json; the draw is code/needed.py's run() (uniform eligible first name
then uniform legal partner, its own stream). Claims: across 1,337 measured first narrowings of closures with an inside
birth in 200 free histories to 1,600 births, the needed history (least kept set of inside births, closed under issuers and
holding the narrowing birth, that still leaves the closure narrow) has mean 1.4-1.6 and a 3-5% tail of 5 or more in every
window; the largest are 6, 11, 9, 10 by window; the three largest are exactly the issuer chain of the narrowing birth.

Check and press:
1. Replay literally the three largest cases (seed 40 birth 216 closure 60; seed 125 birth 1,013 closure 158; seed 197
   birth 747 closure 107): the closure narrows with the kept set, and fails with every smaller set closed under issuers.
2. Is "needed history" well defined as used (closure under issuers forces the narrowing birth's whole ancestry; is that
   the right measure, or does it make depth automatic)? Compare with your corrected narrowing census (counts by window).
3. Reading: is "one law along the history, chains up to about ten in its tail" fairly stated as a sample? Does it bear on
   the owner's north star (a simple output whose producing history keeps getting richer without prescribed choices)?
4. Words: the glossary's words; no words from a space of two or three dimensions for the program's objects.

Verdict first; report what you could not check; never call anything typical, rare or likely without naming the weighting;
the publication hold applies.
