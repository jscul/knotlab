# Referee brief: AGE-LAYER-20261208-001

Independent referee for a study in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/AGE-LAYER-20261208-001/referee-R1/ (your code, results, logs, report.md; return the full report in your reply if the
harness refuses report.md). Do not edit other files, commit, or stop other processes. .venv/bin/python from the repository
root; prlimit --as=8589934592; at most 20 minutes and one or two cores per run. Your own checks must not import the authors'
modules (you may run cohorts.py as a black box, saying so).

Read instrument.md (frozen; frozen.sha256), cohorts.py, analyze_age.py, analysis.json, posthoc.py, posthoc.json, out/*.json.
1. Reproduce one or two jobs (e.g. out/A_s9_b3000.json and out/l94_closed_s12.json) black-box, and recheck with your own SAT
   code at least 15 stored implied knots across arms and classes (missed words, every part free, knots per name).
2. Recompute the frozen decision per arm from out/*.json with your own code, including the permutation null, and the
   per-history signs. Check the verdicts in analysis.json.
3. The one-law 9/10 'lower richer' verdict: is it an artefact of the strata (e.g. the mean knots per name hiding a few
   very high-degree first names; sizes; hit weighting)? Try at least two other matchings (least and greatest knots per
   name; knots meeting the set in two or more names) and say whether the verdict survives.
4. The closed 94 'age, not layer' verdict: power (lesser-count total 273) and whether a difference of the kinds study's
   size could have been seen.
5. Overclaims in the study's records once written (finding.md, decision.md), and the predictions' scoring.
Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
