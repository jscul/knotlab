# Referee brief: GROW-INSIDE-20261214-001 (does a condition grow when births keep landing inside it?)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/GROW-INSIDE-20261214-001/referee-R1/
(if the write of report.md is refused, return it in full in your reply). Do not edit other files, commit, or stop other
processes. Use .venv/bin/python under `prlimit --as=8589934592`; at most 20 minutes and one or two cores per run. Do not
import the authors' modules (research/*/code/*.py of GROW-INSIDE, DEEP-PARTS or KEPT-CHANGES); you may reuse your own
earlier referee code in research/DEEP-PARTS-20261214-001/referee-R1/ and research/KEPT-CHANGES-20261214-001/referee-R1/.

**The study.** Read context.md (if present), instrument.md (frozen), results.md and decision.md (if present). Start: from
the eight-name seed pay (1, 2) then (3, 4); fresh names are numbered on from 9 in sixes. The condition is the widest joint
block (a factor that binds more than one name and is not just the mixed words of its names).

Check with your own code and press:
1. **The oldest order** (pay the two smallest-numbered names of the condition each birth): reproduce widths 14, 18, ...,
   126 and the word counts; is the condition prime at every birth (go beyond 15 variables if you can, with your
   decision-diagram factoring)? Identify the relation on the untouched sixes' parities at births 2, 5, 8, ... and its
   word-count recurrence if you can; is it one relation re-indexed or new each period? Does growth need the oldest names
   specifically, or would other orders that keep paying inside the condition do (try two of your own)?
2. **Uniform inside births** (200 runs): the dissolution hazard (study: 0.03 to 0.09 per birth, half by birth 11 by a
   censoring-aware estimate), the width increments, and whether "dissolved" and the widest-block "condition" are read
   correctly when the widest block switches.
3. **The newest order**: censored at the size limit by birth 4 or 5 in the study; can your representation go further, and
   does the condition hold together?
4. **The plain weighting** from the same start: the share of births inside the condition (4.5%), the chance that the first
   k births are all inside (36.1%, 17.1%, 10.4%, 3.25%, 0.20% for k = 1, 2, 3, 5, 10), and widths reached in 30 births.
5. **Reading.** Is "the law can carry one condition upward along a chosen order, while the plain weighting dilutes it" a
   fair summary? Score the frozen predictions P1 to P4.
6. **Words.** The glossary's words; no words from a space of two or three dimensions for the program's objects.

Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check. Never call anything typical,
rare or likely without naming the weighting. The publication hold applies.
