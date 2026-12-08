# Referee brief: NEIGHBOUR-THIRD-20261208-001 and OWN-OUTPUT-JOINS-20261208-001

Independent referee for two committed studies in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/NEIGHBOUR-THIRD-20261208-001/referee-R1/ (your code, results, logs; return the full report in your reply if the
harness refuses report.md). Do not edit other files, commit, or stop other processes. .venv/bin/python from the repository root;
prlimit --as=8589934592; at most 20 minutes and one or two cores per run (shared machine). Your own checks must not import
the authors' modules, except to run the frozen reader or simulator as a black box, saying so.

A. NEIGHBOUR-THIRD-20261208-001 (read instrument.md, frozen.sha256, third_sim.py, finding.md, decision.md, analyse.py,
   differences.py, analysis.json, differences.json, census/*.json, tapes/*.log):
   1. Recount the band counts by start and draw from the census JSONs (neighbour) and
      research/RUNNING-CLOSINGS-20261207-001/census/*.json (uniform), excluding the built join at birth 10.
   2. Check that third_sim.py's 'either' draw matches the instrument's definition (uniform among names sharing a knot with
      either payer name, payer names excluded) and that the uniform rule reproduces a stored uniform tape (black-box rerun of
      one tape prefix is enough).
   3. Recompute the counting tests and the claim "not significant at four tapes a side"; check the per-offer figures and the
      two stated logging faults.
   4. Overclaims in finding.md and decision.md.
B. OWN-OUTPUT-JOINS-20261208-001 (read instrument.md, frozen.sha256, regrade.py, regrade/finding.md, regrade/*.json, decision.md):
   1. Confirm each of the 16 rows against the JSONs, and independently recheck with your own SAT code at least four of the
      cap-48 depth-one readings and the control's depth-two reading on literal stages rebuilt from the tapes.
   2. Check the claim that none of the 15 reaches depth two is stated within its scope.
Verdict first: confirmed / confirmed with fixes / refuted, per study. Report what you could not check.
