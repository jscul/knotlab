# Referee brief: SPARE-BITS-20261208-001

Independent referee for a study in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/SPARE-BITS-20261208-001/referee-R1/ (your code, results, logs, report.md; return the full report in your reply if
the harness refuses report.md). Do not edit other files, commit, or stop other processes. .venv/bin/python from the
repository root; prlimit --as=8589934592; at most 20 minutes and one or two cores per run (shared machine). Your own checks
must not import the authors' modules, except to run the generator as a black box, saying so.

Read instrument.md (frozen; frozen.sha256), gen_knob.py, bands.py, bands.json, bands_upper.py, bands_upper.json,
cells.json, recheck.json, rows/, census/*.json, tapes/*.json.
1. Generator: gen_knob.py must be the open A461 draw with only the old-third chance changed (no refusal). Black-box rerun of
   one tape prefix per arm (94 and 139 at chance 0.5 and 0.7); check no offer is refused for any rule, and the 9/10 rerun of
   the stored open seed-9 tape of the missing-cells study.
2. With your own SAT code on literal stages rebuilt from the tapes (base, then accepted knots; cause indices into that list;
   a parent closing at birth p sits at index len(base)+p-1), check at least ten of the 20 knob-arm joins spread over the
   four arms: full panel before, exactly word and complement lost after, each of four lower causes and each parent closing
   returning the word, four-to-three (a complete original at which the operand pair takes all four values before the write
   with the free name fixed, three after). Check each part is a credited closing at its own birth.
3. Recount cells.json (tapes with a join) and step 1's band tables and expectations from the censuses and tapes, with your
   own spare-bit computation (names present minus log2(4/3) times knots present, before the write).
4. Overclaims: in particular whether "the open law pays with no written rule" is stated within its scope (a changed
   weighting, stopped lowers, stored readings of a capped reader), and how the frozen step-1 verdict and the post-hoc
   refinement are presented.
Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
