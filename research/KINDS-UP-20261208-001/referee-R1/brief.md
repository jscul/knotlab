# Referee brief: KINDS-UP-20261208-001

Independent referee for a study in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/KINDS-UP-20261208-001/referee-R1/ (your code, results, logs, report.md; return the full report in your reply if the
harness refuses report.md). Do not edit other files, commit, or stop other processes. .venv/bin/python from the repository
root; prlimit --as=8589934592; at most 20 minutes and one or two cores per run. Your own checks must not import the
authors' modules.

Read instrument.md (frozen; frozen.sha256), kinds.py, run_kinds.py, analyze.py, implied_knots.json, analysis.json, run.log.
1. The one parity check: on research/MISSING-CELLS-20261208-001/tapes/l94_closed_s15.json at birth 300 (stage = the tape's
   'base' knots plus its first 300 accepted knots, each a not-all-equal clause pair), with your own SAT code, enumerate the
   allowed words on names [5, 9, 64, 91, 126, 164]: confirm exactly the 8 stated words are missed, that every 5-name
   projection is full, and that the missed set is affine with a parity check on four names that is not a sum of two-name
   equalities holding on the missed words. Say whether names 126 and 164 are upper-born (>= 94) and which knots make the
   fact (e.g. a minimal set of knots whose removal restores a missed word).
2. Recheck at least 10 other implied knots of varied kinds (choice with 1, 2 and 4 pairs, 'other' with 3 to 6 pairs) on
   their stages with your own code, and the controls (founder fixture, J lower eight-name set, {0,2,3,5} on the bare 94
   lower).
3. Recompute the frozen decision (per tape, size-matched, weighted by one over pairs, classes by D1 and D2) from
   implied_knots.json with your own code, and check analysis.json's verdicts.
4. Overclaims, in particular about "the kind does not change going up" given the sampler's bias toward small sets and the
   near-empty D1 upper class; and whether the D2 lower class (facts already on the bare lower) is read correctly.
Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
