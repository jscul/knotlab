# Referee brief: READER-GUARD-20261208-001

Independent referee for a study in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/READER-GUARD-20261208-001/referee-R1/ (your code, results, logs, report.md; return the full report in your reply if
the harness refuses report.md). Do not edit other files, commit, or stop other processes. .venv/bin/python from the
repository root; prlimit --as=8589934592; at most 20 minutes and one or two cores per run. Your own checks must not import
the authors' modules.

Read guard.py, guard.json, layer_up.py, layer_up.json, finding.md, and docs/CORRECTIONS.md's newest entry.
1. With your own SAT code, re-derive the guard's verdict on a sample: at least 6 items it passes (including 2 ladder joins
   from research/MISSING-CELLS-20261208-001/rows and 2 from research/SPARE-BITS-20261208-001/rows, and the built join on
   research/RUNNING-CLOSINGS-20261207-001/census/after10_s1.json birth 10) and at least 6 it fails (including
   research/MISSING-CELLS-20261208-001/census/l94_closed_s15.json birth 162, a spare-bits credit failing for 'no single
   necessary parent', and the cap-48 reading of birth 96 on research/TWO-CONSTITUENTS-20261208-001/tapes/closed_s1.json:
   panel 2,4,7,50,72,110, word 110100, causes 2,6,58,100, parents the closings at births 17 and 49). For each, decide
   yourself whether each part is a valid depth-one reading (an operand read directly on the panel has no lower cause).
2. Check the guard's logic for false refusals or acceptances (parents by omission, the greedy least set, causes per operand).
3. Recheck at least three of the depth-three pairs (the merged originals panel not full at the checkpoints) and five of
   the 'used as part' writes in layer_up.json; check the reuse claims for 139 closed seed 5 (births 134, 171, 251) and 94
   closed seed 33 (births 77, 92, 94, 165).
4. Overclaims in finding.md and the corrections entry.
Literal stage conventions: knot (a,b,c) gives clauses [a+1,b+1,c+1] and [-(a+1),-(b+1),-(c+1)]; stage before birth b is
the tape's 'base' (or, for tapes without one, the stored 47-original lower) followed by the first b-1 accepted knots;
cause indices index that list; a closing at birth p sits at index len(base)+p-1.
Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
